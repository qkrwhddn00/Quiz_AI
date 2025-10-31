import os
from django.shortcuts import render, redirect
from django.urls import reverse
from ..forms import FileUploadForm
from .prompt_builder import generate_quiz_with_gpt
from .quiz_parser import parse_quiz_to_dict
from .dboperations import save_quiz_to_db
from .extract_files import extract_text
from community.models import Post


def index(request):
    form = FileUploadForm()  #
    quiz_text = None

    # ⬇️ FIX: GET 요청 시에도 퀴즈 목록을 가져오도록 로직을 바깥으로 이동
    try:
        recent_posts = Post.objects.exclude(board_type='notice').order_by('-created_at')[:3]
    except Exception:
        recent_posts = []  # (DB가 migrate되지 않았을 수 있으므로)

    if request.method == "POST":
        form = FileUploadForm(request.POST, request.FILES)  #
        if form.is_valid():
            # ... (기존 POST 로직은 그대로 둡니다) ...
            file = form.cleaned_data["file"]
            question_type = form.cleaned_data["question_type"]
            file_name = form.cleaned_data["file_name"] or "Untitled"
            # ... (파일 저장 로직) ...
            upload_folder = "uploads"
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)

            file_path = os.path.join(upload_folder, file.name)
            with open(file_path, "wb") as f:
                for chunk in file.chunks():
                    f.write(chunk)

            try:
                file_text = extract_text(file_path)  #
                if not request.user.is_authenticated:
                    return redirect(reverse('account_login'))
                elif file_text:
                    quiz_text = generate_quiz_with_gpt(file_text, question_type)  #
                    quiz_dict = parse_quiz_to_dict(quiz_text, question_type)  #
                    save_quiz_to_db(quiz_dict, request.user, file_name, question_type)  #

                    # 문제 유형에 따라 다른 뷰로 리다이렉트
                    if question_type == "MCQ":
                        return redirect('multiple')
                    elif question_type == "Short":
                        return redirect('short')
                    else:
                        return redirect('OX')

                else:
                    context = {
                        'error': "파일에서 텍스트를 추출할 수 없습니다.",
                        'form': form,
                        'recent_posts': recent_posts  # POST 실패 시에도 전달
                    }
                    return render(request, 'quiz_app/index.html', context)
            except Exception as e:
                context = {
                    'error': f"오류 발생: {e}",
                    'form': form,
                    'recent_posts': recent_posts  # POST 실패 시에도 전달
                }
                return render(request, 'quiz_app/index.html', context)

    # ⬇️ GET 요청 시 context (recent_posts 포함)
    context = {
        'form': form,
        'recent_posts': recent_posts
    }
    return render(request, 'quiz_app/index.html', context)