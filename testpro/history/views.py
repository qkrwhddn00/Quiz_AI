from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from collections import defaultdict
import dateutil.parser
import json
from datetime import datetime
from quiz_app.models import User_Quiz_Data
from .models import Retake_Quiz_Data
from django.views.decorators.csrf import csrf_exempt


@login_required
def history_view(request):
    user = request.user
    search_query = request.GET.get('search', '')

    quizzes = User_Quiz_Data.objects.filter(user=user).order_by('-created_at')

    if search_query:
        quizzes = quizzes.filter(file_name__icontains=search_query)

    grouped_quizzes = defaultdict(list)
    for quiz in quizzes:
        date_obj = quiz.created_at.date()
        grouped_quizzes[date_obj].append({
            "id": quiz.id,
            "file_name": quiz.file_name,
            "question_type": quiz.question_type,
            "score": quiz.score if quiz.score is not None else "-",
        })

    context = {
        'quizzes': dict(grouped_quizzes),
        'search_query': search_query
    }
    return render(request, 'history/history.html', context)


@login_required
def history_detail_view(request, selected_date):
    """선택한 날짜의 퀴즈 목록 페이지"""
    user = request.user

    try:
        date_obj = datetime.strptime(selected_date, "%Y-%m-%d").date()
    except ValueError:
        try:
            date_obj = dateutil.parser.parse(selected_date).date()
        except Exception as e:
            return render(request, 'history/history_detail.html', {'error': f"잘못된 날짜 형식: {e}"})

    # ✅ 퀴즈 데이터를 **최신순**으로 정렬
    quizzes = list(User_Quiz_Data.objects.filter(user=user, created_at__date=date_obj).order_by('-created_at'))

    quiz_list = []
    for quiz in quizzes:
        # ✅ 다시 푼 점수를 **최신순**으로 정렬
        retake_scores = Retake_Quiz_Data.objects.filter(original_quiz=quiz).order_by('-retake_date')

        quiz_list.append({
            "id": quiz.id,
            "file_name": quiz.file_name,
            "question_type": quiz.question_type,
            "score": quiz.score if quiz.score is not None else "-",
            "score_level": (
                "score-high" if quiz.score is not None and quiz.score >= 8 else
                "score-medium" if quiz.score is not None and quiz.score >= 6 else
                "score-low"
            ),
            "retake_scores": [
                {"score": retake.retake_score, "date": retake.retake_date.strftime("%Y-%m-%d %H:%M:%S")}
                for retake in retake_scores
            ]
        })

    # ✅ 최신순 정렬된 데이터를 템플릿으로 전달
    context = {
        'selected_date': date_obj,
        'quizzes': quiz_list,
    }
    return render(request, 'history/history_detail.html', context)


@login_required
def retake_quiz_view(request, quiz_id):
    quiz = get_object_or_404(User_Quiz_Data, id=quiz_id, user=request.user)

    context = {
        'quiz_id': quiz.id,
        'quiz_data': json.dumps(quiz.quiz_data, ensure_ascii=False),   # 문제 JSON
        'explanation': json.dumps(quiz.explanation, ensure_ascii=False),  # ✅ 해설 JSON 함께 전달
        'question_type': quiz.question_type
    }

    template_mapping = {
        "MCQ": "history/re_4m.html",
        "OX": "history/re_ox.html",
        "Short": "history/re_short.html"
    }

    return render(request, template_mapping.get(quiz.question_type, "history/quiz_detail.html"), context)


@csrf_exempt  # CSRF 문제를 방지
@login_required
def save_retake_score(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
            quiz_id = int(data.get("quiz_id"))
            score = int(data.get("score", 0))

            # 원본 퀴즈 데이터 가져오기
            original_quiz = get_object_or_404(User_Quiz_Data, id=quiz_id, user=request.user)

            # 새로운 다시 풀기 기록 저장
            retake = Retake_Quiz_Data.objects.create(
                user=request.user,
                original_quiz=original_quiz,
                retake_score=score,
                retake_date=timezone.now()
            )

            print(f"Retake Saved: {retake}")

            return JsonResponse({
                "message": "Retake score saved!",
                "retake_score": retake.retake_score,
                "retake_date": retake.retake_date.strftime("%Y-%m-%d %H:%M:%S")
            })

        except Exception as e:
            print(f"Error saving retake score: {str(e)}")
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request"}, status=400)
