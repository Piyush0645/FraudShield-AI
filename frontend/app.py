import html

import altair as alt
import pandas as pd
import requests
import streamlit as st

API_URL = "https://fraudshield-ai-peut.onrender.com"
RISK_COLORS = {"Low": "#2fbf8f", "Medium": "#f2b441", "High": "#ef5b6b"}

st.set_page_config(page_title="FraudShield AI", page_icon="🛡️",
                   layout="wide", initial_sidebar_state="expanded")

for key, value in {"token": None, "user": None, "page": "Overview"}.items():
    st.session_state.setdefault(key, value)

# ---------- Styles ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
.stApp { background:#0b1220; color:#e6edf7; }
.stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp label,
.stApp button, .stApp input, .stApp div[class] { font-family:'Manrope',sans-serif; }
header[data-testid="stHeader"] { background:transparent; }
[data-testid="stToolbarActions"], [data-testid="stDecoration"],
.stDeployButton, #MainMenu, footer { display:none; }
.block-container { max-width:1200px; padding-top:2.5rem; }
section[data-testid="stSidebar"] { background:#0f1a2e; border-right:1px solid #1f2f4a; }
.brand { font-size:24px; font-weight:800; color:#fff; }
.muted { color:#8fa1bd; font-size:13px; }
.title { font-size:30px; font-weight:800; color:#fff; }
.cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:16px; margin:22px 0 14px; }
.card { background:#121f36; border:1px solid #223553; border-top:3px solid var(--c);
        border-radius:12px; padding:18px 20px; }
.value { font-size:34px; font-weight:800; color:#fff; margin-top:6px;
         font-variant-numeric:tabular-nums; }
.split { display:flex; height:12px; border-radius:8px; overflow:hidden; background:#223553; }
.legend { display:flex; gap:22px; margin:10px 0 28px; flex-wrap:wrap; }
.dot { display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:7px; }
.profile { background:#152440; border-radius:10px; padding:14px; margin:18px 0 12px;
           overflow-wrap:anywhere; }
.hero { background:#121f36; border:1px solid #223553; border-radius:16px; padding:40px; }
.hero h1 { color:#fff; font-size:34px; line-height:1.3; padding:18px 0; }
.stButton button, .stFormSubmitButton button { background:#2563eb; color:#fff;
        border:0; border-radius:8px; min-height:42px; font-weight:700; }
.stButton button:hover, .stFormSubmitButton button:hover { background:#1d4ed8; color:#fff; }
[data-testid="stForm"] { border-color:#223553; border-radius:12px; }
/* Hide Streamlit Deploy and toolbar */
button[data-testid="stAppDeployButton"] {
    display: none !important;
}

div[data-testid="stToolbar"] {
    display: none !important;
}

#MainMenu {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# ---------- Helpers ----------
def api_request(endpoint, method="GET", data=None, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        response = requests.request(method, API_URL + endpoint, json=data,
                                    headers=headers, timeout=20)
    except requests.exceptions.ConnectionError:
        return 0, {"detail": "Cannot connect to FastAPI. Check whether the backend is running."}
    except requests.exceptions.Timeout:
        return 0, {"detail": "Backend request timed out."}
    try:
        return response.status_code, response.json()
    except ValueError:
        return response.status_code, {"detail": "Invalid server response"}


def heading(title, subtitle):
    st.html(f'<div class="title">{title}</div><div class="muted">{subtitle}</div>')


# ---------- Sign in / register ----------
def show_auth():
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.html("""
        <div class="hero">
          <div class="brand">🛡️ FraudShield</div>
          <h1>Check a transaction before you trust it.</h1>
          <p class="muted">Machine learning risk scores, AI reports and a chat
          assistant for your transaction data.</p>
        </div>""")

    with right:
        login_tab, register_tab = st.tabs(["Sign in", "Create account"])

        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", use_container_width=True)

            if submitted:
                if not email or not password:
                    st.warning("Enter your email and password.")
                else:
                    status, result = api_request("/api/auth/login", "POST",
                                                 {"email": email, "password": password})
                    if status != 200:
                        st.error(result.get("detail", "Login failed."))
                    else:
                        token = result["access_token"]
                        status, profile = api_request("/api/auth/me", token=token)
                        if status == 200:
                            st.session_state.update(token=token, user=profile, page="Overview")
                            st.rerun()
                        st.error("Unable to load your profile.")

        with register_tab:
            with st.form("register_form"):
                name = st.text_input("Full name")
                reg_email = st.text_input("Email address")
                reg_password = st.text_input("Password", type="password",
                                             help="8 to 128 characters")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", use_container_width=True)

            if submitted:
                if not name or not reg_email or not reg_password:
                    st.warning("Please complete all fields.")
                elif len(name.strip()) < 2:
                    st.warning("Name must contain at least 2 characters.")
                elif not 8 <= len(reg_password) <= 128:
                    st.warning("Password must contain 8 to 128 characters.")
                elif reg_password != confirm:
                    st.error("Passwords do not match.")
                else:
                    status, result = api_request(
                        "/api/auth/register", "POST",
                        {"name": name.strip(), "email": reg_email, "password": reg_password})
                    if status == 201:
                        st.success("Account created. Please sign in.")
                    else:
                        st.error(result.get("detail", "Registration failed."))


# ---------- Dashboard ----------
def show_dashboard():
    heading("Dashboard overview", "Transaction activity and fraud risk at a glance.")

    status, data = api_request("/api/dashboard/stats", token=st.session_state.token)
    if status != 200:
        st.error(data.get("detail", "Unable to load dashboard."))
        return

    cards = [
        ("Total transactions", data.get("total_transactions", 0), "#4c8dff"),
        ("Genuine", data.get("genuine_transactions", 0), RISK_COLORS["Low"]),
        ("Flagged as fraud", data.get("fraud_transactions", 0), RISK_COLORS["High"]),
        ("Fraud rate", f'{data.get("fraud_rate", 0)}%', RISK_COLORS["Medium"]),
    ]
    st.html('<div class="cards">' + "".join(
        f'<div class="card" style="--c:{color}"><div class="muted">{label}</div>'
        f'<div class="value">{value}</div></div>'
        for label, value, color in cards) + "</div>")

    risk = data.get("risk_distribution", {})
    counts = {level: risk.get(level, 0) for level in RISK_COLORS}
    total = sum(counts.values()) or 1
    bar = "".join(f'<div style="width:{n / total * 100}%;background:{RISK_COLORS[k]}"></div>'
                  for k, n in counts.items())
    legend = "".join(f'<span class="muted"><span class="dot" style="background:{RISK_COLORS[k]}">'
                     f'</span>{k} risk: {n}</span>' for k, n in counts.items())
    st.html(f'<div class="split">{bar}</div><div class="legend">{legend}</div>')

    left, right = st.columns([2, 1], gap="large")

    with left:
        st.markdown("#### Risk distribution")
        frame = pd.DataFrame({"Risk": list(counts), "Transactions": list(counts.values())})
        chart = alt.Chart(frame).mark_bar(cornerRadiusEnd=5, size=60).encode(
            x=alt.X("Risk:N", sort=list(RISK_COLORS), title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Transactions:Q", axis=alt.Axis(tickMinStep=1)),
            color=alt.Color("Risk:N", legend=None, scale=alt.Scale(
                domain=list(RISK_COLORS), range=list(RISK_COLORS.values()))),
            tooltip=["Risk", "Transactions"],
        ).properties(height=280, background="transparent")
        st.altair_chart(chart, use_container_width=True)

    with right:
        st.markdown("#### AI activity")
        with st.container(border=True):
            st.metric("Reports generated", data.get("total_reports", 0))
        with st.container(border=True):
            st.metric("Chat messages", data.get("total_chats", 0))

    st.markdown("#### Recent transactions")
    rows = [{
        "Transaction ID": str(t.get("_id", ""))[-8:],
        "Status": t.get("status", "Unknown"),
        "Risk score": t.get("risk_score", 0),
        "Risk level": t.get("risk_level", "Unknown"),
        "Created at": str(t.get("created_at", ""))[:19].replace("T", " "),
    } for t in data.get("recent_transactions", [])]

    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No transactions yet. Make a prediction to see it here.")

    st.caption("Risk scores are model estimates and do not prove that a transaction is fraudulent.")


# ---------- Main ----------
if not st.session_state.token:
    show_auth()
else:
    pages = ["Overview", "Fraud Prediction", "AI Reports", "AI Chatbot", "Transaction History"]

    with st.sidebar:
        st.html('<div class="brand">🛡️ FraudShield</div>'
                '<div class="muted">AI transaction security</div>')
        st.divider()
        st.radio("Navigation", pages, key="page", label_visibility="collapsed")

        user = st.session_state.user
        st.html(f'<div class="profile"><b>{html.escape(str(user.get("name", "")))}</b>'
                f'<div class="muted">{html.escape(str(user.get("email", "")))}</div></div>')

        if st.button("Sign out", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if st.session_state.page == "Overview":
        show_dashboard()
    else:
        heading(st.session_state.page, "FraudShield AI security workspace")
        st.info("This page will be connected to its backend in the next development step.")
