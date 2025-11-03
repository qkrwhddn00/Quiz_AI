from allauth.account.forms import SignupForm
from django import forms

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