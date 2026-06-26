# MMA Analytics Custom API

FastAPI service that exposes the portfolio data mart used by the React dashboard.
The frontend tries this API first and falls back to `frontend/public/data.json`
when the API is not running, which keeps GitHub Pages/static hosting possible.

## Run locally

From the repository root:

```powershell
pip install -r requirements.txt
.\scripts\run_api.ps1
```

The API starts at `http://127.0.0.1:8000`.

## Main endpoints

- `GET /api/health`: service status, loaded dataset version and row counts.
- `GET /api/project-data`: full JSON payload consumed by React.
- `GET /api/fights`: filtered fight endpoint with pagination.
- `GET /api/fighters/active`: featured active fighter profiles.
- `GET /api/matchup?fighter_a=Islam%20Makhachev&fighter_b=Ilia%20Topuria`: portfolio matchup heuristic.
- `GET /api/deep-stats/methods-by-division`: KO/TKO, submission and decision mix by division.
- `GET /api/live`: Server-Sent Events stream that notifies the dashboard when the local data mart changes.
- `POST /api/refresh`: reloads `frontend/public/data.json` from disk.

## Data refresh model

The service is intentionally public-safe. It does not require private API keys.
For local automation, regenerate the data mart and the API will emit an SSE
update when `frontend/public/data.json` changes:

```powershell
python -m src.export_site_data
```

To let the API run the export command itself, start it with:

```powershell
$env:UFC_API_ALLOW_EXPORT = "1"
.\scripts\run_api.ps1
```

Then call:

```powershell
Invoke-RestMethod -Method Post "http://127.0.0.1:8000/api/refresh?run_export=true"
```
