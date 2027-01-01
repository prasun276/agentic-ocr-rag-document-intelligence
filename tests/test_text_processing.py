"""Tests for OCR text cleaning, chunking and graph routing. No API key or OCR engine needed."""
import unittest

from graph.routing import MAX_RETRIES, route_after_confidence, route_after_validation
from rag.chunker import chunk_text
from rag.cleaner import clean_ocr_text


class CleanerTests(unittest.TestCase):
    def test_collapses_blank_lines_and_spaces(self):
        self.assertEqual(clean_ocr_text("  a    b\n\n\nc  "), "a b\nc")

    def test_removes_noise_characters(self):
        self.assertEqual(clean_ocr_text("•Total|42"), "Total 42")


class ChunkerTests(unittest.TestCase):
    def test_empty_text_has_no_chunks(self):
        self.assertEqual(chunk_text("\n  \n"), [])

    def test_long_first_paragraph_adds_no_empty_chunk(self):
        self.assertEqual(chunk_text("a" * 20, max_chars=15), ["a" * 20])

    def test_short_paragraphs_share_a_chunk(self):
        self.assertEqual(chunk_text("one\ntwo"), ["one two"])

    def test_next_chunk_starts_with_overlap(self):
        chunks = chunk_text("a" * 10 + "\n" + "b" * 10, max_chars=15, overlap=3)
        self.assertEqual(chunks, ["a" * 10, "aaa " + "b" * 10])


class RoutingTests(unittest.TestCase):
    def test_confidence_routes(self):
        def route(decision, retries):
            return route_after_confidence({"decision": decision, "retry_count": retries})

        self.assertEqual(route("SUCCESS", 0), "retrieval")
        self.assertEqual(route("LOW_CONFIDENCE", 0), "retry_ocr")
        self.assertEqual(route("LOW_CONFIDENCE", MAX_RETRIES), "stop")
        self.assertEqual(route("FAIL_EMPTY", 0), "stop")

    def test_validation_routes(self):
        self.assertEqual(route_after_validation({"decision": "ACCEPT"}), "end")
        self.assertEqual(route_after_validation({"decision": "REJECT"}), "stop")


if __name__ == "__main__":
    unittest.main()
