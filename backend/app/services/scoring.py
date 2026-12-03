XP_PER_CORRECT = {"easy": 10, "medium": 20, "hard": 30}
PERFECT_BONUS = 50


def score_answers(questions: dict, answers: list) -> dict:
    graded = []
    correct = 0
    xp = 0
    for a in answers:
        q = questions[a.question_id]
        ok = a.selected_index is not None and a.selected_index == q.correct_index
        if ok:
            correct += 1
            xp += XP_PER_CORRECT.get(q.difficulty, 10)
        graded.append((q, a.selected_index, ok))
    total = len(answers)
    if total and correct == total:
        xp += PERFECT_BONUS
    percentage = round(correct * 100 / total) if total else 0
    return {"graded": graded, "correct": correct, "total": total, "percentage": percentage, "xp": xp}