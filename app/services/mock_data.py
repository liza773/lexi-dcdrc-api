# Simple deterministic mock data to allow local testing without hitting Jagriti

MOCK_STATES = [
    {"id": 29, "name": "KARNATAKA"},
    {"id": 27, "name": "MAHARASHTRA"},
]

MOCK_COMMISSIONS = {
    29: [
        {"id": 2901, "name": "Bangalore 1st & Rural Additional"},
        {"id": 2902, "name": "Bangalore Urban"},
    ],
    27: [
        {"id": 2701, "name": "Mumbai Suburban"},
        {"id": 2702, "name": "Pune"},
    ]
}

MOCK_CASES = [
  {
    "case_number": "123/2025",
    "case_stage": "Hearing",
    "filing_date": "2025-02-01",
    "complainant": "John Doe",
    "complainant_advocate": "Adv. Reddy",
    "respondent": "XYZ Ltd.",
    "respondent_advocate": "Adv. Mehta",
    "document_link": "https://e-jagriti.gov.in/documents/case123"
  },
  {
    "case_number": "124/2025",
    "case_stage": "For Orders",
    "filing_date": "2025-03-12",
    "complainant": "Jane Roe",
    "complainant_advocate": "Adv. Reddy",
    "respondent": "ABC Pvt Ltd",
    "respondent_advocate": "Adv. Shah",
    "document_link": "https://e-jagriti.gov.in/documents/case124"
  }
]
