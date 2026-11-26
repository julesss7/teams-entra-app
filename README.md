# Law Firm Operations Assistant

@'
# Law Firm Operations Assistant

A Python and Streamlit prototype that helps a legal team organise its daily work. Developed and tested on a Microsoft 365 test tenant, which has since been deleted. No real client data is included, and all settings are placeholders.

## Features
- **Priorities Dashboard: (tested)** track client matters, deadlines, next actions and urgency, and post the daily priorities table to Teams.
- **Document Renamer (experimental):** builds consistent file names in the format date_client_matter_document-type, avoids overwriting existing files and keeps a CSV log. Still being tested.
- **Teams Messaging: (not yet developed)** select an existing Teams chat and post updates.
- **News & Updates: (not yet developed)** monitor legal and business news and summaries.

## How it works
- Built with Python and Streamlit.
- Signs users in with Microsoft Entra ID using MSAL for Python (OAuth 2.0 authorization code flow, confidential client).
- Uses delegated Microsoft Graph permissions: User.Read, Chat.Read and ChatMessage.Send.
- Caches tokens and refreshes them silently.

## Limitations
- Local prototype: the redirect URI is http://localhost:8501 and tokens are cached in a local file, so it suits one user at a time.

## Setup
1. Clone the repository and run `pip install -r requirements.txt`.
2. Register an app in Microsoft Entra ID with the redirect URI above and the three Graph permissions.
3. Replace `CLIENT_ID` and `TENANT_ID` in `auth.py` with your own values.
4. Create `.streamlit/secrets.toml` containing:
   [microsoft]
   client_secret = "YOUR_CLIENT_SECRET"
5. Run `streamlit run app.py`.
'@ | Set-Content README.md