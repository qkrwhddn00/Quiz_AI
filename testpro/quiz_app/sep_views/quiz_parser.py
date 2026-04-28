import re


ANSWER_PATTERN = r"(?:정답|Answer)\s*:\s*"
EXPLANATION_PATTERN = r"(?:해설|Explanation)\s*"
QUESTION_BLOCK_PATTERN = r"(\d+)\.\s*(.+?)(?=(?:\n\d+\.\s)|\Z)"


def parse_quiz_to_dict(quiz_text, question_type):
    quiz_dict = {}
    questions = re.findall(QUESTION_BLOCK_PATTERN, quiz_text, re.S)

    if question_type == "MCQ":
        choice_pattern = r"([a-dA-D])\)\s*(.*?)(?=(?:\s*[a-dA-D]\)|\s*(?:정답|Answer)\s*:|$))"
        correct_answer_pattern = ANSWER_PATTERN + r"([a-dA-D])"
        explanation_pattern = EXPLANATION_PATTERN + r"(.+)"

        for idx_str, full_text in questions:
            correct_answer_match = re.search(correct_answer_pattern, full_text)
            explanation_match = re.search(explanation_pattern, full_text, re.S)

            correct_answer = (
                correct_answer_match.group(1).lower().strip()
                if correct_answer_match
                else "오류"
            )
            explanation = explanation_match.group(1).strip() if explanation_match else ""

            clean_text = full_text.replace("\r", " ").replace("\n", " ")
            choices = re.findall(choice_pattern, clean_text, re.S)
            choices_dict = {
                key.lower(): value.strip()
                for key, value in choices
                if value.strip()
            }

            question_text = re.split(r"[a-dA-D]\)", full_text)[0]
            question_text = re.split(r"(?:정답|Answer)\s*:|(?:해설|Explanation)\s*", question_text)[0].strip()

            quiz_dict[idx_str] = {
                "question": question_text,
                "choices": choices_dict,
                "correct_answer": correct_answer,
                "explanation": explanation,
            }

    elif question_type == "OX":
        correct_answer_pattern = ANSWER_PATTERN + r"([OX])"
        explanation_pattern = EXPLANATION_PATTERN + r"(.+)"

        for idx_str, full_text in questions:
            correct_answer_match = re.search(correct_answer_pattern, full_text)
            explanation_match = re.search(explanation_pattern, full_text, re.S)

            correct_answer = correct_answer_match.group(1).strip() if correct_answer_match else "오류"
            explanation = explanation_match.group(1).strip() if explanation_match else ""
            question_text = re.split(r"(?:정답|Answer)\s*:|(?:해설|Explanation)\s*", full_text)[0].strip()

            quiz_dict[idx_str] = {
                "question": question_text,
                "correct_answer": correct_answer,
                "explanation": explanation,
            }

    elif question_type == "Short":
        correct_answer_pattern = ANSWER_PATTERN + r"(.+)"
        explanation_pattern = EXPLANATION_PATTERN + r"(.+)"

        for idx_str, full_text in questions:
            correct_answer_match = re.search(correct_answer_pattern, full_text)
            explanation_match = re.search(explanation_pattern, full_text, re.S)

            correct_answer = correct_answer_match.group(1).strip() if correct_answer_match else "오류"
            explanation = explanation_match.group(1).strip() if explanation_match else ""
            question_text = re.split(r"(?:정답|Answer)\s*:|(?:해설|Explanation)\s*", full_text)[0].strip()

            quiz_dict[idx_str] = {
                "question": question_text,
                "correct_answer": correct_answer,
                "explanation": explanation,
            }

    return quiz_dict


def parse_explanation_to_dict(explanation_text):
    explanation_dict = {}
    explanation_pattern = r"(?:해설|Explanation)\s*(\d+)\.\s*(.+?)(?=\n(?:해설|Explanation)\s*\d+\.|\Z)"
    explanations = re.findall(explanation_pattern, explanation_text, re.S)
    for idx, content in explanations:
        explanation_dict[idx] = content.strip()
    return explanation_dict
