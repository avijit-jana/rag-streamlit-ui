import streamlit as st
from backend import RAGBackend

# Use "centered" layout so the main content is centered on the page
st.set_page_config(page_title="RAG Streamlit App", layout="centered")

# Initialize session state variables
if "backend" not in st.session_state:
    st.session_state.backend = RAGBackend()
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# Authentication function
def login():
    # all main content appears centered when using layout="centered"
    st.title("RAG Streamlit App")
    mode = st.radio("Select Auth Mode", ["Existing Identity", "Create New Identity"])
    
    if mode == "Existing Identity":
        uid = st.text_input("Enter User ID", placeholder="uuid-xxxx-xxxx")
        if st.button("Initialize Connection"):
            if not uid.strip():
                st.error("Master, a User ID is required to access previous records.")
            else:
                res_id, msg = st.session_state.backend.verify_user(uid)
                if res_id:
                    st.session_state.user_id = res_id
                    st.rerun()
                else:
                    st.error(f"Access Denied: {msg}")
    else:
        if st.button("Generate New Identity"):
            res_id, _ = st.session_state.backend.verify_user()
            st.session_state.user_id = res_id
            st.rerun()

# Main application function
def main():
    with st.sidebar:
        st.title("🗂️ Control Panel")
        files = st.file_uploader("Sync Knowledge", accept_multiple_files=True, type=['pdf', 'txt'])
        if st.button("Ingest Knowledge") and files:
            with st.status("Syncing...", expanded=True) as s:
                count = st.session_state.backend.ingest_data(files)
                s.update(label=f"Synchronized {count} knowledge units.", state="complete")
        st.divider()
        st.caption(f"Active ID: {st.session_state.user_id}")
        if st.button("Purge Session"):
            st.session_state.messages = []
            st.rerun()

    st.title("💬 Nexus Interface")
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input("Input query..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Processing..."):
                ans = st.session_state.backend.get_answer(prompt, st.session_state.user_id)
                st.markdown(ans)
                st.session_state.messages.append({"role": "assistant", "content": ans})

# Run the application
if __name__ == "__main__":
    if not st.session_state.user_id:
        login()
    else:
        main()
