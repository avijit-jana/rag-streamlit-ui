import streamlit as st
from backend import RAGBackend

st.set_page_config(page_title="RAG Streamlit App", layout="centered")

# Initialize session state
if "backend" not in st.session_state:
    st.session_state.backend = RAGBackend()
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []


def login():
    st.title("RAG Streamlit App")
    mode = st.radio("Select Auth Mode", ["Existing Identity", "Create New Identity"])

    if mode == "Existing Identity":
        uid = st.text_input("Enter User ID", placeholder="uuid-xxxx-xxxx")
        if st.button("Initialize Connection"):
            if not uid.strip():
                st.error("A User ID is required to access previous records.")
            else:
                result = st.session_state.backend.verify_user(uid.strip())
                res_id = result.get("user_id")
                msg = result.get("status", "Unknown error")
                if res_id:
                    st.session_state.user_id = res_id
                    st.rerun()
                else:
                    st.error(f"Access Denied: {msg}")
    else:
        if st.button("Generate New Identity"):
            result = st.session_state.backend.verify_user()
            res_id = result.get("user_id")
            if res_id:
                st.session_state.user_id = res_id
                st.rerun()
            else:
                st.error("Failed to create a new identity. Please try again.")


def main():
    with st.sidebar:
        st.title("🗂️ Control Panel")

        files = st.file_uploader(
            "Sync Knowledge", accept_multiple_files=True, type=["pdf", "txt"]
        )
        if st.button("Ingest Knowledge"):
            if not files:
                st.warning("Please upload at least one file before ingesting.")
            else:
                with st.status("Syncing...", expanded=True) as s:
                    try:
                        count = st.session_state.backend.ingest_data(files)
                        s.update(
                            label=f"Synchronized {count} knowledge units.",
                            state="complete",
                        )
                    except Exception as e:
                        s.update(label=f"Error: {str(e)}", state="error")

        st.divider()
        st.caption(f"Active ID: `{st.session_state.user_id}`")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Clear Chat"):
                st.session_state.messages = []
                st.rerun()
        with col2:
            if st.button("Log Out"):
                st.session_state.user_id = None
                st.session_state.messages = []
                st.rerun()

    st.title("💬 RAG App Interface")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input("Input query..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Processing..."):
                try:
                    ans = st.session_state.backend.get_answer(
                        prompt, st.session_state.user_id
                    )
                    st.markdown(ans)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": ans}
                    )
                except Exception as e:
                    error_msg = f"Error generating response: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": error_msg}
                    )


# Entry point — called at module level for correct Streamlit execution
if not st.session_state.user_id:
    login()
else:
    main()