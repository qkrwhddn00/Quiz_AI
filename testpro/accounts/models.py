from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    # 1) 나이
    age = models.PositiveIntegerField(
        blank=True,
        null=True,
    )

    # 1-1) 휴대전화
    phone_number = models.CharField(
        max_length=20,
        blank=True,
    )

    profile_image = models.ImageField(
        upload_to="profile_images/",
        blank=True,
        null=True,
    )

    # 2) 상태(대학생 / 중·고등학생 / 기타)
    STATUS_CHOICES = [
        ("college", "대학생"),
        ("teen", "중/고등학생"),
        ("other", "기타"),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        blank=True,
        null=True,
    )

    # AbstractUser 안에 이미 username, email, password 등 기본 필드가 다 들어있습니다.
    # pass는 이제 불필요하므로 빼도 됩니다.
