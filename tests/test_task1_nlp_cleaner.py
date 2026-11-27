"""Unit tests for Part 1: task1_nlp_cleaner."""

from contextlib import redirect_stdout
import io
import json
import os
import tempfile
import unittest

from task1_nlp_cleaner import (
    analyze_tickets,
    clean_tickets,
    load_tickets,
    preprocess_text,
    stem_word,
)


class Task1NlpCleanerTests(unittest.TestCase):
    """Verify data cleaning, NLP preprocessing, and summary statistics."""

    def test_clean_tickets_deduplicates_and_filters_invalid(self):
        raw = load_tickets("data/support_tickets.json")
        cleaned = clean_tickets(raw)

        self.assertEqual(
            [ticket["ticket_id"] for ticket in cleaned],
            ["T-101", "T-102", "T-103", "T-105", "T-107", "T-108"],
        )
        self.assertEqual(cleaned[0]["query"], "How do I reset my VPN password?? Urgent!!")

    def test_clean_tickets_handles_html_only_and_missing_ids(self):
        sample = [
            {"ticket_id": "A-1", "category": "IT", "query": "  First <br>query  "},
            {"ticket_id": "A-1", "category": "IT", "query": "Duplicate"},
            {"ticket_id": "A-2", "category": "HR", "query": " <br>  "},
            {"ticket_id": "A-3", "category": "HR", "query": None},
            {"category": "IT", "query": "No ticket id 1"},
            {"category": "IT", "query": "No ticket id 2"},
        ]
        cleaned = clean_tickets(sample)
        self.assertEqual(len(cleaned), 3)
        self.assertEqual(cleaned[0]["query"], "First query")
        self.assertEqual(cleaned[1]["query"], "No ticket id 1")
        self.assertEqual(cleaned[2]["query"], "No ticket id 2")

    def test_preprocess_text_removes_punctuation_stopwords_and_stems(self):
        tokens = preprocess_text("How do I reset my VPN password?? Urgent!!")
        self.assertEqual(tokens, ["reset", "vpn", "password", "urgent"])

        stemmed = preprocess_text("Flickering laptop screens after updates and policies")
        self.assertEqual(stemmed, ["flicker", "laptop", "screen", "update", "policy"])

    def test_stem_word_guards_short_and_special_endings(self):
        self.assertEqual(stem_word("access"), "access")
        self.assertEqual(stem_word("bus"), "bus")
        self.assertEqual(stem_word("boxes"), "box")
        self.assertEqual(stem_word("days"), "day")
        self.assertEqual(stem_word("employees"), "employee")

    def test_analyze_tickets_counts_prints_and_creates_output_dir(self):
        raw = load_tickets("data/support_tickets.json")
        cleaned = clean_tickets(raw)

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = os.path.join(tmp_dir, "nested", "cleaned_tickets.json")
            stdout_buffer = io.StringIO()
            with redirect_stdout(stdout_buffer):
                results = analyze_tickets(cleaned, output_path=output_path)

            output_text = stdout_buffer.getvalue()
            self.assertIn("Valid tickets: 6", output_text)
            self.assertIn("{'IT': 3, 'HR': 2, 'Finance': 1}", output_text)
            self.assertIn("1. vpn (2)", output_text)
            self.assertIn("2. day (2)", output_text)

            with open(output_path, "r", encoding="utf-8") as file:
                saved = json.load(file)
            self.assertEqual(len(results), 6)
            self.assertEqual(saved, results)
            self.assertIn("tokens", saved[0])


if __name__ == "__main__":
    unittest.main()
