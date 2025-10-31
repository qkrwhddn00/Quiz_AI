from django import forms
from .models import Post, Comment, Report


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['board_type', 'category', 'title', 'content', 'is_anonymous']
        labels = {
            'board_type': '게시판',
            'category': '질문 카테고리',
            'title': '제목',
            'content': '내용',
            'is_anonymous': '익명으로 작성',
        }
        widgets = {'content': forms.Textarea(attrs={'rows': 10}), }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # 관리자가 아니면 '공지' 선택 불가
        if not user or not user.is_staff:
            choices = [c for c in self.fields['board_type'].choices if c[0] != 'notice']
            self.fields['board_type'].choices = choices

        # ⬇️ Req 7 & 8: 뷰에서 받은 initial 값(board_type)에 따라 폼 변경
        board_type = self.initial.get('board_type')

        if board_type == 'free':
            # Req 7: '자유' 선택 시 카테고리 필드 삭제
            if 'category' in self.fields:
                del self.fields['category']
            # Req 8: 게시판 선택 비활성화
            self.fields['board_type'].disabled = True

        elif board_type == 'question':
            # Req 8: 게시판 선택 비활성화
            self.fields['board_type'].disabled = True
            # 카테고리 필드 필수 설정
            self.fields['category'].required = True
        else:
            # 기본 글쓰기 (board_type 선택 전): 카테고리 필드 숨김 (JS로 제어)
            self.fields['category'].required = False
            if 'category' in self.fields:
                self.fields['category'].widget = forms.HiddenInput()


class CommentForm(forms.ModelForm):
    parent = forms.ModelChoiceField(queryset=Comment.objects.all(), widget=forms.HiddenInput(), required=False)

    class Meta:
        model = Comment
        fields = ['content', 'is_anonymous', 'is_secret', 'parent']
        labels = {'content': '댓글', 'is_anonymous': '익명', 'is_secret': '비밀 댓글'}
        widgets = {'content': forms.Textarea(attrs={'rows': 3, 'placeholder': '댓글을 입력하세요...'}), }


class ReportForm(forms.ModelForm):
    post = forms.ModelChoiceField(queryset=Post.objects.all(), widget=forms.HiddenInput(), required=False)
    comment = forms.ModelChoiceField(queryset=Comment.objects.all(), widget=forms.HiddenInput(), required=False)

    class Meta:
        model = Report
        fields = ['reason', 'post', 'comment']
        labels = {'reason': '신고 사유'}
        widgets = {'reason': forms.Textarea(attrs={'rows': 4, 'placeholder': '신고 사유를 구체적으로 적어주세요.'}), }

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get('post') and not cleaned_data.get('comment'):
            raise forms.ValidationError("신고 대상이 지정되지 않았습니다.")
        return cleaned_data