# Agent Instructions for PrepScope

## Project Overview
PrepScope is a Python-based agent that uses a web search API and an LLM to generate source-cited interview preparation briefs. 

## Rules for the Agent
1. **Read SPEC.md first:** Always refer to the acceptance criteria in SPEC.md before writing code.
2. **No Hallucinations:** The retrieval function MUST prioritize official company blogs, earnings calls, and reputable tech news. If search results are sparse, the LLM must trigger the fallback message.
3. **Citations are mandatory:** Every fact in the output JSON must be accompanied by a `source_url`.
4. **Testing:** Write unit tests for the fallback logic and the citation parser. 
5. **Never edit the tests to make them pass:** If a test fails, fix the underlying code or explain why the test is wrong.

## Architecture Plan
*   `main.py` - CLI or Streamlit interface.
*   `agent.py` - The core logic (search + generation).
*   `tools.py` - Web search API integration.
*   `tests/` - Evaluation and unit tests.
