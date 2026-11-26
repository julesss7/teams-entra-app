from datetime import date, datetime
from pathlib import Path
import pandas as pd
import streamlit as st
from auth import require_login
from renamer_service import APP_DIR, RENAMING_LOG, append_renaming_log, build_new_filename, unique_destination

st.set_page_config(page_title="Document Renamer", page_icon="📁", layout="wide")
access_token = require_login()
st.title("Document Renamer")
st.warning("This tool creates renamed copies and never overwrites the originals.")

uploaded_files = st.file_uploader("Choose documents", accept_multiple_files=True)
c1, c2 = st.columns(2)
client = c1.text_input("Client")
matter = c2.text_input("Matter")
c3, c4 = st.columns(2)
document_type = c3.text_input("Document type", value="Document")
document_date = c4.date_input("Document date", value=date.today())
destination = Path(st.text_input("Destination folder", value=str(APP_DIR / "processed_files"))).expanduser()

if uploaded_files:
    preview = [{"Original": f.name, "Proposed name": build_new_filename(f.name, client, matter, document_type, document_date)} for f in uploaded_files]
    st.dataframe(pd.DataFrame(preview), use_container_width=True, hide_index=True)
    confirmed = st.checkbox("I reviewed the proposed filenames.")
    if st.button("Create renamed copies", type="primary", disabled=not confirmed):
        if not client.strip() or not matter.strip():
            st.error("Client and matter are required.")
        else:
            destination.mkdir(parents=True, exist_ok=True)
            rows = []
            for uploaded in uploaded_files:
                final_path = unique_destination(destination, build_new_filename(uploaded.name, client, matter, document_type, document_date))
                final_path.write_bytes(uploaded.getbuffer())
                rows.append({"timestamp": datetime.now().isoformat(timespec="seconds"), "original_name": uploaded.name, "new_name": final_path.name, "destination": str(final_path.parent), "status": "Created copy"})
            append_renaming_log(rows)
            st.success(f"Created {len(rows)} renamed file(s).")

if RENAMING_LOG.exists():
    with st.expander("Renaming activity"):
        st.dataframe(pd.read_csv(RENAMING_LOG).iloc[::-1], use_container_width=True, hide_index=True)

st.page_link("app.py", label="Back to home", icon="🏠")
