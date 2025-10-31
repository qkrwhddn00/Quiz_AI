from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.http import HttpResponseBadRequest, JsonResponse

from .models import Post, Comment, Report
from .forms import PostForm, CommentForm, ReportForm


# R: 커뮤니티 메인 (Req 4, 6)
def community_home(request):
    notices = Post.objects.filter(board_type='notice').order_by('-created_at')[:5]
    hot_posts = Post.objects.exclude(board_type='notice') \
                    .annotate(recommend_count=Count('recommendations')) \
                    .order_by('-recommend_count', '-created_at')[:2]  # Req 4

    # Req 6: 최근 자유/질문 게시물 5개씩
    recent_free_posts = Post.objects.filter(board_type='free').order_by('-created_at')[:5]
    recent_question_posts = Post.objects.filter(board_type='question').order_by('-created_at')[:5]

    context = {
        'notices': notices,
        'hot_posts': hot_posts,
        'recent_free_posts': recent_free_posts,
        'recent_question_posts': recent_question_posts,
    }
    return render(request, 'community/community_home.html', context)


# R: 게시물 목록 (자유/질문)
def post_list(request, board_type, category=None):
    posts_query = Post.objects.filter(board_type=board_type)
    board_name_map = dict(Post.BOARD_CHOICES)
    board_name = board_name_map.get(board_type)

    if board_type == 'question':
        if category:
            category_mapping = {
                'lib': 'college_lib', 'sci': 'college_sci', 'eng': 'college_eng',
                'art': 'college_art', 'student': 'student_mid_high',
            }
            db_category = category_mapping.get(category)
            if not db_category:
                return HttpResponseBadRequest("잘못된 카테고리입니다.")

            posts_query = posts_query.filter(category=db_category)
            board_name = dict(Post.CATEGORY_CHOICES).get(db_category)

    posts = posts_query.order_by('-created_at')

    context = {
        'posts': posts,
        'board_name': board_name,
        'board_type': board_type,
    }
    return render(request, 'community/post_list.html', context)


# R: 게시물 상세 (Req 4, 5)
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comment_form = None
    comments = None
    anonymous_map = {}  # Req 5: 익명 매핑 딕셔너리

    if post.board_type != 'notice':
        comment_form = CommentForm()
        all_comments = post.comments.order_by('created_at')

        # Req 5: 익명 매핑 로직
        anon_count = 1
        for c in all_comments:
            if c.is_anonymous:
                if c.author_id not in anonymous_map:
                    # Req 4: 익명 작성자 확인
                    if c.author_id == post.author_id:
                        anonymous_map[c.author_id] = "익명(작성자)"
                    else:
                        anonymous_map[c.author_id] = f"익명{anon_count}"
                        anon_count += 1

        comments = all_comments.filter(parent=None)

    report_form_post = ReportForm(initial={'post': post})
    report_form_comment = ReportForm()

    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'report_form_post': report_form_post,
        'report_form_comment': report_form_comment,
        'anonymous_map': anonymous_map,  # 맵 전달
    }
    return render(request, 'community/post_detail.html', context)


# C: 게시물 생성 (Req 7, 8)
@login_required
def post_create(request, board_type=None):
    initial_data = {}
    # Req 8: URL의 board_type을 폼 초기값으로 설정
    if board_type in ['free', 'question']:
        initial_data['board_type'] = board_type

    if request.method == 'POST':
        # 폼에 user 전달 (공지사항 권한 체크용)
        form = PostForm(request.POST, user=request.user)

        # Req 8: 폼이 비활성화된(disabled) board_type 값을 잃어버리므로, 다시 채워줌
        if initial_data.get('board_type'):
            form.instance.board_type = initial_data['board_type']

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user

            if post.board_type == 'notice' and not request.user.is_staff:
                messages.error(request, '공지사항은 관리자만 작성할 수 있습니다.')
                return redirect('community:home')

            # Req 7: '자유' 글이면 카테고리 강제 None
            if post.board_type == 'free':
                post.category = None

            post.save()
            messages.success(request, '게시글이 등록되었습니다.')
            return redirect('community:post_detail', pk=post.pk)
    else:
        # Req 8: 폼 초기값 전달
        form = PostForm(user=request.user, initial=initial_data)

    context = {'form': form}
    return render(request, 'community/post_form.html', context)


# C: 댓글 생성 (Req 3)
@login_required
def comment_create(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.board_type == 'notice':
        messages.error(request, '공지사항에는 댓글을 달 수 없습니다.')
        return redirect(post)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            is_anonymous = form.cleaned_data.get('is_anonymous')

            # ⬇️ Req 3: 닉네임 글 작성자가 익명 댓글 시도 시 차단
            if not post.is_anonymous and post.author == request.user and is_anonymous:
                messages.error(request, '닉네임으로 작성한 게시물에는 익명으로 댓글을 달 수 없습니다.')
                return redirect('community:post_detail', pk=post.pk)

            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, '댓글이 등록되었습니다.')
            return redirect('community:post_detail', pk=post.pk)

    return redirect('community:post_detail', pk=post.pk)


# D: 댓글 삭제
@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    post_pk = comment.post.pk

    if request.user != comment.author:
        messages.error(request, '삭제 권한이 없습니다.')
        return redirect('community:post_detail', pk=post_pk)

    if request.method == 'POST':
        comment.delete()
        messages.success(request, '댓글이 삭제되었습니다.')

    return redirect('community:post_detail', pk=post_pk)


# U: 게시물 추천
@login_required
def recommend_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        if request.user in post.recommendations.all():
            post.recommendations.remove(request.user)
        else:
            post.recommendations.add(request.user)
    return redirect('community:post_detail', pk=post.pk)


# U: 댓글 추천
@login_required
def recommend_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if request.method == 'POST':
        if request.user in comment.recommendations.all():
            comment.recommendations.remove(request.user)
        else:
            comment.recommendations.add(request.user)
    return redirect('community:post_detail', pk=comment.post.pk)


# C: 신고
@login_required
def report_content(request):
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.save()
            messages.success(request, '신고가 접수되었습니다. 관리자 검토 후 조치하겠습니다.')

            if report.post:
                return redirect('community:post_detail', pk=report.post.pk)
            if report.comment:
                return redirect('community:post_detail', pk=report.comment.post.pk)

    messages.error(request, '신고 접수 중 오류가 발생했습니다.')
    return redirect('community:home')


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # 작성자 본인 확인
    if request.user != post.author:
        messages.error(request, '수정 권한이 없습니다.')
        return redirect('community:post_detail', pk=post.pk)

    # Req 8: 수정 시에도 board_type에 따라 폼을 다르게 전달
    initial_data = {'board_type': post.board_type}

    if request.method == 'POST':
        # instance=post를 넣어주어 '수정' 모드로 폼을 초기화
        form = PostForm(request.POST, instance=post, user=request.user)

        if initial_data.get('board_type'):
            form.instance.board_type = initial_data['board_type']

        if form.is_valid():
            post = form.save(commit=False)
            if post.board_type == 'free':
                post.category = None  # 자유게시판은 카테고리 없음
            post.save()
            messages.success(request, '게시글이 수정되었습니다.')
            return redirect('community:post_detail', pk=post.pk)
    else:
        # 폼을 기존 게시물 내용(instance=post)과
        # 게시판 타입(initial=initial_data)으로 채움
        form = PostForm(instance=post, user=request.user, initial=initial_data)

    context = {
        'form': form,
        'post': post  # 템플릿에서 '수정'임을 알리기 위해 전달
    }
    return render(request, 'community/post_form.html', context)


# ⬇️ Req 4: 게시물 삭제 뷰
@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.user != post.author:
        messages.error(request, '삭제 권한이 없습니다.')
        return redirect('community:post_detail', pk=post.pk)

    if request.method == 'POST':
        post.delete()
        messages.success(request, '게시글이 삭제되었습니다.')
        # 게시판 타입에 따라 올바른 목록으로 리다이렉트
        if post.board_type == 'free':
            return redirect('community:post_list_free')
        else:
            return redirect('community:post_list_question')

    # GET 요청 시 (삭제 확인 페이지 - 여기서는 간소화를 위해 상세페이지로 리다이렉트)
    messages.warning(request, '잘못된 접근입니다. 삭제는 POST 요청만 가능합니다.')
    return redirect('community:post_detail', pk=post.pk)