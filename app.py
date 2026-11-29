from __future__ import annotations

import json
from datetime import datetime, timezone

import streamlit as st

from learner_profile import DIMENSIONS, LIKERT, SECTIONS, build_profile, make_ai_prompt

st.set_page_config(
    page_title="How I Learn · Wizekin",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --ink:#182820; --muted:#66756c; --green:#245c45; --mint:#e8f2eb; --line:#e4e9e4; --paper:#fbfcfa; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:var(--paper); color:var(--ink); }
.block-container { max-width:1100px; padding-top:2.4rem; padding-bottom:4rem; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--ink); letter-spacing:-.035em; }
h1 { font-size:clamp(2.2rem,5vw,3.8rem) !important; line-height:1.04 !important; }
[data-testid="stSidebar"] { background:#f1f5f0; border-right:1px solid var(--line); }
[data-testid="stSidebar"] .block-container { padding-top:2rem; }
.eyebrow { color:var(--green); text-transform:uppercase; font-weight:700; letter-spacing:.13em; font-size:.75rem; }
.hero { background:linear-gradient(120deg,#edf5ed,#f8f5e9); padding:2.2rem 2.4rem; border:1px solid #e4ecdf; border-radius:24px; margin:1.1rem 0 1.8rem; }
.hero p { max-width:720px; color:#526258; font-size:1.08rem; line-height:1.7; }
.card { background:white; border:1px solid var(--line); border-radius:18px; padding:1.2rem 1.4rem; margin:.6rem 0; }
.small-note { color:var(--muted); font-size:.88rem; line-height:1.6; }
div.stButton > button[kind="primary"] { background:var(--green); border-color:var(--green); border-radius:10px; padding:.55rem 1.1rem; }
hr { border-color:var(--line); }
</style>
""", unsafe_allow_html=True)

if "answers" not in st.session_state:
    st.session_state.answers = {}
if "saved_sections" not in st.session_state:
    st.session_state.saved_sections = set()

with st.sidebar:
    st.markdown("## ✳️ Wizekin")
    st.caption("A thoughtful starting point for learning that fits you.")
    st.divider()
    st.markdown("### Your assessment")
    section_titles = [section["title"] for section in SECTIONS]
    selected_title = st.radio("Choose a section", section_titles, label_visibility="collapsed")
    selected_section = next(section for section in SECTIONS if section["title"] == selected_title)
    answered = len(st.session_state.answers)
    total = sum(len(section["questions"]) for section in SECTIONS)
    st.progress(answered / total, text=f"{answered} of {total} responses")
    st.markdown("---")
    if st.button("Start over", use_container_width=True):
        st.session_state.answers = {}
        st.session_state.saved_sections = set()
        st.session_state.pop("profile", None)
        for section in SECTIONS:
            for question_id, *_ in section["questions"]:
                st.session_state.pop(f"q_{question_id}", None)
        st.rerun()
    st.caption("Your answers stay in this browser session. They are not sent to an AI service.")

st.markdown('<div class="eyebrow">A personal learning map</div>', unsafe_allow_html=True)
st.title("How do you learn best?")
st.markdown("""
<div class="hero"><p>This guided reflection helps you describe the conditions, approaches, and motivations that tend to support your learning. Your answers become an editable learner profile and a prompt you can take to an AI assistant to help shape a curriculum.</p><p><strong>No scores of intelligence. No labels.</strong> This is a practical self-reflection tool—not a validated psychological test or diagnosis.</p></div>
""", unsafe_allow_html=True)

with st.expander("How to get useful results", expanded=False):
    st.markdown("""
- Answer for what usually works, not what you think is the ideal answer.
- There are no right or wrong responses. Your preferences can change with the subject or situation.
- The profile is a set of hypotheses for you and an AI to test—not a fixed learning type.
- For a useful curriculum, also tell the AI what you want to learn, why, and how much time you have.
""")

st.subheader(selected_section["title"])
st.write(selected_section["intro"])
for number, (question_id, _dimension, question, _reverse) in enumerate(selected_section["questions"], 1):
    st.markdown(f"**{number}. {question}**")
    st.radio(
        f"Response for question {question_id}",
        options=list(LIKERT),
        format_func=lambda value: LIKERT[value],
        key=f"q_{question_id}",
        index=None,
        horizontal=True,
        label_visibility="collapsed",
    )

if st.button("Save this section", type="primary"):
    unanswered = []
    for question_id, *_ in selected_section["questions"]:
        value = st.session_state.get(f"q_{question_id}")
        if value is None:
            unanswered.append(question_id)
        else:
            st.session_state.answers[question_id] = value
    if unanswered:
        st.warning("Answer each question in this section before saving. Your selections are still here.")
    else:
        st.session_state.saved_sections.add(selected_section["id"])
        st.success("Section saved. Pick another section in the sidebar, or continue to your profile below.")

if st.session_state.saved_sections:
    st.caption("Saved sections: " + " · ".join(
        section["title"] for section in SECTIONS if section["id"] in st.session_state.saved_sections
    ))

st.divider()
st.subheader("Make your profile useful")
st.write("Add a little context so the curriculum prompt is about your goals, not just your preferences.")
left, right = st.columns(2)
with left:
    interests = st.text_input("What subjects or fields interest you?", placeholder="e.g. ecology, music theory, machine learning")
    goal = st.text_input("What would you like to be able to do?", placeholder="e.g. build a small project or understand the foundations")
with right:
    time_budget = st.text_input("How much time can you study?", placeholder="e.g. 3 hours a week for 8 weeks")
    reflection = st.text_area("Anything else an AI tutor should know?", placeholder="What has or hasn't worked for you before? Any constraints or accessibility needs?", height=100)

if st.button("Build my learner profile", type="primary", key="build_profile"):
    if len(st.session_state.answers) < total:
        st.warning(f"Complete and save all sections first. You have saved {len(st.session_state.answers)} of {total} responses.")
    else:
        st.session_state.profile = build_profile(
            st.session_state.answers,
            interests=interests,
            goal=goal,
            time_budget=time_budget,
            reflection=reflection,
        )

profile = st.session_state.get("profile")
if profile:
    st.divider()
    st.markdown('<div class="eyebrow">Your results</div>', unsafe_allow_html=True)
    st.header("A profile to learn from—not a box to fit into")
    st.caption("Scores summarize your responses on each reflection scale. Use the descriptions as ideas to test, not rules.")
    dimensions = profile["assessment"]["dimensions"]
    for row_start in range(0, len(dimensions), 2):
        cols = st.columns(2)
        for col, item in zip(cols, list(dimensions.values())[row_start:row_start + 2]):
            with col:
                score = item["score"]
                st.markdown(f'<div class="card"><strong>{item["name"]}</strong><br><span class="small-note">{("Not enough answers" if score is None else f"{score} / 5 · {item["answered_items"]} prompts")}</span><p>{item["interpretation"]}</p></div>', unsafe_allow_html=True)
    st.subheader("Curriculum prompt")
    st.write("Copy this prompt into the AI assistant you choose. Review and edit the profile before sharing it.")
    prompt = make_ai_prompt(profile)
    st.text_area("Editable prompt", value=prompt, height=300)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    st.download_button(
        "Download learner profile (JSON)",
        data=json.dumps(profile, indent=2, ensure_ascii=False),
        file_name=f"learner-profile-{timestamp}.json",
        mime="application/json",
    )
    st.download_button(
        "Download curriculum prompt (TXT)",
        data=prompt,
        file_name="curriculum-prompt.txt",
        mime="text/plain",
    )
    st.info("Your profile is created in this session only. Download it if you want to keep it; closing or refreshing the session may clear it.")
