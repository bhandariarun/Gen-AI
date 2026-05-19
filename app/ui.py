import os
import sys
from pathlib import Path

# Add project root to sys.path to prevent ModuleNotFoundError
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import requests
import streamlit as st
from app.core.config import load_dotenv

load_dotenv()
API_PORT = os.environ.get("API_PORT", "8002")
API_HOST = os.environ.get("API_HOST", "127.0.0.1")


# Set premium page layout
st.set_page_config(
    page_title="Text-to-SQL Studio",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium dark theme styling
st.markdown("""
<style>
    /* Styling headers and title */
    .title-text {
        background: linear-gradient(45deg, #12c2e9, #c471ed, #f64f59);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }

    .subtitle-text {
        font-size: 1.1rem;
        color: #7f8c8d;
        margin-bottom: 1.5rem;
    }

    .sidebar-title {
        color: #12c2e9;
        font-weight: 700;
        font-size: 1.3rem;
        margin-bottom: 1rem;
    }

    .pipeline-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 15px;
    }

    .badge-chaining {
        background-color: rgba(196, 113, 237, 0.15);
        color: #c471ed;
        border: 1px solid rgba(196, 113, 237, 0.35);
    }

    .badge-agentic {
        background-color: rgba(18, 194, 233, 0.15);
        color: #12c2e9;
        border: 1px solid rgba(18, 194, 233, 0.35);
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Navigation and Configuration Options
st.sidebar.markdown('<div class="sidebar-title">Pipeline Configuration</div>', unsafe_allow_html=True)

pipeline = st.sidebar.selectbox(
    "Select Model Pipeline:",
    ["Prompt Chaining (OpenAI)", "Agentic Workflow (Gemini)"]
)

st.sidebar.markdown("---")
st.sidebar.markdown('<div class="sidebar-title">Pipeline Architecture</div>', unsafe_allow_html=True)

if pipeline.startswith("Prompt Chaining"):
    st.sidebar.info(
        "**Type**: Rules-based Prompt Chaining\n\n"
        "**LLM Model**: `gpt-4o-mini` (OpenAI)\n\n"
        "**Workflow Steps**:\n"
        "1. Decompose Query (Intent/Filter/Joins JSON)\n"
        "2. Generate SQL (PostgreSQL SELECT)\n"
        "3. SQL Safety Validation (core.security)\n"
        "4. Database Execution (core.database)\n"
        "5. Self-Correction Loop (Single attempt fix on syntax error)"
    )
else:
    st.sidebar.info(
        "**Type**: Agentic State Graph Workflow\n\n"
        "**LLM Model**: `gemini-2.5-flash` (Google Gemini)\n\n"
        "**Workflow Nodes**:\n"
        "1. Schema Discovery (list_tables, get_schema)\n"
        "2. Planning (logical query layout)\n"
        "3. SQL Generation (Gemini LLM prompt)\n"
        "4. SQL Validation (Safety check + Auto-correct prompt)\n"
        "5. DB Execution (Native execute)\n"
        "6. Retries / Increment Node (Up to 3 loops on failures)\n"
        "7. Response Summarizer (Synthesized output)"
    )

st.sidebar.markdown("---")
st.sidebar.caption("🤖 Text-to-SQL Studio v3.0.0")

# Main Page Header
st.markdown('<div class="title-text">Text-to-SQL Studio</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">Synthesize SQL queries dynamically from natural language questions.</div>', unsafe_allow_html=True)

if pipeline.startswith("Prompt Chaining"):
    st.markdown('<span class="pipeline-badge badge-chaining">🔗 PROMPT CHAINING PIPELINE ACTIVE</span>', unsafe_allow_html=True)
else:
    st.markdown('<span class="pipeline-badge badge-agentic">🧠 AGENTIC WORKFLOW PIPELINE ACTIVE</span>', unsafe_allow_html=True)

# Question Input
question = st.chat_input("Ask a question about the database (e.g. 'Show me the top 5 customers with their credit limits')")

if question:
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Invoking Text-to-SQL pipeline API..."):
            try:
                # Set API endpoint matching pipeline choice
                endpoint = "/api/v1/chaining" if pipeline.startswith("Prompt Chaining") else "/api/v1/agentic"
                url = f"http://{API_HOST}:{API_PORT}{endpoint}"

                response = requests.post(url, json={"question": question}, timeout=120)

                if response.status_code == 200:
                    data = response.json()
                    status = data.get("status")

                    if status == "success":
                        st.success("Query Executed Successfully!")

                        # Chaining Results
                        if pipeline.startswith("Prompt Chaining"):
                            if data.get("retry_needed"):
                                st.warning("⚠️ Note: The query originally failed but was fixed in a self-correction retry.")

                            st.markdown("#### Generated SQL")
                            st.code(data.get("sql"), language="sql")

                            st.markdown("#### Query Output")
                            results = data.get("result", [])
                            if results:
                                df = pd.DataFrame(results)
                                st.dataframe(df, use_container_width=True)
                            else:
                                st.info("No records matched your request.")

                        # Agentic Results
                        else:
                            st.markdown("### AI Summary")
                            st.write(data.get("summary"))

                            with st.expander("🔍 View Process Log & Agent Trace", expanded=True):
                                st.markdown("#### Formulated SQL")
                                st.code(data.get("sql"), language="sql")

                                col1, col2 = st.columns(2)
                                with col1:
                                    st.markdown(f"**Final Status**: `{data.get('status')}`")
                                with col2:
                                    st.markdown(f"**Retries Taken**: `{data.get('retries')}`")

                                st.markdown("#### Reasoning & Planning")
                                st.info(data.get("plan") or "No plan recorded.")

                                st.markdown("#### Execution Trace Log")
                                for trace_line in data.get("trace", []):
                                    st.text(trace_line)

                                st.markdown("#### Output Records")
                                results = data.get("result", [])
                                if results:
                                    df = pd.DataFrame(results)
                                    st.dataframe(df, use_container_width=True)
                                else:
                                    st.info("No records returned from SQL execution.")
                    else:
                        st.error("Pipeline Execution Encountered Errors")
                        if data.get("sql"):
                            st.code(data.get("sql"), language="sql")
                        st.error(f"Error Message: {data.get('error')}")
                        if data.get("trace"):
                            with st.expander("View Agent Trace"):
                                for step in data.get("trace", []):
                                    st.text(step)
                else:
                    st.error(f"API Request Failed ({response.status_code}): {response.text}")
            except Exception as e:
                st.error(f"Failed to connect to API backend at {API_HOST}:{API_PORT}. Is the API server running? Details: {e}")
