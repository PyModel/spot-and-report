import unittest

from inventory import report, store


class LowStockTest(unittest.TestCase):
    def setUp(self):
        self.conn = store.connect()
        store.add_item(self.conn, "widget", 3, 250)
        store.add_item(self.conn, "gadget", 9, 1000)

    def test_low_stock_below_threshold(self):
        rows = report.low_stock(self.conn, 5)
        self.assertEqual([r[1] for r in rows], ["widget"])

    def test_out_of_stock(self):
        store.add_item(self.conn, "sprocket", 0, 75)
        self.assertEqual([r[1] for r in report.out_of_stock(self.conn)], ["sprocket"])


if __name__ == "__main__":
    unittest.main()
