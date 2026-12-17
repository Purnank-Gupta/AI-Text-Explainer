import os
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="Clario",
    page_icon="🤖",
    layout="wide"
)

client = Groq(api_key=os.environ["GROQ_API_KEY"])


# THEME AND CUSTOM CSS

st.markdown("""
<style>

/* GENERAL LAYOUT */

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1 {
    font-size: 2rem;
    font-weight: 700;
}

[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 12px;
}


/* LIGHT MODE ONLY */

[data-theme="light"] .stApp {
    background-color: #ffffff !important;
    color: #000000 !important;
}

[data-theme="light"] h1,
[data-theme="light"] h2,
[data-theme="light"] h3,
[data-theme="light"] p,
[data-theme="light"] label,
[data-theme="light"] [data-testid="stCaptionContainer"] {
    color: #000000 !important;
}

/* Light mode sidebar */

[data-theme="light"] [data-testid="stSidebar"] {
    background-color: #ffffff !important;
    color: #000000 !important;
}

[data-theme="light"] [data-testid="stSidebar"] * {
    color: #000000 !important;
}

/* Light mode chat input */

[data-theme="light"] [data-testid="stChatInput"] {
    background-color: #ffffff !important;
    border: 1px solid #000000 !important;
    border-radius: 12px !important;
}

[data-theme="light"] [data-testid="stChatInput"] textarea {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

[data-theme="light"] [data-testid="stChatInput"] textarea::placeholder {
    color: #444444 !important;
    opacity: 1 !important;
}

/* Light mode icons and logos */

[data-theme="light"] svg {
    color: #000000 !important;
    stroke: #000000 !important;
}

[data-theme="light"] button {
    color: #000000 !important;
}

[data-theme="light"] header button,
[data-theme="light"] [data-testid="stToolbar"] button {
    color: #000000 !important;
}

[data-theme="light"] header button svg,
[data-theme="light"] [data-testid="stToolbar"] button svg {
    stroke: #000000 !important;
}


/* DARK MODE - UNCHANGED */

[data-theme="dark"] .stApp {
    background-color: #0e1117 !important;
    color: #ffffff !important;
}

[data-theme="dark"] h1,
[data-theme="dark"] h2,
[data-theme="dark"] h3,
[data-theme="dark"] p,
[data-theme="dark"] label,
[data-theme="dark"] [data-testid="stCaptionContainer"] {
    color: #ffffff !important;
}

[data-theme="dark"] [data-testid="stSidebar"] {
    background-color: #161b22 !important;
    color: #ffffff !important;
}

[data-theme="dark"] [data-testid="stSidebar"] * {
    color: #ffffff !important;
}

[data-theme="dark"] [data-testid="stChatInput"] {
    background-color: #161b22 !important;
    border: 1px solid #ffffff !important;
    border-radius: 12px !important;
}

[data-theme="dark"] [data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

[data-theme="dark"] [data-testid="stChatInput"] textarea::placeholder {
    color: #cccccc !important;
    opacity: 1 !important;
}

[data-theme="dark"] svg {
    color: #ffffff !important;
    stroke: #ffffff !important;
}

[data-theme="dark"] button {
    color: #ffffff !important;
}

[data-theme="dark"] header button,
[data-theme="dark"] [data-testid="stToolbar"] button {
    color: #ffffff !important;
}

[data-theme="dark"] header button svg,
[data-theme="dark"] [data-testid="stToolbar"] button svg {
    stroke: #ffffff !important;
}


/* MOBILE RESPONSIVENESS */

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


# CLARIO BRANDING

st.title("Clario")
st.caption("Understand complicated topics in simple language.")


# CHAT MEMORY

if "messages" not in st.session_state:
    st.session_state.messages = []


# SIDEBAR FEATURES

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


# AI PROMPTS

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


# DISPLAY CHAT HISTORY

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# USER INPUT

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
