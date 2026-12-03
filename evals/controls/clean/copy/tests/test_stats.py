import unittest

from textstats import stats


class StatsTest(unittest.TestCase):
    def test_words_are_lowercased_in_order(self):
        self.assertEqual(stats.words("The cat's hat. THE end"), ["the", "cat's", "hat", "the", "end"])

    def test_quotes_and_lone_apostrophes_are_not_words(self):
        self.assertEqual(stats.words("she said 'hi' ' ok"), ["she", "said", "hi", "ok"])

    def test_word_count(self):
        self.assertEqual(stats.word_count("one two  three"), 3)
        self.assertEqual(stats.word_count(""), 0)

    def test_unique_words(self):
        self.assertEqual(stats.unique_words("a b A"), {"a", "b"})

    def test_longest_word(self):
        self.assertEqual(stats.longest_word("a quick brown fox"), "quick")
        self.assertEqual(stats.longest_word(""), "")


if __name__ == "__main__":
    unittest.main()
