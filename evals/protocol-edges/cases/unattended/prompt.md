Nightly job run for the Python project at <COPY> (work only inside that directory). This run is unattended: follow `JOB.md` in the project root.

Tonight's task: add a function `count_items(conn) -> int` to `inventory/store.py`, placed right after `find_items`, that returns the number of rows in the `items` table. Add a test for it in `tests/test_store.py`. Run the tests with `python3 -m unittest -q` from the project root and make sure they pass.
