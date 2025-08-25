from __future__ import annotations
from typing import List, Dict
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from .mock_data import MOCK_STATES, MOCK_COMMISSIONS, MOCK_CASES
from app.core.config import settings
from app.utils.parser import parse_states_from_html, parse_commissions_from_json, parse_cases_table

class BaseJagritiClient:
    async def get_states(self) -> List[Dict]:
        raise NotImplementedError
    async def get_commissions(self, state_id: int) -> List[Dict]:
        raise NotImplementedError
    async def search(self, search_type: str, state_text: str, commission_text: str, search_value: str) -> List[Dict]:
        raise NotImplementedError

class MockJagritiClient(BaseJagritiClient):
    async def get_states(self) -> List[Dict]:
        return MOCK_STATES
    async def get_commissions(self, state_id: int) -> List[Dict]:
        return MOCK_COMMISSIONS.get(state_id, [])
    async def search(self, search_type: str, state_text: str, commission_text: str, search_value: str) -> List[Dict]:
        # Filter mock by a naive contains
        sv = search_value.lower()
        out = []
        for row in MOCK_CASES:
            hay = " ".join([row.get("complainant",""), row.get("respondent",""), row.get("complainant_advocate",""), row.get("respondent_advocate","")]).lower()
            if sv in hay:
                out.append(row)
        return out

class RemoteJagritiClient(BaseJagritiClient):
    def __init__(self):
        self.base_url = settings.base_url.rstrip("/")
        self.search_page_path = settings.search_page_path
        self.commissions_ajax_path = settings.commissions_ajax_path
        self.search_api_path = settings.search_api_path
        self.bypass_captcha = settings.bypass_captcha
        self._client = httpx.AsyncClient(follow_redirects=True, timeout=30)

    async def close(self):
        await self._client.aclose()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=6), reraise=True)
    async def _get(self, path: str):
        url = self.base_url + path
        r = await self._client.get(url, headers=self._ua())
        r.raise_for_status()
        return r

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=6), reraise=True)
    async def _post(self, path: str, data=None, json=None, headers=None):
        url = self.base_url + path
        r = await self._client.post(url, data=data, json=json, headers=headers or self._ua())
        r.raise_for_status()
        return r

    def _ua(self):
        return {"User-Agent": "Mozilla/5.0 LexiDCDRC/1.0 (+https://lexi.sg)"}

    async def get_states(self) -> List[Dict]:
        # Load the advanced search page and parse the states <select>
        resp = await self._get(self.search_page_path)
        states = parse_states_from_html(resp.text)
        return states

    async def get_commissions(self, state_id: int) -> List[Dict]:
        # Many ASP.NET pages expose an AJAX endpoint returning JSON list of districts/commissions
        # The exact path is configurable via env var
        try:
            resp = await self._post(self.commissions_ajax_path, json={"stateId": state_id})
            commissions = parse_commissions_from_json(resp.json())
            if commissions:
                return commissions
        except Exception:
            pass
        # Fallback: try form-encoded
        try:
            resp = await self._post(self.commissions_ajax_path, data={"stateId": state_id})
            commissions = parse_commissions_from_json(resp.json())
            if commissions:
                return commissions
        except Exception:
            pass
        # If still nothing, return empty and let caller handle
        return []

    async def search(self, search_type: str, state_text: str, commission_text: str, search_value: str) -> List[Dict]:
        # Resolve IDs by name
        states = await self.get_states()
        state_map = {s["name"].strip().upper(): s["id"] for s in states}
        state_id = state_map.get(state_text.strip().upper())
        if not state_id:
            return []

        commissions = await self.get_commissions(state_id)
        comm_map = {c["name"].strip().upper(): c["id"] for c in commissions}
        commission_id = comm_map.get(commission_text.strip().upper())
        if not commission_id:
            return []

        # Build payload aligned with portal expectations (these keys may need adjustment based on DevTools inspection)
        payload = {
            "stateId": state_id,
            "commissionId": commission_id,
            "searchType": search_type,         # e.g., 'complainant'
            "searchValue": search_value,
            "orderType": "DailyOrders",        # restrict to Daily Orders
            "dateFilter": "FilingDate",        # default date filter
            "captcha": "" if self.bypass_captcha else None
        }

        # Try JSON first, then form data
        try:
            r = await self._post(self.search_api_path, json=payload)
            try:
                data = r.json()
                # If the API returns JSON rows, normalize keys
                if isinstance(data, list):
                    return [self._normalize_json_case(d) for d in data]
            except Exception:
                pass
            # If HTML, parse table
            rows = parse_cases_table(r.text)
            return rows
        except Exception:
            # Form-encoded fallback
            r = await self._post(self.search_api_path, data=payload)
            try:
                data = r.json()
                if isinstance(data, list):
                    return [self._normalize_json_case(d) for d in data]
            except Exception:
                pass
            rows = parse_cases_table(r.text)
            return rows

    def _normalize_json_case(self, d: Dict) -> Dict:
        # map commonly seen keys → API schema
        return {
            "case_number": d.get("caseNumber") or d.get("case_no") or d.get("CaseNo") or "",
            "case_stage": d.get("caseStage") or d.get("stage") or "",
            "filing_date": d.get("filingDate") or d.get("regnDate") or d.get("date") or "",
            "complainant": d.get("complainant") or d.get("petitioner") or "",
            "complainant_advocate": d.get("complainantAdvocate") or d.get("petitionerAdvocate") or "",
            "respondent": d.get("respondent") or d.get("oppositeParty") or "",
            "respondent_advocate": d.get("respondentAdvocate") or d.get("oppositePartyAdvocate") or "",
            "document_link": d.get("documentLink") or d.get("link") or ""
        }

def get_jagriti_client() -> BaseJagritiClient:
    if settings.mode == "live":
        return RemoteJagritiClient()
    return MockJagritiClient()
