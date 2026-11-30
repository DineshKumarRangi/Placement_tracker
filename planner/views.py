from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.decorators import student_required
from core.services import get_in_app_reminders
from planner.forms import StudySessionForm, StudyTaskForm
from planner.models import StudySession, StudyTask


@student_required
def planner_view(request):
    user = request.user
    today = timezone.localdate()

    # Week offset navigation (?week=0, ?week=1, ?week=-1)
    try:
        week_offset = int(request.GET.get('week', 0))
    except ValueError:
        week_offset = 0

    week_start = today - timedelta(days=today.weekday()) + timedelta(weeks=week_offset)
    week_end = week_start + timedelta(days=6)

    if request.method == 'POST':
        form = StudyTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.student = user
            task.save()
            messages.success(request, f'Added "{task.title}" to your study planner.')
            return redirect(f"{request.path}?week={week_offset}")
    else:
        form = StudyTaskForm(initial={'task_date': today})

    week_tasks = StudyTask.objects.filter(
        student=user,
        task_date__gte=week_start,
        task_date__lte=week_end,
    )

    days = []
    for i in range(7):
        d = week_start + timedelta(days=i)
        day_tasks = [t for t in week_tasks if t.task_date == d]
        total_t = len(day_tasks)
        done_t = sum(1 for t in day_tasks if t.is_completed)
        pct = int(round((done_t / total_t) * 100)) if total_t > 0 else 0
        days.append(
            {
                'date': d,
                'is_today': d == today,
                'tasks': day_tasks,
                'total': total_t,
                'done': done_t,
                'pct': pct,
            }
        )

    planned_minutes = sum(t.duration_minutes for t in week_tasks)
    completed_minutes = sum(t.duration_minutes for t in week_tasks if t.is_completed)
    planned_hours = round(planned_minutes / 60.0, 1)
    completed_hours = round(completed_minutes / 60.0, 1)

    reminders = get_in_app_reminders(user)

    return render(
        request,
        'planner/planner.html',
        {
            'form': form,
            'days': days,
            'week_start': week_start,
            'week_end': week_end,
            'week_offset': week_offset,
            'prev_week': week_offset - 1,
            'next_week': week_offset + 1,
            'planned_hours': planned_hours,
            'completed_hours': completed_hours,
            'reminders': reminders,
        },
    )


@student_required
def task_edit_view(request, pk):
    task = get_object_or_404(StudyTask, pk=pk, student=request.user)
    if request.method == 'POST':
        form = StudyTaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Study task updated.')
            return redirect('planner:planner')
    else:
        form = StudyTaskForm(instance=task)
    return render(request, 'planner/task_form.html', {'form': form, 'task': task})


@student_required
@require_POST
def task_toggle_view(request, pk):
    task = get_object_or_404(StudyTask, pk=pk, student=request.user)
    task.is_completed = not task.is_completed
    task.save()

    if task.is_completed and task.recurrence != StudyTask.RECURRENCE_NONE:
        delta = timedelta(days=1) if task.recurrence == StudyTask.RECURRENCE_DAILY else timedelta(days=7)
        next_date = task.task_date + delta
        StudyTask.objects.get_or_create(
            student=request.user,
            title=task.title,
            task_date=next_date,
            defaults={
                'category': task.category,
                'duration_minutes': task.duration_minutes,
                'priority': task.priority,
                'recurrence': task.recurrence,
                'notes': task.notes,
            },
        )
        messages.success(request, f'Completed "{task.title}" and scheduled next occurrence for {next_date.strftime("%b %d")}.')

    next_url = request.META.get('HTTP_REFERER') or 'planner:planner'
    return redirect(next_url)


@student_required
@require_POST
def task_delete_view(request, pk):
    task = get_object_or_404(StudyTask, pk=pk, student=request.user)
    task.delete()
    messages.success(request, 'Study task deleted.')
    return redirect('planner:planner')


@student_required
@require_POST
def send_email_reminder_view(request):
    """Send a summary of active reminders to the student's registered email."""
    reminders = get_in_app_reminders(request.user)
    if not reminders:
        messages.info(request, 'No active reminders to email right now.')
        return redirect('planner:planner')

    lines = [f"Hi {request.user.display_name},\n\nHere are your active PrepTrack reminders:\n"]
    for r in reminders:
        lines.append(f"- [{r['type'].upper()}] {r['title']}: {r['subtitle']}")
    lines.append('\nStay consistent!\n— PrepTrack')

    send_mail(
        subject='PrepTrack: Your Placement Preparation Reminders',
        message='\n'.join(lines),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[request.user.email],
        fail_silently=True,
    )
    messages.success(request, f'Reminder digest sent to {request.user.email}.')
    return redirect('planner:planner')


@student_required
def session_list_view(request):
    user = request.user
    today = timezone.localdate()
    week_start = today - timedelta(days=today.weekday())

    if request.method == 'POST':
        form = StudySessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.student = user
            session.save()
            messages.success(request, f'Logged study session: {session.subject} ({session.duration_minutes}m).')
            return redirect('planner:session_list')
    else:
        form = StudySessionForm(initial={'session_date': today, 'is_completed': True})

    sessions = StudySession.objects.filter(student=user)
    total_sessions = sessions.count()
    week_minutes = sum(s.duration_minutes for s in sessions.filter(session_date__gte=week_start, is_completed=True))
    today_count = sessions.filter(session_date=today).count()
    total_hours = round(sum(s.duration_minutes for s in sessions if s.is_completed) / 60.0, 1)

    return render(
        request,
        'planner/session_list.html',
        {
            'sessions': sessions[:50],
            'form': form,
            'total_sessions': total_sessions,
            'week_hours': round(week_minutes / 60.0, 1),
            'today_count': today_count,
            'total_hours': total_hours,
        },
    )


@student_required
@require_POST
def session_delete_view(request, pk):
    session = get_object_or_404(StudySession, pk=pk, student=request.user)
    session.delete()
    messages.success(request, 'Study session deleted.')
    return redirect('planner:session_list')
