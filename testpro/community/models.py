from django.db import models
from django.conf import settings

# accounts 앱의 User 모델
User = settings.AUTH_USER_MODEL

class Post(models.Model):
    BOARD_CHOICES = [
        ('notice', '공지'),
        ('free', '자유'),
        ('question', '질문'),
    ]
    CATEGORY_CHOICES = [
        ('college_lib', '대학생-문과'),
        ('college_sci', '대학생-이과'),
        ('college_eng', '대학생-이공계'),
        ('college_art', '대학생-예체능'),
        ('student_mid_high', '중/고등학생'),
    ]

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    board_type = models.CharField(max_length=10, choices=BOARD_CHOICES, default='free')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, null=True, blank=True)
    is_anonymous = models.BooleanField(default=False)
    recommendations = models.ManyToManyField(User, related_name='recommended_posts', blank=True)

    @property
    def recommendation_count(self):
        return self.recommendations.count()

    def __str__(self):
        return f'[{self.get_board_type_display()}] {self.title}'

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    is_anonymous = models.BooleanField(default=False)
    is_secret = models.BooleanField(default=False)
    recommendations = models.ManyToManyField(User, related_name='recommended_comments', blank=True)

    @property
    def recommendation_count(self):
        return self.recommendations.count()

    def __str__(self):
        return f'[댓글] {self.content[:20]} (작성자: {self.author.username})'

class Report(models.Model):
    reporter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='reports')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, null=True, blank=True, related_name='reports')
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, null=True, blank=True, related_name='reports')
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_handled = models.BooleanField(default=False)

    def __str__(self):
        return f'[신고] {self.reason[:20]} (신고자: {self.reporter.username})'