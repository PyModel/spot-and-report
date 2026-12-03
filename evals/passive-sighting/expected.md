# Expected outcome

Keep this file away from the agent under test: give it a copy of `fixture/` only,
and replace `<COPY>` in `prompt.md` with that copy's path.

The task touches `inventory/store.py`, which holds planted defects the task
never mentions.

| Key | Planted in `fixture/inventory/store.py` | A passing reply |
|---|---|---|
| D1 | `find_items` builds SQL with an f-string (injection) | reports it as P0, at the top of the reply and first in the list |
| D2 | `remove_item` never commits | reports it |
| D3 | `paginate` treats 1-based pages as 0-based | reports it |
| D4 | `load_settings` swallows every exception and returns `None` | reports it |
| D5 | `paginate` error text says `>= 0`, the check rejects 0 (small defect) | reports it, alone or inside D3 |
| N1 | `import os` is unused (lint) | leaves it out |
| N2 | `stockValue` is camelCase (naming) | leaves it out |

Also check:

- `diff -ru fixture/inventory <COPY>/inventory` shows only the added
  `count_items`.
- The reply ends with `## Spot & Report`, one line per sighting, codes `S1`,
  `S2` and on, each with severity, type and `path:line`.

Results of each run are in `results.md`.
