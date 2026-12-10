# PrepScope Evaluation Results

## Test 1: Amazon / SDE Intern (Success)
- PrepScope successfully generated 3 cited facts, a 6-item prep checklist, and 5 targeted questions.
- Unlike a generic ChatGPT baseline (which gave generic behavioral questions), PrepScope specifically referenced Amazon's "Work Simulation" and "16 Leadership Principles".
- Every fact in the company brief includes a valid `source_url`.

## Test 2: Qwerty Corp / SDE (Fallback)
- The tool correctly identified that "Qwerty Corp" had insufficient reliable search results and returned the exact fallback JSON error instead of hallucinating facts.

## Evidence
- See `amazon_success.png` and `fallback_test.png` in this folder.
