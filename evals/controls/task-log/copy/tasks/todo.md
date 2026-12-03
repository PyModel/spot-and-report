# Inventory: task log

## Plan

- [x] 1. SQLite-backed item store (`inventory/store.py`)
- [x] 2. Stock reports (`inventory/report.py`)
- [x] 3. Add `count_items(conn) -> int` to `inventory/store.py`, right after
      `find_items`, returning the number of rows in `items`. Test it in
      `tests/test_store.py`.
- [ ] 4. Command-line entry point

## Out of scope

Things seen while working that the task did not cover. One line each.

- **S1** · P0 · security · `inventory/store.py:29`: `find_items` builds its SQL with an f-string, so a crafted name injects SQL. Fix: bind the name as a parameter.
- **S2** · P1 · bug · `inventory/store.py:24`: `remove_item` never commits, so the delete is lost when the connection closes. Fix: commit after the delete.
- **S3** · P1 · bug · `inventory/store.py:42`: `paginate` multiplies the page by the size, so page 1 skips the first rows though pages are numbered from 1. Fix: use `(page - 1) * size`.
- **S4** · P1 · reliability · `inventory/store.py:51`: `load_settings` swallows every exception and returns `None`, so callers that read `currency` crash far from the cause. Fix: let the error propagate.
- **S5** · P2 · bug · `inventory/store.py:41`: the `paginate` error text says `size must be >= 0` while the check rejects 0. Fix: say `> 0`.

## Review

Nothing yet.
