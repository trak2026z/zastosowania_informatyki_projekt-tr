from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import HttpResponse

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from .models import Project, ProjectMember, Task
from core.models import Notification
from django.utils import timezone




# ======================
# PROJECTS
# ======================

@login_required
def project_list(request):
    memberships = ProjectMember.objects.filter(
        user=request.user,
        status=ProjectMember.STATUS_ACCEPTED
    )
    projects = [m.project for m in memberships]

    return render(request, "core/project_list.html", {
        "projects": projects
        
    })


@login_required
def project_create(request):
    if request.method == "POST":
        name = request.POST.get("name")

        if name:
            project = Project.objects.create(
                name=name,
                owner=request.user
            )

            ProjectMember.objects.create(
                user=request.user,
                project=project,
                is_admin=True,
                status=ProjectMember.STATUS_ACCEPTED
            )

            return redirect("project_list")

    return render(request, "core/project_create.html")


@login_required
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    # tylko zaakceptowani członkowie
    if not ProjectMember.objects.filter(
        project=project,
        user=request.user,
        status=ProjectMember.STATUS_ACCEPTED
    ).exists():
        return redirect("project_list")

    members = ProjectMember.objects.filter(
        project=project,
        status=ProjectMember.STATUS_ACCEPTED
    )

    todo_tasks = Task.objects.filter(project=project, completed=False)
    done_tasks = Task.objects.filter(project=project, completed=True)


    is_admin = ProjectMember.objects.filter(
        project=project,
        user=request.user,
        is_admin=True,
        status=ProjectMember.STATUS_ACCEPTED
    ).exists()

    return render(request, "core/project_detail.html", {
        "project": project,
        "members": members,
        "todo_tasks": todo_tasks,
        "done_tasks": done_tasks,
        "is_admin": is_admin,
    })


# ======================
# USERS / INVITES (TEMP)
# ======================

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from .models import Project, ProjectMember, Notification


@login_required
def project_add_user(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    # tylko admin (zaakceptowany)
    if not ProjectMember.objects.filter(
        project=project,
        user=request.user,
        is_admin=True,
        status=ProjectMember.STATUS_ACCEPTED
    ).exists():
        return redirect("project_detail", project_id=project.id)

    error = None

    if request.method == "POST":
        username = request.POST.get("username")

        try:
            user = User.objects.get(username=username)

            membership, created = ProjectMember.objects.get_or_create(
                project=project,
                user=user,
                defaults={
                    "is_admin": False,
                    "status": ProjectMember.STATUS_PENDING
                }
            )

            # jeśli zaproszenie zostało DOPIERO utworzone
            if created:
                # zapis powiadomienia do DB
                Notification.objects.create(
                    user=user,
                    type=Notification.TYPE_INVITATION,
                    project=project,
                    message=f"You were invited to project '{project.name}'"
                )

                # realtime do zapraszanego użytkownika
                channel_layer = get_channel_layer()
                async_to_sync(channel_layer.group_send)(
                    f"user_{user.id}",
                    {
                        "type": "notification",
                        "message": f"You were invited to project '{project.name}'"
                    }
                )

            return redirect("project_detail", project_id=project.id)

        except User.DoesNotExist:
            error = "User does not exist"

    return render(request, "core/project_add_user.html", {
        "project": project,
        "error": error
    })



# ======================
# AUTH
# ======================

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("project_list")
    else:
        form = UserCreationForm()

    return render(request, "registration/register.html", {
        "form": form
    })


# ======================
# TASKS
# ======================

@login_required
def task_create(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    # tylko admin (zaakceptowany)
    if not ProjectMember.objects.filter(
        project=project,
        user=request.user,
        is_admin=True,
        status=ProjectMember.STATUS_ACCEPTED
    ).exists():
        return redirect("project_detail", project_id=project.id)

    members = ProjectMember.objects.filter(
        project=project,
        status=ProjectMember.STATUS_ACCEPTED
    )

    if request.method == "POST":
        title = request.POST.get("title")
        assigned_to_id = request.POST.get("assigned_to")

        if title:
            assigned_user = None
            if assigned_to_id:
                assigned_user = User.objects.get(id=assigned_to_id)

            task = Task.objects.create(
                title=title,
                project=project,
                assigned_to=assigned_user
            )

            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f"project_{project.id}",
                {
                    "type": "task_created",
                    "task": {
                        "id": task.id,
                        "title": task.title,
                        "assigned_to": task.assigned_to.username if task.assigned_to else None,
                    }
                }
            )

            return redirect("project_detail", project_id=project.id)

    return render(request, "core/task_create.html", {
        "project": project,
        "members": members
    })


@login_required
def task_toggle_status(request, task_id):
    if request.method != "POST":
        return HttpResponse(status=405)

    task = get_object_or_404(Task, id=task_id)
    project = task.project

    # sprawdzenie członkostwa (tylko zaakceptowani)
    member = ProjectMember.objects.filter(
        project=project,
        user=request.user,
        status=ProjectMember.STATUS_ACCEPTED
    ).first()

    if not member:
        return HttpResponse(status=403)

    # LOGIKA UPRAWNIEŃ:
    # - jeśli zadanie ma przypisaną osobę → tylko ona może zmienić status
    # - jeśli nie ma przypisanej osoby → tylko admin
    if task.assigned_to:
        if task.assigned_to != request.user:
            return HttpResponse(status=403)
    else:
        if not member.is_admin:
            return HttpResponse(status=403)

    # zmiana statusu + czas
    was_completed = task.completed

    if task.completed:
        task.mark_uncompleted()
    else:
        task.mark_completed()

    # jeśli zadanie zostało właśnie ukończone
    if not was_completed and task.completed:
        completed_time = task.completed_at.strftime("%H:%M")

        members = ProjectMember.objects.filter(
            project=project,
            status=ProjectMember.STATUS_ACCEPTED
        ).select_related("user")

        channel_layer = get_channel_layer()

        for m in members:
            # zapis do DB
            Notification.objects.create(
                user=m.user,
                type=Notification.TYPE_TASK_COMPLETED,
                project=project,
                task=task,
                message=f"{request.user.username} completed task "
                        f"'{task.title}' at {completed_time}"
            )

        # realtime (user websocket)
        async_to_sync(channel_layer.group_send)(
            f"user_{m.user.id}",
            {
                "type": "notification",
                "message": f"{request.user.username} completed "
                           f"'{task.title}' at {completed_time}"
            }
        )

    # realtime broadcast do projektu
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"project_{project.id}",
        {
            "type": "task_status_changed",
            "task": {
                "id": task.id,
                "completed": task.completed,
                "completed_at": (
                    task.completed_at.isoformat()
                    if task.completed_at else None
                )
            }
        }
    )

    return HttpResponse(status=204)

@login_required
def my_invitations(request):
    invitations = ProjectMember.objects.filter(
        user=request.user,
        status=ProjectMember.STATUS_PENDING
    )

    return render(request, "core/my_invitations.html", {
        "invitations": invitations
    })


@login_required
def accept_invitation(request, member_id):
    membership = get_object_or_404(
        ProjectMember,
        id=member_id,
        user=request.user,
        status=ProjectMember.STATUS_PENDING
    )

    # zmiana statusu
    membership.status = ProjectMember.STATUS_ACCEPTED
    membership.save()

    project = membership.project
    channel_layer = get_channel_layer()

    # 1️⃣ REALTIME: dodanie usera do projektu
    async_to_sync(channel_layer.group_send)(
        f"project_{project.id}",
        {
            "type": "user_added",
            "user": {
                "username": membership.user.username,
                "is_admin": membership.is_admin,
            }
        }
    )

    # 2️⃣ REALTIME: powiadomienie admina (navbar)
    async_to_sync(channel_layer.group_send)(
        f"user_{project.owner.id}",
        {
            "type": "invitation_accepted",
            "username": membership.user.username,
        }
    )

    return redirect("my_invitations")




@login_required
def reject_invitation(request, member_id):
    membership = get_object_or_404(
        ProjectMember,
        id=member_id,
        user=request.user,
        status=ProjectMember.STATUS_PENDING
    )

    membership.status = ProjectMember.STATUS_REJECTED
    membership.save()

    project = membership.project

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"user_{project.owner.id}",
        {
            "type": "invitation_rejected",
            "username": membership.user.username,
        }
    )



    return redirect("my_invitations")

@login_required
def notification_list(request):
    notifications = Notification.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "core/notifications.html", {
        "notifications": notifications
    })


@login_required
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )

    notification.is_read = True
    notification.save()

    return redirect("notifications")

@login_required
def project_delete(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    # tylko admin (zaakceptowany)
    if not ProjectMember.objects.filter(
        project=project,
        user=request.user,
        is_admin=True,
        status=ProjectMember.STATUS_ACCEPTED
    ).exists():
        return redirect("project_list")

    if request.method == "POST":
        members = ProjectMember.objects.filter(
            project=project,
            status=ProjectMember.STATUS_ACCEPTED
        ).select_related("user")

        channel_layer = get_channel_layer()

        # powiadomienia dla wszystkich (oprócz usuwającego)
        for m in members:
            if m.user == request.user:
                continue

            Notification.objects.create(
                user=m.user,
                type=Notification.TYPE_PROJECT_DELETED,
                project=project,
                message=f"Project '{project.name}' was deleted"
            )

            async_to_sync(channel_layer.group_send)(
                f"user_{m.user.id}",
                {
                    "type": "notification",
                    "message": f"Project '{project.name}' was deleted"
                }
            )

        project.delete()
        return redirect("project_list")

    return render(request, "core/project_confirm_delete.html", {
        "project": project
    })

@login_required
def task_delete(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    project = task.project

    # tylko admin projektu (zaakceptowany)
    if not ProjectMember.objects.filter(
        project=project,
        user=request.user,
        is_admin=True,
        status=ProjectMember.STATUS_ACCEPTED
    ).exists():
        return redirect("project_detail", project_id=project.id)

    if request.method == "POST":
        members = ProjectMember.objects.filter(
            project=project,
            status=ProjectMember.STATUS_ACCEPTED
        ).select_related("user")

        channel_layer = get_channel_layer()

        for m in members:
            Notification.objects.create(
                user=m.user,
                type=Notification.TYPE_TASK_DELETED,
                project=project,
                task=task,
                message=f"Task '{task.title}' was deleted"
            )

            async_to_sync(channel_layer.group_send)(
                f"user_{m.user.id}",
                {
                    "type": "notification",
                    "message": f"Task '{task.title}' was deleted"
                }
            )

        task_id = task.id
        task.delete()

        # realtime do projektu (frontend usunie task z listy)
        async_to_sync(channel_layer.group_send)(
            f"project_{project.id}",
            {
                "type": "task_deleted",
                "task_id": task_id
            }
        )

        return redirect("project_detail", project_id=project.id)

    return render(request, "core/task_confirm_delete.html", {
        "task": task
    })
