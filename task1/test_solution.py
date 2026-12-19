import unittest
from solution import solution


class TestSolution(unittest.TestCase):

    def test_peru(self):
        self.assertEqual(
            solution(["P>E", "E>R", "R>U"]), "PERU"
        )

    def test_spain(self):
        self.assertEqual(
            solution(["I>N", "A>I", "P>A", "S>P"]), "SPAIN"
        )

    def test_hungary(self):
        self.assertEqual(
            solution(["U>N", "G>A", "R>Y", "H>U", "N>G", "A>R"]),
            "HUNGARY"
        )

    def test_cycle(self):
        self.assertEqual(
            solution(["A>B", "B>A"]), "IMPOSSIBLE"
        )

    def test_successor_conflict(self):
        self.assertEqual(
            solution(["A>B", "A>C"]), "IMPOSSIBLE"
        )

    def test_predecessor_conflict(self):
        self.assertEqual(
            solution(["A>B", "C>B"]), "IMPOSSIBLE"
        )

    def test_disconnected(self):
        self.assertEqual(
            solution(["A>B", "C>D"]), "IMPOSSIBLE"
        )

    def test_duplicate(self):
        self.assertEqual(
            solution(["A>B", "A>B"]), "AB"
        )

    def test_disconnected_cycle(self):
        self.assertEqual(
            solution(["A>B", "C>D", "D>C"]), "IMPOSSIBLE"
        )

    def test_self_loop(self):
        self.assertEqual(
            solution(["A>A"]), "IMPOSSIBLE"
        )

    def test_empty_input(self):
        self.assertEqual(
            solution([]), "IMPOSSIBLE"
        )

    def test_large_input(self):
        self.assertEqual(
            solution(["A>B"] * 10000), "AB"
        )


if __name__ == "__main__":
    unittest.main()