import json
from django.utils import timezone
from django.http import JsonResponse
from ..models import User_Quiz_Data

#부경추가
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt  # CSRF 예외 처리
from history.models import Retake_Quiz_Data  # 다시 풀기 데이터 모델 import


def save_quiz_to_db(quiz_dict, explanation_dict ,user, file_name, question_type):
    User_Quiz_Data.objects.create(
        created_at=timezone.now(),
        quiz_data=quiz_dict,
        explanation=explanation_dict, # ✨ 이 부분을 quiz_dict에서 explanation_dict로 수정!
        user=user,
        file_name=file_name,
        question_type=question_type
    )

def save_quiz_score(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
            score = int(data.get("score", 0))
            latest_quiz = User_Quiz_Data.objects.filter(user=request.user).order_by('-created_at').first()
            if latest_quiz:
                latest_quiz.score = score
                latest_quiz.save()
                return JsonResponse({"message": "Score saved successfully!", "score": latest_quiz.score})
            else:
                return JsonResponse({"error": "No quiz found to update score"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "Invalid request"}, status=400)

#부경추가
@csrf_exempt
@login_required
def save_retake_score(request):
    """사용자가 다시 푼 점수를 저장"""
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

            return JsonResponse({
                "message": "Retake score saved successfully!",
                "retake_score": retake.retake_score,
                "retake_date": retake.retake_date.strftime("%Y-%m-%d %H:%M:%S")
            })

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request"}, status=400)
