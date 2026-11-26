from datetime import date
import pandas as pd
import streamlit as st
from auth import require_login
from task_service import TASK_COLUMNS, load_tasks, save_tasks, sort_tasks, teams_table

st.set_page_config(page_title="Priorities Dashboard", page_icon="✅", layout="wide")
access_token = require_login()
st.title("Priorities Dashboard")

with st.form("add_task_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    client = c1.text_input("Client name")
    matter = c2.text_input("Matter")
    urgency = c3.selectbox("Urgency", ["High", "Medium", "Low"], index=1)
    c4, c5, c6 = st.columns(3)
    status = c4.text_input("Status")
    action = c5.text_input("Next action")
    deadline = c6.date_input("Deadline", value=date.today())
    if st.form_submit_button("Add task"):
        if not client.strip() or not action.strip():
            st.error("Client name and next action are required.")
        else:
            tasks = load_tasks()
            row = pd.DataFrame([{ "Client Name": client.strip(), "Matter": matter.strip(), "Status": status.strip(), "Action": action.strip(), "Deadline": deadline.isoformat(), "Urgency": urgency, "Completed": False }])
            save_tasks(pd.concat([tasks, row], ignore_index=True))
            st.success("Task added.")

st.divider()
tasks = sort_tasks(load_tasks())
edited = st.data_editor(tasks, use_container_width=True, hide_index=True, num_rows="dynamic", key="task_editor")
if st.button("Save changes", type="primary"):
    save_tasks(edited)
    st.success("Changes saved.")

st.subheader("Teams-ready priorities")
st.code(teams_table(sort_tasks(load_tasks())), language="markdown")
st.page_link("app.py", label="Back to home", icon="🏠")
