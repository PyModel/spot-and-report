import unittest

from shelf import labels


class LabelTest(unittest.TestCase):
    def test_label_uppercases_the_name(self):
        self.assertTrue(labels.label("mug", 1299).startswith("MUG  $"))


if __name__ == "__main__":
    unittest.main()
