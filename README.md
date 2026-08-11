# Executive Artifact Synthesizer

A Streamlit proof of concept that turns PDF, Word, PowerPoint, Excel, and CSV
project artifacts into concise 3×3 executive summaries.

## Public-demo safeguards

- Session-isolated, in-memory document storage; no cross-visitor history
- No API key in source control or in the browser
- Free, deterministic demo mode by default
- Upload size, extracted-text, document-count, and AI-call limits
- Friendly errors that do not expose server or provider details
- Duplicate-upload protection and no raw document logging
- Streamlit XSRF/CORS protections enabled

Only upload content you are authorized to process. Hosted instances have
ephemeral storage and are intended for demonstrations, not record keeping.

## Run locally

1. Create a Python virtual environment and install `requirements.txt`.
2. Copy `.env.example` to `.env`.
3. Leave `ENABLE_AI=false` for the no-cost demo, or add an Anthropic API key and
    set `ENABLE_AI=true`.
4. Run `streamlit run main.py`.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository and choose
   `main.py` as the entry point.
3. Deploy without secrets for safe demo mode.
4. To enable live AI, add both `ANTHROPIC_API_KEY` and `ENABLE_AI = true` in the
   app's Secrets settings. Keep the app-level limits low.

For a résumé link, demo mode is the safest default because it cannot incur API
charges. Live AI should additionally be protected by provider-side spend limits;
per-session limits alone can be reset by a visitor.
