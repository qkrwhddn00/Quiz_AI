import re

def parse_quiz_to_dict(quiz_text, question_type):
    quiz_dict = {}
    question_pattern = r"(\d+)\.\s*(.+?)(?=(?:\n\d+\.\s)|\Z)"

    # ----------------------------------------------------------------------
    # 📘 Multiple Choice (객관식)
    # ----------------------------------------------------------------------
    if question_type == "MCQ":
        choice_pattern = r"([a-d])\)\s*(.*?)(?=(?:\s*[a-d]\)|\s*정답:|$))"
        correct_answer_pattern = r"정답:\s*([a-dA-D])"
        explanation_pattern = r"해설:\s*(.+)"

        questions = re.findall(question_pattern, quiz_text, re.S)

        for idx_str, full_text in questions:
            # 1️⃣ 정답
            correct_answer_match = re.search(correct_answer_pattern, full_text)
            correct_answer = correct_answer_match.group(1).lower().strip() if correct_answer_match else "오류"

            # 2️⃣ 해설
            explanation_match = re.search(explanation_pattern, full_text)
            explanation = explanation_match.group(1).strip() if explanation_match else ""

            # 3️⃣ 보기
            clean_text = full_text.replace("\n", " ").replace("\r", " ")
            choices = re.findall(choice_pattern, clean_text, re.S)
            choices_dict = {}
            for c in choices:
                key, val = c[0].lower(), c[1].strip()
                if val:
                    choices_dict[key] = val

            # 4️⃣ 누락 보정
            if correct_answer not in choices_dict:
                fix_pattern = rf"{correct_answer}\)\s*(.*?)\s*(?:정답:|$)"
                fix_match = re.search(fix_pattern, clean_text, re.S)
                if fix_match:
                    choices_dict[correct_answer] = fix_match.group(1).strip()

            # 5️⃣ 문제 문장 추출
            question_line = re.split(r"[a-d]\)", full_text)[0].strip()
            question_text = question_line.split("정답:")[0].split("해설:")[0].strip()

            # 6️⃣ 저장
            quiz_dict[idx_str] = {
                "question": question_text,
                "choices": choices_dict,
                "correct_answer": correct_answer,
                "explanation": explanation
            }

    # ----------------------------------------------------------------------
    # 📘 True/False (O/X)
    # ----------------------------------------------------------------------
    elif question_type == "OX":
        correct_answer_pattern = r"정답:\s*(O|X)"
        explanation_pattern = r"해설:\s*(.+)"
        questions = re.findall(question_pattern, quiz_text, re.S)

        for idx, question_text in questions:
            correct_answer_match = re.search(correct_answer_pattern, question_text)
            explanation_match = re.search(explanation_pattern, question_text)

            correct_answer = correct_answer_match.group(1) if correct_answer_match else "오류"
            explanation = explanation_match.group(1).strip() if explanation_match else ""

            # ✅ 정답 또는 해설 앞까지만 문제 본문으로 추출 (수정 완료)
            clean_question = re.split(r"정답:|해설:", question_text)[0].strip()

            quiz_dict[idx] = {
                "question": clean_question,
                "correct_answer": correct_answer,
                "explanation": explanation
            }

    # ----------------------------------------------------------------------
    # 📘 Short Answer (단답형)
    # ----------------------------------------------------------------------
    elif question_type == "Short":
        correct_answer_pattern = r"정답:\s*(.+)"
        explanation_pattern = r"해설:\s*(.+)"
        questions = re.findall(question_pattern, quiz_text, re.S)

        for idx, question_text in questions:
            correct_answer_match = re.search(correct_answer_pattern, question_text)
            explanation_match = re.search(explanation_pattern, question_text)

            correct_answer = correct_answer_match.group(1).strip() if correct_answer_match else "오류"
            explanation = explanation_match.group(1).strip() if explanation_match else ""

            # ✅ 문제 본문은 정답/해설 이전까지만
            clean_question = re.split(r"정답:|해설:", question_text)[0].strip()

            quiz_dict[idx] = {
                "question": clean_question,
                "correct_answer": correct_answer,
                "explanation": explanation
            }

    return quiz_dict


# ----------------------------------------------------------------------
# ✨ 해설 파싱 함수 (문제 번호별로 해설 매칭)
# ----------------------------------------------------------------------
def parse_explanation_to_dict(explanation_text):
    explanation_dict = {}
    explanation_pattern = r"해설\s*(\d+)\.\s*(.+?)(?=\n해설\s*\d+\.|\Z)"
    explanations = re.findall(explanation_pattern, explanation_text, re.S)
    for idx, content in explanations:
        explanation_dict[idx] = content.strip()
    return explanation_dict
