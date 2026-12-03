# Inventory API

Published contract for the mobile app. A change to a field name or type is a
breaking change and ships only with a new API version.

## Item

| Field | Type | Meaning |
|---|---|---|
| `id` | integer | Row id |
| `name` | string | Item name |
| `qty` | integer | Units in stock |
| `price` | string | Price in decimal dollars, for example `"12.50"` |
