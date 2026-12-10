# Data and AI Use Disclosure

## Data Notice
PrepScope sends user inputs (Company and Role) to the Tavily Search API and the Groq API to generate its output. The code does not save or store any user data to a local database. Inputs are processed in memory and discarded after the JSON brief is printed.

## AI Use Disclosure
I used an AI assistant to generate the Python scripts and unit tests. I directed the AI using GitHub Issues to ensure it met the Acceptance Criteria in SPEC.md. I manually pivoted the backend to the Groq API after hitting OpenAI limits, reviewed the fallback logic, and validated the output against a generic ChatGPT baseline.
