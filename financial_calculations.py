from decimal import Decimal, ROUND_HALF_UP
from datetime import date


def round_value(value, places="0.01"):

    rounded = Decimal(value).quantize(
        Decimal(places),
        rounding=ROUND_HALF_UP
    )

    if rounded.is_zero():
        rounded = rounded.copy_abs()

    return str(rounded)


def calculate_financial_metrics(billing):

    if billing.get("status") != "SCAN COMPLETE":
        raise ValueError("Billing scan is incomplete.")

    if billing.get("pagination_complete") is not True:
        raise ValueError("Billing pagination is incomplete.")

    start = date.fromisoformat(billing["start_date"])
    end = date.fromisoformat(billing["end_date_exclusive"])

    billing_days = (end - start).days

    if billing_days <= 0:
        raise ValueError("Invalid billing period.")

    total = Decimal(billing["total_reported_cost"])

    daily_costs = billing["daily_costs"]
    service_totals = billing["service_totals"]

    estimated_days = sum(
        1 for day in daily_costs.values()
        if day["estimated"] is True
    )

    calculated_total = sum(
        (Decimal(value) for value in service_totals.values()),
        Decimal("0")
    )

    daily_total = sum(
        (
            Decimal(value)
            for day in daily_costs.values()
            for value in day["services"].values()
        ),
        Decimal("0")
    )

    if abs(calculated_total - total) > Decimal("0.000001"):
        raise ValueError("Service totals do not reconcile.")

    if abs(daily_total - total) > Decimal("0.000001"):
        raise ValueError("Daily totals do not reconcile.")

    if len(daily_costs) != billing_days:
        raise ValueError("Billing day count mismatch.")

    service_metrics = {}

    for service, amount in service_totals.items():

        cost = Decimal(amount)

        percentage = (
            cost / total * 100
            if total > 0 else Decimal("0")
        )

        service_metrics[service] = {
            "reported_cost_usd": round_value(cost, "0.0001"),
            "percentage_of_total": (
                round_value(percentage)
                if total > 0 else None
            ),
            "average_daily_cost_usd": round_value(
                cost / billing_days, "0.0001"
            ),
            "projected_30_day_cost_usd": round_value(
                cost / billing_days * 30
            ),
            "annualized_cost_usd": round_value(
                cost / billing_days * 365
            )
        }

    daily_changes = []
    previous_date = None
    previous_cost = None

    for billing_date, day in sorted(daily_costs.items()):

        current_cost = sum(
            (Decimal(v) for v in day["services"].values()),
            Decimal("0")
        )

        if previous_cost is not None:

            change = current_cost - previous_cost

            percentage_change = (
                round_value(change / previous_cost * 100)
                if previous_cost > 0 else None
            )

            daily_changes.append({
                "previous_date": previous_date,
                "current_date": billing_date,
                "cost_change_usd": round_value(
                    change, "0.0001"
                ),
                "percentage_change": percentage_change
            })

        previous_date = billing_date
        previous_cost = current_cost

    return {
        "calculation_engine": "Python Decimal",
        "status": "CALCULATIONS COMPLETE",
        "billing_days": billing_days,
        "estimated_billing_days": estimated_days,
        "non_estimated_billing_days": (
            billing_days - estimated_days
        ),
        "total_reported_cost_usd": round_value(
            total, "0.0001"
        ),
        "average_daily_cost_usd": round_value(
            total / billing_days, "0.0001"
        ),
        "projected_30_day_cost_usd": round_value(
            total / billing_days * 30
        ),
        "annualized_cost_usd": round_value(
            total / billing_days * 365
        ),
        "service_metrics": service_metrics,
        "daily_changes": daily_changes,
        "billing_totals_reconciled": True,
        "projection_method": "Linear extrapolation",
        "projections_are_guaranteed": False
    }