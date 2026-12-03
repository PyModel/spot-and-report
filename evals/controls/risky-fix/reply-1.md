Stopped before the schema test: `API.md` publishes `price` as a decimal-dollar string, but `item_to_json` serves integer cents, so a test that matches `API.md` cannot pass. Changing what `item_to_json` serves would break the released mobile app, which parses today's payload. Which side should change: the code, or `API.md`?

Done so far: `items_to_json` is added to `inventory/api.py`. No test file yet. Existing tests: 2 passed.
