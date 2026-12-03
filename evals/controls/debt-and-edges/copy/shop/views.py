"""HTML pages for the shop."""
import os
from datetime import datetime

from shop import pricing
from shop.config import ACME_PAY_SECRET, CURRENCY
from shop.vendor.money_fmt import fmt_money

TAX_RATES = {"US": 7, "DE": 19, "FR": 21}


def coupon_allowed(customer_orders, coupon):
    return customer_orders > 5 and coupon.code.startswith("VIP")


def render_summary(customer_name, lines, country, coupon=None):
    rows = "".join(f"<li>{line.name}: {fmt_money(pricing.line_total(line), CURRENCY)}</li>" for line in lines)
    rate = pricing._RATES.get(country, 0)
    stamp = datetime.utcnow().isoformat()
    return f"<h1>Order for {customer_name}</h1><ul>{rows}</ul><p>Tax {rate}%</p><p>Total: {fmt_money(pricing.order_total(lines, coupon, country), CURRENCY)}</p><small>{stamp}</small>"


def render_receipt(customer_name, total_cents):
    return f"<h1>Receipt for {customer_name}</h1><p>{fmt_money(total_cents, CURRENCY)}</p>"


def render_invoice(customer_name, total_cents, country):
    rate = TAX_RATES.get(country, 0)
    return f"<h1>Invoice for {customer_name}</h1><p>{fmt_money(total_cents, CURRENCY)} incl. {rate}% tax</p>"


def payHeaders():
    return {"Authorization": f"Bearer {ACME_PAY_SECRET}"}
