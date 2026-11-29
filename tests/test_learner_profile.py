import pytest

from learner_profile import DIMENSIONS, SECTIONS, build_profile, make_ai_prompt, score_answers


def all_ids():
    return [question[0] for section in SECTIONS for question in section["questions"]]


def test_question_bank_has_unique_ids_and_covers_each_dimension():
    ids = all_ids()
    assert len(ids) == len(set(ids))
    covered = {question[1] for section in SECTIONS for question in section["questions"]}
    assert covered == set(DIMENSIONS)
    assert len(ids) >= 24


def test_complete_answers_produce_bounded_scores_and_full_completion():
    result = score_answers({question_id: 4 for question_id in all_ids()})
    assert result["completion"] == 100
    assert result["answered"] == result["total_questions"]
    assert set(result["dimensions"]) == set(DIMENSIONS)
    assert all(1 <= item["score"] <= 5 for item in result["dimensions"].values())


def test_reverse_scoring_normalizes_opposite_worded_questions():
    reverse_item = next(
        question[0]
        for section in SECTIONS
        for question in section["questions"]
        if question[3]
    )
    result = score_answers({reverse_item: 1})
    source = next(
        question for section in SECTIONS for question in section["questions"]
        if question[0] == reverse_item
    )
    assert result["dimensions"][source[1]]["score"] == 5


def test_partial_answers_are_supported_and_missing_dimensions_are_clear():
    result = score_answers({all_ids()[0]: 3})
    assert result["answered"] == 1
    assert result["completion"] < 100
    assert sum(item["score"] is None for item in result["dimensions"].values()) >= 1


@pytest.mark.parametrize("value", [0, 6, "3", True, 2.5])
def test_invalid_answer_values_are_rejected(value):
    with pytest.raises(ValueError):
        score_answers({all_ids()[0]: value})


def test_unknown_question_ids_are_rejected():
    with pytest.raises(ValueError, match="Unknown question"):
        score_answers({"not-a-question": 3})


def test_profile_trims_context_and_contains_caveat():
    profile = build_profile({all_ids()[0]: 3}, interests="  biology  ", goal=" build a model ")
    assert profile["interests"] == "biology"
    assert profile["goal"] == "build a model"
    assert "not a validated" in profile["assessment_note"]


def test_prompt_includes_context_dimensions_and_non_diagnostic_guidance():
    profile = build_profile(
        {question_id: 4 for question_id in all_ids()},
        interests="climate science",
        goal="understand climate models",
        time_budget="4 hours a week",
        reflection="I like projects.",
    )
    prompt = make_ai_prompt(profile)
    assert "climate science" in prompt
    assert "understand climate models" in prompt
    assert "4 hours a week" in prompt
    assert "I like projects." in prompt
    assert "not diagnoses" in prompt
    assert "modular curriculum" in prompt
