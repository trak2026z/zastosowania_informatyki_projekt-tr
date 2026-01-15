from django.urls import path
from .views import project_list, project_create, project_detail

from .views import (
    project_list,
    project_create,
    project_detail,
    project_add_user,
    register,
    task_create,
    task_toggle_status,
    my_invitations,
    accept_invitation,
    reject_invitation,
    notification_list,
    mark_notification_read,
    task_delete,
    project_delete
)

urlpatterns = [
    path("", project_list, name="project_list"),
    path("projects/create/", project_create, name="project_create"),
    path("projects/<int:project_id>/", project_detail, name="project_detail"),
    path(
        "projects/<int:project_id>/add-user/",
        project_add_user,
        name="project_add_user"
    ),
    path("register/", register, name="register"),
    path(
    "projects/<int:project_id>/tasks/create/",
    task_create,
    name="task_create"
    ),
    path(
    "tasks/<int:task_id>/toggle/",
    task_toggle_status,
    name="task_toggle_status"
    ),
    path("invitations/", my_invitations, name="my_invitations"),
    path("invitations/<int:member_id>/accept/", accept_invitation, name="accept_invitation"),
    path("invitations/<int:member_id>/reject/", reject_invitation, name="reject_invitation"),
    path("notifications/", notification_list, name="notifications"),
path(
    "notifications/<int:notification_id>/read/",
    mark_notification_read,
    name="notification_read"
),
path(
    "tasks/<int:task_id>/delete/",
    task_delete,
    name="task_delete"
),
path(
    "projects/<int:project_id>/delete/",
    project_delete,
    name="project_delete"
),







]
