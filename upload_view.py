import os
from django.shortcuts import render, redirect
from django.urls import reverse
from ..forms import FileUploadForm
from .prompt_builder import generate_quiz_with_gpt, generate_explanation_with_gpt # ✨ generate_explanation_with_gpt import 필요
from .quiz_parser import parse_quiz_to_dict, parse_explanation_to_dict # ✨ parse_explanation_to_dict import 필요
from .dboperations import save_quiz_to_db
from .extract_files import extract_text


def index(request):
    form = FileUploadForm()
    # quiz_text = None # 더 이상 필요 없음
    
    if request.method == "POST":
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data["file"]
            question_type = form.cleaned_data["question_type"]
            file_name = form.cleaned_data["file_name"] or "Untitled"
            upload_folder = "uploads"
            
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)

            file_path = os.path.join(upload_folder, file.name)
            with open(file_path, "wb") as f:
                for chunk in file.chunks():
                    f.write(chunk)

            try:
                file_text = extract_text(file_path)
                
                if not request.user.is_authenticated:
                    return redirect(reverse('account_login'))
                
                elif file_text:
                    # 1. GPT로 문제와 정답만 생성
                    quiz_text = generate_quiz_with_gpt(file_text, question_type)
                    quiz_dict = parse_quiz_to_dict(quiz_text, question_type)
                    
                    # 2. GPT로 해설만 생성 (문제와 정답 텍스트를 입력으로 사용)
                    # generate_explanation_with_gpt 함수는 generate_quiz_with_gpt와 동일한 모듈(.prompt_builder)에 있다고 가정합니다.
                    # quiz_text를 GPT에게 다시 전달하여 해당 문제에 대한 해설을 요청합니다.
                    explanation_text = generate_explanation_with_gpt(quiz_text, question_type) 
                    
                    # 3. 해설 텍스트를 파싱하여 해설 딕셔너리 생성
                    # parse_explanation_to_dict 함수는 .quiz_parser 모듈에 있다고 가정합니다.
                    explanation_dict = parse_explanation_to_dict(explanation_text)

                    # 4. 문제와 해설 딕셔너리를 분리하여 DB에 저장
                    # save_quiz_to_db 함수는 이제 explanation_dict를 두 번째 인수로 받습니다.
                    
                    save_quiz_to_db(quiz_dict, explanation_dict, request.user, file_name, question_type)

                    # 문제 유형에 따라 다른 뷰로 리다이렉트
                    if question_type == "MCQ":
                        return redirect('multiple')
                    elif question_type == "Short":
                        return redirect('short')
                    else:
                        return redirect('OX')

                else:
                    return render(request, 'quiz_app/index.html', {
                        'error': "파일에서 텍스트를 추출할 수 없습니다.",
                        'form': form
                    })
            except Exception as e:
                # 파일 삭제 로직 추가 (오류 발생 시 업로드 파일 정리)
                if os.path.exists(file_path):
                    os.remove(file_path)
                    
                return render(request, 'quiz_app/index.html', {
                    'error': f"퀴즈 생성 또는 저장 중 오류 발생: {e}",
                    'form': form
                })
        
        # 유효하지 않은 폼 처리 (파일 업로드 실패 등)
        else:
             return render(request, 'quiz_app/index.html', {
                'error': "유효하지 않은 파일 또는 폼 데이터입니다.",
                'form': form
            })

    return render(request, 'quiz_app/index.html', {'form': form})