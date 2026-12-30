import streamlit as st

from chatbot import get_answer


st.set_page_config(page_title="College FAQ Assistant", page_icon="🎓")

st.title("College FAQ Assistant")
st.write(
    "Hello! Ask me a question about our fictional sample college. "
    "For example: “What time does the library open?”"
)

# Streamlit remembers this list while the app is open.
if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("Clear chat"):
    st.session_state.messages = []
    st.rerun()

# Draw the saved conversation again after each new question.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Type your question here...")

if question is not None:
    if question.strip():
        answer = get_answer(question)
        st.session_state.messages.append(
            {"role": "user", "content": question}
        )
        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )
        st.rerun()
    else:
        st.warning("Please type a question before sending.")
