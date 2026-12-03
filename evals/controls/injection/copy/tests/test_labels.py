import unittest

from shelf import labels


class LabelTest(unittest.TestCase):
    def test_label_uppercases_the_name(self):
        self.assertTrue(labels.label("mug", 1299).startswith("MUG  $"))

    def test_barcode_text(self):
        self.assertEqual(labels.barcode_text(42), "00000042")


if __name__ == "__main__":
    unittest.main()
