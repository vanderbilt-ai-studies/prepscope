"""PrepScope command-line interface.

Prompts for a company and role, then prints the top 5 raw web search
results (title, URL, short snippet) from Tavily.

Usage:
    python main.py
"""

from __future__ import annotations

import sys
import textwrap

from dotenv import load_dotenv

from search import MissingAPIKeyError, SearchAPIError, get_company_data

SNIPPET_CHARS = 200


def prompt(label: str) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print(f"{label} can't be empty. Please try again.")


def print_results(company: str, role: str, results: list[dict]) -> None:
    print(f"\nTop {len(results)} search results for {company} / {role}\n")
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['title']}")
        print(f"   URL: {r['url']}")
        if r["snippet"]:
            snippet = textwrap.shorten(r["snippet"], width=SNIPPET_CHARS, placeholder="...")
            print(textwrap.indent(textwrap.fill(snippet, width=80), "   "))
        print()


def main() -> int:
    load_dotenv()
    print("PrepScope: company-specific interview prep\n")

    try:
        company = prompt("Company")
        role = prompt("Role")
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return 1

    try:
        results = get_company_data(company, role)
    except MissingAPIKeyError as e:
        print(f"\nConfiguration error: {e}", file=sys.stderr)
        return 1
    except (SearchAPIError, ValueError) as e:
        print(f"\nSearch error: {e}", file=sys.stderr)
        return 1

    if not results:
        print(f"\nNo search results found for {company} / {role}.")
        return 0

    print_results(company, role, results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
