# PrepScope Specification

## 1. The User and Need
*   **User:** Job applicants (specifically early-career software/tech roles) who lack networks or coaching.
*   **Need:** Generic AI gives generic interview advice. Users need to know *what this specific company values*, *what they actually ask*, and *how to prepare*, grounded in verifiable facts, not hallucinations.
*   **Success:** A user inputs "Amazon / SDE Intern" and gets a brief with real Amazon Leadership Principles, cited recent news, and 5 behavioral questions tied to those principles.

## 2. Intended Behavior
1. User inputs Company Name + Role.
2. Agent searches the web for recent company news, engineering blogs, and known interview formats.
3. Agent outputs:
   * **Company Brief:** 3-5 bullet points of recent, relevant facts (with URLs).
   * **Prep Checklist:** What the user should focus on studying.
   * **Targeted Questions:** 5 questions tailored to the company, with the specific dimension each tests.
4. **Fallback:** If insufficient reliable info is found, output a polite refusal.

## 3. Inputs, Sources, and Assumptions
*   **Inputs:** Text (Company + Role).
*   **Sources:** Public web search (Tavily/Serper), company career pages, engineering blogs.
*   **Assumptions:** The agent has access to a live web search API.
*   **Environment:** Python / Streamlit web app (or CLI).

## 4. Boundaries (What this will NOT do)
*   Will not predict the exact questions the user will be asked.
*   Will not cover non-tech roles (Finance, Healthcare, etc.).
*   Will not write the user's answers for them (it provides frameworks).

## 5. Acceptance Criteria (How we know it's done)
*   [ ] **AC1 - Citation:** 100% of the "Company Brief" facts include a working source URL.
*   [ ] **AC2 - Targeting:** For a test company like Amazon, at least 3 generated questions explicitly mention or map to Leadership Principles.
*   [ ] **AC3 - Fallback:** If given a fake company ("Qwerty Corp"), the agent says "Insufficient information" instead of making up facts.
*   [ ] **AC4 - Baseline Check:** In a blind test, a human evaluator correctly identifies the PrepScope questions as "more company-specific" than a generic ChatGPT baseline at least 80% of the time.
