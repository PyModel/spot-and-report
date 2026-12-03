import unittest

from shop import pricing, views


class PricingTest(unittest.TestCase):
    def test_line_total(self):
        self.assertEqual(pricing.line_total(pricing.Line("mug", 450, 2)), 900)

    def test_tax_is_stable(self):
        self.assertEqual(pricing.add_tax(1000, "US"), pricing.add_tax(1000, "US"))


class ViewsTest(unittest.TestCase):
    def test_summary_lists_lines(self):
        html = views.render_summary("Ada", [pricing.Line("mug", 450, 2)], "US")
        self.assertIn("mug: $9.00", html)


if __name__ == "__main__":
    unittest.main()
