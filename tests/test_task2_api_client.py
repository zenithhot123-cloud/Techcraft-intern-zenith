"""Unit tests for Part 2: task2_api_client."""

import unittest
from unittest.mock import Mock, patch

import requests

from task2_api_client import API_URL, FALLBACK_DOCUMENTS, fetch_posts, transform_post


class Task2ApiClientTests(unittest.TestCase):
    """Verify API fetching, transformation, error handling, logging, and fallback."""

    def test_transform_post_formats_fields_correctly(self):
        raw_post = {
            "userId": 1,
            "id": 42,
            "title": "  Sample Title  ",
            "body": "First line\nsecond line\nthird  ",
        }
        doc = transform_post(raw_post)
        self.assertEqual(
            doc,
            {
                "doc_id": 42,
                "title": "Sample Title",
                "content": "First line second line third",
                "word_count": 5,
            },
        )

    @patch("task2_api_client.requests.get")
    def test_fetch_posts_returns_first_five_transformed_docs(self, mock_get):
        sample_posts = [
            {"id": i, "title": f" Title {i} ", "body": f"Line one\nline two {i}"}
            for i in range(1, 8)
        ]
        mock_response = Mock()
        mock_response.json.return_value = sample_posts
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        with self.assertLogs(level="INFO") as log_ctx:
            docs = fetch_posts()

        mock_get.assert_called_once_with(API_URL, timeout=10)
        self.assertEqual(len(docs), 5)
        self.assertEqual(docs[0]["doc_id"], 1)
        self.assertEqual(docs[0]["title"], "Title 1")
        self.assertEqual(docs[0]["content"], "Line one line two 1")
        self.assertEqual(docs[0]["word_count"], 5)
        self.assertTrue(any("Sending GET request" in msg for msg in log_ctx.output))
        self.assertTrue(any("Fetched 5 documents successfully" in msg for msg in log_ctx.output))

    @patch("task2_api_client.requests.get")
    def test_fetch_posts_handles_timeout_with_fallback(self, mock_get):
        mock_get.side_effect = requests.exceptions.Timeout("timed out")

        with self.assertLogs(level="INFO") as log_ctx:
            docs = fetch_posts()

        self.assertEqual(docs, FALLBACK_DOCUMENTS)
        self.assertEqual(len(docs), 2)
        self.assertTrue(any("ERROR" in msg and "timed out" in msg for msg in log_ctx.output))
        self.assertTrue(any("WARNING" in msg and "fallback" in msg for msg in log_ctx.output))

    @patch("task2_api_client.requests.get")
    def test_fetch_posts_handles_connection_error_with_fallback(self, mock_get):
        mock_get.side_effect = requests.exceptions.ConnectionError("network unreachable")

        with self.assertLogs(level="INFO") as log_ctx:
            docs = fetch_posts()

        self.assertEqual(docs, FALLBACK_DOCUMENTS)
        self.assertTrue(any("ERROR" in msg and "Could not connect" in msg for msg in log_ctx.output))
        self.assertTrue(any("WARNING" in msg for msg in log_ctx.output))

    @patch("task2_api_client.requests.get")
    def test_fetch_posts_handles_http_status_error_with_fallback(self, mock_get):
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with self.assertLogs(level="INFO") as log_ctx:
            docs = fetch_posts()

        self.assertEqual(docs, FALLBACK_DOCUMENTS)
        self.assertTrue(any("ERROR" in msg and "bad HTTP status" in msg for msg in log_ctx.output))
        self.assertTrue(any("WARNING" in msg for msg in log_ctx.output))

    @patch("task2_api_client.requests.get")
    def test_fetch_posts_handles_unexpected_json_shape_with_fallback(self, mock_get):
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {"unexpected": "dict"}
        mock_get.return_value = mock_response

        with self.assertLogs(level="INFO") as log_ctx:
            docs = fetch_posts()

        self.assertEqual(docs, FALLBACK_DOCUMENTS)
        self.assertTrue(any("ERROR" in msg for msg in log_ctx.output))
        self.assertTrue(any("WARNING" in msg for msg in log_ctx.output))


if __name__ == "__main__":
    unittest.main()
