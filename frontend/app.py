
import html

import altair as alt
import pandas as pd
import requests
import streamlit as st

API_URL = "https://fraudshield-ai-peut.onrender.com"
RISK_COLORS = {
    "Low": "#2fbf8f",
    "Medium": "#f2b441",
    "High": "#ef5b6b"
}

st.set_page_config(
    page_title="FraudShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

for key, value in {
    "token": None,
    "user": None,
    "page": "Overview"
}.items():
    st.session_state.setdefault(key, value)


# ---------- Styles ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

.stApp { background:#0b1220; color:#e6edf7; }
.stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp label, .stApp button, .stApp input, .stApp div[class] {
    font-family:'Manrope',sans-serif;
}
header[data-testid="stHeader"] { background:transparent; }
[data-testid="stToolbarActions"], [data-testid="stDecoration"],
.stDeployButton, #MainMenu, footer { display:none; }
.block-container { max-width:1200px; padding-top:2.5rem; }
section[data-testid="stSidebar"] {
    background:#0f1a2e;
    border-right:1px solid #1f2f4a;
}
.brand { font-size:24px; font-weight:800; color:#fff; }
.muted { color:#8fa1bd; font-size:13px; }
.title { font-size:30px; font-weight:800; color:#fff; }
.cards {
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(190px,1fr));
    gap:16px;
    margin:22px 0 14px;
}
.card {
    background:#121f36;
    border:1px solid #223553;
    border-top:3px solid var(--c);
    border-radius:12px;
    padding:18px 20px;
}
.value {
    font-size:34px;
    font-weight:800;
    color:#fff;
    margin-top:6px;
    font-variant-numeric:tabular-nums;
}
.split {
    display:flex;
    height:12px;
    border-radius:8px;
    overflow:hidden;
    background:#223553;
}
.legend {
    display:flex;
    gap:22px;
    margin:10px 0 28px;
    flex-wrap:wrap;
}
.dot {
    display:inline-block;
    width:9px;
    height:9px;
    border-radius:50%;
    margin-right:7px;
}
.profile {
    background:#152440;
    border-radius:10px;
    padding:14px;
    margin:18px 0 12px;
    overflow-wrap:anywhere;
}
.hero {
    background:#121f36;
    border:1px solid #223553;
    border-radius:16px;
    padding:40px;
}
.hero h1 {
    color:#fff;
    font-size:34px;
    line-height:1.3;
    padding:18px 0;
}
.stButton button, .stFormSubmitButton button {
    background:#2563eb;
    color:#fff;
    border:0;
    border-radius:8px;
    min-height:42px;
    font-weight:700;
}
.stButton button:hover, .stFormSubmitButton button:hover {
    background:#1d4ed8;
    color:#fff;
}
[data-testid="stForm"] {
    border-color:#223553;
    border-radius:12px;
}
button[data-testid="stAppDeployButton"] {
    display:none !important;
}
div[data-testid="stToolbar"] {
    display:none !important;
}
#MainMenu {
    display:none !important;
}
</style>
""", unsafe_allow_html=True)


# ---------- API Helper ----------
def api_request(endpoint, method="GET", data=None, token=None):
    headers = {
        "Authorization": f"Bearer {token}"
    } if token else {}

    try:
        response = requests.request(
            method,
            API_URL + endpoint,
            json=data,
            headers=headers,
            timeout=60
        )

    except requests.exceptions.ConnectionError:
        return 0, {
            "detail": "Cannot connect to FastAPI. Check the backend service."
        }

    except requests.exceptions.Timeout:
        return 0, {
            "detail": "Backend request timed out. Please try again."
        }

    except requests.exceptions.RequestException as error:
        return 0, {
            "detail": f"Request failed: {str(error)}"
        }

    try:
        return response.status_code, response.json()
    except ValueError:
        return response.status_code, {
            "detail": "Invalid server response"
        }


def show_api_error(result, default_message):
    detail = result.get("detail", default_message)

    if isinstance(detail, (dict, list)):
        st.error(default_message)
        st.json(detail)
    else:
        st.error(str(detail))


def heading(title, subtitle):
    st.html(
        f'<div class="title">{title}</div>'
        f'<div class="muted">{subtitle}</div>'
    )


# ---------- Sign in / Register ----------
def show_auth():
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.html("""
        <div class="hero">
          <div class="brand">🛡️ FraudShield</div>
          <h1>Check a transaction before you trust it.</h1>
          <p class="muted">
          Machine learning risk scores, AI reports and a chat
          assistant for your transaction data.
          </p>
        </div>
        """)

    with right:
        login_tab, register_tab = st.tabs([
            "Sign in",
            "Create account"
        ])

        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input(
                    "Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Sign in",
                    use_container_width=True
                )

            if submitted:
                if not email or not password:
                    st.warning("Enter your email and password.")
                else:
                    status, result = api_request(
                        "/api/auth/login",
                        "POST",
                        {
                            "email": email,
                            "password": password
                        }
                    )

                    if status != 200:
                        show_api_error(result, "Login failed.")
                    else:
                        token = result["access_token"]

                        status, profile = api_request(
                            "/api/auth/me",
                            token=token
                        )

                        if status == 200:
                            st.session_state.update(
                                token=token,
                                user=profile,
                                page="Overview"
                            )
                            st.rerun()
                        else:
                            show_api_error(
                                profile,
                                "Unable to load your profile."
                            )

        with register_tab:
            with st.form("register_form"):
                name = st.text_input("Full name")
                reg_email = st.text_input("Email address")

                reg_password = st.text_input(
                    "Password",
                    type="password",
                    help="8 to 128 characters"
                )

                confirm = st.text_input(
                    "Confirm password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create account",
                    use_container_width=True
                )

            if submitted:
                if not name or not reg_email or not reg_password:
                    st.warning("Please complete all fields.")

                elif len(name.strip()) < 2:
                    st.warning(
                        "Name must contain at least 2 characters."
                    )

                elif not 8 <= len(reg_password) <= 128:
                    st.warning(
                        "Password must contain 8 to 128 characters."
                    )

                elif reg_password != confirm:
                    st.error("Passwords do not match.")

                else:
                    status, result = api_request(
                        "/api/auth/register",
                        "POST",
                        {
                            "name": name.strip(),
                            "email": reg_email,
                            "password": reg_password
                        }
                    )

                    if status == 201:
                        st.success(
                            "Account created. Please sign in."
                        )
                    else:
                        show_api_error(
                            result,
                            "Registration failed."
                        )


# ---------- Dashboard ----------
def show_dashboard():
    heading(
        "Dashboard overview",
        "Transaction activity and fraud risk at a glance."
    )

    status, data = api_request(
        "/api/dashboard/stats",
        token=st.session_state.token
    )

    if status != 200:
        show_api_error(data, "Unable to load dashboard.")
        return

    cards = [
        (
            "Total transactions",
            data.get("total_transactions", 0),
            "#4c8dff"
        ),
        (
            "Genuine",
            data.get("genuine_transactions", 0),
            RISK_COLORS["Low"]
        ),
        (
            "Flagged as fraud",
            data.get("fraud_transactions", 0),
            RISK_COLORS["High"]
        ),
        (
            "Fraud rate",
            f'{data.get("fraud_rate", 0)}%',
            RISK_COLORS["Medium"]
        ),
    ]

    st.html(
        '<div class="cards">' +
        "".join(
            f'<div class="card" style="--c:{color}">'
            f'<div class="muted">{label}</div>'
            f'<div class="value">{value}</div></div>'
            for label, value, color in cards
        ) +
        "</div>"
    )

    risk = data.get("risk_distribution", {})

    counts = {
        level: risk.get(level, 0)
        for level in RISK_COLORS
    }

    total = sum(counts.values()) or 1

    bar = "".join(
        f'<div style="width:{n / total * 100}%;'
        f'background:{RISK_COLORS[k]}"></div>'
        for k, n in counts.items()
    )

    legend = "".join(
        f'<span class="muted">'
        f'<span class="dot" style="background:{RISK_COLORS[k]}">'
        f'</span>{k} risk: {n}</span>'
        for k, n in counts.items()
    )

    st.html(
        f'<div class="split">{bar}</div>'
        f'<div class="legend">{legend}</div>'
    )

    left, right = st.columns([2, 1], gap="large")

    with left:
        st.markdown("#### Risk distribution")

        frame = pd.DataFrame({
            "Risk": list(counts),
            "Transactions": list(counts.values())
        })

        chart = alt.Chart(frame).mark_bar(
            cornerRadiusEnd=5,
            size=60
        ).encode(
            x=alt.X(
                "Risk:N",
                sort=list(RISK_COLORS),
                title=None,
                axis=alt.Axis(labelAngle=0)
            ),
            y=alt.Y(
                "Transactions:Q",
                axis=alt.Axis(tickMinStep=1)
            ),
            color=alt.Color(
                "Risk:N",
                legend=None,
                scale=alt.Scale(
                    domain=list(RISK_COLORS),
                    range=list(RISK_COLORS.values())
                )
            ),
            tooltip=["Risk", "Transactions"]
        ).properties(
            height=280,
            background="transparent"
        )

        st.altair_chart(
            chart,
            use_container_width=True
        )

    with right:
        st.markdown("#### AI activity")

        with st.container(border=True):
            st.metric(
                "Reports generated",
                data.get("total_reports", 0)
            )

        with st.container(border=True):
            st.metric(
                "Chat messages",
                data.get("total_chats", 0)
            )

    st.markdown("#### Recent transactions")

    rows = [{
        "Transaction ID": str(t.get("_id", ""))[-8:],
        "Status": t.get("status", "Unknown"),
        "Risk score": t.get("risk_score", 0),
        "Risk level": t.get("risk_level", "Unknown"),
        "Created at": str(
            t.get("created_at", "")
        )[:19].replace("T", " ")
    } for t in data.get("recent_transactions", [])]

    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info(
            "No transactions yet. Make a prediction to see it here."
        )

    st.caption(
        "Risk scores are model estimates and do not prove "
        "that a transaction is fraudulent."
    )


# ---------- Fraud Prediction ----------
def show_prediction():
    heading(
        "Fraud Prediction",
        "Enter transaction features to check its fraud risk."
    )

    st.info(
        "The model requires 30 numeric inputs. "
        "V1 to V28 are anonymized PCA features from the original dataset. "
        "Use actual transaction feature values when available."
    )

    with st.form("prediction_form"):
        st.markdown("#### Basic transaction details")

        col1, col2 = st.columns(2)

        with col1:
            time_value = st.number_input(
                "Time",
                min_value=0.0,
                value=0.0,
                step=1.0,
                help="Seconds elapsed between this transaction and the first transaction in the dataset."
            )

        with col2:
            amount_value = st.number_input(
                "Amount",
                min_value=0.0,
                value=0.0,
                step=1.0,
                help="Transaction amount."
            )

        st.divider()
        st.markdown("#### Anonymized transaction features")

        features = {}
        feature_columns = st.columns(2)

        for index in range(1, 29):
            feature_name = f"V{index}"
            column = feature_columns[(index - 1) % 2]

            with column:
                features[feature_name] = st.number_input(
                    feature_name,
                    value=0.0,
                    step=0.1,
                    format="%.6f",
                    key=f"prediction_{feature_name}"
                )

        st.divider()

        submitted = st.form_submit_button(
            "Check Fraud Risk",
            use_container_width=True
        )

    if submitted:
        transaction_data = {
            "Time": time_value,
            "Amount": amount_value,
            **features
        }

        with st.spinner("Analyzing transaction. Please wait..."):
            status, result = api_request(
                "/api/predict",
                "POST",
                transaction_data,
                token=st.session_state.token
            )

        if status == 200:
            st.success("Transaction analysis completed.")
            st.markdown("### Prediction result")

            prediction_status = result.get("status", "Unknown")
            risk_level = result.get("risk_level", "Unknown")
            risk_score = result.get("risk_score", 0)

            result_col1, result_col2, result_col3 = st.columns(3)

            with result_col1:
                st.metric("Prediction", prediction_status)

            with result_col2:
                st.metric("Risk score", f"{risk_score}%")

            with result_col3:
                st.metric("Risk level", risk_level)

            if prediction_status == "Fraudulent":
                st.error(
                    "Warning: The model classified this transaction "
                    "as potentially fraudulent."
                )
            elif prediction_status == "Genuine":
                st.success(
                    "The model classified this transaction as genuine."
                )
            else:
                st.warning(
                    "The model returned an unknown prediction status."
                )

            st.caption(
                f"Transaction ID: {result.get('transaction_id', 'Not available')}"
            )

            st.caption(
                "This is a machine-learning estimate, not a guarantee "
                "that a transaction is safe or fraudulent."
            )

        else:
            show_api_error(
                result,
                "Unable to predict this transaction."
            )


# ---------- Transaction History ----------
def show_transaction_history():
    heading(
        "Transaction History",
        "View all your previously analyzed transactions."
    )

    st.write(
        "Your transaction records are securely retrieved "
        "from your account."
    )

    if st.button("Refresh Transactions"):
        st.rerun()

    with st.spinner("Loading your transaction history..."):
        status, data = api_request(
            "/api/transactions",
            token=st.session_state.token
        )

    if status != 200:
        show_api_error(
            data,
            "Unable to load transaction history."
        )
        return

    transactions = data.get("transactions", [])

    if not isinstance(transactions, list):
        st.error("Unexpected transaction data received from backend.")
        return

    if not transactions:
        st.info(
            "No transactions found. Go to Fraud Prediction "
            "and analyze your first transaction."
        )
        return

    total = len(transactions)

    genuine_count = sum(
        1 for t in transactions
        if t.get("status") == "Genuine"
    )

    fraud_count = sum(
        1 for t in transactions
        if t.get("status") == "Fraudulent"
    )

    average_risk = sum(
        float(t.get("risk_score", 0) or 0)
        for t in transactions
    ) / total

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total transactions", total)
    col2.metric("Genuine", genuine_count)
    col3.metric("Fraudulent", fraud_count)
    col4.metric("Average risk", f"{average_risk:.2f}%")

    st.divider()
    st.markdown("### All transactions")

    rows = []

    for transaction in transactions:
        transaction_data = transaction.get("transaction", {})

        rows.append({
            "Transaction ID": str(transaction.get("_id", ""))[-8:],
            "Amount": transaction_data.get("Amount", 0),
            "Prediction": transaction.get("status", "Unknown"),
            "Risk Score (%)": transaction.get("risk_score", 0),
            "Risk Level": transaction.get("risk_level", "Unknown"),
            "Date": str(
                transaction.get("created_at", "")
            )[:19].replace("T", " ")
        })

    frame = pd.DataFrame(rows)

    st.dataframe(
        frame,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Amount": st.column_config.NumberColumn(
                "Amount",
                format="%.2f"
            ),
            "Risk Score (%)": st.column_config.NumberColumn(
                "Risk Score (%)",
                format="%.2f%%"
            )
        }
    )

    st.divider()
    st.markdown("### Transaction details")

    for transaction in transactions:
        transaction_data = transaction.get("transaction", {})

        transaction_id = str(transaction.get("_id", "Unknown"))
        prediction = transaction.get("status", "Unknown")
        amount = transaction_data.get("Amount", 0)
        risk_score = transaction.get("risk_score", 0)
        risk_level = transaction.get("risk_level", "Unknown")
        created_at = str(transaction.get("created_at", "Unknown"))

        with st.expander(
            f"Transaction {transaction_id[-8:]} | "
            f"{prediction} | Amount: {amount}"
        ):
            detail_col1, detail_col2, detail_col3 = st.columns(3)

            detail_col1.metric("Prediction", prediction)
            detail_col2.metric("Risk score", f"{risk_score}%")
            detail_col3.metric("Risk level", risk_level)

            st.write(f"**Full Transaction ID:** {transaction_id}")
            st.write(f"**Created at:** {created_at}")

            st.markdown("#### Original transaction inputs")

            if transaction_data:
                input_frame = pd.DataFrame(
                    list(transaction_data.items()),
                    columns=["Feature", "Value"]
                )

                st.dataframe(
                    input_frame,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("Transaction input details are unavailable.")

    st.caption(
        "Transaction history is limited to records returned by the backend. "
        "Risk scores are machine-learning estimates."
    )


# ---------- AI Reports ----------
def show_ai_reports():
    heading(
        "AI Fraud Analysis Reports",
        "Generate detailed AI-powered reports for your transactions."
    )

    st.info(
        "Select a previously analyzed transaction. Gemini AI will "
        "generate a report using its saved prediction and risk details."
    )

    with st.spinner("Loading your transactions..."):
        transaction_status, transaction_data = api_request(
            "/api/transactions",
            token=st.session_state.token
        )

    if transaction_status != 200:
        show_api_error(
            transaction_data,
            "Unable to load transactions."
        )
        return

    transactions = transaction_data.get("transactions", [])

    if not transactions:
        st.warning(
            "No transactions found. First analyze a transaction "
            "using the Fraud Prediction page."
        )
        return

    st.markdown("### Generate a new report")

    transaction_options = {}

    for transaction in transactions:
        transaction_id = str(transaction.get("_id", ""))

        if not transaction_id:
            continue

        amount = transaction.get("transaction", {}).get("Amount", 0)
        prediction = transaction.get("status", "Unknown")
        risk = transaction.get("risk_level", "Unknown")

        label = (
            f"ID: {transaction_id[-8:]} | "
            f"Amount: {amount} | "
            f"{prediction} | {risk} Risk"
        )

        transaction_options[label] = transaction_id

    if not transaction_options:
        st.warning("No valid transaction IDs were found.")
        return

    selected_label = st.selectbox(
        "Choose a transaction",
        list(transaction_options.keys())
    )

    selected_transaction_id = transaction_options[selected_label]

    if st.button(
        "Generate AI Report",
        use_container_width=True
    ):
        with st.spinner(
            "Gemini AI is analyzing your transaction. "
            "This may take a little time..."
        ):
            status, result = api_request(
                f"/api/ai/report/{selected_transaction_id}",
                method="POST",
                token=st.session_state.token
            )

        if status == 200:
            st.session_state["latest_ai_report"] = result.get(
                "report", ""
            )
            st.session_state["latest_ai_report_id"] = result.get(
                "report_id", ""
            )
            st.session_state["latest_ai_transaction_id"] = (
                selected_transaction_id
            )

            st.success("AI report generated successfully!")
            st.rerun()

        else:
            show_api_error(
                result,
                "Unable to generate AI report. Please check your Gemini configuration."
            )

    latest_report = st.session_state.get("latest_ai_report")

    if latest_report:
        st.divider()
        st.markdown("### Latest generated report")
        st.markdown(latest_report)

        st.caption(
            "Report ID: " +
            str(st.session_state.get("latest_ai_report_id", ""))
        )

        st.caption(
            "Transaction ID: " +
            str(st.session_state.get("latest_ai_transaction_id", ""))
        )

    st.divider()
    st.markdown("### Previous AI Reports")

    if st.button("Refresh Report History"):
        st.rerun()

    with st.spinner("Loading saved reports..."):
        history_status, history_data = api_request(
            "/api/ai/reports",
            token=st.session_state.token
        )

    if history_status != 200:
        show_api_error(
            history_data,
            "Unable to load saved AI reports."
        )
        return

    reports = history_data.get("reports", [])

    st.metric(
        "Total saved reports",
        history_data.get("total", len(reports))
    )

    if not reports:
        st.info(
            "No saved reports yet. Generate your first AI report above."
        )
        return

    for report in reports:
        report_id = str(report.get("_id", "Unknown"))
        transaction_id = str(report.get("transaction_id", "Unknown"))
        risk_score = report.get("risk_score", 0)
        risk_level = report.get("risk_level", "Unknown")
        created_at = str(report.get("created_at", "Unknown"))
        report_text = report.get("report", "")

        with st.expander(
            f"Report {report_id[-8:]} | "
            f"{risk_level} Risk | Score: {risk_score}%"
        ):
            st.write(f"**Report ID:** {report_id}")
            st.write(f"**Transaction ID:** {transaction_id}")
            st.write(f"**Risk Score:** {risk_score}%")
            st.write(f"**Risk Level:** {risk_level}")
            st.write(f"**Created At:** {created_at}")

            st.divider()
            st.markdown(report_text)

    st.caption(
        "AI reports provide advisory analysis based on available "
        "transaction information. They do not prove fraud."
    )


# ---------- AI Chatbot ----------
def show_chatbot():
    heading(
        "FraudShield AI Chatbot",
        "Your AI assistant for fraud detection and financial security."
    )

    st.info(
        "Ask questions about fraud detection, transaction risk, "
        "phishing, online scams and safe banking practices. "
        "Never share your passwords, PINs or OTPs."
    )

    token = st.session_state.token

    # Load saved chat history
    with st.spinner("Loading chat history..."):
        status, data = api_request(
            "/api/chat/history",
            token=token
        )

    if status != 200:
        show_api_error(
            data,
            "Unable to load chat history."
        )
        return

    history = data.get("history", [])

    if not isinstance(history, list):
        st.error("Unexpected chat history received from backend.")
        return

    st.markdown("### Conversation")

    if not history:
        st.info(
            "Welcome to FraudShield AI! Ask your first question below."
        )

    # Backend returns newest first, so reverse for display
    for chat in reversed(history):
        user_message = chat.get("message", "")
        ai_response = chat.get("response", "")

        with st.chat_message("user"):
            st.markdown(user_message)

        with st.chat_message("assistant"):
            st.markdown(ai_response)

    st.divider()
    st.markdown("### Ask FraudShield AI")

    with st.form("chat_form", clear_on_submit=True):
        message = st.text_area(
            "Your question",
            placeholder=(
                "Example: How does machine learning detect "
                "fraudulent transactions?"
            ),
            max_chars=2000,
            height=100
        )

        submitted = st.form_submit_button(
            "Send Message",
            use_container_width=True
        )

    if submitted:
        if not message.strip():
            st.warning("Please enter a question.")

        else:
            with st.spinner("FraudShield AI is thinking..."):
                chat_status, result = api_request(
                    "/api/chat/message",
                    method="POST",
                    data={
                        "message": message.strip()
                    },
                    token=token
                )

            if chat_status == 200:
                st.success("AI response received successfully.")

                # Display the newly generated response immediately
                st.markdown("### AI Response")
                st.markdown(result.get("response", ""))

                st.rerun()

            else:
                show_api_error(
                    result,
                    "Unable to get an AI response. Please try again."
                )

    st.caption(
        "AI responses are educational and advisory. "
        "Never share sensitive banking information with the chatbot."
    )


# ---------- Main Application ----------
if not st.session_state.token:
    show_auth()

else:
    pages = [
        "Overview",
        "Fraud Prediction",
        "AI Reports",
        "AI Chatbot",
        "Transaction History"
    ]

    with st.sidebar:
        st.html(
            '<div class="brand">🛡️ FraudShield</div>'
            '<div class="muted">AI transaction security</div>'
        )

        st.divider()

        st.radio(
            "Navigation",
            pages,
            key="page",
            label_visibility="collapsed"
        )

        user = st.session_state.user or {}

        st.html(
            f'<div class="profile">'
            f'<b>{html.escape(str(user.get("name", "")))}</b>'
            f'<div class="muted">'
            f'{html.escape(str(user.get("email", "")))}'
            f'</div></div>'
        )

        if st.button(
            "Sign out",
            use_container_width=True
        ):
            st.session_state.clear()
            st.rerun()

    if st.session_state.page == "Overview":
        show_dashboard()

    elif st.session_state.page == "Fraud Prediction":
        show_prediction()

    elif st.session_state.page == "AI Reports":
        show_ai_reports()

    elif st.session_state.page == "AI Chatbot":
        show_chatbot()

    elif st.session_state.page == "Transaction History":
        show_transaction_history()
