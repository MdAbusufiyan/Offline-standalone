# wiki_backend.py
import requests
from bs4 import BeautifulSoup
import re


# ---------- 1. FETCH PAGE (ONLY NETWORK CALL) ----------
def WikiFetch(name):

    url = "https://en.wikipedia.org/wiki/" + name.replace(" ", "_")
    # Wikipedia requires contact info (email or website) in the User-Agent
    # Example: "AppName/1.0 (https://myapp.com; admin@myapp.com)"
    headers = {"User-Agent": "LabBuddy/1.0 (https://labbuddy.org; info@labbuddy.org)"}

    response = requests.get(url, headers=headers, timeout=15)
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    infobox = soup.find("table", class_="infobox")

    if not infobox:
        return None

    return infobox.find_all("tr"), response.url


def _parse_nfpa_diamond(cell):
    """
    Extract NFPA 704 values from a Wikipedia infobox cell.

    Returns a string like "H:2, F:3, R:0, S:" with labeled keys so the
    frontend never depends on positional order.

    Strategy (in priority order):
      1. Parse color-coded <div> elements (modern Wikipedia template).
      2. Parse <area> alt-text from the image map (always present).
      3. Fallback: return None so the caller can try other extraction.
    """

    # ── Strategy 1: color-coded divs ──
    diamond = cell.find("div", class_="nfpa-704-diamond")
    if diamond:
        vals = {}
        # Blue = Health, Red = Flammability, Yellow = Reactivity
        color_map = {"blue": "H", "red": "F", "yellow": "R"}
        for color, key in color_map.items():
            div = diamond.find("div", class_=lambda c: c and f"nfpa-704-diamond-{color}" in c)
            if div:
                vals[key] = div.get_text(strip=True)

        # White = Special  (class varies: white-wors, white-wox, etc.)
        for div in diamond.find_all("div", class_=lambda c: c and "nfpa-704-diamond-white" in str(c)):
            txt = div.get_text(strip=True)
            if txt:
                vals["S"] = txt
                break

        if vals.get("H") or vals.get("F") or vals.get("R"):
            return "H:{}, F:{}, R:{}, S:{}".format(
                vals.get("H", "-"), vals.get("F", "-"),
                vals.get("R", "-"), vals.get("S", ""),
            )

    # ── Strategy 2: <area> alt-text ──
    areas = cell.find_all("area")
    if areas:
        vals = {}
        for area in areas:
            alt = (area.get("alt") or area.get("title") or "").lower()
            # alt looks like "Health 2: …" or "Flammability 3: …"
            m = re.match(r"(health|flammability|instability|reactivity|special)\s*(\d?)", alt)
            if m:
                label = m.group(1)
                value = m.group(2)
                if label == "health":
                    vals["H"] = value
                elif label == "flammability":
                    vals["F"] = value
                elif label in ("instability", "reactivity"):
                    vals["R"] = value
                elif label == "special":
                    # Special may have text like "W" or "OX" after the number
                    code = re.search(r":\s*(.+)", alt)
                    vals["S"] = code.group(1).strip() if code else ""

        if vals.get("H") or vals.get("F") or vals.get("R"):
            return "H:{}, F:{}, R:{}, S:{}".format(
                vals.get("H", "-"), vals.get("F", "-"),
                vals.get("R", "-"), vals.get("S", ""),
            )

    return None


def _extract_field(rows, field_name):

    hazards_started = False

    for row in rows:

        header = row.find("th")

        # Detect Hazards section start
        if header and "Hazards" in header.get_text():
            hazards_started = True
            continue

        # Stop when next section begins
        if hazards_started and header:
            break

        if hazards_started:
            cells = row.find_all("td")

            if len(cells) == 2:
                label = cells[0].get_text(" ", strip=True)

                if field_name.lower() in label.lower():

                    # ---------- TEXT EXTRACTION ----------
                    text_value = cells[1].get_text(" ", strip=True)

                    # ---------- IMAGE EXTRACTION ----------
                    imgs = cells[1].find_all("img")

                    img_labels = []
                    for img in imgs:
                        alt = img.get("alt")
                        title = img.get("title")

                        if alt:
                            img_labels.append(alt)
                        elif title:
                            img_labels.append(title)

                    # ---------- SPECIAL HANDLING : NFPA ----------
                    if "nfpa" in field_name.lower():
                        nfpa = _parse_nfpa_diamond(cells[1])
                        if nfpa:
                            return nfpa
                    
                    # ---------- IMAGE EXTRACTION (PICTOGRAMS ETC) ----------
                    if img_labels:
                        return ", ".join(img_labels)

                    # ---------- DEFAULT TEXT ----------
                    return text_value


    return ""

def WikiMainHazards(rows):
    return _extract_field(rows, "Main hazards")

def WikiPictograms(rows):
    return _extract_field(rows, "Pictograms")

def WikiSignalWord(rows):
    return _extract_field(rows, "Signal word")

def WikiHazardStatements(rows):
    return _extract_field(rows, "Hazard statements")

def WikiPrecautionary(rows):
    return _extract_field(rows, "Precautionary statements")

def WikiNFPA(rows):
    return _extract_field(rows, "NFPA 704")

def WikiData(rows):

    def normalize(value):
        return value if value else "Not found"

    return {
        "Main hazards": normalize(WikiMainHazards(rows)),
        "Pictograms": normalize(WikiPictograms(rows)),
        "Signal word": normalize(WikiSignalWord(rows)),
        "Hazard statements": normalize(WikiHazardStatements(rows)),
        "Precautionary statements": normalize(WikiPrecautionary(rows)),
        "NFPA 704": normalize(WikiNFPA(rows)),
    }


def WikiOutput(data):

    print("\n===== WIKIPEDIA OUTPUT =====")

    if not data:
        print("No Wikipedia hazard data found.")
        return

    for k, v in data.items():
        print(f"{k}: {v}")
