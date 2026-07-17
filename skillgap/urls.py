from django.contrib import admin
from django.urls import path, include

from analyzer.views import HomeView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("analyzer.urls")),
    path("", HomeView.as_view(), name="home"),
]
