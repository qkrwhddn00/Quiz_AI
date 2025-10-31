from django.contrib import admin
from .models import Post, Comment, Report

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'board_type', 'category', 'author', 'is_anonymous', 'recommendation_count', 'created_at')
    list_filter = ('board_type', 'category', 'is_anonymous', 'created_at')
    search_fields = ('title', 'content', 'author__username')
    readonly_fields = ('recommendations',)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'post', 'author', 'content_preview', 'is_anonymous', 'is_secret', 'parent', 'created_at')
    list_filter = ('is_anonymous', 'is_secret', 'created_at')
    search_fields = ('content', 'author__username', 'post__title')

    def content_preview(self, obj):
        return obj.content[:30]
    content_preview.short_description = '내용 (미리보기)'

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'reporter', 'post', 'comment', 'reason_preview', 'created_at', 'is_handled')
    list_filter = ('is_handled', 'created_at')
    search_fields = ('reason', 'reporter__username')
    list_editable = ('is_handled',)

    def reason_preview(self, obj):
        return obj.reason[:50]
    reason_preview.short_description = '신고 사유'