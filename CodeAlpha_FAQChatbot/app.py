import json
import re
from pathlib import Path

import streamlit as st
from nltk.tokenize import RegexpTokenizer
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="College FAQ Chatbot",
    page_icon="🎓",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""

/* KEEP HEADER BLUE-PURPLE */
.hero {
    background: linear-gradient(120deg, #1769d2, #6539c7) !important;
    color: white !important;
}

.hero h1,
.hero p {
    color: white !important;
}

/* CHAT MESSAGES */
[data-testid="stChatMessage"] {
    background-color: #ffffff !important;
    border: 1px solid #e1e7f0 !important;
    border-radius: 12px !important;
}

[data-testid="stChatMessage"] p {
    color: #172033 !important;
}

/* INPUT BOX */
[data-testid="stChatInput"] textarea {
    background-color: #ffffff !important;
    color: #172033 !important;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #eaf0fa !important;
    color: #172033 !important;
}
<style>
section[data-testid="stMain"] {
    color: #222222 !important;
}

section[data-testid="stMain"] p,
section[data-testid="stMain"] span,
section[data-testid="stMain"] label,
section[data-testid="stMain"] h1,
section[data-testid="stMain"] h2,
section[data-testid="stMain"] h3 {
    color: #222222;
}

[data-testid="stChatMessage"] p {
    color: #222222 !important;
}

[data-testid="stChatInput"] textarea {
    color: #222222 !important;
}

.hero {
    background: linear-gradient(120deg, #1769d2, #6539c7);
    padding: 28px;
    border-radius: 16px;
    color: white !important;
    margin-bottom: 20px;
}

.hero h1, .hero p {
    color: white !important;
}
/* LIGHT THEME */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #f4f7fc !important;
    color: #172033 !important;
}

[data-testid="stMain"] {
    background-color: #f4f7fc !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #172033 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- NLP SETUP ----------------

tokenizer = RegexpTokenizer(r'\w+')
stemmer = PorterStemmer()


def preprocess(text):
    words = tokenizer.tokenize(text.lower())

    processed_words = [
        stemmer.stem(word)
        for word in words
    ]

    return " ".join(processed_words)


# ---------------- LOAD FAQ DATA ----------------

FAQ_FILE = Path(__file__).parent / "faqs.json"

try:
    with open(FAQ_FILE, "r", encoding="utf-8") as file:
        faq_data = json.load(file)

    if isinstance(faq_data, dict):
        faq_data = faq_data.get("faqs", [])

    if not isinstance(faq_data, list) or not faq_data:
        st.error("Your faqs.json file must contain a non-empty FAQ list.")
        st.stop()

except FileNotFoundError:
    st.error("faqs.json not found. Keep it in the same folder as app.py.")
    st.stop()

except json.JSONDecodeError:
    st.error("There is a JSON formatting error in faqs.json.")
    st.stop()


# ---------------- VALIDATE FAQ DATA ----------------

faqs = []

for item in faq_data:
    if isinstance(item, dict) and item.get("question") and item.get("answer"):
        faqs.append({
            "question": str(item["question"]),
            "answer": str(item["answer"]),
            "category": str(item.get("category", "General"))
        })

if not faqs:
    st.error("No valid questions and answers were found in faqs.json.")
    st.stop()


# ---------------- TF-IDF MODEL ----------------

questions = [faq["question"] for faq in faqs]

processed_questions = [
    preprocess(question)
    for question in questions
]

vectorizer = TfidfVectorizer()

question_vectors = vectorizer.fit_transform(processed_questions)


# ---------------- CHATBOT RESPONSE ----------------

def get_answer(user_question, selected_category):

    processed_input = preprocess(user_question)

    if not processed_input.strip():
        return "Please enter a valid question."

    input_vector = vectorizer.transform([processed_input])

    similarities = cosine_similarity(
        input_vector,
        question_vectors
    )[0]

    eligible_indices = [
        i for i, faq in enumerate(faqs)
        if selected_category == "All Categories"
        or faq["category"] == selected_category
    ]

    if not eligible_indices:
        return "No FAQs are available in this category."

    best_index = max(
        eligible_indices,
        key=lambda i: similarities[i]
    )

    best_score = similarities[best_index]

    if best_score < 0.15:
        return (
            "Sorry, I couldn't find a suitable answer. "
            "Please try asking another college-related question."
        )

    return faqs[best_index]["answer"]


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🎓 College AI Assistant</h1>
    <p>Your smart assistant for college information.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.title("🎓 College Assistant")
st.sidebar.write("Your college information hub.")

st.sidebar.divider()

st.sidebar.subheader("FAQ Categories")

categories = sorted(set(
    faq["category"] for faq in faqs
))

category_options = ["All Categories"] + categories

selected_category = st.sidebar.selectbox(
    "Choose a category",
    category_options
)

st.sidebar.divider()

st.sidebar.subheader("Quick Questions")

filtered_faqs = [
    faq for faq in faqs
    if selected_category == "All Categories"
    or faq["category"] == selected_category
]

quick_questions = [
    faq["question"] for faq in filtered_faqs
]

if quick_questions:

    selected_question = st.sidebar.selectbox(
        "Choose a question",
        ["Select a question"] + quick_questions
    )

    if st.sidebar.button("Ask Question", use_container_width=True):

        if selected_question != "Select a question":

            answer = get_answer(
                selected_question,
                selected_category
            )

            st.session_state.messages.append({
                "role": "user",
                "content": selected_question
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()

if st.sidebar.button("Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()


# ---------------- CHAT HISTORY ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------- DISPLAY CHAT ----------------

st.subheader("💬 Chat with your College Assistant")

st.write("Ask me anything about your college!")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# ---------------- USER INPUT ----------------

user_input = st.chat_input(
    "Ask your college-related question..."
)

if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    answer = get_answer(
        user_input,
        selected_category
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "College AI Assistant | CodeAlpha AI Internship | Task 2"
)