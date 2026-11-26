from __future__ import annotations

import json
from pathlib import Path

import msal
import requests
import streamlit as st

CLIENT_ID = "d45678eb-db33-419e-aea5-570c1582cf86"
TENANT_ID = "6a6782d0-f16f-41f3-994b-5dbe6671c686"
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
REDIRECT_URI = "http://localhost:8501"
SCOPES = ["User.Read", "Chat.Read", "ChatMessage.Send"]

APP_DIR = Path(__file__).resolve().parent
TOKEN_CACHE_FILE = APP_DIR / ".msal_token_cache.json"
AUTH_FLOW_FILE = APP_DIR / ".msal_auth_flow.json"


def _client_secret() -> str:
    return st.secrets["microsoft"]["client_secret"]


def load_token_cache() -> msal.SerializableTokenCache:
    cache = msal.SerializableTokenCache()
    if TOKEN_CACHE_FILE.exists():
        try:
            cache.deserialize(TOKEN_CACHE_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return cache


def save_token_cache(cache: msal.SerializableTokenCache) -> None:
    if cache.has_state_changed:
        TOKEN_CACHE_FILE.write_text(cache.serialize(), encoding="utf-8")


def save_auth_flow(flow: dict) -> None:
    AUTH_FLOW_FILE.write_text(json.dumps(flow), encoding="utf-8")


def load_auth_flow() -> dict | None:
    if not AUTH_FLOW_FILE.exists():
        return None
    try:
        return json.loads(AUTH_FLOW_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError):
        return None


def clear_auth_flow() -> None:
    if AUTH_FLOW_FILE.exists():
        AUTH_FLOW_FILE.unlink()


def clear_token_cache() -> None:
    if TOKEN_CACHE_FILE.exists():
        TOKEN_CACHE_FILE.unlink()


def get_msal_app(cache: msal.SerializableTokenCache) -> msal.ConfidentialClientApplication:
    return msal.ConfidentialClientApplication(
        client_id=CLIENT_ID,
        authority=AUTHORITY,
        client_credential=_client_secret(),
        token_cache=cache,
    )


def process_auth_callback() -> None:
    query_params = st.query_params
    if "code" not in query_params:
        return

    auth_flow = st.session_state.get("auth_flow") or load_auth_flow()
    if auth_flow is None:
        st.error("The saved Microsoft sign-in request could not be found. Please click Login again.")
        return

    try:
        cache = load_token_cache()
        app = get_msal_app(cache)
        result = app.acquire_token_by_auth_code_flow(auth_flow, dict(query_params))

        if "access_token" not in result:
            st.error("Microsoft sign-in failed.")
            st.json(result)
            return

        save_token_cache(cache)
        clear_auth_flow()
        st.session_state.pop("auth_flow", None)
        st.query_params.clear()
        st.rerun()
    except (ValueError, KeyError) as exc:
        st.error("The Microsoft sign-in response could not be verified.")
        st.exception(exc)


def get_access_token() -> tuple[str | None, dict]:
    cache = load_token_cache()
    app = get_msal_app(cache)
    accounts = app.get_accounts()

    if not accounts:
        return None, {}

    result = app.acquire_token_silent(SCOPES, account=accounts[0])
    if result and "access_token" in result:
        save_token_cache(cache)
        return result["access_token"], result.get("id_token_claims", {})

    return None, {}


def get_microsoft_profile(access_token: str) -> dict:
    try:
        response = requests.get(
            "https://graph.microsoft.com/v1.0/me",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=15,
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError):
        return {}


def render_auth_bar() -> str | None:
    process_auth_callback()
    access_token, claims = get_access_token()

    status_col, action_col = st.columns([5, 1])
    if access_token:
        profile = get_microsoft_profile(access_token)
        display_name = (
            profile.get("displayName")
            or profile.get("userPrincipalName")
            or claims.get("name")
            or claims.get("preferred_username")
            or "Microsoft user"
        )
        status_col.success(f"Microsoft 365: signed in as {display_name}")
        if action_col.button("Sign out", key="global_sign_out"):
            clear_token_cache()
            clear_auth_flow()
            st.rerun()
        return access_token

    status_col.caption("Microsoft 365")
    if action_col.button("Login", type="primary", key="global_login"):
        cache = load_token_cache()
        app = get_msal_app(cache)
        flow = app.initiate_auth_code_flow(scopes=SCOPES, redirect_uri=REDIRECT_URI)
        if "auth_uri" not in flow:
            st.error("Could not start Microsoft sign-in.")
            st.json(flow)
        else:
            st.session_state["auth_flow"] = flow
            save_auth_flow(flow)
            st.markdown(
                f'<meta http-equiv="refresh" content="0; url={flow["auth_uri"]}">',
                unsafe_allow_html=True,
            )
    return None


def require_login() -> str:
    token = render_auth_bar()
    if not token:
        st.info("Please log in to Microsoft 365 from the button above.")
        st.stop()
    return token
