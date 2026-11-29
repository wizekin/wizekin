# Wizekin · How I Learn

A small, privacy-conscious Streamlit app for reflecting on how you approach learning, then turning those reflections into a learner profile and an editable curriculum-planning prompt.

## Run locally

Requires Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. The assessment has seven sections and 28 reflection prompts. Answer and save each section, add your interests and goal, then build your profile. You can download the result as JSON or the AI prompt as plain text.

## What's included

- Guided reflection across structure, examples and principles, pace, ways of engaging, autonomy, ambiguity, feedback, and motivation.
- Clear progress, section-by-section saving, profile interpretations, and a curriculum prompt tailored to goals and available time.
- JSON and text downloads; no account or model API key is required.
- Transparent scoring with reverse-keyed questions and automated tests.

## Privacy and limitations

Answers live in Streamlit's session state while you use the app. This app does not intentionally send answers to an AI provider or save them to a database. As with any hosted web app, the hosting provider may process technical request/session data; use the local version for the most control. Downloaded files are under your control.

This is an informal self-reflection tool, **not** a validated psychometric instrument, clinical assessment, intelligence test, or diagnosis. It does not identify a fixed “learning style.” Scores are summaries of responses to prompts written for this app. Preferences can vary by context, and effective learning often involves a mix of explanation, examples, retrieval, practice, feedback, and rest. Treat the results as hypotheses to test and revise.

## Run tests

```bash
pytest -q
```

## Project files

- `app.py` — Streamlit interface and downloads.
- `learner_profile.py` — question bank, scoring, profile builder, and curriculum prompt.
- `tests/test_learner_profile.py` — tests for coverage, scoring, validation, and prompt generation.
