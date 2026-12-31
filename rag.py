
import os
import re
from datetime import date, datetime

import streamlit as st
from google import genai
from dotenv import load_dotenv

from retrieve import retrieve_documents
from database import get_fd_details
from calculations import (
    calculate_personal_fd,
    calculate_family_fd_summary
)
from comparison import compare_fd_and_debt_fund
from web_retrival import get_web_documents


# ==========================================
# INITIALIZATION
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

MODEL_NAME = "gemini-3.5-flash-lite"

PENDING_COMPARISON = {}


# ==========================================
# SESSION STATE HELPERS
# ==========================================

def get_pending_comparison():

    try:
        return st.session_state.setdefault(
            "pending_fd_debt_comparison",
            {}
        )

    except Exception:
        return PENDING_COMPARISON


def clear_pending_comparison():

    try:
        st.session_state["pending_fd_debt_comparison"] = {}

    except Exception:
        PENDING_COMPARISON.clear()


# ==========================================
# FAMILY MEMBER
# ==========================================

def identify_member(question):

    members = ["Father", "Mother", "Daughter", "Son"]

    for member in members:

        if member.lower() in question.lower():
            return member

    return None


# ==========================================
# QUESTION DETECTION
# ==========================================

def is_comparison_question(question):

    q = question.lower()

    # Original FD vs debt fund question

    if (
        ("fd" in q or "fixed deposit" in q)
        and ("debt fund" in q or "mutual fund" in q)
        and any(word in q for word in [
            "compare", "vs", "versus", "difference",
            "move", "switch", "tax", "save"
        ])
    ):
        return True

    # Continue an existing comparison conversation

    pending = get_pending_comparison()

    if pending:
        return True

    # Follow-up containing comparison inputs

    comparison_fields = [
        "investment amount",
        "investment period",
        "fd interest rate",
        "debt fund return",
        "tax slab"
    ]

    matched_fields = sum(
        field in q for field in comparison_fields
    )

    return matched_fields >= 3


def is_fd_maturity_question(question):

    q = question.lower()

    return any(word in q for word in [
        "fd maturity",
        "maturity amount",
        "maturity value",
        "how much will my fd",
        "fd interest earned"
    ])


def is_family_summary_question(question):

    q = question.lower()

    return (
        ("family" in q or "total" in q or "combined" in q)
        and any(word in q for word in [
            "fd", "fixed deposit", "investment", "portfolio"
        ])
        and any(word in q for word in [
            "summary", "total", "overall", "how much"
        ])
    )


def is_highest_fd_question(question):

    q = question.lower()

    return (
        any(word in q for word in [
            "highest", "largest", "maximum", "biggest", "most"
        ])
        and any(word in q for word in [
            "fd", "fixed deposit", "investment"
        ])
    )


# ==========================================
# PERSONAL PORTFOLIO DETECTION
# ==========================================

def is_personal_portfolio_question(question):

    q = question.lower()

    personal_terms = [
        "my investments",
        "my total investments",
        "total investments",
        "my portfolio",
        "my assets",
        "my net worth",
        "my holdings",
        "my fd",
        "my savings",
        "my financial health",
        "how much do i have",
        "how much money do i have"
    ]

    return any(term in q for term in personal_terms)


# ==========================================
# EXACT SBI PENALTY VERIFICATION
# ==========================================

def is_exact_sbi_penalty_question(question):

    q = question.lower()

    return (
        "sbi" in q
        and any(word in q for word in [
            "penalty",
            "penal interest",
            "premature withdrawal",
            "premature closure"
        ])
        and any(word in q for word in [
            "exact",
            "percentage",
            "rate",
            "how much"
        ])
    )


def has_official_sbi_penalty_evidence(pdf_results, web_documents):

    percentage_pattern = r"\b\d+(?:\.\d+)?\s*%"

    penalty_pattern = (
        r"(?:penalty|penal interest|premature withdrawal|premature closure)"
        r"[^.]{0,180}\d+(?:\.\d+)?\s*%"
        r"|\d+(?:\.\d+)?\s*%[^.]{0,180}"
        r"(?:penalty|penal interest|premature withdrawal|premature closure)"
    )

    for result in pdf_results:

        metadata = result.get("metadata", {})

        source = metadata.get("source", "").lower()
        content = result.get("document", "").lower()

        is_sbi_document = (
            "sbi_fd_rules" in source
            or "sbi_official_policy" in source
        )

        if (
            is_sbi_document
            and re.search(percentage_pattern, content)
            and re.search(penalty_pattern, content)
        ):
            return True

    for document in web_documents:

        metadata = document.get("metadata", {})

        source = metadata.get("source", "").lower()
        source_type = metadata.get("source_type", "").lower()

        content = document.get("text", "").lower()

        is_official_sbi = (
            "sbi.co.in" in source
            and source_type == "official"
        )

        if (
            is_official_sbi
            and re.search(percentage_pattern, content)
            and re.search(penalty_pattern, content)
        ):
            return True

    return False


# ==========================================
# COMPARISON INPUT EXTRACTION
# ==========================================

def extract_comparison_inputs(question):

    q = question.lower().replace(",", "")

    # Investment amount

    amount = None

    amount_match = re.search(
        r"(?:₹|rs\.?\s*)(\d+(?:\.\d+)?)\s*(lakh|lac|crore)?",
        q
    )

    if amount_match:

        amount = float(amount_match.group(1))

        unit = amount_match.group(2)

        if unit in ["lakh", "lac"]:
            amount *= 100000

        elif unit == "crore":
            amount *= 10000000

    else:

        amount_match = re.search(
            r"(?:investment\s+amount|amount|principal|investment)"
            r"\s*(?::|=|of|is)?\s*₹?\s*(\d+(?:\.\d+)?)"
            r"\s*(lakh|lac|crore)?",
            q
        )

        if amount_match:

            amount = float(amount_match.group(1))

            unit = amount_match.group(2)

            if unit in ["lakh", "lac"]:
                amount *= 100000

            elif unit == "crore":
                amount *= 10000000

    # Investment period

    years_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:years|year|yrs|yr)\b",
        q
    )

    years = float(years_match.group(1)) if years_match else None

    # Percentage values

    percentages = [
        float(x) for x in re.findall(
            r"(\d+(?:\.\d+)?)\s*%",
            q
        )
    ]

    fd_rate = percentages[0] if len(percentages) >= 1 else None
    debt_rate = percentages[1] if len(percentages) >= 2 else None
    tax_slab = percentages[2] if len(percentages) >= 3 else None

    # Labelled FD rate

    fd_match = re.search(
        r"(?:fd|fixed deposit)(?:\s+interest)?(?:\s+rate)?"
        r"\s*(?:\(\%\))?\s*(?:of|is|at|:|=)?\s*"
        r"(\d+(?:\.\d+)?)\s*%",
        q
    )

    # Labelled debt fund return

    debt_match = re.search(
        r"(?:expected\s+)?debt fund\s+"
        r"(?:returning|return|rate|at|of)"
        r"\s*(?:\(\%\))?\s*(?:is|:|=)?\s*"
        r"(\d+(?:\.\d+)?)\s*%",
        q
    )

    # Labelled tax slab

    tax_match = re.search(
        r"(?:assumed\s+)?(?:tax slab|tax rate|tax)"
        r"\s*(?:\(\%\))?\s*(?:of|is|at|:|=)?\s*"
        r"(\d+(?:\.\d+)?)\s*%",
        q
    )

    if fd_match:
        fd_rate = float(fd_match.group(1))

    if debt_match:
        debt_rate = float(debt_match.group(1))

    if tax_match:
        tax_slab = float(tax_match.group(1))

    return {
        "principal": amount,
        "years": years,
        "fd_rate": fd_rate,
        "debt_fund_return": debt_rate,
        "tax_slab": tax_slab
    }


# ==========================================
# FUND CLASSIFICATION AND DATE EXTRACTION
# ==========================================

def extract_fund_classification(question):

    q = question.lower()

    # Explicit negative response

    negative_patterns = [
        r"\bnot a specified fund\b",
        r"\bnot specified\b",
        r"\bdoes not qualify\b",
        r"\bdoesn't qualify\b",
        r"\bno,?\s+(?:the )?factsheet",
        r"\bno,?\s+(?:the )?amc"
    ]

    if any(re.search(pattern, q) for pattern in negative_patterns):
        return False

    # A positive answer must refer to supporting fund information.
    # A bare "yes" is not enough.

    has_source_reference = any(term in q for term in [
        "factsheet",
        "fact sheet",
        "amc confirms",
        "amc classification",
        "scheme document",
        "fund document"
    ])

    has_positive_answer = (
        re.search(r"\byes\b", q)
        or re.search(r"\bqualifies\b", q)
        or re.search(r"\bis a specified fund\b", q)
    )

    if has_source_reference and has_positive_answer:
        return True

    return None


def extract_purchase_date(question):

    q = question.lower()

    # YYYY-MM-DD

    match = re.search(
        r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b",
        q
    )

    if match:

        try:
            return date(
                int(match.group(1)),
                int(match.group(2)),
                int(match.group(3))
            )

        except ValueError:
            return None

    # DD/MM/YYYY or DD-MM-YYYY

    match = re.search(
        r"\b(\d{1,2})[/-](\d{1,2})[/-](20\d{2})\b",
        q
    )

    if match:

        try:
            return date(
                int(match.group(3)),
                int(match.group(2)),
                int(match.group(1))
            )

        except ValueError:
            return None

    return None


# ==========================================
# CHART STATE HELPER
# ==========================================

def save_chart(key, data):

    try:
        st.session_state[key] = data

    except Exception:
        pass


# ==========================================
# CALCULATION RESPONSE
# ==========================================

def handle_calculation(question, mode):

    comparison = is_comparison_question(question)
    family_summary = is_family_summary_question(question)
    highest_fd = is_highest_fd_question(question)
    fd_maturity = is_fd_maturity_question(question)

    if not any([
        comparison,
        family_summary,
        highest_fd,
        fd_maturity
    ]):
        return None

    if mode == "Personal":

        return (
            "Your personal financial accounts are not connected yet. "
            "I cannot calculate values from your actual financial records. "
            "You can still ask general financial questions."
        )

    if mode == "Explore":

        return (
            "You can try this calculation in Demo mode using "
            "synthetic or hypothetical financial data. "
            "Select Demo from the sidebar."
        )

    # ======================================
    # FD VS DEBT FUND
    # ======================================

    if comparison:

        pending = get_pending_comparison()

        new_values = extract_comparison_inputs(question)

        # Keep values collected in earlier chat turns

        for key, value in new_values.items():

            if value is not None:
                pending[key] = value

        # Collect fund classification

        classification = extract_fund_classification(question)

        if classification is not None:
            pending["debt_fund_is_specified"] = classification

        # Collect purchase date

        purchase_date = extract_purchase_date(question)

        if purchase_date is not None:
            pending["purchase_date"] = purchase_date

        # First collect the five calculation inputs

        required_fields = [
            "principal",
            "years",
            "fd_rate",
            "debt_fund_return",
            "tax_slab"
        ]

        prompts = {
            "principal": "Investment amount (₹)",
            "years": "Investment period in whole years",
            "fd_rate": "FD interest rate (%)",
            "debt_fund_return": "Expected debt fund return (%)",
            "tax_slab": "Assumed marginal tax rate (%)"
        }

        missing = [
            field for field in required_fields
            if pending.get(field) is None
        ]

        if missing:

            missing_text = "\n".join(
                f"- {prompts[field]}" for field in missing
            )

            return (
                "I can compare the two investments. "
                "Please provide:\n\n"
                f"{missing_text}\n\n"
                "You can reply with the missing values together."
            )

        # Then collect classification and purchase date

        if pending.get("debt_fund_is_specified") is None:

            return (
                "Before estimating debt fund tax, I need to check "
                "the fund's tax classification.\n\n"
                "**Does the fund factsheet or AMC documentation "
                "confirm that it qualifies as a specified mutual fund?**\n\n"
                "Please reply with either:\n"
                "- Yes, the factsheet confirms it is a specified fund.\n"
                "- No, the factsheet does not confirm this.\n\n"
                "A simple yes without reference to the factsheet or "
                "AMC documentation will not be treated as verification."
            )

        if pending.get("purchase_date") is None:

            return (
                "Please provide the date on which you purchased "
                "the debt fund units.\n\n"
                "Example: 2024-05-01\n\n"
                "This date matters because tax treatment can depend "
                "on the acquisition date."
            )

        # Run deterministic calculation

        try:

            result = compare_fd_and_debt_fund(
                principal=pending["principal"],
                years=pending["years"],
                fd_rate=pending["fd_rate"],
                debt_fund_return=pending["debt_fund_return"],
                tax_slab=pending["tax_slab"],
                debt_fund_is_specified=pending["debt_fund_is_specified"],
                purchase_date=pending["purchase_date"]
            )

        except (ValueError, TypeError) as error:

            clear_pending_comparison()

            return (
                f"Unable to calculate: {error}\n\n"
                "Please check the fund classification and purchase date "
                "before starting another comparison."
            )

        # Clear collected inputs after successful calculation

        clear_pending_comparison()

        # Save chart data

        save_chart("comparison_chart", {
            "FD": result["fd_post_tax_value"],
            "Debt Fund": result["debt_fund_post_tax_value"]
        })

        difference = abs(result["difference"])

        return (
            "### FD vs Debt Fund Comparison\n\n"

            f"**Investment:** ₹{result['initial_investment']:,.2f}\n\n"

            f"**Period:** {result['investment_period_years']} years\n\n"

            "| Result | Estimated value |\n"
            "|---|---:|\n"
            f"| FD estimated tax | ₹{result['fd_estimated_tax']:,.2f} |\n"
            f"| FD after assumed tax | ₹{result['fd_post_tax_value']:,.2f} |\n"
            f"| Debt fund before tax | ₹{result['debt_fund_pre_tax_value']:,.2f} |\n"
            f"| Debt fund estimated tax | ₹{result['debt_fund_estimated_tax']:,.2f} |\n"
            f"| Debt fund after assumed tax | ₹{result['debt_fund_post_tax_value']:,.2f} |\n\n"

            f"**Difference in estimated final values:** ₹{difference:,.2f}\n\n"

            f"**Higher estimated final value:** "
            f"{result['higher_estimated_value']}\n\n"

            "### Important limitations\n\n"

            "- The debt fund classification was supplied by the user "
            "based on fund documentation; it was not independently verified.\n"
            "- The model assumes the qualifying specified-fund tax treatment "
            "and uses the supplied marginal tax rate.\n"
            "- FD interest taxation is simplified as annual taxation.\n"
            "- Cess, surcharge, deductions, tax-regime effects, TDS timing, "
            "exit loads and transaction costs are not separately calculated.\n\n"

            "**This is an illustrative comparison, not a calculation "
            "of actual tax saved.** A higher final value does not guarantee "
            "a better investment outcome."
        )

    # ======================================
    # FAMILY SUMMARY
    # ======================================

    if family_summary:

        result = calculate_family_fd_summary()

        return (
            "### Family FD Summary\n\n"
            f"**Total invested:** ₹{result['total_fd_investment']:,.2f}\n\n"
            f"**Estimated maturity:** ₹{result['estimated_total_maturity']:,.2f}\n\n"
            f"**Estimated interest:** ₹{result['estimated_interest']:,.2f}\n\n"
            "Based on synthetic Demo records. Maturity amounts are estimates."
        )

    # ======================================
    # HIGHEST FD
    # ======================================

    if highest_fd:

        members = ["Father", "Mother", "Daughter", "Son"]

        investments = []

        for member in members:

            records = calculate_personal_fd(member)

            if isinstance(records, str):
                continue

            total = sum(
                record["principal"] for record in records
            )

            if total > 0:
                investments.append((member, total))

        if not investments:
            return "No synthetic FD records are available."

        investments.sort(
            key=lambda x: x[1],
            reverse=True
        )

        winner, amount = investments[0]

        save_chart("family_chart", {
            member: value for member, value in investments
        })

        return (
            "### Highest FD Investment\n\n"
            f"**{winner}** has the highest FD investment: "
            f"₹{amount:,.2f}.\n\n"
            "Based on synthetic Demo records."
        )

    # ======================================
    # INDIVIDUAL FD MATURITY
    # ======================================

    if fd_maturity:

        member = identify_member(question)

        if not member:

            return (
                "Whose FD maturity would you like to calculate? "
                "Please specify Father, Mother, Daughter or Son."
            )

        results = calculate_personal_fd(member)

        if isinstance(results, str):
            return results

        answer = f"### {member}'s Estimated FD Maturity\n\n"

        for record in results:

            answer += (
                f"**Bank:** {record['bank']}\n\n"
                f"**Principal:** ₹{record['principal']:,.2f}\n\n"
                f"**Interest rate:** {record['interest_rate']}%\n\n"
                f"**Maturity date:** {record['maturity_date']}\n\n"
                f"**Estimated maturity:** ₹{record['maturity_amount']:,.2f}\n\n"
                f"**Estimated interest:** ₹{record['interest_earned']:,.2f}\n\n"
                "---\n\n"
            )

        answer += (
            "Based on synthetic Demo records. These are estimates, "
            "not official bank payout quotations."
        )

        return answer

    return None


# ==========================================
# PDF CONTEXT
# ==========================================

def build_pdf_context(results):

    context = ""

    for result in results:

        metadata = result["metadata"]

        context += (
            f"\nSource: {metadata.get('source', 'Unknown')}\n"
            f"Page: {metadata.get('page', 'Unknown')}\n"
            f"Content: {result['document']}\n"
        )

    return context


# ==========================================
# WEB CONTEXT
# ==========================================

def build_web_context(documents):

    context = ""

    for document in documents:

        metadata = document["metadata"]

        context += (
            f"\nTitle: {metadata.get('title', 'Unknown')}\n"
            f"URL: {metadata.get('source', 'Unknown')}\n"
            f"Source type: {metadata.get('source_type', 'Unknown')}\n"
            f"Content: {document['text'][:6000]}\n"
        )

    return context


# ==========================================
# MAIN CHATBOT
# ==========================================

def generate_answer(question, mode="Demo"):

    # 1. Deterministic calculations first

    calculation_answer = handle_calculation(question, mode)

    if calculation_answer is not None:
        return calculation_answer

    # 2. Personal portfolio safeguard

    if (
        mode == "Personal"
        and is_personal_portfolio_question(question)
    ):

        return (
            "Your personal financial accounts are not connected yet, "
            "so I cannot access or calculate your total investments.\n\n"
            "You can connect your accounts when integration becomes "
            "available, or share your investment details so I can "
            "calculate your portfolio manually."
        )

    # 3. PDF retrieval

    try:

        pdf_results = retrieve_documents(
            question,
            n_results=3
        )

    except Exception as error:

        print("PDF retrieval error:", error)
        pdf_results = []

    pdf_context = build_pdf_context(pdf_results)

    # 4. Live web retrieval

    try:

        web_documents = get_web_documents(
            question,
            max_results=5
        )

    except Exception as error:

        print("Web retrieval error:", error)
        web_documents = []

    web_context = build_web_context(web_documents)

    # 5. Exact SBI penalty verification

    if is_exact_sbi_penalty_question(question):

        if not has_official_sbi_penalty_evidence(
            pdf_results,
            web_documents
        ):

            return (
                "I could not verify this exact figure from the "
                "available official SBI documents.\n\n"
                "Third-party websites may report penalty percentages, "
                "but I cannot confirm them as official SBI policy "
                "without supporting SBI documentation."
            )

    # 6. Personal records are strictly mode-specific

    personal_context = ""

    if mode == "Demo":

        member = identify_member(question)

        if member:

            records = get_fd_details(member)

            for record in records:

                personal_context += (
                    f"\nSynthetic record: {record}\n"
                )

    elif mode == "Personal":

        personal_context = (
            "No personal financial accounts are connected. "
            "Do not claim to know the user's personal holdings."
        )

    # 7. Gemini response

    if client is None:

        return (
            "The Gemini API key is not configured. "
            "Please check your local environment configuration."
        )

    prompt = f"""
You are WealthNest AI, a reliable financial assistant.

MODE: {mode}

USER QUESTION:
{question}

PDF EVIDENCE:
{pdf_context if pdf_context else "No relevant PDF passages retrieved."}

LIVE WEB EVIDENCE:
{web_context if web_context else "No live web passages retrieved."}

PERSONAL DATA:
{personal_context if personal_context else "No matching personal data."}

INSTRUCTIONS:

1. Answer the actual question directly and concisely.
2. Use relevant PDF evidence and web evidence.
3. Do not require both sources to contain the same fact.
4. Prefer official government, RBI, SEBI and bank sources for rules.
5. Clearly distinguish official, industry and third-party sources.
6. Never present a third-party statement as an official legal rule.
7. For PDF facts, cite document name and page number.
8. For web facts, cite source title and URL.
9. Never invent publication dates, URLs or page numbers.
10. Do not invent personal financial information.
11. Demo data is fictional and must be labelled synthetic.
12. Explore mode must never use personal or Demo database records.
13. Personal mode must never use Demo database records.
14. Explain uncertainty or conflicting evidence briefly.
15. Do not invent tax rules, returns or calculations.
16. Keep answers short, clear and beginner-friendly.

STRICT EVIDENCE RULES:

1. Never present a financial figure as officially verified
   unless retrieved official evidence supports that figure.

2. Third-party websites are not official confirmation.

3. If an exact penalty, tax rate, interest rate or charge
   cannot be verified from official evidence, explicitly say:
   "I could not verify this exact figure from the
   available official documents."

4. Clearly distinguish:
   - Officially verified information
   - Third-party information
   - Estimates and assumptions

5. Never fill missing evidence using model knowledge.

6. Never invent a source, URL, document name or page number.

Do not begin with Hello or repeat the WealthNest introduction.

Answer:
"""

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        answer = response.text or (
            "I couldn't generate an answer. Please try again."
        )

        return answer

    except Exception as error:

        print("Gemini error:", error)

        return (
            "I retrieved the available information, but the AI "
            "service could not generate a response. Please try again."
        )


# ==========================================
# TERMINAL MODE
# ==========================================

if __name__ == "__main__":

    from modes import select_mode

    selected_mode = select_mode()

    print(f"\nWelcome to WealthNest {selected_mode} Mode!")

    while True:

        question = input(
            "\nAsk WealthNest (1/2/3 to switch mode, exit to stop): "
        ).strip()

        if question.lower() == "exit":
            break

        if question in ["1", "2", "3"]:

            selected_mode = {
                "1": "Explore",
                "2": "Demo",
                "3": "Personal"
            }[question]

            clear_pending_comparison()

            print(f"\nSwitched to {selected_mode} Mode!")
            continue

        if question:

            print("\n--- WealthNest Answer ---")
            print(generate_answer(question, selected_mode))
