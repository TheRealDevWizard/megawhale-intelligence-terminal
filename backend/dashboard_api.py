
# backend/dashboard_api.py

"""
Compatibility entrypoint.

Some setups prefer running:
  uvicorn backend.dashboard_api:app --reload

Internally, we use backend.app as the single source of truth.
"""

from backend.app import app  # re-export