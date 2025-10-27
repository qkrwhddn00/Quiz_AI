from django.db import models
from django.conf import settings
from quiz_app.models import User_Quiz_Data  # 기존 문제 데이터

class Retake_Quiz_Data(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="retake_quizzes"
    )
    original_quiz = models.ForeignKey(
        User_Quiz_Data,
        on_delete=models.CASCADE,
        related_name="retakes"
    )
    retake_score = models.IntegerField()  # ✅ 다시 푼 점수
    retake_date = models.DateTimeField(auto_now_add=True)  # ✅ 다시 푼 날짜

    def __str__(self):
        return f"{self.user.username} - Retake {self.retake_score} on {self.retake_date}"
