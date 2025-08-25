from typing import List, Literal, Optional
from pydantic import BaseModel, Field

SearchType = Literal[
    "case_number", 
    "complainant", 
    "respondent", 
    "complainant_advocate", 
    "respondent_advocate", 
    "industry_type", 
    "judge"
]

class CaseSearchRequest(BaseModel):
    state: str = Field(..., description="State name as shown on Jagriti, e.g. 'KARNATAKA'")
    commission: str = Field(..., description="District Commission name as shown on Jagriti")
    search_value: str = Field(..., description="Value to search (name/number/etc.)")

class CaseResponse(BaseModel):
    case_number: str
    case_stage: str
    filing_date: str
    complainant: str
    complainant_advocate: str
    respondent: str
    respondent_advocate: str
    document_link: str
