import os
from typing import Dict, List

import requests


_SERPER_KEY_INDEX = 0
_REQUEST_HEADERS = {
    "User-Agent": "LabBuddy-SDS/1.0 (+https://labbuddy.org; info@labbuddy.org)",
}


def _load_serper_keys() -> List[str]:
    """
    Load API keys from environment.
    Primary: SERPER_API_KEYS (comma-separated)
    Fallback: SERPER_API_KEY (single key)
    """
    keys_csv = os.getenv("SERPER_API_KEYS", "")
    keys = [k.strip() for k in keys_csv.split(",") if k.strip()]
    if keys:
        return keys

    single = os.getenv("SERPER_API_KEY", "").strip()
    return [single] if single else []


def serper_google_search(query: str, max_results: int = 10, timeout: int = 15) -> List[dict]:
    """
    Search via Serper Google API and return organic result objects.
    Returns an empty list when API key is missing or request fails.
    """
    global _SERPER_KEY_INDEX

    keys = _load_serper_keys()
    if not keys:
        return []

    url = "https://google.serper.dev/search"
    payload = {"q": query, "num": max_results}

    # Round-robin start point; try each key once per request.
    start_idx = _SERPER_KEY_INDEX % len(keys)
    for offset in range(len(keys)):
        idx = (start_idx + offset) % len(keys)
        api_key = keys[idx]
        headers = {
            "X-API-KEY": api_key,
            "Content-Type": "application/json",
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)
            response.raise_for_status()
            body = response.json()
            organic = body.get("organic", [])
            # advance pointer for next call
            _SERPER_KEY_INDEX = (idx + 1) % len(keys)
            return organic if isinstance(organic, list) else []
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else None
            if status in (403, 429):
                continue
            return []
        except requests.RequestException:
            continue
        except ValueError:
            return []

    return []

def filter_and_rank_links(organic_results: List[dict]) -> List[str]:
    """
    Keep filtering minimal: extract links and dedupe while preserving
    Serper's original ordering.
    """
    seen = set()
    links: List[str] = []

    for item in organic_results:
        if not isinstance(item, dict):
            continue
        link = str(item.get("link", "")).strip()
        if not link or link in seen:
            continue
        seen.add(link)
        links.append(link)

    return links


def _header_has_pdf_signal(headers: requests.structures.CaseInsensitiveDict) -> bool:
    content_type = str(headers.get("Content-Type", "")).lower()
    content_disposition = str(headers.get("Content-Disposition", "")).lower()
    return ("application/pdf" in content_type) or (".pdf" in content_disposition)


def _looks_like_pdf_url(url: str) -> bool:
    # Fast allow-list signal before network checks.
    return str(url or "").lower().split("?", 1)[0].endswith(".pdf")


def _is_valid_pdf_link(url: str, timeout: int = 8) -> bool:
    """
    Validate a URL as a real PDF without downloading full files.
    Strategy:
    1) HEAD request checks PDF headers when available.
    2) Fallback GET with Range to verify headers or magic bytes (%PDF-).
    """
    url = str(url or "").strip()
    if not url:
        return False

    get = None
    try:
        head = requests.head(
            url,
            headers=_REQUEST_HEADERS,
            timeout=timeout,
            allow_redirects=True,
        )
        if head.status_code < 400 and _header_has_pdf_signal(head.headers):
            return True
    except requests.RequestException:
        pass

    try:
        get = requests.get(
            url,
            headers={**_REQUEST_HEADERS, "Range": "bytes=0-1023"},
            timeout=timeout,
            allow_redirects=True,
            stream=True,
        )
        if get.status_code >= 400:
            return False
        if _header_has_pdf_signal(get.headers):
            return True

        first_chunk = b""
        for chunk in get.iter_content(chunk_size=1024):
            if chunk:
                first_chunk = chunk
                break
        return first_chunk.startswith(b"%PDF-")
    except requests.RequestException:
        return False
    finally:
        if get is not None:
            try:
                get.close()
            except Exception:
                pass


def search_sds_pdfs(compound: str, top_n: int = 5) -> List[str]:
    """
    Pipeline-compatible SDS fetcher used by main.py.
    Returns top N SDS links as a list.
    """
    compound = (compound or "").strip()
    if not compound:
        return []

    query = f"sds for {compound}"
    raw_results = serper_google_search(query, max_results=max(top_n * 6, 20))
    ranked_links = filter_and_rank_links(raw_results)

    validated: List[str] = []
    # Bound validation work to keep latency predictable.
    max_candidates = max(top_n * 4, 12)
    candidates = ranked_links[:max_candidates]
    prioritized = [x for x in candidates if _looks_like_pdf_url(x)]
    fallback = [x for x in candidates if not _looks_like_pdf_url(x)]

    for link in prioritized + fallback:
        if _is_valid_pdf_link(link):
            validated.append(link)
            if len(validated) >= top_n:
                break

    return validated


def SDSData(links: List[str], top_n: int = 5) -> Dict[str, str]:
    data: Dict[str, str] = {}
    links = links or []
    for i in range(top_n):
        key = f"SDS_Link_{i + 1}"
        data[key] = links[i] if i < len(links) else ""
    return data


def SDSLink1(data: Dict[str, str]) -> str:
    return (data or {}).get("SDS_Link_1", "")


def SDSLink2(data: Dict[str, str]) -> str:
    return (data or {}).get("SDS_Link_2", "")


def SDSLink3(data: Dict[str, str]) -> str:
    return (data or {}).get("SDS_Link_3", "")


def SDSLink4(data: Dict[str, str]) -> str:
    return (data or {}).get("SDS_Link_4", "")


def SDSLink5(data: Dict[str, str]) -> str:
    return (data or {}).get("SDS_Link_5", "")


def SDSOutput(data: Dict[str, str]) -> None:
    print("\n===== SDS PDF LINKS =====")
    data = data or {}
    for i in range(1, 6):
        link = data.get(f"SDS_Link_{i}", "")
        if link:
            print(f"{i}. {link}")


def get_sds_data(compound: str, top_n: int = 5) -> Dict[str, str]:
    """
    Backward-compatible helper for callers that expect dict output directly.
    """
    return SDSData(search_sds_pdfs(compound, top_n=top_n), top_n=top_n)


if __name__ == "__main__":
    compound_name = "Ethanol"
    links = search_sds_pdfs(compound_name, top_n=5)
    results = SDSData(links)
    SDSOutput(results)
