from typing import List
from fastapi import APIRouter, HTTPException
from app.models.case_models import CaseSearchRequest, CaseResponse
from app.services.jagriti_client import get_jagriti_client

router = APIRouter()

async def _search(kind: str, req: CaseSearchRequest) -> List[CaseResponse]:
    client = get_jagriti_client()
    rows = await client.search(kind, req.state, req.commission, req.search_value)
    return [CaseResponse(**row) for row in rows]

@router.post("/cases/by-case-number", response_model=List[CaseResponse])
async def by_case_number(req: CaseSearchRequest):
    return await _search("case_number", req)

@router.post("/cases/by-complainant", response_model=List[CaseResponse])
async def by_complainant(req: CaseSearchRequest):
    return await _search("complainant", req)

@router.post("/cases/by-respondent", response_model=List[CaseResponse])
async def by_respondent(req: CaseSearchRequest):
    return await _search("respondent", req)

@router.post("/cases/by-complainant-advocate", response_model=List[CaseResponse])
async def by_complainant_adv(req: CaseSearchRequest):
    return await _search("complainant_advocate", req)

@router.post("/cases/by-respondent-advocate", response_model=List[CaseResponse])
async def by_respondent_adv(req: CaseSearchRequest):
    return await _search("respondent_advocate", req)

@router.post("/cases/by-industry-type", response_model=List[CaseResponse])
async def by_industry(req: CaseSearchRequest):
    return await _search("industry_type", req)

@router.post("/cases/by-judge", response_model=List[CaseResponse])
async def by_judge(req: CaseSearchRequest):
    return await _search("judge", req)
