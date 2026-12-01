from datetime import timedelta
from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.http import HttpResponseForbidden
from examinations.models import Quiz, Question, Option
from .models import Student, Attempt, StudentAnswer
from .forms import StudentDetailsForm


def start_attempt(request, code, slug):
    quiz = get_object_or_404(
        Quiz,
        code=code,
        slug=slug,
        is_published=True
    )

    if not quiz.is_open:
        return HttpResponseForbidden(
            "This examination is not currently available."
        )

    if request.method == "POST":
        form = StudentDetailsForm(request.POST)

        if form.is_valid():
            student = form.save()
            now = timezone.now()

            attempt = Attempt.objects.create(
                student=student,
                quiz=quiz,
                started_at=now,
                deadline=now + timedelta(
                    minutes=quiz.duration_minutes
                )
            )

            return redirect("take_exam", token=attempt.token)

    else:
        form = StudentDetailsForm()

    return render(
        request,
        "students/student_details.html",
        {
            "quiz": quiz,
            "form": form
        }
    )

def take_exam(request, token):
    attempt = get_object_or_404(Attempt, token=token)
    if attempt.is_submitted:
        return redirect("exam_result", token=token)
    if timezone.now() >= attempt.deadline:
        submit_attempt(attempt)
        return redirect("exam_result", token=token)
    questions = attempt.quiz.questions.prefetch_related("options").all()
    if request.method == "POST":
        with transaction.atomic():
            for question in questions:
                selected_id = request.POST.get(f"question_{question.id}")
                option = Option.objects.filter(pk=selected_id, question=question).first() if selected_id else None
                StudentAnswer.objects.update_or_create(
                    attempt=attempt, question=question, defaults={"selected_option": option})
            if request.POST.get("submit_exam") == "1":
                submit_attempt(attempt)
                return redirect("exam_result", token=token)
    remaining = max(0, int((attempt.deadline - timezone.now()).total_seconds()))
    saved = {a.question_id: a.selected_option_id for a in attempt.answers.all()}
    return render(request, "examinations/take_exam.html",
                  {"attempt": attempt, "questions": questions, "remaining": remaining, "saved": saved})

def submit_attempt(attempt):
    if attempt.is_submitted:
        return
    score = 0
    for answer in attempt.answers.select_related("selected_option", "question"):
        if answer.selected_option and answer.selected_option.is_correct:
            score += answer.question.marks
    attempt.score = score
    attempt.submitted_at = timezone.now()
    attempt.is_submitted = True
    attempt.save(update_fields=["score", "submitted_at", "is_submitted"])

def exam_result(request, token):
    attempt = get_object_or_404(
        Attempt,
        token=token,
        is_submitted=True
    )

    questions = attempt.quiz.questions.prefetch_related("options").all()

    student_answers = StudentAnswer.objects.filter(
        attempt=attempt
    ).select_related("selected_option")

    answer_map = {
        answer.question_id: answer.selected_option_id
        for answer in student_answers
    }

    question_reviews = []

    for question in questions:
        question_reviews.append({
            "question": question,
            "selected_option_id": answer_map.get(question.id),
        })

    return render(request, "students/result.html", {
        "attempt": attempt,
        "questions": questions,
        "question_reviews": question_reviews,
    })
