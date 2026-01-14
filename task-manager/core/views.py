from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import ProjectMember, Project, Task
from django.shortcuts import get_object_or_404


@login_required
def project_list(request):
    memberships = ProjectMember.objects.filter(user=request.user)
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
                is_admin=True
            )

            return redirect("project_list")

    return render(request, "core/project_create.html")

@login_required
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    # sprawdzenie czy użytkownik należy do projektu
    if not ProjectMember.objects.filter(
        project=project,
        user=request.user
    ).exists():
        return redirect("project_list")

    members = ProjectMember.objects.filter(project=project)
    tasks = Task.objects.filter(project=project)

    is_admin = ProjectMember.objects.filter(
        project=project,
        user=request.user,
        is_admin=True
    ).exists()

    return render(request, "core/project_detail.html", {
        "project": project,
        "members": members,
        "tasks": tasks,
        "is_admin": is_admin,
    })