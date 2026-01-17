# Run uvicorn with auto-reload (development)
# Usage: Open PowerShell in repo root and run: .\run_uvicorn.ps1
python -m uvicorn asgi:app --reload --host 0.0.0.0 --port 8000
