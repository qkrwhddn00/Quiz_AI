from allauth.account.forms import SignupForm
from django import forms

from .models import User

class CustomSignupForm(SignupForm):
    userAge = forms.IntegerField(required=True, min_value=1, max_value=110)
    userStatus = forms.ChoiceField(
        required=True,
        choices=[("college","대학생"),("teen","중/고등학생"),("other","기타")],
    )

    def save(self, request):
        user = super().save(request)
        user.age = self.cleaned_data["userAge"]
        user.status = self.cleaned_data["userStatus"]
        user.save()
        return user


class MyPageForm(forms.ModelForm):
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(
            attrs={
                "class": "w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500",
                "placeholder": "이메일",
            }
        ),
        label="이메일",
    )
    phone_number = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500",
                "placeholder": "휴대전화 (예: 010-0000-0000)",
            }
        ),
        label="휴대전화",
    )
    age = forms.IntegerField(
        required=False,
        min_value=1,
        widget=forms.NumberInput(
            attrs={
                "class": "w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500",
                "placeholder": "나이",
            }
        ),
        label="나이",
    )
    status = forms.ChoiceField(
        required=False,
        choices=[("", "선택 없음")] + list(User.STATUS_CHOICES),
        widget=forms.Select(
            attrs={
                "class": "w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500",
            }
        ),
        label="상태",
    )
    profile_image = forms.ImageField(
        required=False,
        widget=forms.ClearableFileInput(
            attrs={
                "class": "block w-full cursor-pointer rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-700 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500",
            }
        ),
        label="프로필 이미지",
        help_text="500KB 이하의 JPG/PNG 이미지를 권장합니다.",
    )

    class Meta:
        model = User
        fields = ["email", "phone_number", "age", "status", "profile_image"]

    def clean_status(self):
        value = self.cleaned_data.get("status")
        return value or None

    def clean_profile_image(self):
        image = self.cleaned_data.get("profile_image")
        if image and image.size > 1024 * 1024:
            raise forms.ValidationError("프로필 이미지는 1MB 이하 파일만 업로드할 수 있습니다.")
        return image
