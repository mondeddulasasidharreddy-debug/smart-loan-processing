"""Smart Loan Processing - a simple rule-based loan approval system."""

import json
import os

DATA_FILE = "loan_applications.json"

# Loan type: (annual interest %, maximum amount, maximum tenure in years)
LOAN_TYPES = {
    "1": ("Home", 8.5, 10_000_000, 30),
    "2": ("Car", 9.5, 2_000_000, 7),
    "3": ("Education", 10.0, 4_000_000, 15),
    "4": ("Personal", 13.0, 1_500_000, 5),
}


def load_applications():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE) as f:
        return json.load(f)


def save_applications(applications):
    with open(DATA_FILE, "w") as f:
        json.dump(applications, f, indent=2)


def ask_number(prompt, low, high, cast=float):
    """Keep asking until the user enters a number within range."""
    while True:
        try:
            value = cast(input(prompt))
            if low <= value <= high:
                return value
        except ValueError:
            pass
        print(f"  Please enter a number from {low} to {high}.")


def calculate_emi(amount, annual_rate, years):
    r = annual_rate / 12 / 100
    n = years * 12
    return amount * r * (1 + r) ** n / ((1 + r) ** n - 1)


def evaluate(app):
    """Return (status, reasons) for an application."""
    reasons = []
    if not 21 <= app["age"] <= 60:
        reasons.append("Age must be between 21 and 60")
    if app["income"] < 20_000:
        reasons.append("Monthly income is below Rs. 20,000")
    if app["credit_score"] < 650:
        reasons.append("Credit score is below 650")
    if app["emi"] + app["existing_emi"] > 0.5 * app["income"]:
        reasons.append("Total EMIs exceed 50% of monthly income")

    if reasons:
        return "REJECTED", reasons
    if app["credit_score"] < 750:
        return "MANUAL REVIEW", ["Credit score is between 650 and 749"]
    return "APPROVED", ["All eligibility rules passed"]


def new_application(applications):
    print("\n--- New Loan Application ---")
    name = ""
    while not name:
        name = input("Applicant name: ").strip()

    age = ask_number("Age: ", 18, 100, int)
    income = ask_number("Monthly income (Rs.): ", 0, 100_000_000)
    existing_emi = ask_number("Existing monthly EMIs (Rs.): ", 0, 100_000_000)
    credit_score = ask_number("Credit score (300-900): ", 300, 900, int)

    for key, (label, rate, limit, _) in LOAN_TYPES.items():
        print(f"  {key}. {label} loan ({rate}% p.a., up to Rs. {limit:,})")
    choice = str(ask_number("Loan type: ", 1, 4, int))
    loan_type, rate, limit, max_years = LOAN_TYPES[choice]

    amount = ask_number("Loan amount (Rs.): ", 10_000, limit)
    years = ask_number(f"Tenure in years (1-{max_years}): ", 1, max_years, int)

    app = {
        "id": len(applications) + 1,
        "name": name,
        "age": age,
        "income": income,
        "existing_emi": existing_emi,
        "credit_score": credit_score,
        "loan_type": loan_type,
        "amount": amount,
        "years": years,
        "emi": round(calculate_emi(amount, rate, years), 2),
    }
    app["status"], app["reasons"] = evaluate(app)

    applications.append(app)
    save_applications(applications)
    show(app)


def show(app):
    print(f"\nApplication #{app['id']} - {app['name']}")
    print(f"{app['loan_type']} loan: Rs. {app['amount']:,.0f} for {app['years']} years")
    print(f"Monthly EMI: Rs. {app['emi']:,.2f}")
    print(f"Decision: {app['status']}")
    for reason in app["reasons"]:
        print(f"  - {reason}")


def main():
    applications = load_applications()
    while True:
        print("\n===== SMART LOAN PROCESSING =====")
        print("1. Apply for a loan")
        print("2. View all applications")
        print("3. Search by application ID")
        print("4. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            new_application(applications)
        elif choice == "2":
            if not applications:
                print("No applications yet.")
            for app in applications:
                show(app)
        elif choice == "3":
            app_id = ask_number("Application ID: ", 1, 1_000_000, int)
            match = next((a for a in applications if a["id"] == app_id), None)
            show(match) if match else print("Application not found.")
        elif choice == "4":
            print("Thank you!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
