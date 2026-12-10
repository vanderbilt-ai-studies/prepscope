"""PrepScope command-line interface.

Prompts for a company and role, searches the web (search.py), then has an
LLM turn the results into a cited prep brief (generate.py). The brief is
printed to the console as JSON.

Usage:
    python main.py
    python main.py > brief.json      # prompts and progress go to stderr

Exit codes:
    0  brief generated
    1  error (missing API key, search or generation failure, cancelled)
    2  insufficient information (fallback JSON was printed)
"""

from __future__ import annotations

import json
import sys

from dotenv import load_dotenv

import generate
import search


def status(msg: str) -> None:
    """Progress messages go to stderr so stdout is pure JSON."""
    print(msg, file=sys.stderr)


def prompt(label: str) -> str:
    while True:
        print(f"{label}: ", end="", file=sys.stderr, flush=True)
        value = input().strip()
        if value:
            return value
        status(f"{label} can't be empty. Please try again.")


def main() -> int:
    load_dotenv()
    status("PrepScope: company-specific interview prep\n")

    try:
        company = prompt("Company")
        role = prompt("Role")
    except (KeyboardInterrupt, EOFError):
        status("\nCancelled.")
        return 1

    try:
        status(f"\nSearching the web for {company} / {role}...")
        results = search.get_company_data(company, role)
        status("Generating brief...\n")
        brief = generate.generate_prep_brief(results, company, role)
    except (search.MissingAPIKeyError, generate.MissingAPIKeyError) as e:
        status(f"Configuration error: {e}")
        return 1
    except (search.SearchAPIError, generate.GenerationError, ValueError) as e:
        status(f"Error: {e}")
        return 1
    except KeyboardInterrupt:
        status("\nCancelled.")
        return 1

    print(json.dumps(brief, indent=2, ensure_ascii=False))
    return 2 if "error" in brief else 0


if __name__ == "__main__":
    sys.exit(main())
