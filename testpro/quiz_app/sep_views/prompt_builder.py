import os

import openai


client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


SYSTEM_PROMPT = """
You are a professional quiz creator.
Generate exactly 10 quiz questions in Korean from the provided text.

Rules:
- Questions must be grounded only in the provided text.
- Prefer reasoning and understanding over simple memorization.
- Do not include any conversational text.
- Do not include explanations in the quiz output.
- Follow the requested output format exactly.
"""


EXPLANATION_SYSTEM_PROMPT = """
You are a professional academic assessor.
Write explanations in Korean for the supplied quiz questions and answers.

Rules:
- Generate exactly 10 explanations when 10 questions are provided.
- Start each explanation with the format "해설 N.".
- Do not include any extra introduction or closing text.
"""


def generate_quiz_with_gpt(text, question_type):
    if question_type == "MCQ":
        prompt = f"""
다음 글을 바탕으로 한국어 객관식 문제 10개를 만들어 주세요.

[출력 형식]
1. 문제
a) 선택지
b) 선택지
c) 선택지
d) 선택지
정답: a

- 반드시 1번부터 10번까지 생성하세요.
- 각 문항은 보기 4개를 포함해야 합니다.
- 정답 표기는 반드시 "정답: a" 형식만 사용하세요.

[지문]
{text}
"""
    elif question_type == "Short":
        prompt = f"""
다음 글을 바탕으로 한국어 단답형 문제 10개를 만들어 주세요.

[출력 형식]
1. 문제
정답: 답

- 반드시 1번부터 10번까지 생성하세요.
- 정답은 짧은 단어 또는 짧은 구로 작성하세요.
- 정답 표기는 반드시 "정답: 답" 형식만 사용하세요.

[지문]
{text}
"""
    elif question_type == "OX":
        prompt = f"""
다음 글을 바탕으로 한국어 O/X 문제 10개를 만들어 주세요.

[출력 형식]
1. 문제
정답: O

- 반드시 1번부터 10번까지 생성하세요.
- 정답 표기는 반드시 "정답: O" 또는 "정답: X" 형식만 사용하세요.

[지문]
{text}
"""
    else:
        raise ValueError("Unsupported question type.")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=10000,
    )
    return response.choices[0].message.content


def generate_explanation_with_gpt(quiz_text, question_type):
    prompt = f"""
아래 퀴즈의 각 문항에 대한 해설을 한국어로 작성해 주세요.

[출력 형식]
해설 1. 내용
해설 2. 내용

- 문항 수에 맞춰 해설을 작성하세요.
- 객관식은 왜 정답이 맞는지, 왜 오답이 틀렸는지 간단히 설명하세요.
- 단답형과 O/X는 정답의 근거를 간단히 설명하세요.

[문항 유형]
{question_type}

[퀴즈]
{quiz_text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": EXPLANATION_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=10000,
    )
    return response.choices[0].message.content
