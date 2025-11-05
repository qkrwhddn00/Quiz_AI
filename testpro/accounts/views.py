from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse

from .forms import MyPageForm

from allauth.account.views import LoginView  # noqa: F401


def _safe_reverse(*names: str) -> str:
    for name in names:
        try:
            return reverse(name)
        except NoReverseMatch:
            continue
    return "#"


@login_required
def mypage_view(request):
    user = request.user
    if request.method == "POST":
        form = MyPageForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "프로필 정보가 업데이트되었습니다.")
            return redirect("accounts:mypage")
    else:
        form = MyPageForm(instance=user)

    profile_fields = {
        "username": user.get_full_name() or user.username or "미입력",
        "email": user.email or "미입력",
        "phone_number": user.phone_number or "미입력",
        "age": user.age if user.age is not None else "미입력",
        "status": dict(user.STATUS_CHOICES).get(user.status, "미입력") if user.status else "미입력",
    }

    menu_items = [
        {
            "label": "히스토리",
            "description": "최근 학습 기록과 성과를 확인하세요.",
            "icon": "truck",
            "url": _safe_reverse("history:history", "history"),
        },
        {
            "label": "내가쓴 글",
            "description": "작성한 커뮤니티 글을 한곳에서 관리하세요.",
            "icon": "heart",
            "url": _safe_reverse("community:post_list_free"),
        },
    ]

    return render(
        request,
        "quiz_app/mypage.html",  # <-- 이와 같이 수정
        {
            "form": form,
            "profile_fields": profile_fields,
            "menu_items": menu_items,
            "profile_image_url": user.profile_image.url if user.profile_image else None,
        },
    )
