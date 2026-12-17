
import os
import sqlite3
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="Clario",
    page_icon="🤖",
    layout="wide"
)

client = Groq(api_key=os.environ["GROQ_API_KEY"])

# DATABASE

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clario.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats(id)
            )
        """)


def load_chats():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, title
            FROM chats
            ORDER BY id DESC
        """).fetchall()

        chats = {}

        for chat_id, title in rows:
            message_rows = conn.execute("""
                SELECT role, content
                FROM messages
                WHERE chat_id = ?
                ORDER BY id
            """, (chat_id,)).fetchall()

            chats[chat_id] = {
                "title": title,
                "messages": [
                    {"role": role, "content": content}
                    for role, content in message_rows
                ]
            }

        return chats


def create_chat():
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO chats (title) VALUES (?)",
            ("New Chat",)
        )
        return cursor.lastrowid


def save_message(chat_id, role, content):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO messages (chat_id, role, content)
            VALUES (?, ?, ?)
        """, (chat_id, role, content))


def update_chat_title(chat_id, title):
    with get_connection() as conn:
        conn.execute("""
            UPDATE chats
            SET title = ?
            WHERE id = ?
        """, (title, chat_id))


initialize_database()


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


/* HIDE ONLY THE RERUN BUTTON */

[data-testid="stToolbar"] button[aria-label="Rerun"],
[data-testid="stToolbar"] button[title="Rerun"] {
    display: none !important;
}


/* CLARIO LOGO THEME */

[data-theme="light"] [data-testid="stImage"] img {
    filter: invert(1);
}

[data-theme="dark"] [data-testid="stImage"] img {
    filter: none;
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


# LOAD CHAT HISTORY FROM DATABASE

chats = load_chats()

if not chats:
    first_chat_id = create_chat()
    chats = load_chats()
    st.session_state.selected_chat_id = first_chat_id

if (
    "selected_chat_id" not in st.session_state
    or st.session_state.selected_chat_id not in chats
):
    st.session_state.selected_chat_id = next(iter(chats))


# SIDEBAR

st.sidebar.title("Clario")


# REFRESH BUTTON

if st.sidebar.button("↻ Refresh", use_container_width=True):
    st.session_state.refresh_notice = True
    st.rerun()

if st.session_state.pop("refresh_notice", False):
    st.sidebar.success("Chat history refreshed.")


# NEW CHAT BUTTON

if st.sidebar.button("＋ New Chat", use_container_width=True):
    new_chat_id = create_chat()
    st.session_state.selected_chat_id = new_chat_id
    st.rerun()


# CHAT HISTORY

st.sidebar.markdown("---")
st.sidebar.subheader("Chat History")

chat_ids = list(chats.keys())

selected_chat_id = st.sidebar.selectbox(
    "Previous conversations",
    options=chat_ids,
    format_func=lambda chat_id: chats[chat_id]["title"],
    key="selected_chat_id"
)


# AI FEATURES

st.sidebar.markdown("---")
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


# CURRENT CHAT

current_chat = chats[selected_chat_id]


# CLARIO BRANDING

st.image("clario_logo.png", width=240)
st.caption("Understand complicated topics in simple language.")


# DISPLAY CHAT HISTORY

for message in current_chat["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# USER QUERY INPUT

user_input = st.chat_input("Enter your text here...")


if user_input:

    # SAVE USER MESSAGE

    save_message(
        selected_chat_id,
        "user",
        user_input
    )

    # SET CHAT TITLE FROM FIRST QUERY

    if current_chat["title"] == "New Chat":
        new_title = user_input[:35]
        update_chat_title(selected_chat_id, new_title)

    # DISPLAY USER MESSAGE

    with st.chat_message("user"):
        st.write(user_input)

    # BUILD CONVERSATION CONTEXT

    updated_messages = current_chat["messages"] + [
        {
            "role": "user",
            "content": user_input
        }
    ]

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ] + updated_messages

    # GENERATE AI RESPONSE

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=messages
                )

                ai_reply = response.choices[0].message.content

                st.write(ai_reply)

                # SAVE AI RESPONSE

                save_message(
                    selected_chat_id,
                    "assistant",
                    ai_reply
                )

            except Exception as e:
                st.error(f"Something went wrong: {e}")

