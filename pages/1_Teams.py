import streamlit as st
from auth import require_login
from graph import chat_display_name, list_chats, send_chat_message

st.set_page_config(page_title="Teams Messaging", page_icon="💬", layout="wide")
access_token = require_login()

st.title("Teams Messaging")
st.caption("Post a message to an existing Microsoft Teams chat.")

if st.button("Refresh chats"):
    st.cache_data.clear()

@st.cache_data(ttl=60, show_spinner=False)
def cached_chats(token: str):
    return list_chats(token)

with st.spinner("Loading Teams chats..."):
    chats, error = cached_chats(access_token)

if error:
    st.error("Could not load Teams chats.")
    with st.expander("Technical details"):
        st.code(error)
elif not chats:
    st.info("No existing chats were found for this Microsoft account.")
else:
    labels = []
    chat_by_label = {}
    for index, chat in enumerate(chats, start=1):
        label = f"{chat_display_name(chat)} · {chat.get('chatType', 'chat')} · {index}"
        labels.append(label)
        chat_by_label[label] = chat

    selected_label = st.selectbox("Destination chat", labels)
    message = st.text_area("Message", height=180, placeholder="Write the message to post in Teams...")

    if st.button("Post to Teams", type="primary", disabled=not message.strip()):
        selected_chat = chat_by_label[selected_label]
        ok, detail = send_chat_message(access_token, selected_chat["id"], message.strip())
        if ok:
            st.success("Message posted to Teams.")
        else:
            st.error("The message could not be posted.")
            with st.expander("Technical details"):
                st.code(detail)

st.page_link("app.py", label="Back to home", icon="🏠")
