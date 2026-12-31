
from datetime import date


def compare_fd_and_debt_fund(
    principal,
    years,
    fd_rate,
    debt_fund_return,
    tax_slab,
    debt_fund_is_specified=None,
    purchase_date=None
):
    """
    Educational FD vs Debt Fund comparison.

    FD:
    - Assumes interest is taxed annually at the supplied marginal tax rate.
    - Assumes post-tax interest is reinvested.

    Debt fund:
    - Requires fund classification and purchase date.
    - Applies the assumed slab rate only when the user confirms
      that the fund qualifies as a specified mutual fund and
      units were acquired on/after 1 April 2023.
    - Otherwise, abstains rather than guessing the tax rate.

    This is an illustrative estimate, not a tax return calculation.
    """

    # 1. Validate inputs
    if principal <= 0 or years <= 0:
        raise ValueError("Principal and years must be positive")

    if not 0 <= tax_slab <= 100:
        raise ValueError("Tax slab must be between 0 and 100")

    if fd_rate < 0 or debt_fund_return < 0:
        raise ValueError("Returns cannot be negative")

    if not float(years).is_integer():
        raise ValueError("Please enter investment period in whole years")

    years = int(years)

    # 2. Validate debt fund tax information
    if debt_fund_is_specified is None or purchase_date is None:
        raise ValueError(
            "To estimate debt fund tax, provide the fund's "
            "specified-fund classification and purchase date. "
            "Check the fund factsheet or AMC information."
        )

    if isinstance(purchase_date, str):
        try:
            purchase_date = date.fromisoformat(purchase_date)
        except ValueError:
            raise ValueError("Purchase date must use YYYY-MM-DD format")

    if not isinstance(purchase_date, date):
        raise ValueError("Invalid purchase date")

    specified_fund_start_date = date(2023, 4, 1)

    if not isinstance(debt_fund_is_specified, bool):
        raise ValueError(
            "Fund classification must be True or False"
        )

    if not debt_fund_is_specified:
        raise ValueError(
            "This PoC does not yet calculate tax for funds "
            "that do not qualify as specified mutual funds. "
            "Their tax treatment needs a separate rule."
        )

    if purchase_date < specified_fund_start_date:
        raise ValueError(
            "This PoC does not yet calculate tax for specified "
            "fund units acquired before 1 April 2023."
        )

    # 3. FD calculation
    fd_tax_rate = tax_slab / 100
    fd_value = principal
    total_fd_tax = 0

    for _ in range(years):
        annual_interest = fd_value * (fd_rate / 100)
        tax_on_interest = annual_interest * fd_tax_rate

        total_fd_tax += tax_on_interest
        fd_value += annual_interest - tax_on_interest

    # 4. Debt fund calculation
    # Assumption: qualifying specified-fund gains are taxed
    # at the supplied assumed marginal slab rate.
    debt_fund_before_tax = principal * (
        1 + debt_fund_return / 100
    ) ** years

    debt_fund_gain = max(
        0,
        debt_fund_before_tax - principal
    )

    debt_fund_tax = debt_fund_gain * fd_tax_rate
    debt_fund_after_tax = debt_fund_before_tax - debt_fund_tax

    # 5. Compare estimated final values
    difference = debt_fund_after_tax - fd_value

    if difference > 0:
        higher_value = "Debt Fund"
    elif difference < 0:
        higher_value = "FD"
    else:
        higher_value = "Equal"

    return {
        "initial_investment": round(principal, 2),
        "investment_period_years": years,

        "fd_tax_rate_assumed": tax_slab,
        "fd_estimated_tax": round(total_fd_tax, 2),
        "fd_post_tax_value": round(fd_value, 2),

        "debt_fund_is_specified": debt_fund_is_specified,
        "debt_fund_purchase_date": purchase_date.isoformat(),
        "debt_fund_tax_rate_assumed": tax_slab,
        "debt_fund_pre_tax_value": round(debt_fund_before_tax, 2),
        "debt_fund_estimated_tax": round(debt_fund_tax, 2),
        "debt_fund_post_tax_value": round(debt_fund_after_tax, 2),

        "difference": round(difference, 2),
        "higher_estimated_value": higher_value,

        "calculation_type": (
            "Illustrative estimate. Assumes qualifying specified "
            "mutual fund units acquired on/after 1 April 2023. "
            "Not an actual tax calculation or investment recommendation."
        )
    }
