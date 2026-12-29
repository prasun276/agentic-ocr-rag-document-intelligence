"""Retry routing tests. OCR and model calls are replaced, so no API key is used."""
import os
import unittest
from unittest.mock import patch

import numpy as np

os.environ.setdefault("OPENAI_API_KEY", "test-key")

import agents.confidence_agent as confidence
import agents.retry_strategy_agent as retry
import graph.document_graph as document_graph


def scored(value):
    return {"text": "text", "avg_confidence": value, "word_count": 1}


def run(first, retries):
    """Run the real graph with the given first-pass and retry confidence scores."""
    def answer(state):
        return {"answer": "ok"}

    image = np.zeros((10, 10), dtype=np.uint8)
    with patch.object(confidence, "ocr_with_confidence", return_value=scored(first)), \
         patch.object(retry, "ocr_with_confidence", side_effect=[scored(v) for v in retries]), \
         patch.object(retry, "STRATEGIES", [("a", lambda p: image), ("b", lambda p: image)]), \
         patch.object(retry.pytesseract, "image_to_string", return_value="retried text"), \
         patch.object(document_graph, "ocr_agent", lambda s: {"raw_text": "first text"}), \
         patch.object(document_graph, "retrieval_agent", lambda s: {}), \
         patch.object(document_graph, "answer_agent", answer), \
         patch.object(document_graph, "validator_agent", lambda s: {"decision": "ACCEPT"}):
        return document_graph.build_graph().invoke(
            {"input_path": "scan.png", "question": "q", "retry_count": 0}
        )


class RetryTests(unittest.TestCase):
    def test_good_scan_does_not_retry(self):
        result = run(90, [])
        self.assertEqual((result["answer"], result["retry_count"]), ("ok", 0))

    def test_first_retry_recovers(self):
        result = run(40, [75])
        self.assertEqual((result["answer"], result["retry_count"]), ("ok", 1))
        self.assertEqual(result["raw_text"], "retried text")

    def test_second_retry_recovers(self):
        result = run(40, [50, 75])
        self.assertEqual((result["answer"], result["retry_count"]), ("ok", 2))

    def test_stops_after_two_retries(self):
        result = run(40, [50, 55])
        self.assertIn("confidence too low", result["answer"])
        self.assertEqual(result["retry_count"], 2)


if __name__ == "__main__":
    unittest.main()
