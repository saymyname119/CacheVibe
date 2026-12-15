import unittest

import numpy as np

from app.semantic_cache import SemanticCache


class SemanticCacheTests(unittest.TestCase):
    def setUp(self):
        self.cache = SemanticCache(max_entries=2)
        self.embedding = np.array([1.0, 0.0])

    def test_hit_refreshes_recency_across_clusters(self):
        self.cache.put("first", self.embedding, "first", 1)
        self.cache.put("second", self.embedding, "second", 2)
        self.assertIsNotNone(self.cache.lookup(self.embedding, [1]))

        self.cache.put("third", self.embedding, "third", 3)

        self.assertIsNone(self.cache.lookup(self.embedding, [2]))
        self.assertEqual(self.cache.lookup(self.embedding, [1]).result, "first")
        self.assertEqual(self.cache.stats()["total_entries"], 2)

    def test_replacing_entry_refreshes_recency(self):
        self.cache.put("same query", self.embedding, "old", 1)
        self.cache.put("same query", self.embedding, "other cluster", 2)
        self.cache.put("same query", self.embedding, "updated", 1)
        self.cache.put("new query", self.embedding, "new", 3)

        self.assertIsNone(self.cache.lookup(self.embedding, [2]))
        self.assertEqual(self.cache.lookup(self.embedding, [1]).result, "updated")
        self.assertEqual(self.cache.lookup(self.embedding, [3]).result, "new")

    def test_clear_resets_recency_and_stats(self):
        self.cache.put("first", self.embedding, "first", 1)
        self.cache.lookup(self.embedding, [1])
        self.cache.lookup(self.embedding, [2])

        self.cache.clear()

        self.assertEqual(self.cache.stats(), {
            "total_entries": 0, "hit_count": 0, "miss_count": 0, "hit_rate": 0.0,
        })
        for cluster in (2, 3, 4):
            self.cache.put(str(cluster), self.embedding, cluster, cluster)
        self.assertIsNone(self.cache.lookup(self.embedding, [2]))
        self.assertEqual(self.cache.stats()["total_entries"], 2)
