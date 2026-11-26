import streamlit as st
from auth import require_login

st.set_page_config(page_title="News & Updates", page_icon="📰", layout="wide")
access_token = require_login()
st.title("News & Updates")
st.info("This feature is reserved for the next development stage.")
st.write("Planned functions include saved topics, source monitoring, summaries, and priority alerts.")
st.page_link("app.py", label="Back to home", icon="🏠")
