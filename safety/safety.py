"""Unified safety-data backend used by the compound pipeline."""

import re
from typing import Any, Callable, Dict, Iterable, Optional

from .sds_fetch import (
    SDSData,
    SDSOutput,
    SDSLink1,
    SDSLink2,
    SDSLink3,
    SDSLink4,
    SDSLink5,
    get_sds_data,
    search_sds_pdfs,
)
from .wiki_backend import (
    WikiData,
    WikiFetch,
    WikiMainHazards,
    WikiNFPA,
    WikiOutput,
    WikiPictograms,
    WikiPrecautionary,
    WikiSignalWord,
    WikiHazardStatements,
)

SDSFetch = search_sds_pdfs


def fetch_wikipedia_safety(compound_names: Iterable[str]) -> Optional[Dict[str, str]]:
    """Fetch the first available Wikipedia safety profile for compound names."""
    for name in compound_names:
        result = WikiFetch(name)
        if result:
            rows, source_url = result
            data = WikiData(rows)
            data["source_url"] = source_url
            return data
    return None


def fetch_sds_safety(compound_names: Iterable[str]) -> Optional[Dict[str, str]]:
    """Fetch SDS PDF links for the first compound name with matching results."""
    for name in compound_names:
        links = SDSFetch(name)
        if links:
            return SDSData(links)
    return None


def parse_pubchem_ghs(
    data: Dict[str, Any], legacy_precautionary_format: bool = False
) -> Dict[str, Any]:
    """Extract PubChem GHS classification fields from a PUG View response."""
    result = {
        "pictograms": [],
        "signal_word": None,
        "ghs_statements": [],
        "precautionary_codes": [],
    }

    record = (data or {}).get("Record") or {}
    stack = list(record.get("Section") or [])
    ghs_section = None
    while stack:
        section = stack.pop()
        if not isinstance(section, dict):
            continue
        if (section.get("TOCHeading") or "").strip().lower() == "ghs classification":
            ghs_section = section
            break
        stack.extend(section.get("Section") or [])

    if not ghs_section:
        return result

    for info in ghs_section.get("Information") or []:
        name = (info.get("Name") or "").strip().lower()
        value = (info.get("Value") or {}).get("StringWithMarkup") or []
        if name == "pictogram(s)":
            result["pictograms"] = [
                markup["Extra"]
                for row in value
                for markup in row.get("Markup") or []
                if markup.get("Extra")
            ]
        elif name == "signal":
            strings = [row["String"] for row in value if row.get("String")]
            result["signal_word"] = strings[0] if strings else None
        elif name == "ghs hazard statements":
            result["ghs_statements"] = [
                row["String"] for row in value if row.get("String")
            ]
        elif name == "precautionary statement codes":
            strings = [row["String"] for row in value if row.get("String")]
            if legacy_precautionary_format:
                merged = strings[0] if strings else ""
                cleaned = merged.replace("and", "")
            else:
                merged = ", ".join(strings)
                cleaned = merged.replace(" and ", ",").replace(";", ",")
            result["precautionary_codes"] = [
                part.strip() for part in cleaned.split(",") if part.strip()
            ]

    return result


def nfpa_is_verified(nfpa_value):
    """Return whether an NFPA value is already in the labeled format."""
    if not nfpa_value or nfpa_value.lower() == "not found":
        return True
    return nfpa_value.startswith("H:")


def repair_cached_nfpa(compound, log: Callable[[str], None]):
    """Correct legacy cached NFPA values using the compound's Wikipedia names."""
    if not isinstance(compound, dict):
        return compound

    wiki = compound.get("Wikipedia")
    if not isinstance(wiki, dict):
        return compound

    nfpa = wiki.get("NFPA 704")
    if nfpa_is_verified(nfpa):
        return compound

    pubchem = compound.get("PubChem") or {}
    synonyms = pubchem.get("Synonyms") or [pubchem.get("Title") or ""]
    names = [name for name in synonyms if name]

    for name in names:
        try:
            result = WikiFetch(name)
            if not result:
                continue
            rows, _ = result
            fresh_nfpa = WikiNFPA(rows)
            if fresh_nfpa and fresh_nfpa.lower() != "not found":
                log(f"[NFPA] corrected '{nfpa}' → '{fresh_nfpa}' for '{name}'")
                wiki["NFPA 704"] = fresh_nfpa
                return compound
        except Exception as exc:
            log(f"[NFPA] re-fetch failed for '{name}': {exc}")
            continue

    log(f"[NFPA] could not re-verify for synonyms={names}, keeping '{nfpa}'")
    parts = re.findall(r"[0-9A-Za-z]+", nfpa or "")
    if len(parts) >= 3:
        wiki["NFPA 704"] = "H:{}, F:{}, R:{}, S:{}".format(
            parts[0], parts[1], parts[2], parts[3] if len(parts) > 3 else ""
        )
        log(f"[NFPA] best-effort conversion: '{nfpa}' → '{wiki['NFPA 704']}'")

    return compound


__all__ = [
    "SDSData",
    "SDSFetch",
    "SDSOutput",
    "SDSLink1",
    "SDSLink2",
    "SDSLink3",
    "SDSLink4",
    "SDSLink5",
    "get_sds_data",
    "WikiData",
    "WikiFetch",
    "WikiMainHazards",
    "WikiNFPA",
    "WikiOutput",
    "WikiPictograms",
    "WikiPrecautionary",
    "WikiSignalWord",
    "WikiHazardStatements",
    "fetch_sds_safety",
    "fetch_wikipedia_safety",
    "nfpa_is_verified",
    "parse_pubchem_ghs",
    "repair_cached_nfpa",
    "search_sds_pdfs",
]
