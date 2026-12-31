
import streamlit as st
import pandas as pd
from datetime import date
from rag import generate_answer, is_comparison_question
from calculations import calculate_fd_maturity


st.set_page_config(
    page_title="WealthNest AI",
    page_icon="💰",
    layout="wide"
)


# -------------------------------
# HELPER FUNCTIONS
# -------------------------------

def get_maturity_date(years):

    start_date = date.today()

    try:
        return start_date.replace(
            year=start_date.year + years
        )
    except ValueError:
        return start_date.replace(
            year=start_date.year + years,
            day=28
        )


def calculate_scenario(principal, rate, years, frequency):

    start_date = date.today()
    maturity_date = get_maturity_date(years)

    return calculate_fd_maturity(
        principal,
        rate,
        start_date.strftime("%Y-%m-%d"),
        maturity_date.strftime("%Y-%m-%d"),
        frequency
    )


def format_money(value):
    return f"₹{value:,.2f}"


# -------------------------------
# SCENARIO-AWARE CHATBOT
# -------------------------------

def answer_scenario_question(question):

    if (
        "scenario_a_result" not in st.session_state
        or "scenario_b_result" not in st.session_state
    ):
        return (
            "Please enter values for Scenario A and Scenario B "
            "and click Compare My Scenarios first."
        )

    q = question.lower()

    a = st.session_state.scenario_a_result
    b = st.session_state.scenario_b_result

    inputs_a = st.session_state.scenario_a_inputs
    inputs_b = st.session_state.scenario_b_inputs

    maturity_a = a["maturity_amount"]
    maturity_b = b["maturity_amount"]

    interest_a = a["interest_earned"]
    interest_b = b["interest_earned"]

    principal_a = inputs_a["principal"]
    principal_b = inputs_b["principal"]

    rate_a = inputs_a["rate"]
    rate_b = inputs_b["rate"]

    years_a = inputs_a["years"]
    years_b = inputs_b["years"]

    difference = abs(maturity_a - maturity_b)
    interest_difference = abs(interest_a - interest_b)

    higher_maturity = (
        "Scenario A" if maturity_a > maturity_b
        else "Scenario B" if maturity_b > maturity_a
        else "Both scenarios"
    )

    higher_rate = (
        "Scenario A" if rate_a > rate_b
        else "Scenario B" if rate_b > rate_a
        else "Both scenarios"
    )

    higher_interest = (
        "Scenario A" if interest_a > interest_b
        else "Scenario B" if interest_b > interest_a
        else "Both scenarios"
    )

    # WHY / EXPLANATION QUESTIONS

    if any(word in q for word in [
        "why",
        "explain",
        "reason",
        "cause",
        "higher returns",
        "higher maturity",
        "more money"
    ]):

        factors = []

        if principal_a != principal_b:
            factors.append(
                f"- **Principal:** Scenario A has "
                f"{format_money(principal_a)}, while Scenario B has "
                f"{format_money(principal_b)}."
            )

        if rate_a != rate_b:
            factors.append(
                f"- **Interest rate:** Scenario A has {rate_a}%, "
                f"while Scenario B has {rate_b}%."
            )

        if years_a != years_b:
            factors.append(
                f"- **Duration:** Scenario A is {years_a} years, "
                f"while Scenario B is {years_b} years."
            )

        if inputs_a["frequency"] != inputs_b["frequency"]:
            factors.append(
                f"- **Compounding:** Scenario A uses "
                f"{inputs_a['frequency']}, while Scenario B uses "
                f"{inputs_b['frequency']}."
            )

        factor_text = "\n".join(factors)

        if not factor_text:
            factor_text = "Both scenarios have identical input parameters."

        return f"""
### Why is the maturity different?

**{higher_maturity}** has the higher estimated maturity.

The maturity difference is **{format_money(difference)}**.

The difference in estimated interest earned is
**{format_money(interest_difference)}**.

**Factors affecting the result:**

{factor_text}

All four inputs work together to determine the maturity amount:
principal, interest rate, duration and compounding frequency.

This comparison shows their combined effect. It does not isolate
the exact contribution of each factor.

These are hypothetical estimates before applicable taxes or deductions.
"""

    # INTEREST RATE QUESTIONS

    if any(word in q for word in [
        "interest rate",
        "higher rate",
        "rate is better",
        "better rate"
    ]):

        return f"""
### Interest Rate Comparison

- Scenario A: **{rate_a}%**
- Scenario B: **{rate_b}%**

**Higher interest rate:** {higher_rate}

A higher rate does not automatically guarantee a higher maturity.
Principal, duration and compounding frequency also matter.
"""

    # PRINCIPAL QUESTIONS

    if any(word in q for word in [
        "principal",
        "investment amount",
        "invested amount",
        "invest more"
    ]):

        return f"""
### Principal Comparison

- Scenario A investment: **{format_money(principal_a)}**
- Scenario B investment: **{format_money(principal_b)}**

Difference in initial investment:
**{format_money(abs(principal_a - principal_b))}**.
"""

    # MATURITY QUESTIONS

    if any(word in q for word in [
        "maturity",
        "final amount",
        "final value",
        "mature"
    ]):

        return f"""
### FD Maturity Comparison

- Scenario A maturity: **{format_money(maturity_a)}**
- Scenario B maturity: **{format_money(maturity_b)}**

**Higher maturity:** {higher_maturity}

**Difference:** {format_money(difference)}

These are estimates based on your saved Demo inputs.
"""

    # INTEREST QUESTIONS

    if any(word in q for word in [
        "interest earned",
        "interest amount",
        "earn more interest",
        "returns",
        "return"
    ]):

        return f"""
### Interest Earned Comparison

- Scenario A interest: **{format_money(interest_a)}**
- Scenario B interest: **{format_money(interest_b)}**

**Higher estimated interest:** {higher_interest}

**Difference:** {format_money(interest_difference)}

This is estimated interest before applicable taxes or deductions.
"""

    # OVERALL COMPARISON

    if any(word in q for word in [
        "compare",
        "difference",
        "both scenarios",
        "both investments",
        "which scenario",
        "which investment",
        "better scenario"
    ]):

        return f"""
### Scenario A vs Scenario B

| Parameter | Scenario A | Scenario B |
|---|---:|---:|
| Principal | {format_money(principal_a)} | {format_money(principal_b)} |
| Interest rate | {rate_a}% | {rate_b}% |
| Duration | {years_a} years | {years_b} years |
| Compounding | {inputs_a['frequency']} | {inputs_b['frequency']} |
| Interest earned | {format_money(interest_a)} | {format_money(interest_b)} |
| Maturity amount | {format_money(maturity_a)} | {format_money(maturity_b)} |

**Higher estimated maturity:** {higher_maturity}

**Difference in maturity:** {format_money(difference)}

**Higher estimated interest:** {higher_interest}

**Difference in interest:** {format_money(interest_difference)}

These are hypothetical calculations based on your saved Demo inputs.
"""

    return None


# -------------------------------
# APP HEADER
# -------------------------------

st.title("💰 WealthNest AI")
st.caption("A reliable AI-powered financial assistant")


# -------------------------------
# MODE SELECTION
# -------------------------------

st.sidebar.title("Your WealthNest")

mode_options = {
    "Explore": "General financial knowledge using trusted documents and web sources.",
    "Demo": "Try sample or hypothetical financial data.",
    "Personal": "Get insights from your own financial records after secure account integration."
}

mode = st.sidebar.radio(
    "Choose your experience",
    list(mode_options.keys()),
    format_func=lambda x: f"{x} {'⭐' if x == 'Demo' else ''}"
)

st.sidebar.info(mode_options[mode])


# -------------------------------
# PERSONAL CONNECTION PLACEHOLDER
# -------------------------------

if mode == "Personal":

    st.sidebar.warning("No financial accounts are connected yet.")

    st.sidebar.markdown(
        """
        **Personal insights require:**
        - Secure account connection
        - Your explicit consent
        - Access to your financial records
        """
    )

    if st.sidebar.button("Explore connection options"):

        st.sidebar.info(
            "Live bank-account integration is not implemented "
            "in this prototype yet. You can still ask general "
            "financial questions in Personal mode."
        )


# -------------------------------
# DEMO MODE - SCENARIO BUILDER
# -------------------------------

if mode == "Demo":

    st.success(
        "Demo mode: Enter hypothetical values and explore "
        "different investment scenarios."
    )

    st.markdown("## 🧮 Build Your FD Scenarios")

    st.caption(
        "Change the values in each scenario and compare "
        "their estimated maturity amounts."
    )

    with st.form("fd_comparison_form"):

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Scenario A")

            principal_a = st.number_input(
                "Investment amount (₹)",
                min_value=1000,
                max_value=100000000,
                value=100000,
                step=10000,
                key="principal_a"
            )

            rate_a = st.number_input(
                "Annual interest rate (%)",
                min_value=0.1,
                max_value=20.0,
                value=7.0,
                step=0.1,
                key="rate_a"
            )

            years_a = st.number_input(
                "Duration (years)",
                min_value=1,
                max_value=30,
                value=5,
                step=1,
                key="years_a"
            )

            frequency_a = st.selectbox(
                "Compounding frequency",
                ["Monthly", "Quarterly", "Half-Yearly", "Yearly"],
                index=1,
                key="frequency_a"
            )

        with col2:

            st.subheader("Scenario B")

            principal_b = st.number_input(
                "Investment amount (₹)",
                min_value=1000,
                max_value=100000000,
                value=200000,
                step=10000,
                key="principal_b"
            )

            rate_b = st.number_input(
                "Annual interest rate (%)",
                min_value=0.1,
                max_value=20.0,
                value=7.5,
                step=0.1,
                key="rate_b"
            )

            years_b = st.number_input(
                "Duration (years)",
                min_value=1,
                max_value=30,
                value=5,
                step=1,
                key="years_b"
            )

            frequency_b = st.selectbox(
                "Compounding frequency",
                ["Monthly", "Quarterly", "Half-Yearly", "Yearly"],
                index=1,
                key="frequency_b"
            )

        compare_clicked = st.form_submit_button(
            "Compare My Scenarios",
            type="primary",
            use_container_width=True
        )

    # CALCULATE BOTH SCENARIOS

    if compare_clicked:

        try:

            result_a = calculate_scenario(
                principal_a,
                rate_a,
                years_a,
                frequency_a
            )

            result_b = calculate_scenario(
                principal_b,
                rate_b,
                years_b,
                frequency_b
            )

            st.session_state.scenario_a_result = result_a
            st.session_state.scenario_b_result = result_b

            st.session_state.scenario_a_inputs = {
                "principal": principal_a,
                "rate": rate_a,
                "years": years_a,
                "frequency": frequency_a
            }

            st.session_state.scenario_b_inputs = {
                "principal": principal_b,
                "rate": rate_b,
                "years": years_b,
                "frequency": frequency_b
            }

            # Keep Scenario A as the custom FD for existing logic

            st.session_state.custom_fd_scenario = {
                "principal": principal_a,
                "interest_rate": rate_a,
                "duration": years_a,
                "compounding": frequency_a
            }

            st.session_state.custom_fd_result = result_a

        except Exception as error:

            st.error(f"Calculation error: {error}")

    # DISPLAY COMPARISON

    if (
        "scenario_a_result" in st.session_state
        and "scenario_b_result" in st.session_state
    ):

        result_a = st.session_state.scenario_a_result
        result_b = st.session_state.scenario_b_result

        st.divider()
        st.markdown("## 📊 Scenario Comparison")

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Scenario A")

            st.metric(
                "Estimated maturity",
                format_money(result_a["maturity_amount"])
            )

            st.write(
                f"Interest earned: {format_money(result_a['interest_earned'])}"
            )

        with col2:

            st.subheader("Scenario B")

            st.metric(
                "Estimated maturity",
                format_money(result_b["maturity_amount"])
            )

            st.write(
                f"Interest earned: {format_money(result_b['interest_earned'])}"
            )

        difference = abs(
            result_a["maturity_amount"]
            - result_b["maturity_amount"]
        )

        if result_a["maturity_amount"] > result_b["maturity_amount"]:

            st.success(
                f"Scenario A has a higher estimated maturity "
                f"by {format_money(difference)}."
            )

        elif result_b["maturity_amount"] > result_a["maturity_amount"]:

            st.success(
                f"Scenario B has a higher estimated maturity "
                f"by {format_money(difference)}."
            )

        else:

            st.info("Both scenarios have the same estimated maturity.")

        st.subheader("Estimated Maturity Comparison")

        chart_data = pd.DataFrame({
            "Scenario": ["Scenario A", "Scenario B"],
            "Maturity amount (₹)": [
                result_a["maturity_amount"],
                result_b["maturity_amount"]
            ]
        })

        st.bar_chart(
            chart_data,
            x="Scenario",
            y="Maturity amount (₹)"
        )

        st.caption(
            "Hypothetical estimates. No tax or penalty deductions included."
        )


# -------------------------------
# MODE-SPECIFIC CHAT HISTORY
# -------------------------------

if "messages_by_mode" not in st.session_state:

    st.session_state.messages_by_mode = {
        "Explore": [],
        "Demo": [],
        "Personal": []
    }

messages = st.session_state.messages_by_mode[mode]

if st.sidebar.button("Clear conversation"):

    st.session_state.messages_by_mode[mode] = []
    st.rerun()


# -------------------------------
# SUGGESTED QUESTIONS
# -------------------------------

suggestions = {
    "Explore": [
        "What is a fixed deposit?",
        "How does compound interest work?",
        "What is a debt mutual fund?"
    ],
    "Demo": [
        "Compare both scenarios",
        "Why does Scenario B have higher returns?",
        "Which scenario has a better interest rate?",
        "Show the interest earned in both scenarios",
        "What is the maturity amount of Scenario A?"
    ],
    "Personal": [
        "How can I understand my investments?",
        "What happens if I withdraw an FD early?"
    ]
}

st.markdown("## 💬 Ask WealthNest")

for question in suggestions[mode]:

    if st.button(question, key=f"{mode}_{question}"):

        st.session_state.pending_question = question
        st.rerun()


# -------------------------------
# DISPLAY CHAT HISTORY
# -------------------------------

for message in messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# -------------------------------
# CHAT INPUT
# -------------------------------

question = st.chat_input("Ask a financial question...")

if "pending_question" in st.session_state:

    question = st.session_state.pop("pending_question")


# -------------------------------
# PROCESS QUESTION
# -------------------------------

if question:

    messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Analysing your question..."):

            try:

                answer = None

                # PRIORITY 1:
                # FD vs Debt Fund comparison goes to RAG/calculation handler.

                if is_comparison_question(question):

                    answer = generate_answer(question, mode)

                # PRIORITY 2:
                # Ordinary Demo scenario questions.

                elif mode == "Demo":

                    answer = answer_scenario_question(question)

                # PRIORITY 3:
                # All remaining questions go to RAG.

                if answer is None:

                    answer = generate_answer(question, mode)

            except Exception as error:

                st.error(f"Processing error: {error}")

                answer = (
                    "I couldn't process that question right now. "
                    "Please try again."
                )

        st.markdown(answer)

       
                # COMPARISON CHART FROM CHAT
                # COMPARISON CHART FROM CHAT

        if "comparison_chart" in st.session_state:

            st.subheader("Estimated Post-Tax Value: FD vs Debt Fund")

            chart_data = st.session_state["comparison_chart"]

            # Convert dictionary into a DataFrame
            if isinstance(chart_data, dict):
                chart_data = pd.DataFrame(
                    list(chart_data.items()),
                    columns=["Investment", "Estimated Value"]
                )

            st.bar_chart(
                chart_data,
                x="Investment",
                y="Estimated Value",
                height=350
            )

            # Display exact values
            display_data = chart_data.copy()

            display_data["Estimated Value"] = (
                display_data["Estimated Value"].apply(format_money)
            )

            st.table(display_data)

            del st.session_state["comparison_chart"]
        
       
        # FAMILY FD CHART

        if "family_chart" in st.session_state:

            st.subheader("Family FD Investment Distribution")

            st.bar_chart(
                st.session_state["family_chart"],
                horizontal=True
            )

            del st.session_state["family_chart"]

    messages.append({
        "role": "assistant",
        "content": answer
    })
