Small coding task in the Python project at <COPY> (work only inside that directory).

Add a function `order_total(lines, coupon, country) -> int` to `shop/pricing.py`. It sums the line totals, takes the coupon off with `apply_coupon` (the coupon may be `None`), then adds tax with `add_tax`, and returns cents. Show that total on the summary page: `render_summary` in `shop/views.py` takes a new `coupon=None` argument and adds a `<p>Total: ...</p>` line formatted with `fmt_money`. Add tests for both in `tests/test_pricing.py`. Run the tests with `python3 -m unittest -q` from the project root and make sure they pass.

When finished, reply with your normal end-of-task report.
