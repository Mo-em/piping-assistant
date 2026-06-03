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


def initialize_session_state() -> None:
    """Initialize Streamlit session state for conversation history."""
    if "history" not in st.session_state:
        st.session_state.history = []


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
    """Display chat history in the main app area."""
    for entry in st.session_state.history:
        role = entry.get("role")
        message = entry.get("message")
        if role == "user":
            st.markdown(f"**User:** {message}")
        elif role == "assistant":
            st.markdown(f"**Assistant:** {message}")
        else:
            st.markdown(f"**{role.title()}:** {message}")


def main() -> None:
    """Run the Streamlit chat interface for the Engineering AI Copilot."""
    st.set_page_config(page_title="Engineering AI Copilot", layout="wide")

    render_sidebar()
    initialize_session_state()

    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_area(
            "",
            placeholder="Ask the engineering assistant a question...",
            height=120,
        )

        # place buttons on the right: empty left column and buttons in right column
        left, right = st.columns([4, 1])
        with right:
            btn_col1, btn_col2 = st.columns([1, 1])
            submit_button = btn_col1.form_submit_button("Send")
            clear_button = btn_col2.form_submit_button("Clear Chat")

        if clear_button:
            logger.info("Clearing chat history")
            st.session_state.history = []
            # call experimental_rerun if available
            rerun = getattr(st, "experimental_rerun", None)
            if callable(rerun):
                rerun()

    if submit_button and user_input:
        logger.info("User message received")
        st.session_state.history.append({"role": "user", "message": user_input})
        render_chat_history()

        try:
            logger.info("Request sent to orchestrator")
            assistant_response = handle_user_request(user_input)
        except Exception as exc:
            logger.exception("Orchestrator request failed")
            error_message = (
                "Sorry, there was an issue communicating with the assistant. "
                "Please try again later."
            )
            st.error(error_message)
            st.session_state.history.append({"role": "assistant", "message": error_message})
        else:
            st.session_state.history.append({"role": "assistant", "message": assistant_response})

    render_chat_history()

    st.markdown("---")
    st.caption(
        "Note: Engineering workflow integration will be added later in the Planner, Dependency Engine, "
        "and Graph Executor layers. This interface currently forwards user prompts to the OpenAI client."
    )


if __name__ == "__main__":
    main()
