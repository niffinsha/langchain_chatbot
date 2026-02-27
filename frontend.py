import streamlit as st
import requests

# ---------------- CONFIG ----------------
API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="centered"
)

# ---------------- SESSION STATE ----------------
if "username" not in st.session_state:
    st.session_state.username = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ---------------- TITLE ----------------
st.title("🤖 AI Chat Assistant")

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.header("Account")

    if st.session_state.username is None:

        auth_mode = st.radio("Select Option", ["Login", "Register"])

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Submit"):

            if not username:
                st.warning("Enter username")
                st.stop()

            if auth_mode == "Register":
                res = requests.post(
                    f"{API_URL}/register",
                    json={"username": username, "password": password}
                )

                if res.status_code == 200:
                    st.success("Registered successfully! Now login.")
                else:
                    st.error(res.json().get("detail", "Error"))

            else:
                # Login (no password check in backend)
                st.session_state.username = username
                st.success("Logged in!")
                st.rerun()

    else:
        st.success(f"Logged in as {st.session_state.username}")
        if st.button("Logout"):
            st.session_state.username = None
            st.session_state.chat_history = []
            st.rerun()

# ---------------- CHAT AREA ----------------
if st.session_state.username:

    # Display messages
    for role, message in st.session_state.chat_history:
        if role == "user":
            st.chat_message("user").write(message)
        else:
            st.chat_message("assistant").write(message)

    # Input box
    user_input = st.chat_input("Type your message...")

    if user_input:

        # Add user message
        st.session_state.chat_history.append(("user", user_input))

        try:
            response = requests.post(
                f"{API_URL}/{st.session_state.username}/chat",
                json={"message": user_input},
                timeout=60
            )

            if response.status_code == 200:
                ai_reply = response.json()["response"]
            else:
                ai_reply = f"Server Error: {response.text}"

        except Exception as e:
            ai_reply = f"Connection Error: {e}"

        # Add assistant reply
        st.session_state.chat_history.append(("assistant", ai_reply))

        st.rerun()

else:
    st.info("Please login to start chatting.")