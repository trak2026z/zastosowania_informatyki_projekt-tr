from django.urls import path
from .views import project_list, project_create, project_detail

urlpatterns = [
    path("", project_list, name="project_list"),
    path("projects/create/", project_create, name="project_create"),
    path("projects/<int:project_id>/", project_detail, name="project_detail"),
]
