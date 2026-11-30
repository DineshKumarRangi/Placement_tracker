from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.forms import (
    GoalForm,
    LoginForm,
    ProjectForm,
    StudentProfileForm,
    StudentRegistrationForm,
    StyledPasswordChangeForm,
    UserBasicForm,
)
from accounts.models import Goal, Project, StudentProfile
from core.decorators import student_required


def register_view(request):
    if request.user.is_authenticated:
        return redirect('core:home')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to PrepTrack, {user.display_name}!')
            return redirect('dashboard:student_home')
    else:
        form = StudentRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('core:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.display_name}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url:
                return redirect(next_url)
            if user.is_admin_role:
                return redirect('dashboard:admin_home')
            return redirect('dashboard:student_home')
    else:
        form = LoginForm(request)
    return render(request, 'accounts/login.html', {'form': form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been signed out.')
    return redirect('accounts:login')


@student_required
def profile_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        user_form = UserBasicForm(request.POST, instance=request.user)
        profile_form = StudentProfileForm(request.POST, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')
    else:
        user_form = UserBasicForm(instance=request.user)
        profile_form = StudentProfileForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'profile': profile,
        },
    )


@login_required
def password_change_view(request):
    if request.method == 'POST':
        form = StyledPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been updated successfully.')
            return redirect('accounts:password_change')
    else:
        form = StyledPasswordChangeForm(request.user)
    return render(request, 'accounts/password_change.html', {'form': form})


@student_required
def goal_list_view(request):
    goals = Goal.objects.filter(student=request.user)
    status_filter = request.GET.get('status', 'all')
    if status_filter == 'active':
        goals = goals.filter(is_completed=False)
    elif status_filter == 'completed':
        goals = goals.filter(is_completed=True)

    if request.method == 'POST':
        form = GoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.student = request.user
            goal.save()
            messages.success(request, 'Goal added successfully.')
            return redirect('accounts:goals')
    else:
        form = GoalForm()

    all_goals = Goal.objects.filter(student=request.user)
    total_count = all_goals.count()
    completed_count = all_goals.filter(is_completed=True).count()
    return render(
        request,
        'accounts/goals.html',
        {
            'goals': goals,
            'form': form,
            'status_filter': status_filter,
            'total_count': total_count,
            'completed_count': completed_count,
        },
    )


@student_required
def goal_edit_view(request, pk):
    goal = get_object_or_404(Goal, pk=pk, student=request.user)
    if request.method == 'POST':
        form = GoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
            messages.success(request, 'Goal updated.')
            return redirect('accounts:goals')
    else:
        form = GoalForm(instance=goal)
    return render(request, 'accounts/goal_form.html', {'form': form, 'goal': goal})


@student_required
@require_POST
def goal_delete_view(request, pk):
    goal = get_object_or_404(Goal, pk=pk, student=request.user)
    goal.delete()
    messages.success(request, 'Goal deleted.')
    return redirect('accounts:goals')


@student_required
@require_POST
def goal_toggle_view(request, pk):
    goal = get_object_or_404(Goal, pk=pk, student=request.user)
    goal.is_completed = not goal.is_completed
    if goal.is_completed:
        goal.completion_percentage = 100
    else:
        goal.completion_percentage = 50
    goal.save()
    messages.success(request, f'Goal "{goal.title}" updated.')
    return redirect('accounts:goals')


@student_required
def project_list_view(request):
    projects = Project.objects.filter(student=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.student = request.user
            project.save()
            messages.success(request, f'Added project "{project.title}".')
            return redirect('accounts:projects')
    else:
        form = ProjectForm()
    return render(
        request,
        'accounts/projects.html',
        {'projects': projects, 'form': form},
    )


@student_required
def project_edit_view(request, pk):
    project = get_object_or_404(Project, pk=pk, student=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, f'Updated project "{project.title}".')
            return redirect('accounts:projects')
    else:
        form = ProjectForm(instance=project)
    return render(request, 'accounts/project_form.html', {'form': form, 'project': project})


@student_required
@require_POST
def project_delete_view(request, pk):
    project = get_object_or_404(Project, pk=pk, student=request.user)
    title = project.title
    project.delete()
    messages.success(request, f'Deleted project "{title}".')
    return redirect('accounts:projects')
