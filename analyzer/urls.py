from django.urls import path

from .views import AnalyzeSkillGapView

urlpatterns = [
    path("analyze/", AnalyzeSkillGapView.as_view(), name="analyze-skill-gap"),
]
