# AI-Learning-Buddy---Infosys-Capstone-Project
AI Learning Buddy capstone project — Streamlit app
# AI Learning Buddy 🌿

A simple AI-powered learning buddy built for the Infosys Springboard capstone project.

Sunny is a friendly AI tutor that can:
- Explain a topic in simple language
- Give a real-life example
- Quiz the learner on the topic
- Give feedback on the learner's quiz answers

## Try it live
https://ai-learning-buddy---infosys-capstone-project-acraztsoxpbtwfdhq.streamlit.app/

## Tech
- Python
- Streamlit (frontend)
- Google Gemini API (the AI backend, called directly via REST requests)

## Run it locally
1. Clone this repo
2. `pip install -r requirements.txt`
3. Get a free API key at [aistudio.google.com](https://aistudio.google.com) (no credit card required)
4. Create a file at `.streamlit/secrets.toml` in the project folder with:
```toml
   GEMINI_API_KEY = "your-key-here"
```
5. Run the app:
