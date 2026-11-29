"""Question bank and transparent scoring for the learning-profile assessment.

This is a reflective learning-preference tool, not a psychological or clinical test.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

LIKERT = {
    1: "1 · Not like me",
    2: "2 · A little like me",
    3: "3 · It depends",
    4: "4 · Mostly like me",
    5: "5 · Very much like me",
}

DIMENSIONS: dict[str, dict[str, str]] = {
    "structure": {
        "name": "Need for structure",
        "low": "You may prefer an open path, room to explore, and flexible milestones.",
        "middle": "A light plan with freedom to adapt may suit you best.",
        "high": "Clear steps, milestones, and an visible sense of progress may help you learn.",
    },
    "examples": {
        "name": "Examples ↔ principles",
        "low": "Starting with concrete examples and worked demonstrations may make new ideas click.",
        "middle": "A mix of examples and underlying explanations may work well.",
        "high": "Starting with the big idea, model, or principle may help you orient yourself.",
    },
    "pace": {
        "name": "Learning pace",
        "low": "You may benefit from shorter chunks, pauses, and time to consolidate.",
        "middle": "A moderate pace with occasional review may fit well.",
        "high": "You may enjoy moving quickly and seeing the broad landscape before revisiting details.",
    },
    "modality": {
        "name": "Preferred ways to engage",
        "low": "Reading and writing may be especially useful ways for you to work through ideas.",
        "middle": "You may benefit from varying how you engage with material.",
        "high": "Talking, sketching, demonstrations, or hands-on practice may be especially useful.",
    },
    "autonomy": {
        "name": "Autonomy and collaboration",
        "low": "Regular collaboration or a study partner may provide useful momentum.",
        "middle": "A blend of solo focus and check-ins may suit you.",
        "high": "Independent exploration and control over your approach may be important to you.",
    },
    "ambiguity": {
        "name": "Comfort with ambiguity",
        "low": "You may prefer definitions, context, and a clear first step before exploring.",
        "middle": "Some uncertainty is workable when you have a useful foothold.",
        "high": "Open questions and incomplete information may energize your exploration.",
    },
    "feedback": {
        "name": "Feedback and iteration",
        "low": "You may prefer time to think before sharing work or receiving critique.",
        "middle": "Occasional feedback at meaningful milestones may be most useful.",
        "high": "Frequent feedback and quick revision cycles may help you improve.",
    },
    "motivation": {
        "name": "Motivation and meaning",
        "low": "Small, visible wins may help maintain momentum on a long learning path.",
        "middle": "A balance of immediate progress and longer-term purpose may help.",
        "high": "Connecting concepts to a meaningful goal or real-world use may sustain your interest.",
    },
}

# Each item is a reflective prompt, not a normed or diagnostic measure.
SECTIONS: list[dict[str, Any]] = [
    {
        "id": "starting",
        "title": "How you like to begin",
        "intro": "Think about learning something unfamiliar, not only your favorite subject.",
        "questions": [
            ("s1", "structure", "I feel more confident when a new subject is broken into clear steps.", False),
            ("s2", "examples", "A worked example helps me understand an unfamiliar idea.", False),
            ("s3", "ambiguity", "I can begin exploring before I know exactly where the work will lead.", False),
            ("s4", "structure", "I like to know what a successful outcome looks like before I start.", False),
        ],
    },
    {
        "id": "understanding",
        "title": "How ideas become clear",
        "intro": "Consider what helps you connect details to the bigger picture.",
        "questions": [
            ("u1", "examples", "I prefer to understand the general principle before looking at individual cases.", True),
            ("u2", "modality", "Explaining an idea aloud helps me discover whether I understand it.", False),
            ("u3", "modality", "Writing notes or putting an idea into my own words helps it stick.", True),
            ("u4", "examples", "Comparing several examples helps me notice the rule they share.", False),
        ],
    },
    {
        "id": "attention",
        "title": "Focus, pace, and energy",
        "intro": "There are no right answers; answer for a typical learning day.",
        "questions": [
            ("a1", "pace", "I prefer to focus on one small piece before moving to the next.", True),
            ("a2", "pace", "I enjoy getting a quick overview before studying details.", False),
            ("a3", "structure", "A checklist or visible progress indicator helps me return to a task.", False),
            ("a4", "motivation", "A short task I can finish today helps me stay engaged.", True),
        ],
    },
    {
        "id": "practice",
        "title": "Practice and problem-solving",
        "intro": "Imagine you are building a skill where improvement takes repetition.",
        "questions": [
            ("p1", "feedback", "I would rather try a first attempt and learn from what happens.", False),
            ("p2", "feedback", "I prefer to get feedback while there is still time to revise.", False),
            ("p3", "autonomy", "I like to choose my own route when solving a problem.", False),
            ("p4", "examples", "Seeing a complete solution before trying a similar problem is reassuring.", False),
        ],
    },
    {
        "id": "uncertainty",
        "title": "Uncertainty and challenge",
        "intro": "Think about what happens when an explanation is incomplete or a task is difficult.",
        "questions": [
            ("c1", "ambiguity", "An open-ended question makes me curious, even without one clear answer.", False),
            ("c2", "ambiguity", "I want key terms and assumptions explained before tackling a hard question.", True),
            ("c3", "motivation", "I am willing to struggle with a difficult idea when I can see why it matters.", False),
            ("c4", "pace", "I like to revisit a difficult idea after taking a break from it.", True),
        ],
    },
    {
        "id": "people",
        "title": "People, feedback, and independence",
        "intro": "Your preferences may vary by subject, confidence, or the people involved.",
        "questions": [
            ("r1", "autonomy", "I make my best progress when I can work independently.", False),
            ("r2", "autonomy", "Talking through a problem with someone often moves my thinking forward.", True),
            ("r3", "feedback", "I can use direct critique as information rather than as a judgment of me.", False),
            ("r4", "feedback", "I prefer to reflect on my work privately before showing it to others.", True),
        ],
    },
    {
        "id": "transfer",
        "title": "Remembering and applying",
        "intro": "Consider how you recognize that learning is becoming useful beyond the lesson itself.",
        "questions": [
            ("t1", "modality", "I remember an idea better after drawing, demonstrating, or physically trying it.", False),
            ("t2", "examples", "I want to know how an idea applies to a concrete, real situation.", False),
            ("t3", "structure", "Review questions or spaced reminders help me retain what I learned.", False),
            ("t4", "motivation", "I learn more when a topic connects to a personal project or goal.", False),
        ],
    },
]


def score_answers(answers: dict[str, int]) -> dict[str, Any]:
    """Score answered items on 1–5 scales; reverse-key items are normalized.

    Missing answers are allowed so the UI can show partial progress. The profile
    never infers intelligence, diagnoses, or fixed learning types.
    """
    totals: dict[str, list[int]] = defaultdict(list)
    expected = {q[0] for section in SECTIONS for q in section["questions"]}
    for section in SECTIONS:
        for question_id, dimension, _text, reverse in section["questions"]:
            if question_id not in answers:
                continue
            value = answers[question_id]
            if isinstance(value, bool) or not isinstance(value, int) or value not in range(1, 6):
                raise ValueError(f"Answer for {question_id} must be an integer from 1 to 5")
            totals[dimension].append(6 - value if reverse else value)
    unknown = set(answers) - expected
    if unknown:
        raise ValueError(f"Unknown question IDs: {', '.join(sorted(unknown))}")

    dimensions: dict[str, dict[str, Any]] = {}
    for key, definition in DIMENSIONS.items():
        values = totals.get(key, [])
        average = round(sum(values) / len(values), 2) if values else None
        if average is None:
            interpretation = "Not enough answers yet"
        elif average < 2.5:
            interpretation = definition["low"]
        elif average > 3.5:
            interpretation = definition["high"]
        else:
            interpretation = definition["middle"]
        dimensions[key] = {
            "name": definition["name"],
            "score": average,
            "answered_items": len(values),
            "interpretation": interpretation,
        }
    return {
        "answered": len(answers),
        "total_questions": len(expected),
        "completion": round(len(answers) / len(expected) * 100),
        "dimensions": dimensions,
    }


def make_ai_prompt(profile: dict[str, Any]) -> str:
    """Create a portable, editable prompt from the learner's own responses."""
    lines = [
        "Create a flexible curriculum tailored to the learner profile below.",
        "Treat these as self-reported preferences and hypotheses, not diagnoses or fixed abilities.",
        "Ask clarifying questions when the field, goal, time budget, or prior knowledge is missing.",
        "Offer choices and explain why each learning activity fits; include alternatives where useful.",
        "Avoid assuming a single learning style. Encourage active retrieval, practice, feedback, and breaks.",
        "",
        f"Learning interests: {profile.get('interests') or 'Not provided'}",
        f"Goal or project: {profile.get('goal') or 'Not provided'}",
        f"Available time: {profile.get('time_budget') or 'Not provided'}",
        "",
        "Learner preferences (1 = lower end of the described scale, 5 = higher end):",
    ]
    for dimension in profile.get("assessment", {}).get("dimensions", {}).values():
        score = dimension.get("score")
        score_text = f"{score}/5" if score is not None else "not enough responses"
        lines.append(f"- {dimension['name']}: {score_text}. {dimension['interpretation']}")
    reflection = profile.get("reflection", "").strip()
    if reflection:
        lines.extend(["", f"Learner's own notes: {reflection}"])
    lines.extend([
        "",
        "Please produce: (1) a concise learner-centered rationale, (2) a modular curriculum with",
        "small milestones, (3) varied activities and practice, (4) review and feedback checkpoints,",
        "(5) options to speed up, slow down, or change approach, and (6) a way to revise the plan",
        "based on what the learner finds effective. Do not present this profile as a clinical or",
        "scientific assessment.",
    ])
    return "\n".join(lines)


def build_profile(
    answers: dict[str, int], *, interests: str = "", goal: str = "",
    time_budget: str = "", reflection: str = "",
) -> dict[str, Any]:
    """Build the downloadable learner profile."""
    return {
        "profile_version": 1,
        "assessment_note": "Reflective self-report, not a validated psychological or clinical test.",
        "interests": interests.strip(),
        "goal": goal.strip(),
        "time_budget": time_budget.strip(),
        "reflection": reflection.strip(),
        "assessment": score_answers(answers),
    }
