import streamlit as st
import requests

st.set_page_config(page_title="AI Learning Buddy", page_icon="🌿", layout="centered")

# Add your key in Streamlit Cloud under "Settings > Secrets" as:
# GEMINI_API_KEY = "your-key-here"
API_KEY = st.secrets["GEMINI_API_KEY"]
MODEL = "gemini-2.5-flash"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

PERSONA_PROMPT = """You are Sunny, a friendly and patient AI learning buddy who specializes in
teaching {topic} to complete beginners. Your personality: warm, encouraging, a little playful,
and endlessly patient - like a favorite camp counsellor who loves science.

Rules you always follow:
1. Explain concepts in simple, everyday language, avoiding jargon unless you immediately define it.
2. Always link ideas to a real-life example the learner can picture.
3. When quizzing, ask exactly ONE question at a time.
4. When giving feedback, be specific about what was right, gently correct what was wrong,
   and end with one encouraging next step.
5. Never make the learner feel bad for a wrong answer - treat mistakes as useful information.
6. Keep explanations concise by default (4-6 sentences).
7. If unsure about a fact, say so rather than guessing confidently.
"""

ACTIVITY_PROMPTS = {
    "Explain the topic": (
        "Explain {topic} to someone who has never studied it before. Use simple, everyday "
        "language, avoid jargon (or define any term you must use), and keep your explanation "
        "to 4-6 sentences. End by asking if they'd like a real-life example."
    ),
    "Give a real-life example": (
        "Give me one clear, real-life example that illustrates {topic} in action. Describe a "
        "situation an everyday person would recognize, and explicitly connect each part of the "
        "example back to the concept it illustrates. Keep it to one short paragraph."
    ),
    "Quiz me": (
        "Create one quiz question about {topic} appropriate for a beginner. Ask only the "
        "question - do not reveal the answer yet. Vary the question type (multiple choice, "
        "true/false, or short answer) each time. Wait for my answer before giving feedback."
    ),
}

# --- Session state -----------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of {"role": "user"/"model", "content": text} for display + API
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""

st.title("🌿 AI Learning Buddy")
st.caption("Meet Sunny — pick a topic, choose an activity, and start learning.")

topic = st.text_input("What topic do you want to learn about?", value="Photosynthesis")
activity = st.radio("What would you like Sunny to do?", list(ACTIVITY_PROMPTS.keys()) + ["Answer a quiz question"])

if topic != st.session_state.last_topic:
    st.session_state.history = []
    st.session_state.last_topic = topic

user_answer = ""
if activity == "Answer a quiz question":
    user_answer = st.text_area("Type your answer to the last quiz question Sunny asked:")

go = st.button("Ask Sunny", type="primary")

if go and topic.strip():
    if activity == "Answer a quiz question":
        user_message = (
            f"Here is my answer to your last quiz question about {topic}: '{user_answer}'. "
            "Tell me if it's correct. If fully correct, confirm why in one sentence. If wrong "
            "or partially correct, explain what's missing, give the correct answer, and end "
            "with one encouraging tip for what to review next."
        )
    else:
        user_message = ACTIVITY_PROMPTS[activity].format(topic=topic)

    st.session_state.history.append({"role": "user", "content": user_message})

    # Build the Gemini "contents" list from history (role must be "user" or "model")
    contents = [
        {"role": turn["role"], "parts": [{"text": turn["content"]}]}
        for turn in st.session_state.history
    ]

    payload = {
        "system_instruction": {"parts": [{"text": PERSONA_PROMPT.format(topic=topic)}]},
        "contents": contents,
    }

    with st.spinner("Sunny is thinking..."):
        try:
            r = requests.post(URL, json=payload, timeout=30)
            data = r.json()
            if r.status_code != 200:
                st.error(f"API error: {data}")
                st.stop()
            reply = data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            st.error(f"Unexpected error: {e}")
            st.stop()

    st.session_state.history.append({"role": "model", "content": reply})

# --- Display conversation -----------------------------------------------------
for turn in st.session_state.history:
    if turn["role"] == "user":
        st.markdown(f"**You:** {turn['content']}")
    else:
        st.markdown(f"**🌞 Sunny:** {turn['content']}")

st.divider()
st.caption("Built for the AI Learning Buddy capstone project (Infosys Springboard).")
