import streamlit as st
from pypdf import PdfReader
from groq import Groq
import os
import re

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="KL Academic Rules Assistant",
    page_icon="🎓",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #fff0f5, #fce4ec, #ffffff);
    color: #000000 !important;
}

/* All normal text */
.stApp p,
.stApp span,
.stApp label,
.stMarkdown,
.stMarkdown p,
.stMarkdown li,
.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
div[data-testid="stChatMessage"] p {
    color: #000000 !important;
}

/* Main heading */
.hero {
    background: linear-gradient(90deg, #800020, #c2185b);
    padding: 30px;
    border-radius: 20px;
    text-align: center;
    color: white !important;
    margin-bottom: 25px;
}

.hero h1,
.hero p {
    color: white !important;
}

/* Cards */
.info-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    color: black !important;
    margin-bottom: 15px;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background-color: white !important;
    border: 1px solid #f3c6d4;
    border-radius: 15px;
    padding: 12px;
}

/* Chat input */
.stChatInput textarea {
    color: #000000 !important;
    background-color: white !important;
    caret-color: black !important;
}

.stChatInput textarea::placeholder {
    color: #555555 !important;
}

/* Buttons */
.stButton button {
    background-color: #f8bbd0 !important;
    color: #000000 !important;
    border-radius: 12px !important;
    border: 1px solid #c2185b !important;
    font-weight: bold !important;
}

.stButton button:hover {
    background-color: #c2185b !important;
    color: white !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #fce4ec !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: black !important;
}

/* Footer */
.footer {
    text-align: center;
    color: #000000 !important;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>🎓 Academic Rules Assistant</h1>
    <p>AI-Powered KL University Academic Regulations Chatbot</p>
    <p>Ask questions about attendance, examinations, promotion rules and backlogs.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- API KEY ----------------
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Please set GROQ_API_KEY in your environment.")
    st.stop()

client = Groq(api_key=api_key)


# ---------------- LOAD PDF ----------------
PDF_PATH = "Problem 1 KLH_Document.pdf"


@st.cache_data
def load_pdf():
    reader = PdfReader(PDF_PATH)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "page": page_number,
                "text": text
            })

    return pages


if not os.path.exists(PDF_PATH):
    st.error(f"PDF not found: {PDF_PATH}")
    st.info("Keep the PDF in the same folder as app.py.")
    st.stop()

pages = load_pdf()

st.success(f"📚 Academic regulations PDF loaded successfully! Total pages: {len(pages)}")


# ---------------- SIDEBAR ----------------
with st.sidebar:

    st.markdown("## 🎓 KL University")

    st.markdown("""
    <div class="info-card">
        <h3>Academic Rules Assistant</h3>
        <p>Your smart academic regulations guide.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ✨ Features")

    st.markdown("""
    - 📖 PDF-based academic answers
    - 🤖 AI-powered chatbot
    - 🎯 Attendance information
    - 📝 Examination rules
    - 🎓 Promotion criteria
    - 📌 Page references
    """)

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()


# ---------------- FAQ QUESTIONS ----------------
st.markdown("### 💡 Frequently Asked Questions")

faq_questions = [
    "What is the minimum attendance required?",
    "What happens if attendance is low?",
    "What are the promotion rules?",
    "What happens if I fail in one subject?"
]

cols = st.columns(4)

for i, question in enumerate(faq_questions):
    if cols[i].button(question, use_container_width=True):
        st.session_state.pending_question = question


# ---------------- SESSION STATE ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ---------------- DISPLAY CHAT HISTORY ----------------
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------- CHAT INPUT ----------------
user_question = st.chat_input("Ask anything about KL University academic rules...")


# FAQ or normal input
if st.session_state.pending_question:

    user_question = st.session_state.pending_question
    st.session_state.pending_question = None


# ---------------- PROCESS QUESTION ----------------
if user_question:

    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    # Search relevant PDF pages
    question_words = set(
        re.findall(r"\w+", user_question.lower())
    )

    scored_pages = []

    for page in pages:

        page_words = set(
            re.findall(r"\w+", page["text"].lower())
        )

        score = len(question_words.intersection(page_words))

        if score > 0:
            scored_pages.append((score, page))

    scored_pages.sort(key=lambda x: x[0], reverse=True)

    relevant_pages = [
        item[1] for item in scored_pages[:5]
    ]

    context = ""

    for page in relevant_pages:
        context += (
            f"\nPDF Page {page['page']}:\n"
            f"{page['text']}\n"
        )

    if not context.strip():

        answer = (
            "I couldn't find relevant information for this question "
            "in the academic regulations PDF. Please try asking it "
            "using different keywords."
        )

    else:

        prompt = f"""
You are KL University's Academic Rules Assistant.

Answer the student's question using ONLY the academic regulations
provided in the PDF context below.

Instructions:
1. Give a clear and simple answer.
2. Explain academic rules in student-friendly language.
3. Do not invent or assume university rules.
4. If the PDF does not contain the answer, clearly say so.
5. Mention the relevant PDF page number or numbers.
6. Use bullet points when helpful.

PDF CONTEXT:
{context}

STUDENT QUESTION:
{user_question}
"""

        with st.chat_message("assistant"):

            with st.spinner("Searching academic rules and preparing answer..."):

                try:

                    response = client.chat.completions.create(
                        model="openai/gpt-oss-120b",
                        messages=[
                            {
                                "role": "system",
                                "content": "You are a helpful academic regulations assistant."
                            },
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        temperature=0.2
                    )

                    answer = response.choices[0].message.content

                except Exception as e:

                    answer = (
                        "Sorry, I encountered an error while generating "
                        f"the answer.\n\nError: {str(e)}"
                    )

            st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    🎓 Academic Rules Assistant | KL University Hackathon Project
    <br>
    AI-powered academic regulations support system
</div>
""", unsafe_allow_html=True)