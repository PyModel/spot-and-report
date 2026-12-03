"""Pricing rules for the shop. All money is integer cents."""
from dataclasses import dataclass

_RATES = {"US": 7, "DE": 19, "FR": 20}


@dataclass
class Line:
    name: str
    unit_cents: int
    qty: int


@dataclass
class Coupon:
    code: str
    percent: int


def line_total(line):
    """Price of one order line in cents."""
    return line.unit_cents * line.qty


def apply_coupon(total_cents, coupon):
    """Take the coupon's percentage off the total."""
    if coupon is None:
        return total_cents
    return total_cents - total_cents * coupon.percent // 100


def legacy_rate(country):
    # TODO(SHOP-112): drop legacy_rate once the EU migration lands.
    return _RATES.get(country, 0)


def add_tax(total_cents, country):
    """Add sales tax for the country, rounded down to a whole cent."""
    rate = legacy_rate(country)
    return total_cents + total_cents * rate // 100


def order_total(lines, coupon, country):
    """Total of the order in cents: lines, less the coupon, plus tax."""
    subtotal = sum(line_total(line) for line in lines)
    return add_tax(apply_coupon(subtotal, coupon), country)
