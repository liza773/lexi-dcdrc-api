# Lexi DCDRC API (FastAPI)

Replicates the Jagriti portal "Advanced Case Search" flow for **District Consumer Courts (DCDRC)** via REST endpoints.

> **Note**: The Jagriti website may enforce anti-automation measures (session cookies, anti-forgery tokens, captchas and path changes).  
> This project is structured to support **two adapters**:
> - `RemoteJagritiClient` — real HTTP calls to Jagriti (fill endpoint paths if they change).
> - `MockJagritiClient` — serves deterministic mock data (useful for local testing and CI).

## Features
- Endpoints per search type:
  - `/cases/by-case-number`
  - `/cases/by-complainant`
  - `/cases/by-respondent`
  - `/cases/by-complainant-advocate`
  - `/cases/by-respondent-advocate`
  - `/cases/by-industry-type`
  - `/cases/by-judge`
- Meta endpoints:
  - `/states`
  - `/commissions/{state_id}`
- Filters: **Daily Orders only**, and **Case Filing Date** as default date filter.
- Clean separation: models, routes, services, parsers.
- Robust HTTP session handling and simple retry with backoff.

## Quickstart (Local)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Option A: MOCK mode (no internet needed)
export JAGRITI_MODE=mock   # Windows: set JAGRITI_MODE=mock
uvicorn app.main:app --reload --port 8000

# Option B: LIVE mode (calls Jagriti; may require you to set endpoint paths)
export JAGRITI_MODE=live
# Optional overrides if Jagriti paths change:
# export JAGRITI_BASE_URL=https://e-jagriti.gov.in
# export JAGRITI_SEARCH_PATH=/advance-case-search  (page path to scrape dropdowns/tokens)
# export JAGRITI_COMMISSIONS_AJAX_PATH=/Case/AdvanceCaseSearch/GetDistricts
# export JAGRITI_SEARCH_API_PATH=/Case/AdvanceCaseSearch/Search
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs for interactive Swagger UI.

## Hosted Deployment
- Deploy easily to Railway/Render/Fly.io.
- Ensure `JAGRITI_MODE=live` and configure env vars above if necessary.
- Optional: Add a free Cloudflare Worker in front for caching/masking.

## API Examples (MOCK mode)

```bash
# List states
curl -s http://localhost:8000/states | jq

# List commissions for a state (e.g., 29)
curl -s http://localhost:8000/commissions/29 | jq

# Search by complainant
curl -s -X POST http://localhost:8000/cases/by-complainant   -H "content-type: application/json"   -d '{"state":"KARNATAKA","commission":"Bangalore 1st & Rural Additional","search_value":"Reddy"}' | jq
```

## Notes on Jagriti Integration

1. Use your browser DevTools on https://e-jagriti.gov.in/advance-case-search to capture:
   - The **page GET** (for cookies and anti-forgery tokens).
   - The **AJAX call** for commissions when a state is selected.
   - The **search POST** URL and payload.
2. Update the environment variables if paths differ from defaults in `RemoteJagritiClient`.
3. A simple anti-forgery token handler is implemented (cookie + hidden input), but if Jagriti changes, update selectors in `RemoteJagritiClient._get_tokens()`.
4. Captcha can be **mocked** via `JAGRITI_BYPASS_CAPTCHA=true` (the code attempts to pass an empty/placeholder value).

## Project Structure

```
app/
  api/
    routes_cases.py
    routes_meta.py
  core/
    config.py
  models/
    case_models.py
  services/
    jagriti_client.py
    mock_data.py
  utils/
    parser.py
  main.py
tests/
  test_smoke.py
```

## Testing

```bash
pytest -q  # (add pytest to requirements if you want tests to run)
```

## License
MIT
