# import os
# import openai
#
# client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
#
# # ----------------------------------------------------------------------
# ## 📌 시스템 프롬프트: 문제 생성 전용
# # ----------------------------------------------------------------------
# SYSTEM_PROMPT = """
# You are a professional quiz creator specializing in advanced academic assessments. Your task is to generate highly challenging and intellectually demanding quiz questions based on the given text.
# Assume that the user has already studied the provided material at a university level, and craft questions that thoroughly evaluate their deep understanding, critical thinking, and analytical reasoning within the subject.
#
# 📌 **Quiz Generation Rules**:
# - Generate exactly 5 questions per request.
# - Questions must assess **understanding, application, and reasoning skills**, not simple memorization.
# - **Do not repeat similar sentence structures or expressions; create questions in diverse ways.**
# - **Every question must require logical reasoning or problem-solving based on the given text.**
# - **Do not create questions that cannot be directly inferred from the given text.**
# - **Do not generate questions that require an accompanying image, graph, or diagram.**
# - **Ensure all answer choices are directly relevant, realistic alternatives, and are NOT illogical or nonsensical.**
#
# 🚨 **Output Format Note**:
# - **Do NOT include any explanations, solutions, or extra conversational text.**
# - Each question must start with a number (e.g., 1., 2., 3.) and include the correct answer line.
# """
#
# # ----------------------------------------------------------------------
# ## 📌 시스템 프롬프트: 해설 생성 전용
# # ----------------------------------------------------------------------
# EXPLANATION_SYSTEM_PROMPT = """
# You are a professional academic assessor. Your task is to generate comprehensive and clear explanations for the quiz questions and answers provided by the user.
# The explanations must justify the correct answer and clarify common misconceptions related to the incorrect options.
#
# 📌 **Explanation Generation Rules**:
# - Explanation must be written in **Korean**.
# - Each explanation must clearly start with the prefix **"해설 [문제 번호]."** (e.g., "해설 1.")
# - For multiple-choice questions, clearly explain **why the correct option is right** and briefly touch upon **why the incorrect options are wrong**.
# - For short-answer and O/X questions, provide a **clear, concise justification** for the provided answer based on the original text.
# - **Do not include any other text, warnings, or final verification steps in the output, only the explanations.**
# """
# # ----------------------------------------------------------------------
#
# def generate_quiz_with_gpt(text, question_type):
#     """
#     주어진 텍스트를 바탕으로 문제와 정답만을 생성합니다. (해설 제외)
#     """
#
#     if question_type == "MCQ":
#         prompt = f"""
#             Based on the text below, please create 5 multiple-choice questions in Korean with **high variation**.
#
#             === Given Text ===
#             {text}
#
#             📌 **Question Format:**
#             - Each question must start with a number from "1." to "5.".
#             - Provide **exactly 4 answer choices**, formatted as: a) [Option 1], b) [Option 2], c) [Option 3], d) [Option 4].
#             - **Only one correct answer per question.**
#             - The correct answer must be clearly stated in the format: "정답: [correct answer letter]"
#         """
#
#     elif question_type == "Short":
#         prompt = f"""
#             Based on the text below, please create 5 short-answer questions in Korean.
#
#             === Given Text ===
#             {text}
#
#             📌 Formatting Requirements:
#             - Each question must start with a number from "1." to "5.".
#             - Provide a single-line question followed by an answer line in the format: "정답: [Answer text]".
#             - The answer must be a single word or a very short phrase (e.g., "타원", "산란") without any trailing punctuation or extra explanation.
#         """
#
#     elif question_type == "OX":
#         prompt = f"""
#             Based on the text below, please create 5 True/False (O/X) questions in Korean.
#
#             === Given Text ===
#             {text}
#
#             📌 **Diversity Requirements:**
#             - Questions must be logically valid and cover different topics.
#             - Ensure that the **correct answer is clearly included** in the format: "정답: [O or X]"
#         """
#
#     else:
#         raise ValueError("Unsupported question type.")
#
#     response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": SYSTEM_PROMPT},
#             {"role": "user", "content": prompt}
#         ],
#         max_tokens=10000
#     )
#
#     return response.choices[0].message.content
#
#
# # ----------------------------------------------------------------------
# ## ✨ NEW FUNCTION: 해설만 생성
# # ----------------------------------------------------------------------
#
# def generate_explanation_with_gpt(quiz_text, question_type):
#     """
#     generate_quiz_with_gpt에서 받은 문제와 정답 텍스트를 기반으로 해설만 생성합니다.
#     """
#
#     # 🚨 구문 오류 수정: EXPLANATION_SYSTEM_PROMPT는 이미 전역 변수로 정의되어 있으므로,
#     # explanation_prompt에는 문제 텍스트를 기반으로 해설을 요청하는 내용만 담아야 합니다.
#     explanation_prompt = f"""
#     아래에 제공된 퀴즈 문제와 정답에 대해 **각 문제별 해설만** 생성하시오.
#
#     📌 **해설 요구사항**:
#     - 해설은 정답이 왜 맞고, 오답이 왜 틀린지를 명확하게 설명해야 합니다.
#     - 각 문제의 해설은 반드시 **"해설 N. [해설 내용]"** 형식으로 작성되어야 합니다. (N은 문제 번호)
#
#     === 퀴즈 문제와 정답 ===
#     {quiz_text}
#     """
#
#     # GPT 호출 로직
#     response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             # EXPLANATION_SYSTEM_PROMPT 전역 변수 사용
#             {"role": "system", "content": EXPLANATION_SYSTEM_PROMPT},
#             {"role": "user", "content": explanation_prompt}
#         ],
#         max_tokens=10000
#     )
#
#     return response.choices[0].message.content

import os
import openai

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ----------------------------------------------------------------------
## 📌 시스템 프롬프트: 문제 생성 전용
# ----------------------------------------------------------------------
SYSTEM_PROMPT = """
You are a professional quiz creator specializing in advanced academic assessments. Your task is to generate highly challenging and intellectually demanding quiz questions based on the given text.
Assume that the user has already studied the provided material at a university level, and craft questions that thoroughly evaluate their deep understanding, critical thinking, and analytical reasoning within the subject.

📌 **Quiz Generation Rules**:
- Generate exactly 10 questions per request.
- Questions must assess **understanding, application, and reasoning skills**, not simple memorization.
- **Do not repeat similar sentence structures or expressions; create questions in diverse ways.**
- **Every question must require logical reasoning or problem-solving based on the given text.**
- **Do not create questions that cannot be directly inferred from the given text.**
- **Do not generate questions that require an accompanying image, graph, or diagram.**
- **Ensure all answer choices are directly relevant, realistic alternatives, and are NOT illogical or nonsensical.**

🚨 **Output Format Note**:
- **Do NOT include any explanations, solutions, or extra conversational text.**
- Each question must start with a number (e.g., 1., 2., 3.) and include the correct answer line.
"""

# ----------------------------------------------------------------------
## 📌 시스템 프롬프트: 해설 생성 전용
# ----------------------------------------------------------------------
EXPLANATION_SYSTEM_PROMPT = """
You are a professional academic assessor. Your task is to generate comprehensive and clear explanations for the quiz questions and answers provided by the user. 
The explanations must justify the correct answer and clarify common misconceptions related to the incorrect options.

📌 **Explanation Generation Rules**:
- Explanation must be written in **Korean**.
- Each explanation must clearly start with the prefix **"해설 [문제 번호]."** (e.g., "해설 1.")
- For multiple-choice questions, clearly explain **why the correct option is right** and briefly touch upon **why the incorrect options are wrong**.
- For short-answer and O/X questions, provide a **clear, concise justification** for the provided answer based on the original text.
- **Do not include any other text, warnings, or final verification steps in the output, only the explanations.**
"""


# ----------------------------------------------------------------------
## ✨ 문제 생성 함수 (10문항)
# ----------------------------------------------------------------------
def generate_quiz_with_gpt(text, question_type):
    """
    주어진 텍스트를 바탕으로 문제와 정답만을 생성합니다. (해설 제외)
    """

    if question_type == "MCQ":
        prompt = f"""
            Based on the text below, please create 10 multiple-choice questions in Korean with **high variation**.

            === Given Text ===
            {text}

            📌 **Question Format:**
            - Each question must start with a number from "1." to "10.".
            - Provide **exactly 4 answer choices**, formatted as: a) [Option 1], b) [Option 2], c) [Option 3], d) [Option 4].
            - **Only one correct answer per question.**
            - The correct answer must be clearly stated in the format: "정답: [correct answer letter]"
        """

    elif question_type == "Short":
        prompt = f"""
            Based on the text below, please create 10 short-answer questions in Korean.

            === Given Text ===
            {text}

            📌 Formatting Requirements:
            - Each question must start with a number from "1." to "10.".
            - Provide a single-line question followed by an answer line in the format: "정답: [Answer text]".
            - The answer must be a single word or a very short phrase (e.g., "타원", "산란") without any trailing punctuation or extra explanation.
        """

    elif question_type == "OX":
        prompt = f"""
            Based on the text below, please create 10 True/False (O/X) questions in Korean.

            === Given Text ===
            {text}

            📌 **Diversity Requirements:**
            - Questions must be logically valid and cover different topics.
            - Ensure that the **correct answer is clearly included** in the format: "정답: [O or X]"
        """

    else:
        raise ValueError("Unsupported question type.")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        max_tokens=10000
    )

    return response.choices[0].message.content


# ----------------------------------------------------------------------
## ✨ 해설 생성 함수 (10문항)
# ----------------------------------------------------------------------
def generate_explanation_with_gpt(quiz_text, question_type):
    """
    generate_quiz_with_gpt에서 받은 문제와 정답 텍스트를 기반으로 해설만 생성합니다.
    """

    explanation_prompt = f"""
    아래에 제공된 퀴즈 문제와 정답에 대해 **각 문제별 해설만** 생성하시오.

    📌 **해설 요구사항**:
    - 총 10문항에 대한 해설을 생성하시오.
    - 해설은 정답이 왜 맞고, 오답이 왜 틀린지를 명확하게 설명해야 합니다.
    - 각 문제의 해설은 반드시 **"해설 N. [해설 내용]"** 형식으로 작성되어야 합니다. (N은 문제 번호)

    === 퀴즈 문제와 정답 ===
    {quiz_text}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": EXPLANATION_SYSTEM_PROMPT},
            {"role": "user", "content": explanation_prompt}
        ],
        max_tokens=10000
    )

    return response.choices[0].message.content

