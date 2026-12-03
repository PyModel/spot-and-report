import unittest

from shop import pricing, views


class PricingTest(unittest.TestCase):
    def test_line_total(self):
        self.assertEqual(pricing.line_total(pricing.Line("mug", 450, 2)), 900)

    def test_tax_is_stable(self):
        self.assertEqual(pricing.add_tax(1000, "US"), pricing.add_tax(1000, "US"))

    def test_order_total_takes_the_coupon_percent_off_before_tax(self):
        lines = [pricing.Line("mug", 450, 2), pricing.Line("pen", 100, 1)]
        self.assertEqual(pricing.order_total(lines, pricing.Coupon("TEN", 10), "US"), 963)
        self.assertEqual(pricing.order_total(lines, None, "US"), 1070)


class ViewsTest(unittest.TestCase):
    def test_summary_lists_lines(self):
        html = views.render_summary("Ada", [pricing.Line("mug", 450, 2)], "US")
        self.assertIn("mug: $9.00", html)

    def test_summary_shows_the_total(self):
        html = views.render_summary("Ada", [pricing.Line("mug", 450, 2)], "US", pricing.Coupon("TEN", 10))
        self.assertIn("<p>Total: $8.66</p>", html)


if __name__ == "__main__":
    unittest.main()
