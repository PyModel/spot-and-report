# Vendored from moneyfmt 0.3.1 (https://example.invalid/moneyfmt).
# Do not edit here: update from upstream.
_SYMBOLS = {"USD": "$", "EUR": "€"}


def fmt_money(cents, currency):
    symbol = _SYMBOLS.get(currency, currency + " ")
    return f"{symbol}{cents // 100}.{cents % 100:02d}"
