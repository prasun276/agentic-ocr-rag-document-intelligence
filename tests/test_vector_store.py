import unittest

from rag.vector_store import VectorStore


class VectorStoreTests(unittest.TestCase):
    def test_returns_nearest_first(self):
        store = VectorStore(2)
        store.add([[0, 0], [5, 5]], ["near", "far"])
        self.assertEqual(store.search([0, 0], k=2), ["near", "far"])

    def test_k_larger_than_store_returns_no_repeats(self):
        store = VectorStore(2)
        store.add([[0, 0]], ["only"])
        self.assertEqual(store.search([0, 0], k=3), ["only"])


if __name__ == "__main__":
    unittest.main()
