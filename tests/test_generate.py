"""Unit tests for generate.py: fallback logic (AC3) and citation handling (AC1).

No network or API key needed; the OpenAI client is replaced with a fake.
Run from the project folder:

    python -m unittest discover tests -v
"""

import json
import os
import sys
import unittest
from types import SimpleNamespace as NS
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import generate  # noqa: E402

FALLBACK = {"error": "Insufficient information available to generate a reliable brief."}

AMAZON_RESULTS = [
    {"title": f"Amazon news {i}", "url": f"https://news.example.com/{i}",
     "snippet": "Amazon's Leadership Principles include Customer Obsession."}
    for i in range(4)
] + [{"title": "Unrelated page", "url": "https://other.example.com/a", "snippet": "Nothing here."}]

QWERTY_RESULTS = [
    {"title": "QWERTY keyboard layout", "url": f"https://en.wikipedia.org/wiki/QWERTY{i}",
     "snippet": "The QWERTY layout dates to the 1870s."}
    for i in range(5)
]

GOOD_OUTPUT = {
    "insufficient": False,
    "company_brief": [
        {"fact": "Fact A", "source_id": 1},
        {"fact": "Fact B", "source_id": 2},
        {"fact": "Fact C", "source_id": 4},
    ],
    "prep_checklist": ["Review the Leadership Principles", "Practice data structures"],
    "questions": [{"question": f"Question {i}", "dimension": "Customer Obsession"} for i in range(5)],
}


class FakeOpenAI:
    """Stands in for openai.OpenAI; records calls and returns a fixed payload."""

    def __init__(self, payload):
        self.payload = payload
        self.calls = []
        self.chat = NS(completions=NS(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        return NS(choices=[NS(message=NS(content=json.dumps(self.payload), refusal=None))])


class GenerateTestCase(unittest.TestCase):
    def run_generate(self, results, company, payload=GOOD_OUTPUT, env=None):
        fake = FakeOpenAI(payload)
        env = {"OPENAI_API_KEY": "test-key"} if env is None else env
        with mock.patch.dict(os.environ, env, clear=True), \
             mock.patch.object(generate, "OpenAI", lambda api_key: fake):
            out = generate.generate_prep_brief(results, company, "SDE Intern")
        return out, fake.calls


class TestFallback(GenerateTestCase):
    def test_empty_results_return_exact_fallback_without_llm_call(self):
        out, calls = self.run_generate([], "Amazon")
        self.assertEqual(out, FALLBACK)
        self.assertEqual(calls, [])

    def test_none_results_return_fallback(self):
        out, calls = self.run_generate(None, "Amazon")
        self.assertEqual(out, FALLBACK)
        self.assertEqual(calls, [])

    def test_fake_company_returns_fallback(self):
        # AC3: "Qwerty Corp" must not match pages about QWERTY keyboards.
        out, calls = self.run_generate(QWERTY_RESULTS, "Qwerty Corp")
        self.assertEqual(out, FALLBACK)
        self.assertEqual(calls, [])

    def test_fewer_than_three_relevant_results_return_fallback(self):
        two_relevant = AMAZON_RESULTS[:2] + AMAZON_RESULTS[4:]
        out, calls = self.run_generate(two_relevant, "Amazon")
        self.assertEqual(out, FALLBACK)
        self.assertEqual(calls, [])

    def test_exactly_three_relevant_results_calls_llm(self):
        three_relevant = AMAZON_RESULTS[:3]
        payload = {**GOOD_OUTPUT, "company_brief": [
            {"fact": "A", "source_id": 1}, {"fact": "B", "source_id": 2}, {"fact": "C", "source_id": 3}]}
        out, calls = self.run_generate(three_relevant, "Amazon", payload)
        self.assertEqual(len(calls), 1)
        self.assertNotIn("error", out)

    def test_model_reporting_insufficient_returns_fallback(self):
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon", {**GOOD_OUTPUT, "insufficient": True})
        self.assertEqual(out, FALLBACK)

    def test_fewer_than_three_cited_facts_returns_fallback(self):
        payload = {**GOOD_OUTPUT, "company_brief": GOOD_OUTPUT["company_brief"][:2]}
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon", payload)
        self.assertEqual(out, FALLBACK)

    def test_fallback_is_a_fresh_copy(self):
        out, _ = self.run_generate([], "Amazon")
        out["extra"] = 1
        again, _ = self.run_generate([], "Amazon")
        self.assertEqual(again, FALLBACK)


class TestCitations(GenerateTestCase):
    def test_output_has_exactly_the_three_keys(self):
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon")
        self.assertEqual(set(out), {"company_brief", "prep_checklist", "questions"})

    def test_every_brief_fact_has_source_url_from_search_results(self):
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon")
        allowed = {r["url"] for r in AMAZON_RESULTS}
        for item in out["company_brief"]:
            self.assertEqual(set(item), {"fact", "source_url"})
            self.assertIn(item["source_url"], allowed)

    def test_source_ids_map_to_the_right_urls(self):
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon")
        self.assertEqual(
            [b["source_url"] for b in out["company_brief"]],
            ["https://news.example.com/0", "https://news.example.com/1", "https://news.example.com/3"],
        )

    def test_invalid_source_ids_are_dropped(self):
        payload = {**GOOD_OUTPUT, "company_brief": GOOD_OUTPUT["company_brief"] + [
            {"fact": "Made up", "source_id": 99},
            {"fact": "Zero", "source_id": 0},
            {"fact": "Negative", "source_id": -1},
        ]}
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon", payload)
        facts = [b["fact"] for b in out["company_brief"]]
        self.assertEqual(facts, ["Fact A", "Fact B", "Fact C"])

    def test_brief_is_capped_at_five_facts(self):
        payload = {**GOOD_OUTPUT, "company_brief": [
            {"fact": f"Fact {i}", "source_id": 1 + i % 4} for i in range(8)]}
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon", payload)
        self.assertEqual(len(out["company_brief"]), 5)

    def test_irrelevant_results_are_not_sent_to_the_model(self):
        _, calls = self.run_generate(AMAZON_RESULTS, "Amazon")
        user_prompt = calls[0]["messages"][1]["content"]
        self.assertNotIn("https://other.example.com/a", user_prompt)

    def test_model_cannot_cite_the_irrelevant_result(self):
        # Only 4 relevant sources are numbered, so source 5 is out of range.
        payload = {**GOOD_OUTPUT, "company_brief": GOOD_OUTPUT["company_brief"] + [
            {"fact": "From unrelated page", "source_id": 5}]}
        out, _ = self.run_generate(AMAZON_RESULTS, "Amazon", payload)
        self.assertNotIn("https://other.example.com/a", [b["source_url"] for b in out["company_brief"]])

    def test_request_uses_strict_json_schema(self):
        _, calls = self.run_generate(AMAZON_RESULTS, "Amazon")
        fmt = calls[0]["response_format"]
        self.assertEqual(fmt["type"], "json_schema")
        self.assertTrue(fmt["json_schema"]["strict"])


class TestErrors(GenerateTestCase):
    def test_missing_openai_key_raises_clear_error(self):
        with self.assertRaises(generate.MissingAPIKeyError) as ctx:
            self.run_generate(AMAZON_RESULTS, "Amazon", env={})
        self.assertIn("OPENAI_API_KEY", str(ctx.exception))

    def test_missing_key_not_needed_for_fallback(self):
        out, _ = self.run_generate([], "Amazon", env={})
        self.assertEqual(out, FALLBACK)


class TestRelevance(unittest.TestCase):
    def test_company_name_in_domain_counts(self):
        r = {"title": "Careers", "url": "https://www.janestreet.com/join", "snippet": ""}
        self.assertTrue(generate.is_relevant(r, "Jane Street"))

    def test_partial_word_does_not_count(self):
        r = {"title": "Amazonian rainforest facts", "url": "https://example.com", "snippet": ""}
        self.assertFalse(generate.is_relevant(r, "Amazon"))

    def test_non_http_url_is_not_relevant(self):
        r = {"title": "Amazon", "url": "javascript:alert(1)", "snippet": "Amazon"}
        self.assertFalse(generate.is_relevant(r, "Amazon"))


if __name__ == "__main__":
    unittest.main()
