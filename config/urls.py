from django.contrib import admin
from django.urls import include, path

from core import views

from .module_urls import urlpatterns as module_patterns

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("search/", views.search, name="search"),
    path("about/", views.about, name="about"),
    path("accounts/", include("accounts.urls")),
    path("admin/", admin.site.urls),
    *module_patterns,
]
