import os
from django.shortcuts import render, redirect
from django.urls import reverse
from ..forms import FileUploadForm

# ✨ jongwoo 추가분: 해설 생성/파싱
from .prompt_builder import (
    generate_quiz_with_gpt,
    generate_explanation_with_gpt,
)
from .quiz_parser import (
    parse_quiz_to_dict,
    parse_explanation_to_dict,
)

from .dboperations import save_quiz_to_db
from .extract_files import extract_text
from community.models import Post


def index(request):
    # 공통: 업로드 폼 준비
    form = FileUploadForm()

    # ✅ park 쪽: GET에서도 최근 게시글 보여주기
    try:
        recent_posts = Post.objects.exclude(board_type="notice").order_by("-created_at")[:3]
    except Exception:
        # (초기 환경에서 community 마이그레이션이 안 되었을 가능성)
        recent_posts = []

    if request.method == "POST":
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data["file"]
            question_type = form.cleaned_data["question_type"]
            file_name = form.cleaned_data["file_name"] or "Untitled"

            # 공통: 업로드 저장 경로
            upload_folder = "uploads"
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)

            file_path = os.path.join(upload_folder, file.name)
            with open(file_path, "wb") as f:
                for chunk in file.chunks():
                    f.write(chunk)

            try:
                # 파일 텍스트 추출
                file_text = extract_text(file_path)

                # 로그인 요구
                if not request.user.is_authenticated:
                    return redirect(reverse("account_login"))

                if file_text:
                    # ✨ 문제 생성/파싱
                    quiz_text = generate_quiz_with_gpt(file_text, question_type)
                    quiz_dict = parse_quiz_to_dict(quiz_text, question_type)

                    # ✨ 해설 생성/파싱 (jongwoo 추가)
                    explanation_text = generate_explanation_with_gpt(quiz_text, question_type)
                    explanation_dict = parse_explanation_to_dict(explanation_text)

                    # ✨ DB 저장
                    # 👉 저장 함수가 (퀴즈, 해설, 유저, 파일명, 유형) 시그니처를 기대한다고 가정
                    save_quiz_to_db(quiz_dict, explanation_dict, request.user, file_name, question_type)

                    # 유형별 라우팅
                    if question_type == "MCQ":
                        return redirect("multiple")
                    elif question_type == "Short":
                        return redirect("short")
                    else:
                        return redirect("OX")
                else:
                    # 텍스트 추출 실패
                    context = {
                        "error": "파일에서 텍스트를 추출할 수 없습니다.",
                        "form": form,
                        "recent_posts": recent_posts,
                    }
                    return render(request, "quiz_app/index.html", context)

            except Exception as e:
                # ⚠️ 오류 시 업로드 파일 정리(jongwoo 추가)
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass

                context = {
                    "error": f"오류 발생: {e}",
                    "form": form,
                    "recent_posts": recent_posts,
                }
                return render(request, "quiz_app/index.html", context)

        else:
            # 폼 검증 실패
            context = {
                "error": "유효하지 않은 파일 또는 폼 데이터입니다.",
                "form": form,
                "recent_posts": recent_posts,
            }
            return render(request, "quiz_app/index.html", context)

    # GET
    context = {
        "form": form,
        "recent_posts": recent_posts,
    }
    return render(request, "quiz_app/index.html", context)
