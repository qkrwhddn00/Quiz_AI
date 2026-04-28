import os

from django.shortcuts import redirect, render
from django.urls import reverse

from community.models import Post

from ..forms import FileUploadForm
from .dboperations import save_quiz_to_db
from .extract_files import extract_text
from .prompt_builder import generate_explanation_with_gpt, generate_quiz_with_gpt
from .quiz_parser import parse_explanation_to_dict, parse_quiz_to_dict


def index(request):
    form = FileUploadForm()

    try:
        recent_posts = Post.objects.exclude(board_type="notice").order_by("-created_at")[:3]
    except Exception:
        recent_posts = []

    if request.method == "POST":
        form = FileUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            return render(
                request,
                "quiz_app/index.html",
                {
                    "error": "유효하지 않은 파일 또는 입력값입니다.",
                    "form": form,
                    "recent_posts": recent_posts,
                },
            )

        if not request.user.is_authenticated:
            return redirect(reverse("account_login"))

        if not os.getenv("OPENAI_API_KEY"):
            return render(
                request,
                "quiz_app/index.html",
                {
                    "error": "OPENAI_API_KEY가 설정되지 않아 문제를 생성할 수 없습니다.",
                    "form": form,
                    "recent_posts": recent_posts,
                },
            )

        file = form.cleaned_data["file"]
        question_type = form.cleaned_data["question_type"]
        file_name = form.cleaned_data["file_name"] or "Untitled"

        upload_folder = "uploads"
        os.makedirs(upload_folder, exist_ok=True)

        file_path = os.path.join(upload_folder, file.name)
        try:
            with open(file_path, "wb") as uploaded_file:
                for chunk in file.chunks():
                    uploaded_file.write(chunk)

            file_text = extract_text(file_path)
            if not file_text:
                raise ValueError("파일에서 텍스트를 추출하지 못했습니다.")

            quiz_text = generate_quiz_with_gpt(file_text, question_type)
            quiz_dict = parse_quiz_to_dict(quiz_text, question_type)
            if not quiz_dict:
                raise ValueError("생성된 문제를 해석하지 못했습니다. 다시 시도해 주세요.")

            explanation_text = generate_explanation_with_gpt(quiz_text, question_type)
            explanation_dict = parse_explanation_to_dict(explanation_text)

            save_quiz_to_db(
                quiz_dict,
                explanation_dict,
                request.user,
                file_name,
                question_type,
            )

            if question_type == "MCQ":
                return redirect("multiple")
            if question_type == "Short":
                return redirect("short")
            return redirect("OX")

        except Exception as exc:
            return render(
                request,
                "quiz_app/index.html",
                {
                    "error": f"오류 발생: {exc}",
                    "form": form,
                    "recent_posts": recent_posts,
                },
            )
        finally:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except OSError:
                    pass

    return render(
        request,
        "quiz_app/index.html",
        {
            "form": form,
            "recent_posts": recent_posts,
        },
    )
