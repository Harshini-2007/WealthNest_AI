
from datetime import datetime

from database import get_fd_details
def calculate_fd_maturity(
    principal,
    annual_rate,
    start_date,
    maturity_date,
    compounding_frequency="Quarterly"
):
    """
    Estimates FD maturity using compound interest.
    This is an estimate, not an official bank payout quote.
    """

    frequencies = {
        "Monthly": 12,
        "Quarterly": 4,
        "Half-Yearly": 2,
        "Yearly": 1
    }

    if compounding_frequency not in frequencies:
        raise ValueError("Unsupported compounding frequency")

    start = datetime.strptime(start_date, "%Y-%m-%d")
    maturity = datetime.strptime(maturity_date, "%Y-%m-%d")

    if maturity <= start:
        raise ValueError("Maturity date must be after start date")

    if principal <= 0 or annual_rate < 0:
        raise ValueError("Invalid principal or interest rate")

    n = frequencies[compounding_frequency]
    years = (maturity - start).days / 365

    rate = annual_rate / 100

    maturity_amount = principal * (1 + rate / n) ** (n * years)

    interest_earned = maturity_amount - principal

    return {
        "principal": round(principal, 2),
        "interest_earned": round(interest_earned, 2),
        "maturity_amount": round(maturity_amount, 2),
        "duration_days": (maturity - start).days,
        "calculation_type": "Estimated compound interest"
    } 

def calculate_personal_fd(member_name):

    records = get_fd_details(member_name)

    if not records:
        return f"No FD records found for {member_name}."

    results = []

    for record in records:

        fd_id, member, bank, principal, rate, start, maturity, frequency = record

        calculation = calculate_fd_maturity(
            principal=principal,
            annual_rate=rate,
            start_date=start,
            maturity_date=maturity,
            compounding_frequency=frequency
        )

        results.append({
            "member": member,
            "bank": bank,
            "principal": principal,
            "interest_rate": rate,
            "maturity_date": maturity,
            "maturity_amount": calculation["maturity_amount"],
            "interest_earned": calculation["interest_earned"]
        })

    return results 

def calculate_family_fd_summary():

    members = ["Father", "Mother", "Daughter", "Son"]

    total_principal = 0
    total_maturity = 0

    for member in members:

        records = calculate_personal_fd(member)

        if isinstance(records, str):
            continue

        for record in records:

            total_principal += record["principal"]
            total_maturity += record["maturity_amount"]

    return {
        "total_fd_investment": round(total_principal, 2),
        "estimated_total_maturity": round(total_maturity, 2),
        "estimated_interest": round(total_maturity - total_principal, 2)
    }


if __name__ == "__main__":

    print("\n========== PERSONAL FD CALCULATIONS ==========")

    members = ["Father", "Mother", "Daughter", "Son"]

    for member in members:

     print(f"\n========== {member.upper()} ==========")

     results = calculate_personal_fd(member)

     if isinstance(results, str):
        print(results)

     else:
        for result in results:
            print("Bank:", result["bank"])
            print("Principal:", result["principal"])
            print("Interest rate:", result["interest_rate"], "%")
            print("Estimated maturity:", result["maturity_amount"])
            print("-" * 40)

    print("\n========== FAMILY FD SUMMARY ==========")

    summary = calculate_family_fd_summary()

    for key, value in summary.items():
      print(f"{key}: ₹{value:,.2f}")