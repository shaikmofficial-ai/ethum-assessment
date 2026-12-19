import unittest
from solution import rejected, rejected_per_client


class TestRateLimiter(unittest.TestCase):

    # Part A - Single client

    def test_example_one(self):
        self.assertEqual(
            rejected([1, 1, 1, 2, 3, 4, 5, 6], 3, 3),
            [3, 4]
        )

    def test_example_two(self):
        self.assertEqual(
            rejected([10, 11, 12, 13, 14, 20], 2, 5),
            [2, 3, 4]
        )

    def test_empty_input(self):
        self.assertEqual(rejected([], 3, 5), [])

    def test_single_request(self):
        self.assertEqual(rejected([1], 3, 5), [])

    def test_same_timestamp(self):
        self.assertEqual(
            rejected([1, 1, 1, 1, 1], 2, 5),
            [2, 3, 4]
        )

    def test_window_boundary(self):
        self.assertEqual(
            rejected([1, 6, 11], 1, 5),
            []
        )

    def test_rejected_not_counted(self):
        self.assertEqual(
            rejected([1, 2, 3, 6], 1, 5),
            [1, 2]
        )

    def test_large_input(self):
        self.assertEqual(
            rejected([1] * 100000, 3, 5),
            list(range(3, 100000))
        )

    # Part B - Multiple clients

    def test_multiple_clients(self):
        self.assertEqual(
            rejected_per_client(
                [("a",1), ("b",1), ("a",2),
                 ("a",3), ("b",3), ("a",7)],
                2, 5
            ),
            [3]
        )

    def test_independent_clients(self):
        self.assertEqual(
            rejected_per_client(
                [("a",1), ("b",1), ("c",1)],
                1, 5
            ),
            []
        )

    def test_client_limit(self):
        self.assertEqual(
            rejected_per_client(
                [("a",1), ("b",1), ("a",2), ("b",2)],
                1, 5
            ),
            [2, 3]
        )

    def test_client_window_expiry(self):
        self.assertEqual(
            rejected_per_client(
                [("a",1), ("a",2), ("a",6)],
                1, 5
            ),
            [1]
        )

    def test_empty_clients(self):
        self.assertEqual(
            rejected_per_client([], 2, 5),
            []
        )

    def test_large_client_count(self):
        self.assertEqual(
            rejected_per_client(
                [(str(i), 1) for i in range(10000)],
                1, 5
            ),
            []
        )


if __name__ == "__main__":
    unittest.main()