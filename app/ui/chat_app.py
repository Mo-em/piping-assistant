import logging
import sys
from pathlib import Path

import streamlit as st

# Ensure the project root is on sys.path so "app" can be imported when Streamlit runs this file directly.
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.orchestrator.engineering_orchestrator import handle_user_request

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
    st.title("Engineering AI Copilot")

    render_sidebar()
    initialize_session_state()

    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_area(
            "Enter your message:",
            placeholder="Ask the engineering assistant a question...",
            height=120,
        )
        submit_button = st.form_submit_button("Send")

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
