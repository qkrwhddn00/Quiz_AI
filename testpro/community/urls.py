from django.urls import path
from . import views

app_name = 'community'

urlpatterns = [
    path('', views.community_home, name='home'),
    path('free/', views.post_list, {'board_type': 'free'}, name='post_list_free'),
    path('question/', views.post_list, {'board_type': 'question'}, name='post_list_question'),
    path('question/<str:category>/', views.post_list, {'board_type': 'question'}, name='post_list_question_category'),

    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('create/', views.post_create, name='post_create'),
    path('create/<str:board_type>/', views.post_create, name='post_create_typed'), # Req 8

    path('post/<int:pk>/comment/', views.comment_create, name='comment_create'),
    path('comment/<int:pk>/delete/', views.comment_delete, name='comment_delete'),

    path('post/<int:pk>/recommend/', views.recommend_post, name='recommend_post'),
    path('comment/<int:pk>/recommend/', views.recommend_comment, name='recommend_comment'),

    path('report/', views.report_content, name='report_content'),

    path('post/<int:pk>/edit/', views.post_edit, name='post_edit'),
    path('post/<int:pk>/delete/', views.post_delete, name='post_delete'),
]