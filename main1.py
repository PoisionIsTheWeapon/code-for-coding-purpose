from hf import generate_response
from groq import generate_response
import io, time
import streamlit as st

SYSTEM_PROMPT = """You are an AI Teaching Assistant.
- Explain clearly and accurately
- Break down complex ideas
- Provide examples when helpful
- Adjust explanation based on difficulty level
"""

def ai_generate(question, level, concise, temperature=0.3):
    level_map = {
        "Beginner": "Explain in very simple terms.",
        "Intermediate": "Explain clearly with examples.",
        "Advanced": "Provide deep, detailed explanation."
    }

    style = "Give a concise answer." if concise else "Give a detailed explanation."

    prompt = f"{SYSTEM_PROMPT}\n{level_map[level]}\n{style}\n\nQuestion: {question}"

    try:
        return generate_response(prompt, temperature=temperature)
    except Exception as e:
        return f"❌ Error: {str(e)}"

def export_bytes(history):
    text = "\n\n".join(
        [f"Q{i}: {h['question']}\nLevel: {h['level']}\nA{i}: {h['answer']}"
         for i, h in enumerate(history, 1)]
    )
    return io.BytesIO(text.encode("utf-8"))

def setup_ui():
    st.set_page_config(page_title="🤖 AI Teaching Assistant", layout="centered")

    st.markdown("""
    <style>
    .stTextInput input {font-size:16px;}
    .block {padding:10px;border-radius:10px;background:#f7fbff;}
    </style>
    """, unsafe_allow_html=True)

    st.title("🤖 AI Teaching Assistant")
    st.write("Ask questions and get clear, structured explanations.")

    st.session_state.setdefault("history", [])

    col1, col2 = st.columns([1, 2])

    with col1:
        if st.button("🧹 Clear"):
            st.session_state.history = []
            st.rerun()

    with col2:
        if st.session_state.history:
            st.download_button(
                "📤 Export",
                export_bytes(st.session_state.history),
                "AI_Assistant_History.txt",
                "text/plain"
            )

    with st.form("ask_form", clear_on_submit=True):
        q = st.text_input("💬 Enter your question:")

        c1, c2 = st.columns([2, 1])
        level = c1.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
        concise = c2.checkbox("Concise", value=False)

        ask = st.form_submit_button("Ask")

        if ask:
            if not q.strip():
                st.warning("⚠️ Please enter a question.")
            else:
                with st.spinner("Thinking..."):
                    start = time.time()
                    ans = ai_generate(q.strip(), level, concise)
                    elapsed = round(time.time() - start, 2)

                st.session_state.history.insert(0, {
                    "question": q.strip(),
                    "answer": ans,
                    "level": level
                })

                st.success(f"✅ Answer generated in {elapsed}s")
                st.rerun()

    if not st.session_state.history:
        return

    st.markdown("### 📜 Conversation History")

    for i, h in enumerate(st.session_state.history, 1):
        with st.expander(f"Q{i}: {h['question']} ({h['level']})"):

            st.markdown(h["answer"])

            colA, colB = st.columns([1, 1])

            with colA:
                st.code(h["answer"], language="markdown")

            with colB:
                if st.button(f"🔁 Regenerate {i}"):
                    with st.spinner("Regenerating..."):
                        new_ans = ai_generate(h["question"], h["level"], False)
                    st.session_state.history[i-1]["answer"] = new_ans
                    st.rerun()

def main():
    setup_ui()

if __name__ == "__main__":
    main()