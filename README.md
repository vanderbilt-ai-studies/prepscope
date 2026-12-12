# prepscope
Project Lead: Cullen Kehoe, cullen.t.kehoe@vanderbilt.edu
Company-specific interview prep, with receipts
# PrepScope

## The Ambition
**What it is:** PrepScope is an interview-prep agent that takes a company and role as input and returns a source-cited company intelligence brief, a focused prep checklist, and targeted questions tied to what that company actually tests. It says "insufficient information" instead of inventing, so users can trust what it tells them.

**Who it's for:** First-generation students and applicants targeting smaller firms or niche roles where public prep material is sparse. These users often lack the alumni networks or expensive coaching that provide company-specific insights.

**Why it's a stretch (What I need to learn):** A standard AI or prep site gives generic lists. PrepScope acts as an agentic researcher: it must retrieve real-time public data (engineering blogs, recent news), ground its output by citing exactly where every fact came from, and explicitly state "insufficient information" rather than hallucinating when a company has a thin public footprint. Building this requires moving beyond simple prompting into retrieval-augmented generation (RAG), citation grounding, and fallback mechanism design.

## Scope and Boundaries
*   **Primary domain:** Software / Tech
*   **Role type:** Early-career individual contributor (intern → new grad → L3/L4)
*   **Explicitly out of scope (Will NOT do):** Finance, healthcare/regulated industries, consulting, and executive roles.

## Evaluation Plan
I will test PrepScope on 5–8 companies I have verified myself, against a generic AI baseline, to show whether the output is really specific to each company. 
*   **Criteria:** Factual accuracy (verified via citations), Question targeting (questions map to company-specific dimensions), and the "Looks good but isn't" trap (blind test to see if users can distinguish my output from generic ChatGPT output).
*   **Baseline:** Generic ChatGPT prompts without company context.
*   **Measure:** Running each company prompt 3x to check for model variance.

## Time Estimate
4–5 weeks, roughly 10–12 hours per week.

## Question for the Consult
For my baseline comparison, I plan to run a blind human evaluation where I mix my PrepScope questions with generic ChatGPT questions and ask a reviewer to guess which is which. What is the most rigorous way to score "company-specific" against this baseline without introducing my own bias?

## Evaluation & Verdict
**Live Test Results:**
*   **Amazon / SDE Intern:** Successfully generated 3 cited facts (with URLs), a 6-item prep checklist, and 5 targeted questions (including one specifically mapping to Amazon's "Work Simulation"). See `results/amazon_success.png`.
*   **Baseline Comparison:** When asked the same prompt, ChatGPT provided generic behavioral questions with no URLs. PrepScope successfully beat the baseline in specificity and citation grounding.
*   **Fallback (AC3):** Successfully returned `{"error": "Insufficient information"}` for a fake company ("Qwerty Corp"), proving the search-relevance filter works and prevents hallucinations. See `results/fallback_test.png`.

**Diagnosis & Iteration:**
*   During development, the OpenAI API hit a `429 Insufficient Quota` error. Instead of giving up, I diagnosed the issue, pivoted to the free Groq API (Llama 3), and updated the client base URL in `generate.py`. This pivot is documented in the commit history.

## Links
* [Project Specification](./SPEC.md)
* [Agent Directions](./CLAUD.md)
* [Evaluation Notes](./results/evaluation_notes.md)
