import streamlit as st
from auth import render_auth_bar

st.set_page_config(page_title="Law Firm Operations Assistant", page_icon="⚖️", layout="wide")

access_token = render_auth_bar()

st.title("Law Firm Operations Assistant")
st.caption("One central workspace for daily legal operations.")

if not access_token:
    st.info("Log in with Microsoft 365 to access the application.")
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {display: none;}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

st.divider()
st.subheader("Features")

col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.markdown("### 💬 Teams Messaging")
        st.write("Select an existing Teams chat and post operational updates.")
        st.page_link("pages/1_Teams.py", label="Open Teams Messaging", icon="➡️")

    with st.container(border=True):
        st.markdown("### 📰 News & Updates")
        st.write("Monitor legal and business news, summaries, and priority alerts.")
        st.page_link("pages/3_News.py", label="Open News & Updates", icon="➡️")

with col2:
    with st.container(border=True):
        st.markdown("### ✅ Priorities Dashboard")
        st.write("Track client matters, deadlines, next actions, and urgency.")
        st.page_link("pages/2_Priorities.py", label="Open Priorities", icon="➡️")

    with st.container(border=True):
        st.markdown("### 📁 Document Renamer")
        st.write("Create consistent, safe filenames without overwriting originals.")
        st.page_link("pages/4_Document_Renamer.py", label="Open Document Renamer", icon="➡️")
