import streamlit as st
try:
    from anthropic import Anthropic
except Exception:
    Anthropic = None

st.set_page_config(page_title="AI Learning Buddy", page_icon="🌿", layout="centered")

# --- API client -------------------------------------------------------------
# Add your key in Streamlit Cloud under "Settings > Secrets" as:
# ANTHROPIC_API_KEY = "sk-ant-..."
if Anthropic is None:
    st.error(
        "Required package 'anthropic' is not installed. Please pip install anthropic and restart."
    )
    st.stop()

client = Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
MODEL = "claude-sonnet-5"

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
    st.session_state.history = []  # list of {"role": ..., "content": ...}
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""

st.title("🌿 AI Learning Buddy")
st.caption("Meet Sunny — pick a topic, choose an activity, and start learning.")

topic = st.text_input("What topic do you want to learn about?", value="Photosynthesis")
activity = st.radio("What would you like Sunny to do?", list(ACTIVITY_PROMPTS.keys()) + ["Answer a quiz question"])

# reset conversation if topic changes
if topic != st.session_state.last_topic:
    st.session_state.history = []
    st.session_state.last_topic = topic

user_answer = ""
if activity == "Answer a quiz question":
    user_answer = st.text_area("Type your answer to the last quiz question Sunny asked:")

go = st.button("Ask Sunny", type="primary")

if go and topic.strip():
    system_prompt = PERSONA_PROMPT.format(topic=topic)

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

    with st.spinner("Sunny is thinking..."):
        try:
            response = client.messages.create(
                model=MODEL,
                max_tokens=500,
                system=system_prompt,
                messages=st.session_state.history,
            )
            reply = response.content[0].text
        except Exception as e:
            st.error(f"API error: {e}")
            st.stop()

    st.session_state.history.append({"role": "assistant", "content": reply})

# --- Display conversation -----------------------------------------------------
for turn in st.session_state.history:
    if turn["role"] == "user":
        st.markdown(f"**You:** {turn['content']}")
    else:
        st.markdown(f"**🌞 Sunny:** {turn['content']}")

st.divider()
st.caption("Built for the AI Learning Buddy capstone project (Infosys Springboard).")
