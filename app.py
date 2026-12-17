```python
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

/* Main layout */
.stApp {
    background-color: var(--background-color);
    color: var(--text-color);
}

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Title and caption follow selected theme */
h1 {
    font-size: 2rem;
    font-weight: 700;
    color: var(--text-color);
}

[data-testid="stCaptionContainer"] {
    color: var(--text-color);
}

/* Chat messages */
[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 12px;
}

/* Dark mode fixes */
html[data-theme="dark"] .stApp,
body[data-theme="dark"] .stApp {
    background-color: var(--background-color);
    color: #ffffff;
}

html[data-theme="dark"] h1,
html[data-theme="dark"] [data-testid="stCaptionContainer"],
html[data-theme="dark"] [data-testid="stSidebar"] *,
body[data-theme="dark"] h1,
body[data-theme="dark"] [data-testid="stCaptionContainer"] {
    color: #ffffff;
}

/* Share and three-dot menu icons */
html[data-theme="dark"] header[data-testid="stHeader"] button,
html[data-theme="dark"] [data-testid="stToolbar"] button,
body[data-theme="dark"] header[data-testid="stHeader"] button,
body[data-theme="dark"] [data-testid="stToolbar"] button {
    color: #ffffff !important;
}

html[data-theme="dark"] header[data-testid="stHeader"] button svg,
html[data-theme="dark"] [data-testid="stToolbar"] button svg,
body[data-theme="dark"] header[data-testid="stHeader"] button svg,
body[data-theme="dark"] [data-testid="stToolbar"] button svg {
    fill: none !important;
    stroke: #ffffff !important;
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


st.title("Clario")
st.caption("Understand complicated topics in simple language.")


if "messages" not in st.session_state:
    st.session_state.messages = []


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


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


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
```
