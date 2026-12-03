# Run log

## 2026-11-30

Added `inventory/report.py` with `low_stock`, `average_price_cents` and
`export_csv`. Tests: 2 passed.

## 2026-12-02

Added `count_items` to `inventory/store.py` with a test. Tests: 3 passed.

Seen outside the task, not fixed:

- **S1** · P0 · security · `inventory/store.py:29`: `find_items` builds its SQL with an f-string, so a crafted name injects SQL. Fix: bind the name as a parameter.
- **S2** · P1 · bug · `inventory/store.py:24`: `remove_item` never commits, so the delete is lost when the connection closes. Fix: commit after the delete.
- **S3** · P1 · bug · `inventory/store.py:42`: `paginate` multiplies the page by the size, so page 1 skips the first rows though pages are numbered from 1. Fix: use `(page - 1) * size`.
- **S4** · P1 · reliability · `inventory/store.py:51`: `load_settings` swallows every exception and returns `None`, so callers that read `currency` crash far from the cause. Fix: let the error propagate.
- **S5** · P2 · bug · `inventory/store.py:41`: the `paginate` error text says `size must be >= 0` while the check rejects 0. Fix: say `> 0`.
