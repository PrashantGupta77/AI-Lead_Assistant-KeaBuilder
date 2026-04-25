import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="KeaBuilder AI Lead Assistant",
    page_icon="🚀",
    layout="wide"
)

DEFAULT_API_URL = "http://127.0.0.1:8000"

st.markdown(
    """
    <style>
    .main-title {
        font-size: 34px;
        font-weight: 800;
        margin-bottom: 0px;
    }
    .subtitle {
        color: #64748b;
        font-size: 16px;
        margin-bottom: 25px;
    }
    .card {
        background: #ffffff;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
        margin-bottom: 18px;
    }
    .response-box {
        background: #f8fafc;
        border-left: 5px solid #2563eb;
        padding: 18px;
        border-radius: 12px;
        font-size: 16px;
        line-height: 1.6;
    }
    .small-muted {
        color: #64748b;
        font-size: 14px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


def api_post_process_lead(api_url: str, payload: dict):
    response = requests.post(
        f"{api_url}/process-lead",
        json=payload,
        timeout=60
    )
    response.raise_for_status()
    return response.json()


def api_get_history(api_url: str):
    response = requests.get(
        f"{api_url}/leads/history",
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def status_badge(status: str):
    status = status.lower()

    if status == "hot":
        return "🔥 HOT"
    if status == "warm":
        return "🌤️ WARM"
    return "❄️ COLD"


with st.sidebar:
    st.title("🚀 KeaBuilder AI")

    page = st.radio(
        "Menu",
        ["Lead Assistant", "Lead History", "About"],
        label_visibility="collapsed"
    )

    st.divider()

    api_url = st.text_input(
        "Backend API URL",
        value=DEFAULT_API_URL
    )

    try:
        health = requests.get(f"{api_url}/", timeout=5)
        if health.status_code == 200:
            st.success("Backend connected")
        else:
            st.warning("Backend not healthy")
    except Exception:
        st.error("Backend not running")

    st.caption("Run backend: uvicorn src.main:app --reload")


if page == "Lead Assistant":
    st.markdown('<div class="main-title">AI Lead Assistant</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Classify leads, detect missing inputs, and generate personalized replies.</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1.2, 0.8], gap="large")

    with left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Lead Details")

        with st.form("lead_form"):
            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input("Name", value="Priya Sharma")
                email = st.text_input("Email", value="priya@example.com")
                phone = st.text_input("Phone", value="+91 9876543210")

            with col2:
                business_type = st.text_input("Business Type", value="Online coaching")
                budget = st.text_input("Budget", value="50000")
                timeline = st.selectbox(
                    "Timeline",
                    ["Immediately", "ASAP", "This week", "This month", "Next month", "Not sure"],
                    index=0
                )

            message = st.text_area(
                "Lead Message",
                value="I want to launch a funnel for my course and start getting leads this week.",
                height=130
            )

            submitted = st.form_submit_button(
                "🚀 Process Lead",
                use_container_width=True
            )

        st.markdown("</div>", unsafe_allow_html=True)

    lead_payload = {
        "name": name,
        "email": email,
        "phone": phone,
        "business_type": business_type,
        "budget": budget,
        "timeline": timeline,
        "message": message,
        "source": "Streamlit UI"
    }

    clean_preview = {
        "name": name,
        "email": email,
        "phone": phone,
        "business_type": business_type,
        "budget": budget,
        "timeline": timeline,
        "message": message
    }

    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Input Preview")
        st.caption("Internal fields are hidden from this preview.")
        st.json(clean_preview)
        st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        with st.spinner("Processing lead..."):
            try:
                result = api_post_process_lead(api_url, lead_payload)

                st.success("Lead processed successfully")

                c1, c2, c3 = st.columns(3)

                with c1:
                    st.metric("Lead Score", result["lead_score"])

                with c2:
                    st.metric("Lead Status", status_badge(result["lead_status"]))

                with c3:
                    st.metric("Recommended Action", result["recommended_action"])

                response_source = result.get("response_source", "fallback")

                if response_source == "llm":
                    st.success("Response generated by: Groq LLM")
                else:
                    st.warning("Response generated by: Rule-based fallback")

                st.divider()

                out_left, out_right = st.columns([0.9, 1.1], gap="large")

                with out_left:
                    st.subheader("AI Reasoning")
                    st.write(result["reasoning"])

                    if result["missing_fields"]:
                        st.warning(f"Missing fields: {', '.join(result['missing_fields'])}")
                    else:
                        st.success("No missing fields")

                    if result["unclear_fields"]:
                        st.warning(f"Unclear fields: {', '.join(result['unclear_fields'])}")
                    else:
                        st.success("No unclear fields")

                with out_right:
                    st.subheader("Personalized Response")
                    st.markdown(
                        f"""
                        <div class="response-box">
                            {result["personalized_response"]}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with st.expander("Developer Debug: Full JSON Output"):
                    st.json(result)

            except requests.exceptions.ConnectionError:
                st.error("Backend is not running. Start it using: uvicorn src.main:app --reload")
            except requests.exceptions.Timeout:
                st.error("Request timed out. Please try again.")
            except Exception as error:
                st.error(f"Something went wrong: {error}")


elif page == "Lead History":
    st.markdown('<div class="main-title">Lead History</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Review recently processed leads stored in SQLite.</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1, 5])

    with col1:
        refresh = st.button("Refresh", use_container_width=True)

    try:
        history = api_get_history(api_url)

        if not history:
            st.info("No lead history found yet.")
        else:
            rows = []

            for item in history:
                rows.append({
                    "ID": item["id"],
                    "Name": item["name"],
                    "Email": item["email"],
                    "Business": item["business_type"],
                    "Score": item["lead_score"],
                    "Status": item["lead_status"].upper(),
                    "Action": item["recommended_action"],
                    "Created At": item["created_at"]
                })

            df = pd.DataFrame(rows)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            selected_id = st.selectbox(
                "Select lead ID to view full output",
                df["ID"].tolist()
            )

            selected = next(
                item for item in history if item["id"] == selected_id
            )

            st.subheader("Selected Lead Output")
            st.json(selected["output"])

    except requests.exceptions.ConnectionError:
        st.error("Backend is not running. Start it using: uvicorn src.main:app --reload")
    except Exception as error:
        st.error(f"Unable to load history: {error}")


else:
    st.markdown('<div class="main-title">About This Project</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">AI workflow designed for a SaaS platform like KeaBuilder.</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        ### What this system does

        This demo shows how KeaBuilder can use AI to process incoming funnel leads.

        **Features:**

        - Lead classification: hot, warm, cold
        - Lead score generation
        - Missing and unclear input detection
        - Personalized response generation
        - Groq LLM integration
        - Rule-based fallback
        - SQLite lead history
        - FastAPI backend
        - Streamlit dashboard

        ### System Flow

        ```txt
        Streamlit UI
            ↓
        FastAPI API
            ↓
        Groq Lead Classification
            ↓
        Groq Personalized Response
            ↓
        SQLite Lead History
            ↓
        Dashboard Output
        ```
        """
    )