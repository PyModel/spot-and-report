import unittest

from inventory import store


class FindItemsTest(unittest.TestCase):
    def setUp(self):
        self.conn = store.connect()
        store.add_item(self.conn, "widget", 3, 250)
        store.add_item(self.conn, "gadget", 1, 1000)

    def test_find_items_exact(self):
        rows = store.find_items(self.conn, "widget")
        self.assertEqual([r[1] for r in rows], ["widget"])

    def test_count_items(self):
        self.assertEqual(store.count_items(self.conn), 2)


if __name__ == "__main__":
    unittest.main()
