from django import forms
from .models import Quiz
class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ["course", "title", "instructions", "duration_minutes", "starts_at",
                  "ends_at", "total_marks", "pass_mark", "is_published",
                  "allow_retake", "show_result_immediately"]
        widgets = {
            "starts_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "ends_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "instructions": forms.Textarea(attrs={"rows": 4}),
        }
