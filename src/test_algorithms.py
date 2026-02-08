
# 52 tests for both quicksort variants and the hash table.

import random
import copy
import unittest

from quicksort_analysis import (
    randomized_quicksort,
    deterministic_quicksort,
)
from hash_chaining import HashTableChaining


# ---- randomized quicksort tests ----

class TestRandomizedQuicksort(unittest.TestCase):

    def _sort(self, arr):
        if len(arr) > 0:
            randomized_quicksort(arr, 0, len(arr) - 1)
        return arr

    def test_random_array(self):
        arr = [random.randint(-1000, 1000) for _ in range(200)]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_sorted_array(self):
        arr = list(range(500))
        expected = list(range(500))
        self.assertEqual(self._sort(arr), expected)

    def test_reverse_sorted_array(self):
        arr = list(range(500, 0, -1))
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_repeated_elements(self):
        arr = [5, 3, 5, 1, 3, 5, 1, 1, 3]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_all_same_elements(self):
        arr = [7] * 100
        expected = [7] * 100
        self.assertEqual(self._sort(arr), expected)

    def test_negative_numbers(self):
        arr = [-5, -1, -10, -3, -8, -2]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_mixed_positive_negative(self):
        arr = [3, -1, 4, -1, 5, -9, 2, 6, -5]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_empty_array(self):
        arr = []
        self.assertEqual(self._sort(arr), [])

    def test_single_element(self):
        arr = [42]
        randomized_quicksort(arr, 0, 0)
        self.assertEqual(arr, [42])

    def test_two_elements_sorted(self):
        arr = [1, 2]
        self.assertEqual(self._sort(arr), [1, 2])

    def test_two_elements_unsorted(self):
        arr = [2, 1]
        self.assertEqual(self._sort(arr), [1, 2])

    def test_large_array(self):
        arr = [random.randint(0, 100000) for _ in range(5000)]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_multiple_runs_same_result(self):
        # random pivot shouldn't change the final sorted order
        original = [random.randint(0, 100) for _ in range(100)]
        expected = sorted(original)
        for _ in range(5):
            arr = copy.deepcopy(original)
            self.assertEqual(self._sort(arr), expected)


# ---- deterministic quicksort tests ----
# keeping input sizes small so the first-element pivot doesn't blow the stack

class TestDeterministicQuicksort(unittest.TestCase):

    def _sort(self, arr):
        if len(arr) > 0:
            deterministic_quicksort(arr, 0, len(arr) - 1)
        return arr

    def test_random_array(self):
        arr = [random.randint(-1000, 1000) for _ in range(200)]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_sorted_small(self):
        arr = list(range(50))
        expected = list(range(50))
        self.assertEqual(self._sort(arr), expected)

    def test_reverse_sorted_small(self):
        arr = list(range(50, 0, -1))
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_repeated_elements(self):
        arr = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)

    def test_empty_array(self):
        arr = []
        self.assertEqual(self._sort(arr), [])

    def test_single_element(self):
        arr = [99]
        deterministic_quicksort(arr, 0, 0)
        self.assertEqual(arr, [99])

    def test_two_elements(self):
        arr = [10, 5]
        self.assertEqual(self._sort(arr), [5, 10])

    def test_all_same(self):
        arr = [4, 4, 4, 4, 4]
        self.assertEqual(self._sort(arr), [4, 4, 4, 4, 4])

    def test_negative_numbers(self):
        arr = [-20, -5, -15, -1, -10]
        expected = sorted(arr)
        self.assertEqual(self._sort(arr), expected)


# ---- hash table: basic insert / search / delete ----

class TestHashTableBasicOperations(unittest.TestCase):

    def setUp(self):
        self.ht = HashTableChaining(initial_capacity=8)

    def test_insert_and_search_single(self):
        self.ht.insert(10, "apple")
        self.assertEqual(self.ht.search(10), "apple")

    def test_insert_and_search_multiple(self):
        self.ht.insert(1, "a")
        self.ht.insert(2, "b")
        self.ht.insert(3, "c")
        self.assertEqual(self.ht.search(1), "a")
        self.assertEqual(self.ht.search(2), "b")
        self.assertEqual(self.ht.search(3), "c")

    def test_search_nonexistent_key(self):
        self.ht.insert(1, "a")
        self.assertIsNone(self.ht.search(999))

    def test_search_empty_table(self):
        self.assertIsNone(self.ht.search(42))

    def test_insert_updates_existing_key(self):
        self.ht.insert(5, "old")
        self.ht.insert(5, "new")
        self.assertEqual(self.ht.search(5), "new")
        self.assertEqual(len(self.ht), 1)

    def test_delete_existing_key(self):
        self.ht.insert(10, "apple")
        result = self.ht.delete(10)
        self.assertTrue(result)
        self.assertIsNone(self.ht.search(10))

    def test_delete_nonexistent_key(self):
        self.ht.insert(10, "apple")
        result = self.ht.delete(99)
        self.assertFalse(result)

    def test_delete_from_empty_table(self):
        result = self.ht.delete(1)
        self.assertFalse(result)

    def test_delete_then_reinsert(self):
        self.ht.insert(7, "first")
        self.ht.delete(7)
        self.assertIsNone(self.ht.search(7))
        self.ht.insert(7, "second")
        self.assertEqual(self.ht.search(7), "second")

    def test_delete_middle_of_chain(self):
        # force collisions with enough keys, then remove one
        for i in range(20):
            self.ht.insert(i, f"val_{i}")
        self.ht.delete(10)
        self.assertIsNone(self.ht.search(10))
        for i in range(20):
            if i != 10:
                self.assertEqual(self.ht.search(i), f"val_{i}")

    def test_size_after_inserts(self):
        for i in range(10):
            self.ht.insert(i, f"val_{i}")
        self.assertEqual(len(self.ht), 10)

    def test_size_after_deletes(self):
        for i in range(10):
            self.ht.insert(i, f"val_{i}")
        self.ht.delete(3)
        self.ht.delete(7)
        self.assertEqual(len(self.ht), 8)

    def test_size_no_double_count_on_update(self):
        self.ht.insert(1, "a")
        self.ht.insert(1, "b")
        self.ht.insert(1, "c")
        self.assertEqual(len(self.ht), 1)

    def test_contains(self):
        self.ht.insert(42, "answer")
        self.assertIn(42, self.ht)
        self.assertNotIn(99, self.ht)


# ---- hash table: string keys ----

class TestHashTableStringKeys(unittest.TestCase):

    def setUp(self):
        self.ht = HashTableChaining()

    def test_string_keys(self):
        self.ht.insert("hello", 1)
        self.ht.insert("world", 2)
        self.assertEqual(self.ht.search("hello"), 1)
        self.assertEqual(self.ht.search("world"), 2)
        self.assertIsNone(self.ht.search("missing"))

    def test_string_key_delete(self):
        self.ht.insert("foo", "bar")
        self.assertTrue(self.ht.delete("foo"))
        self.assertIsNone(self.ht.search("foo"))

    def test_mixed_key_types(self):
        # int 1 and string "1" should be stored separately
        self.ht.insert(1, "int_key")
        self.ht.insert("1", "str_key")
        self.assertEqual(self.ht.search(1), "int_key")
        self.assertEqual(self.ht.search("1"), "str_key")


# ---- hash table: resizing behavior ----

class TestHashTableResizing(unittest.TestCase):

    def test_resize_preserves_all_data(self):
        ht = HashTableChaining(initial_capacity=4, max_load_factor=0.75)
        data = {i: f"val_{i}" for i in range(100)}
        for k, v in data.items():
            ht.insert(k, v)

        for k, v in data.items():
            self.assertEqual(ht.search(k), v,
                             f"Key {k} lost after resizing")

    def test_capacity_grows(self):
        ht = HashTableChaining(initial_capacity=4, max_load_factor=0.75)
        initial_cap = ht._capacity
        for i in range(50):
            ht.insert(i, i)
        self.assertGreater(ht._capacity, initial_cap)

    def test_resize_count_increases(self):
        ht = HashTableChaining(initial_capacity=4, max_load_factor=0.75)
        for i in range(100):
            ht.insert(i, i)
        self.assertGreater(ht._resize_count, 0)

    def test_load_factor_stays_bounded(self):
        ht = HashTableChaining(initial_capacity=4, max_load_factor=0.75)
        for i in range(500):
            ht.insert(i, i)
        self.assertLessEqual(ht.load_factor(), 0.75)


# ---- hash table: collision stats ----

class TestHashTableCollisions(unittest.TestCase):

    def test_collision_count_nonnegative(self):
        ht = HashTableChaining(initial_capacity=8)
        for i in range(50):
            ht.insert(i, i)
        self.assertGreaterEqual(ht._collisions, 0)

    def test_chain_lengths_consistent_with_size(self):
        ht = HashTableChaining(initial_capacity=16)
        for i in range(100):
            ht.insert(i, i)
        chain_lengths = ht.get_chain_lengths()
        self.assertEqual(sum(chain_lengths), len(ht))

    def test_max_chain_length_reasonable(self):
        # with a decent hash and α ~0.75, chains should stay short
        ht = HashTableChaining(initial_capacity=16, max_load_factor=0.75)
        for i in range(1000):
            ht.insert(i, i)
        chain_lengths = ht.get_chain_lengths()
        self.assertLess(max(chain_lengths), 15)


# ---- hash table: edge cases ----

class TestHashTableEdgeCases(unittest.TestCase):

    def test_insert_zero_key(self):
        ht = HashTableChaining()
        ht.insert(0, "zero")
        self.assertEqual(ht.search(0), "zero")

    def test_insert_negative_key(self):
        ht = HashTableChaining()
        ht.insert(-5, "neg")
        self.assertEqual(ht.search(-5), "neg")

    def test_insert_large_key(self):
        ht = HashTableChaining()
        ht.insert(10**9, "big")
        self.assertEqual(ht.search(10**9), "big")

    def test_insert_none_value(self):
        ht = HashTableChaining()
        ht.insert(1, None)
        # search returns None for both "not found" and actual None values,
        # so we verify the key existed by checking that delete works
        self.assertIsNone(ht.search(1))
        self.assertTrue(ht.delete(1))
        self.assertFalse(ht.delete(1))

    def test_many_deletes_then_inserts(self):
        ht = HashTableChaining()
        for i in range(100):
            ht.insert(i, i)
        for i in range(100):
            ht.delete(i)
        self.assertEqual(len(ht), 0)
        for i in range(100):
            ht.insert(i, i * 10)
        self.assertEqual(len(ht), 100)
        self.assertEqual(ht.search(50), 500)

    def test_high_load_factor_still_works(self):
        # correctness shouldn't break even at α=5.0, just gets slower
        ht = HashTableChaining(initial_capacity=4, max_load_factor=5.0)
        for i in range(200):
            ht.insert(i, f"v{i}")
        for i in range(200):
            self.assertEqual(ht.search(i), f"v{i}")


if __name__ == "__main__":
    unittest.main(verbosity=2)