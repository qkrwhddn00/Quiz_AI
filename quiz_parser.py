import re

def parse_quiz_to_dict(quiz_text, question_type):
    quiz_dict = {}
    question_pattern = r"(\d+)\.\s*(.+?)(?=(?:\n\d+\.\s)|\Z)"

    if question_type == "MCQ":
        # 보기 패턴: a) b) c) d) 를 정확히 분리
        choice_pattern = r"([a-d])\)\s*(.*?)(?=(?:\s*[a-d]\)|\s*정답:|$))"
        correct_answer_pattern = r"정답:\s*([a-dA-D])"

        questions = re.findall(question_pattern, quiz_text, re.S)

        for idx_str, full_text in questions:
            # 1️⃣ 정답 추출
            correct_answer_match = re.search(correct_answer_pattern, full_text)
            correct_answer = correct_answer_match.group(1).lower().strip() if correct_answer_match else "오류"

            # 2️⃣ 보기 추출
            # 줄바꿈을 공백으로 변환해 한 줄로 만들어도 보기가 깨지지 않게 처리
            clean_text = full_text.replace("\n", " ").replace("\r", " ")
            choices = re.findall(choice_pattern, clean_text, re.S)
            choices_dict = {}

            for c in choices:
                key = c[0].lower()
                val = c[1].strip()
                if val:
                    choices_dict[key] = val

            # 3️⃣ 정답 보기가 누락된 경우 보정
            if correct_answer not in choices_dict:
                fix_pattern = rf"{correct_answer}\)\s*(.*?)\s*(?:정답:|$)"
                fix_match = re.search(fix_pattern, clean_text, re.S)
                if fix_match:
                    choices_dict[correct_answer] = fix_match.group(1).strip()

            # 4️⃣ 문제 문장 추출
            question_line = re.split(r"[a-d]\)", full_text)[0].strip()
            question_text = question_line.split("정답:")[0].strip()

            # 5️⃣ 결과 저장
            quiz_dict[idx_str] = {
                "question": question_text,
                "choices": choices_dict,
                "correct_answer": correct_answer
            }

            print(f"🎯 {idx_str}번 보기:", choices_dict)

    elif question_type == "OX":
        correct_answer_pattern = r"정답:\s*(O|X)"
        questions = re.findall(question_pattern, quiz_text, re.S)
        for idx, question_text in questions:
            correct_answer_match = re.search(correct_answer_pattern, question_text)
            correct_answer = correct_answer_match.group(1) if correct_answer_match else "오류"
            quiz_dict[idx] = {
                "question": question_text.strip().split("\n")[0].strip(),
                "correct_answer": correct_answer
            }

    elif question_type == "Short":
        correct_answer_pattern = r"정답:\s*(.+)"
        questions = re.findall(question_pattern, quiz_text, re.S)
        for idx, question_text in questions:
            correct_answer_match = re.search(correct_answer_pattern, question_text)
            correct_answer = correct_answer_match.group(1).strip() if correct_answer_match else "오류"
            quiz_dict[idx] = {
                "question": question_text.strip().split("\n")[0].strip(),
                "correct_answer": correct_answer
            }

    return quiz_dict


# ✨ 해설 파싱 함수 (문제와 동일 번호로 해설 연결)
def parse_explanation_to_dict(explanation_text):
    explanation_dict = {}
    explanation_pattern = r"해설\s*(\d+)\.\s*(.+?)(?=\n해설\s*\d+\.|\Z)"
    explanations = re.findall(explanation_pattern, explanation_text, re.S)
    for idx, content in explanations:
        explanation_dict[idx] = content.strip()
    return explanation_dict
