"""Cross-check the browser demonstration against the release verifier."""

from pathlib import Path
import json
import shutil
import subprocess
import unittest

from verify_independent import (
    adjacency_words, is_connected, is_crumby, is_partial_2_tree, key_words, parse_graph6,
)


# Number the two copies of F in the order x, a, b, c, d, e, f, g, h.
# Edges transcribed from §2 of https://arxiv.org/pdf/2605.04706#page=2.
G18 = [
    (0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (3, 5),
    (4, 6), (5, 7), (5, 8), (6, 7), (6, 8),
    (0, 9),
    (9, 10), (9, 11), (10, 12), (11, 13), (12, 13), (12, 14),
    (13, 15), (14, 16), (14, 17), (15, 16), (15, 17),
]


@unittest.skipUnless(shutil.which("node"), "browser checker requires Node.js")
class PinterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Read the actual masks and conflict paths from the shipped JavaScript.
        script = """
            const {pinterGraph} = require('./docs/examples/colorings.js');
            const full = pinterGraph(18);
            const smaller = pinterGraph(17);
            const first = smaller.solutions[0];
            console.log(JSON.stringify({
              18: full, 17: smaller,
              blue: full.conflict(first).path,
              red: full.conflict(first | (1 << 17)).path
            }));
        """
        cls.browser = json.loads(subprocess.check_output(
            ["node", "-e", script], cwd=Path(__file__).resolve().parent,
        ))

    def test_every_assignment(self):
        for order, expected in [(18, 0), (17, 28)]:
            with self.subTest(order=order):
                graph = self.browser[str(order)]
                self.assertEqual(graph["total"], 1 << order)
                self.assertEqual(graph["names"][-1], "h₂" if order == 18 else "g₂")
                edges = [(a, b) for a, b in G18 if a < order and b < order]
                self.assertEqual(sorted(map(tuple, graph["edges"])), sorted(edges))
                adjacency = [0] * order
                for a, b in edges:
                    adjacency[a] |= 1 << b
                    adjacency[b] |= 1 << a
                self.assertTrue(is_connected(adjacency))
                self.assertTrue(is_partial_2_tree(adjacency))
                self.assertEqual(max(v.bit_count() for v in adjacency), 3)
                solutions = [mask for mask in range(1 << order) if is_crumby(adjacency, mask)]
                self.assertEqual(len(solutions), expected)
                self.assertEqual(graph["solutions"], solutions)

    def test_both_initial_obstructions(self):
        names = self.browser["18"]["names"]
        self.assertEqual([names[v] for v in self.browser["blue"]], ["g₂", "f₂", "h₂"])
        self.assertEqual([names[v] for v in self.browser["red"]], ["d₂", "c₂", "e₂", "h₂"])

    def test_released_certificate_matches_third_solution(self):
        path = Path(__file__).resolve().parent / "docs/examples/pinter-certificate.json"
        record = json.loads(path.read_text())
        self.assertEqual((record["order"], record["index"]), (17, 2720043))
        adj = parse_graph6(record["graph6"].encode(), 17)
        self.assertEqual(adjacency_words(adj), key_words(record["key"].encode()))
        red = int(record["witness"], 16)
        self.assertEqual(record["red"], [i for i in range(17) if red & (1 << i)])
        self.assertTrue(is_crumby(adj, red))

        # Map x₁, a₁, …, h₁, x₂, a₂, …, g₂ to the released vertex numbers.
        mapping = [13, 4, 5, 10, 9, 15, 16, 0, 1, 14, 2, 3, 12, 11, 6, 7, 8]
        self.assertEqual(sorted(mapping), list(range(17)))
        graph = self.browser["17"]
        edges = sorted(sorted([mapping[a], mapping[b]]) for a, b in graph["edges"])
        self.assertEqual(edges, record["edges"])
        self.assertEqual(edges, [[a, b] for a in range(17)
                                 for b in range(a + 1, 17) if adj[a] & (1 << b)])
        mask = sum(1 << i for i, v in enumerate(mapping) if red & (1 << v))
        self.assertEqual(mask, graph["solutions"][2])


if __name__ == "__main__":
    unittest.main()
