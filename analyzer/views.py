from django.views.generic import TemplateView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .utils import extract_and_compare_skills


class HomeView(TemplateView):
    """Serves the single-page frontend."""

    template_name = "index.html"


class AnalyzeSkillGapView(APIView):
    """
    POST /api/analyze/
    Body: {"resume_text": "...", "jd_text": "..."}
    Returns matched skills, missing skills, and match percentage.
    """

    def post(self, request):
        resume_text = (request.data.get("resume_text") or "").strip()
        jd_text = (request.data.get("jd_text") or "").strip()

        if not resume_text or not jd_text:
            return Response(
                {"error": "Both resume_text and jd_text are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = extract_and_compare_skills(resume_text, jd_text)
        except ValueError as exc:
            return Response(
                {"error": str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as exc:  # noqa: BLE001 - surface a clean error to the client
            return Response(
                {"error": f"Analysis failed: {exc}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(result, status=status.HTTP_200_OK)
