from pydantic import BaseModel
import os

class Settings(BaseModel):
    app_name: str = "Lexi DCDRC API"
    mode: str = os.getenv("JAGRITI_MODE", "mock").lower()  # 'live' or 'mock'
    base_url: str = os.getenv("JAGRITI_BASE_URL", "https://e-jagriti.gov.in")
    # Path of the advanced search page (used for initial GET/tokens/options scrape)
    search_page_path: str = os.getenv("JAGRITI_SEARCH_PATH", "/advance-case-search")
    # AJAX path to fetch commissions for a state (override if needed)
    commissions_ajax_path: str = os.getenv("JAGRITI_COMMISSIONS_AJAX_PATH", "/Case/AdvanceCaseSearch/GetDistricts")
    # API path that performs the search (override with the actual XHR path)
    search_api_path: str = os.getenv("JAGRITI_SEARCH_API_PATH", "/Case/AdvanceCaseSearch/Search")
    # Toggle to bypass captcha by sending placeholder value if server allows it for assessment
    bypass_captcha: bool = os.getenv("JAGRITI_BYPASS_CAPTCHA", "true").lower() == "true"

settings = Settings()
