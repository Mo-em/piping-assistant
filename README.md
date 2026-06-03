# EngineeringAI — First Working Version (UI)

This repository contains an MVP Engineering AI Copilot with a Streamlit chat UI.

- **Status:** First working version with UI
- **Behavior:** The chat interface forwards user prompts to OpenAI and returns responses. No other external integrations are implemented yet.

Chat interface file:

- `app/ui/chat_app.py` — Streamlit-based chat UI. Run it with Streamlit to start the chat surface.

Quick start (from repository root):

```powershell
python -m pip install -r requirements.txt  # if you maintain a requirements file
streamlit run app/ui/chat_app.py
```

Notes:

- Ensure your `OPENAI_API_KEY` environment variable is set before running.
- The UI currently sends the user prompt to the orchestrator which falls back to the OpenAI client when no engineering workflow is triggered.

Repository goal:

- Provide a lightweight developer preview of the Engineering AI Copilot with a simple chat UI and routing to OpenAI.

If you'd like, I can also commit and push these changes for you (you'll need to provide authentication/access or run the included script locally).