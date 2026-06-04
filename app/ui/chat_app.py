import logging
import sys
from pathlib import Path

import streamlit as st

# Ensure the project root is on sys.path so "app" can be imported when Streamlit runs this file directly.
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.orchestrator.engineering_orchestrator import handle_user_request, get_workflow_status

logger = logging.getLogger(__name__)

COMPOSER_MAX_WIDTH = "min(820px, 94%)"
COMPOSER_BORDER = "#d1d5db"
COMPOSER_BG = "#ffffff"
SEND_ENABLED_BG = "#1a1a1a"
SEND_DISABLED_BG = "#e5e7eb"
SEND_DISABLED_ICON = "#9ca3af"


def initialize_session_state() -> None:
    """Initialize Streamlit session state for conversation history."""
    if "history" not in st.session_state:
        st.session_state.history = []


def inject_composer_styles() -> None:
    """Apply Cursor-like light-theme styling to the bottom-fixed chat composer."""
    st.markdown(
        f"""
        <style>
        #MainMenu {{ visibility: hidden; }}
        footer {{ visibility: hidden; }}

        div.block-container {{
            padding-bottom: 140px;
            max-width: 900px;
        }}

        [data-testid="stBottomBlockContainer"] {{
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 16px 20px !important;
            position: relative !important;
        }}

        [data-testid="stBottom"] > div {{
            background: transparent !important;
        }}

        [data-testid="stChatInput"] {{
            position: relative !important;
            max-width: {COMPOSER_MAX_WIDTH} !important;
            margin: 0 auto !important;
            background: {COMPOSER_BG} !important;
            border-radius: 16px !important;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06) !important;
            border: 1px solid {COMPOSER_BORDER} !important;
            padding: 12px 48px 36px 14px !important;
            min-height: 72px !important;
        }}

        [data-testid="stChatInput"] > div {{
            position: static !important;
        }}

        [data-testid="stChatInput"] textarea {{
            resize: none !important;
            max-height: 320px !important;
            min-height: 24px !important;
            border: none !important;
            outline: none !important;
            background: transparent !important;
            font-size: 15px !important;
            line-height: 1.5 !important;
            padding: 0 !important;
            margin: 0 !important;
            color: #111827 !important;
            caret-color: #111827 !important;
            box-shadow: none !important;
        }}

        [data-testid="stChatInput"] textarea::placeholder {{
            color: #9ca3af !important;
        }}

        [data-testid="stChatInput"] button {{
            position: absolute !important;
            right: 10px !important;
            bottom: 10px !important;
            top: auto !important;
            left: auto !important;
            width: 32px !important;
            height: 32px !important;
            min-width: 32px !important;
            min-height: 32px !important;
            border-radius: 8px !important;
            background: {SEND_ENABLED_BG} !important;
            color: #ffffff !important;
            border: none !important;
            box-shadow: none !important;
            margin: 0 !important;
            padding: 0 !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            z-index: 5 !important;
        }}

        [data-testid="stChatInput"] button:disabled {{
            background: {SEND_DISABLED_BG} !important;
            color: {SEND_DISABLED_ICON} !important;
            opacity: 1 !important;
            cursor: default !important;
        }}

        [data-testid="stBottomBlockContainer"] .composer-task-strip {{
            position: absolute;
            left: 50%;
            transform: translateX(-50%);
            width: {COMPOSER_MAX_WIDTH};
            box-sizing: border-box;
            padding: 0 14px 0 14px;
            bottom: 46px;
            z-index: 4;
            pointer-events: none;
            font-size: 12px;
            line-height: 1.4;
            color: #6b7280;
            display: flex;
            align-items: center;
            gap: 6px;
            flex-wrap: wrap;
        }}

        .composer-task-strip .composer-task-dot {{
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #22c55e;
            flex-shrink: 0;
        }}

        .composer-task-strip .composer-task-name {{
            color: #374151;
            font-weight: 500;
        }}

        .composer-task-strip .composer-task-sep {{
            color: #d1d5db;
        }}

        .composer-task-strip .composer-task-status {{
            color: #6b7280;
        }}

        [data-testid="stChatMessage"] {{
            max-width: {COMPOSER_MAX_WIDTH};
            margin-left: auto;
            margin-right: auto;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_composer_task_strip() -> None:
    """Minimal active-task line beneath the composer textarea (Cursor-style context row)."""
    workflow = get_workflow_status()
    task = workflow.get("task")
    if not task:
        return

    task_label = task.replace("_", " ").title()
    status = (workflow.get("status") or "unknown").replace("_", " ").title()
    st.markdown(
        f"""
        <div class="composer-task-strip" aria-live="polite">
            <span class="composer-task-dot" aria-hidden="true"></span>
            <span class="composer-task-name">{task_label}</span>
            <span class="composer-task-sep">·</span>
            <span class="composer-task-status">{status}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> None:
    """Render the sidebar content for system status and future integrations."""
    st.sidebar.title("System Status")
    st.sidebar.markdown("- **Status:** Online")
    st.sidebar.markdown("- **Model:** gpt-4.1-mini")
    st.sidebar.markdown("- **API:** OpenAI")

    workflow = get_workflow_status()
    if workflow.get("task"):
        st.sidebar.markdown("---")
        st.sidebar.header("ACTIVE TASK")
        st.sidebar.markdown(f"**{workflow['task'].replace('_', ' ').title()}**")
        st.sidebar.markdown(f"**Status:** {workflow['status']}")

        if workflow.get("completed_inputs"):
            st.sidebar.markdown("**Completed:**")
            for item in workflow["completed_inputs"]:
                st.sidebar.markdown(f"- ✓ {item.replace('_', ' ').title()}")

        if workflow.get("missing_inputs"):
            st.sidebar.markdown("**Missing:**")
            for item in workflow["missing_inputs"]:
                st.sidebar.markdown(f"- ○ {item.replace('_', ' ').title()}")

    st.sidebar.markdown("---")
    st.sidebar.header("Future Integrations")
    st.sidebar.markdown("- Planner")
    st.sidebar.markdown("- Dependency Engine")
    st.sidebar.markdown("- Graph Executor")
    st.sidebar.markdown("\nThis interface is an MVP chat surface for the Engineering AI Copilot.")


def render_chat_history() -> None:
    """Display chat history using Streamlit chat message bubbles."""
    for entry in st.session_state.history:
        role = entry.get("role", "assistant")
        message = entry.get("message", "")
        if role not in ("user", "assistant"):
            role = "assistant"
        with st.chat_message(role):
            st.markdown(message)


def handle_user_message(user_input: str) -> None:
    """Append user message, call orchestrator, and append assistant response."""
    logger.info("User message received")
    st.session_state.history.append({"role": "user", "message": user_input})

    try:
        logger.info("Request sent to orchestrator")
        assistant_response = handle_user_request(user_input)
    except Exception:
        logger.exception("Orchestrator request failed")
        error_message = (
            "Sorry, there was an issue communicating with the assistant. Please try again later."
        )
        st.error(error_message)
        st.session_state.history.append({"role": "assistant", "message": error_message})
    else:
        if isinstance(assistant_response, dict):
            text = assistant_response.get("message") or str(assistant_response)
        else:
            text = str(assistant_response)
        st.session_state.history.append({"role": "assistant", "message": text})


def main() -> None:
    """Run the Streamlit chat interface for the Engineering AI Copilot."""
    st.set_page_config(page_title="Engineering AI Copilot", layout="wide")

    render_sidebar()
    initialize_session_state()
    inject_composer_styles()

    prompt = st.chat_input(
        "Ask anything…",
        key="user_input",
        accept_file=False,
        accept_audio=False,
    )
    render_composer_task_strip()
    if prompt and prompt.strip():
        handle_user_message(prompt.strip())

    render_chat_history()

    st.markdown("---")
    st.caption(
        "Note: Engineering workflow integration will be added later in the Planner, Dependency Engine, "
        "and Graph Executor layers. This interface currently forwards user prompts to the OpenAI client."
    )


if __name__ == "__main__":
    main()
