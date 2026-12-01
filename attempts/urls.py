from django.urls import path
from . import views

urlpatterns = [
 
    # Start examination
    path(
        "quiz/<str:code>/<slug:slug>/start/",
        views.start_attempt,
        name="start_attempt"
    ),

    # Take examination
    path(
        "exam/<uuid:token>/",
        views.take_exam,
        name="take_exam"
    ),

    # Examination result
    path(
        "result/<uuid:token>/",
        views.exam_result,
        name="exam_result"
    ),
]
