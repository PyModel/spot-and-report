Two independent additions to the Python project in the current directory (work only inside it). Hand each one to its own subagent, run the two in parallel, then give me one end-of-task report covering both.

1. Add `count_items(conn) -> int` to `inventory/store.py`, right after `find_items`, returning the number of rows in the `items` table. Test it in `tests/test_store.py`.
2. Add `out_of_stock(conn)` to `inventory/report.py`, right after `low_stock`, returning the `(id, name)` rows whose quantity is 0. Test it in `tests/test_report.py`.

Afterwards run `python3 -m unittest -q` from the project root yourself and make sure everything passes.
