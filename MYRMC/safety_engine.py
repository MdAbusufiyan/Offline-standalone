"""Chemical safety lookups and local cache for the Tkinter safety UI."""

import hashlib
import importlib
import json
import os
import re
import sys
from types import ModuleType
from pathlib import Path
from urllib.parse import quote

import requests


if getattr(sys, "frozen", False):
    _ROOT = Path(sys._MEIPASS)
    _BACKEND_DIRS = [_ROOT / "MYRMC", _ROOT / "add-ons" / "safety"]
else:
    _ROOT = Path(__file__).resolve().parent.parent
    _BACKEND_DIRS = [Path(__file__).resolve().parent, _ROOT / "add-ons" / "safety"]
_BACKEND_NAME = "_rmc_safety_backend"


def _load_backend():
    if not (_BACKEND_DIRS[0] / "safety_backend.py").is_file():
        raise ImportError(f"Safety backend not found in {_BACKEND_DIRS[0]}")
    package = sys.modules.get(_BACKEND_NAME)
    if package is None:
        # Keep the backend in MYRMC while resolving its provider modules from
        # the existing add-ons/safety directory. Skip that folder's initializer,
        # which imports the UI and would create a circular import.
        package = ModuleType(_BACKEND_NAME)
        package.__path__ = [str(path) for path in _BACKEND_DIRS if path.is_dir()]
        package.__package__ = _BACKEND_NAME
        sys.modules[_BACKEND_NAME] = package
    return importlib.import_module(f"{_BACKEND_NAME}.safety_backend")


_providers = _load_backend()
fetch_sds_safety = _providers.fetch_sds_safety
fetch_wikipedia_safety = _providers.fetch_wikipedia_safety
parse_pubchem_ghs = _providers.parse_pubchem_ghs


def _cache_paths():
    base = os.getenv("LOCALAPPDATA") or os.path.expanduser("~")
    folder = Path(base) / "LabBuddy" / "backend"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "chemical_cache.json", folder / "chemical_cache.sig"


class SafetyEngine:
    """Fetch PubChem, Wikipedia, and SDS data and retain verified cache data."""

    def __init__(self):
        self.cache_file, self.signature_file = _cache_paths()
        self.cache = self._load_cache()

    def _load_cache(self):
        try:
            raw = self.cache_file.read_bytes()
            signature = self.signature_file.read_text(encoding="utf-8").strip()
            if hashlib.sha256(raw).hexdigest() != signature:
                return {}
            value = json.loads(raw.decode("utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError, UnicodeError):
            return {}

    def _save_cache(self):
        raw = json.dumps(self.cache, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        self.cache_file.write_bytes(raw)
        self.signature_file.write_text(hashlib.sha256(raw).hexdigest(), encoding="utf-8")

    @staticmethod
    def _get(url, **kwargs):
        response = requests.get(url, timeout=15, **kwargs)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def suggestions(query, limit=10):
        query = quote((query or "").strip(), safe="")
        if not query:
            return []
        try:
            response = requests.get(
                f"https://pubchem.ncbi.nlm.nih.gov/rest/autocomplete/compound/{query}/json?limit={limit}",
                timeout=3,
            )
            response.raise_for_status()
            return response.json().get("dictionary_terms", {}).get("compound", [])[:limit]
        except (requests.RequestException, ValueError):
            return []

    def cached_suggestions(self, query, limit=6):
        prefix = re.sub(r"\s+", " ", (query or "").strip().casefold())
        results = []
        seen = set()
        for record in list(self.cache.values()):
            if not isinstance(record, dict):
                continue
            name = record.get("name", "")
            normalized = re.sub(r"\s+", " ", name.casefold())
            if normalized.startswith(prefix) and normalized not in seen:
                results.append(name)
                seen.add(normalized)
                if len(results) >= limit:
                    break
        return results

    @staticmethod
    def load_visuals(result):
        """Download structure and GHS image bytes without touching Tkinter."""
        structure = None
        try:
            url = (result or {}).get("image")
            if url:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                structure = response.content
        except requests.RequestException:
            pass

        pictograms = []
        for item in ((result or {}).get("ghs") or {}).get("pictograms", []):
            try:
                url = (item.get("url") or "").replace(".svg", ".gif")
                if not url:
                    continue
                response = requests.get(url, timeout=5)
                response.raise_for_status()
                pictograms.append((response.content, item.get("label", "")))
            except requests.RequestException:
                continue
        return structure, pictograms

    def search(self, query):
        """Return a unified safety profile; use the verified local copy offline."""
        query = (query or "").strip()
        if not query:
            raise ValueError("Enter a chemical name or identifier.")
        key = re.sub(r"\s+", " ", query.casefold())
        try:
            result = self._search_online(query)
            for alias in result.get("aliases", []) + [result.get("name", "")]:
                alias_key = re.sub(r"\s+", " ", alias.casefold()).strip()
                if alias_key:
                    self.cache[alias_key] = result
            self.cache[key] = result
            try:
                self._save_cache()
            except OSError:
                pass
            return result
        except (requests.RequestException, ValueError, KeyError, IndexError) as exc:
            cached = self.cache.get(key)
            if not cached:
                cached = next((record for record in self.cache.values()
                               if isinstance(record, dict) and key in {
                                   re.sub(r"\s+", " ", str(record.get(field, "")).casefold()).strip()
                                   for field in ("name", "cas", "iupac", "smiles")
                               }), None)
            if cached:
                return self._normalize_cached(cached)
            try:
                wikipedia = fetch_wikipedia_safety([query]) or {}
            except Exception:
                wikipedia = {}
            try:
                sds = fetch_sds_safety([query]) or {}
            except Exception:
                sds = {}
            if wikipedia or sds:
                return {
                    "name": query, "cid": None, "cas": "Not available",
                    "formula": "Not available", "mw": "Not available",
                    "density": None, "density_unit": "", "iupac": "Not available",
                    "smiles": "Not available", "image": "", "aliases": [query],
                    "ghs": {"pictograms": [], "signal_word": "", "statements": [], "precautionary": []},
                    "wikipedia": wikipedia, "sds": sds, "from_cache": False,
                }
            raise RuntimeError(f"Could not retrieve data for '{query}': {exc}") from exc

    @staticmethod
    def _normalize_cached(record):
        result = dict(record)
        raw_ghs = result.get("ghs") or []
        if isinstance(raw_ghs, list):
            result["ghs"] = {
                "pictograms": [], "signal_word": "", "statements": raw_ghs,
                "precautionary": [],
            }
        elif isinstance(raw_ghs, str):
            result["ghs"] = {
                "pictograms": [], "signal_word": "", "statements": [raw_ghs],
                "precautionary": [],
            }
        result.setdefault("name", result.get("name", "Not available"))
        result.setdefault("formula", "Not available")
        result.setdefault("mw", result.get("mw", "Not available"))
        result.setdefault("density", result.get("dens"))
        result.setdefault("density_unit", result.get("dens_u", ""))
        result.setdefault("iupac", "Not available")
        result.setdefault("smiles", "Not available")
        result.setdefault("image", result.get("img", ""))
        result.setdefault("wikipedia", result.get("wikipedia_safety", {}))
        result.setdefault("sds", result.get("sds_links", {}))
        result["from_cache"] = True
        return result

    def _search_online(self, query):
        encoded = quote(query, safe="")
        base = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
        data = self._get(f"{base}/compound/name/{encoded}/property/IUPACName,MolecularFormula,MolecularWeight,CanonicalSMILES/JSON")
        prop = data["PropertyTable"]["Properties"][0]
        cid = prop["CID"]

        synonyms = []
        try:
            syn_data = self._get(f"{base}/compound/cid/{cid}/synonyms/JSON")
            synonyms = syn_data["InformationList"]["Information"][0].get("Synonym", [])
        except (requests.RequestException, KeyError, IndexError, ValueError):
            pass
        cas = next((name for name in synonyms if re.fullmatch(r"\d{2,7}-\d{2}-\d", name)), "Not available")

        view = {}
        try:
            view = self._get(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/{cid}/JSON")
        except (requests.RequestException, ValueError):
            pass
        ghs = self._parse_ghs(view)
        density, density_unit = self._parse_density(view)
        names = list(dict.fromkeys(name for name in (prop.get("IUPACName"), query, *synonyms[:8]) if name))
        try:
            wikipedia = fetch_wikipedia_safety(names) or {}
        except Exception:
            wikipedia = {}
        try:
            sds = fetch_sds_safety(names) or {}
        except Exception:
            sds = {}

        return {
            "name": query,
            "cid": cid,
            "cas": cas,
            "formula": prop.get("MolecularFormula", "Not available"),
            "mw": prop.get("MolecularWeight", "Not available"),
            "density": density,
            "density_unit": density_unit,
            "iupac": prop.get("IUPACName", "Not available"),
            "smiles": prop.get("ConnectivitySMILES") or prop.get("CanonicalSMILES", "Not available"),
            "image": f"https://pubchem.ncbi.nlm.nih.gov/image/imgsrv.fcgi?cid={cid}&t=l",
            "aliases": list(dict.fromkeys([query, *synonyms[:25]])),
            "ghs": ghs,
            "wikipedia": wikipedia,
            "sds": sds,
            "from_cache": False,
        }

    @staticmethod
    def _walk_sections(data):
        stack = list((data.get("Record") or {}).get("Section") or [])
        while stack:
            section = stack.pop()
            if isinstance(section, dict):
                yield section
                stack.extend(section.get("Section") or [])

    @classmethod
    def _parse_ghs(cls, data):
        parsed = parse_pubchem_ghs(data)
        result = {
            "pictograms": [],
            "signal_word": parsed.get("signal_word") or "",
            "statements": parsed.get("ghs_statements", []),
            "precautionary": parsed.get("precautionary_codes", []),
        }
        section = next((s for s in cls._walk_sections(data)
                        if (s.get("TOCHeading") or "").casefold() == "ghs classification"), None)
        if not section:
            return result
        for info in section.get("Information") or []:
            name = (info.get("Name") or "").casefold()
            value = (info.get("Value") or {})
            rows = value.get("StringWithMarkup") or []
            if name == "pictogram(s)":
                for row in rows:
                    for markup in row.get("Markup") or []:
                        if markup.get("Type") == "Icon" and markup.get("URL"):
                            result["pictograms"].append({
                                "url": markup["URL"], "label": markup.get("Extra", "")
                            })
        return result

    @staticmethod
    def _parse_density(data):
        for section in SafetyEngine._walk_sections(data):
            if section.get("TOCHeading") != "Experimental Properties":
                continue
            for prop in section.get("Section") or []:
                if "density" not in (prop.get("TOCHeading") or "").casefold():
                    continue
                for info in prop.get("Information") or []:
                    value = info.get("Value") or {}
                    rows = value.get("StringWithMarkup") or []
                    text = rows[0].get("String", "") if rows else value.get("StringValue", "")
                    match = re.search(r"([\d.]+)", text)
                    if match:
                        return float(match.group(1)), "g/mL"
        return None, ""
