"""Web-search retrieval for PrepScope (Tavily).

Exposes get_company_data(company, role), which returns the top raw search
results for a company/role pair. No LLM processing happens here.

The Tavily API key is read from the TAVILY_API_KEY environment variable;
main.py loads it from a .env file via python-dotenv.
"""

from __future__ import annotations

import os
from urllib.parse import urlsplit

import requests

TAVILY_URL = "https://api.tavily.com/search"
TOP_N = 5
TIMEOUT_SECONDS = 20


class MissingAPIKeyError(RuntimeError):
    """Raised when TAVILY_API_KEY is not configured."""


class SearchAPIError(RuntimeError):
    """Raised when the Tavily request fails or returns something unusable."""


def _get_api_key() -> str:
    key = os.getenv("TAVILY_API_KEY", "").strip()
    if not key:
        raise MissingAPIKeyError(
            "TAVILY_API_KEY is not set. Create a .env file in the project folder "
            "containing a line like:\n\n    TAVILY_API_KEY=tvly-your-key-here\n\n"
            "You can get a key at https://app.tavily.com."
        )
    return key


def _build_query(company: str, role: str) -> str:
    return f"{company} {role} interview process, company values and recent news"


def _is_valid_url(url: str) -> bool:
    parts = urlsplit(url)
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def get_company_data(company: str, role: str, max_results: int = TOP_N) -> list[dict]:
    """Search Tavily for company/role prep material.

    Returns up to `max_results` results, each a dict with keys
    "title", "url" and "snippet". Results without a valid http(s) URL are
    dropped so every result can be cited.

    Raises:
        ValueError: company or role is empty.
        MissingAPIKeyError: TAVILY_API_KEY is not set.
        SearchAPIError: the request failed or the response couldn't be read.
    """
    company, role = (company or "").strip(), (role or "").strip()
    if not company:
        raise ValueError("Company name cannot be empty.")
    if not role:
        raise ValueError("Role cannot be empty.")

    api_key = _get_api_key()

    try:
        resp = requests.post(
            TAVILY_URL,
            json={
                "query": _build_query(company, role),
                "max_results": max_results,
                "search_depth": "basic",
            },
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=TIMEOUT_SECONDS,
        )
    except requests.RequestException as e:
        raise SearchAPIError(f"Could not reach Tavily: {e.__class__.__name__}") from e

    if resp.status_code in (401, 403):
        raise SearchAPIError("Tavily rejected the API key. Check TAVILY_API_KEY in your .env file.")
    if resp.status_code == 429:
        raise SearchAPIError("Tavily rate limit or plan quota reached. Try again later.")
    if not resp.ok:
        raise SearchAPIError(f"Tavily returned HTTP {resp.status_code}.")

    try:
        items = resp.json().get("results", [])
    except ValueError as e:
        raise SearchAPIError("Tavily returned a response that isn't valid JSON.") from e

    results = []
    for item in items:
        url = (item.get("url") or "").strip()
        if not _is_valid_url(url):
            continue
        results.append(
            {
                "title": (item.get("title") or "").strip() or "(untitled)",
                "url": url,
                "snippet": (item.get("content") or "").strip(),
            }
        )
    return results[:max_results]
