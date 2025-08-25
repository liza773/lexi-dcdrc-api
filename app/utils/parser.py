from bs4 import BeautifulSoup
from typing import List, Dict, Any

def parse_states_from_html(html: str) -> List[dict]:
    soup = BeautifulSoup(html, "lxml")
    options = []
    # Try multiple likely selectors
    candidates = soup.select("select#StateId option") or soup.select("select[name='StateId'] option") or soup.select("select[id*='state'] option")
    for opt in candidates:
        val = (opt.get("value") or "").strip()
        text = (opt.text or "").strip()
        if val and text and text.upper() != "SELECT":
            options.append({"id": int(val), "name": text})
    return options

def parse_commissions_from_json(json_like: Any) -> List[dict]:
    # Expecting list of { "value":123, "text":"District Name" } or {id,name}
    out = []
    if isinstance(json_like, list):
        for item in json_like:
            if isinstance(item, dict):
                idv = item.get("value") or item.get("id")
                name = item.get("text") or item.get("name")
                if idv and name:
                    out.append({"id": int(idv), "name": name})
    return out

def parse_cases_table(html: str) -> List[Dict[str, str]]:
    soup = BeautifulSoup(html, "lxml")
    table = soup.find("table")
    rows = []
    if not table:
        return rows
    # heuristic: find header positions
    headers = [th.get_text(strip=True).lower() for th in table.find_all("th")]
    for tr in table.find_all("tr"):
        tds = tr.find_all("td")
        if not tds:
            continue
        vals = [td.get_text(strip=True) for td in tds]
        link = tr.find("a")
        href = link.get("href") if link else ""
        row = {
            "case_number": _pick(headers, vals, ["case no", "case number", "caseno", "caseid"]),
            "case_stage": _pick(headers, vals, ["stage", "case stage", "status"]),
            "filing_date": _pick(headers, vals, ["filing date", "date of filing", "regn date", "date"]),
            "complainant": _pick(headers, vals, ["complainant", "petitioner"]),
            "complainant_advocate": _pick(headers, vals, ["complainant advocate", "petitioner advocate", "advocate (complainant)"]),
            "respondent": _pick(headers, vals, ["respondent", "opposite party"]),
            "respondent_advocate": _pick(headers, vals, ["respondent advocate", "opposite party advocate", "advocate (respondent)"]),
            "document_link": href
        }
        rows.append(row)
    return rows

def _pick(headers, vals, candidates):
    for c in candidates:
        for i, h in enumerate(headers):
            if c in h:
                if i < len(vals):
                    return vals[i]
    # fallback: return first/empty
    return vals[0] if vals else ""
