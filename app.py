import os
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="Clario",
    page_icon="🤖",
    layout="wide"
)

client = Groq(api_key=os.environ["GROQ_API_KEY"])

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #ffffff;
    color: #111111;
}

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Title */
h1 {
    font-size: 2rem;
    font-weight: 700;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 12px;
}

/* Dark mode */
@media (prefers-color-scheme: dark) {

    .stApp {
        background-color: #0e1117 !important;
        color: #ffffff !important;
    }

    h1, h2, h3, p,
    [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    /* Header buttons: Share and three-dot menu */
    header[data-testid="stHeader"] button,
    [data-testid="stToolbar"] button {
        color: #ffffff !important;
    }

    header[data-testid="stHeader"] button svg,
    [data-testid="stToolbar"] button svg {
        stroke: #ffffff !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161b22;
    }
}

/* Mobile responsive layout */
@media (max-width: 768px) {
    .block-container {
        padding: 1rem 0.8rem;
    }

    h1 {
        font-size: 1.6rem;
    }
}

</style>
""", unsafe_allow_html=True)


# Clario branding
st.title("Clario")
st.caption("Understand complicated topics in simple language.")


# Chat memory
if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
st.sidebar.title("AI Features")

feature = st.sidebar.selectbox(
    "Choose a feature:",
    ["Explain", "Summarize", "Difficulty Level"]
)


if feature == "Difficulty Level":
    level = st.sidebar.selectbox(
        "Choose difficulty:",
        ["Beginner", "Intermediate", "Advanced"]
    )


# AI prompts
if feature == "Explain":

    system_prompt = """
    You are an expert educational tutor.

    Explain complicated text and concepts in easy language.

    1. Start with a short introduction.
    2. Break complicated ideas into sections with headings.
    3. Explain important points step by step.
    4. Give relevant real-life examples.
    5. Explain technical terms in simple language.
    6. Use comparisons and analogies where useful.
    7. Do not skip important information.
    8. Avoid unnecessary jargon and repetition.
    9. End with an "In Simple Words" section.

    Use headings, bullet points and numbered steps.
    Adjust explanation length to the complexity of the topic.
    """

elif feature == "Summarize":

    system_prompt = """
    Summarize the given text in 3-5 concise bullet points.
    Keep all important information.
    Avoid unnecessary details.
    Use clear and simple English.
    """

elif feature == "Difficulty Level":

    system_prompt = f"""
    Explain the given text at a {level} level.

    Beginner: Use simple language and basic examples.
    Intermediate: Use moderate technical detail and examples.
    Advanced: Include technical terminology and deeper details.

    Adjust vocabulary and complexity accordingly.
    """


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# User input
user_input = st.chat_input("Enter your text here...")


if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.write(user_input)

    messages = [
        {"role": "system", "content": system_prompt}
    ] + st.session_state.messages

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=messages
            )

            ai_reply = response.choices[0].message.content

            st.write(ai_reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_reply
    })
