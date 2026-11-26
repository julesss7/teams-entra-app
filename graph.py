from __future__ import annotations

import requests

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"


def list_chats(access_token: str) -> tuple[list[dict], str | None]:
    chats: list[dict] = []
    url = f"{GRAPH_ROOT}/me/chats?$top=50"
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        while url:
            response = requests.get(url, headers=headers, timeout=20)
            response.raise_for_status()
            payload = response.json()
            chats.extend(payload.get("value", []))
            url = payload.get("@odata.nextLink")
        return chats, None
    except requests.HTTPError as exc:
        return [], exc.response.text if exc.response is not None else str(exc)
    except (requests.RequestException, ValueError) as exc:
        return [], str(exc)


def send_chat_message(access_token: str, chat_id: str, message: str) -> tuple[bool, str]:
    try:
        response = requests.post(
            f"{GRAPH_ROOT}/chats/{chat_id}/messages",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json={"body": {"contentType": "text", "content": message}},
            timeout=20,
        )
        response.raise_for_status()
        return True, response.json().get("id", "Message sent")
    except requests.HTTPError as exc:
        return False, exc.response.text if exc.response is not None else str(exc)
    except (requests.RequestException, ValueError) as exc:
        return False, str(exc)


def chat_display_name(chat: dict) -> str:
    topic = (chat.get("topic") or "").strip()
    if topic:
        return topic
    return {
        "oneOnOne": "One-to-one chat",
        "meeting": "Meeting chat",
    }.get(chat.get("chatType"), "Unnamed group chat")
