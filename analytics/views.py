import csv
import json
from datetime import timedelta

from django.db.models import Avg, Count, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from companies.models import Application
from core.decorators import student_required
from core.services import calculate_readiness_score
from interviews.models import MockInterview
from planner.models import StudySession, StudyTask
from preparation.models import AptitudeLog, Problem, SQLQuestion, SubjectProgress, Topic


def _resolve_date_range(range_key):
    today = timezone.localdate()
    if range_key == '7d':
        return today - timedelta(days=6), today
    if range_key == '30d':
        return today - timedelta(days=29), today
    if range_key == '90d':
        return today - timedelta(days=89), today
    return None, today


@student_required
def analytics_overview_view(request):
    user = request.user
    range_key = request.GET.get('range', '30d')
    start_date, end_date = _resolve_date_range(range_key)

    readiness = calculate_readiness_score(user)
    solved_statuses = [Problem.STATUS_SOLVED, Problem.STATUS_REVISION]

    problems_qs = Problem.objects.filter(student=user, status__in=solved_statuses)
    sql_qs = SQLQuestion.objects.filter(student=user, status__in=solved_statuses)
    apt_qs = AptitudeLog.objects.filter(student=user)
    tasks_qs = StudyTask.objects.filter(student=user, is_completed=True)
    sessions_qs = StudySession.objects.filter(student=user, is_completed=True)
    mocks_qs = MockInterview.objects.filter(student=user)
    apps_qs = Application.objects.filter(student=user)

    if start_date:
        problems_qs = problems_qs.filter(date_solved__gte=start_date, date_solved__lte=end_date)
        sql_qs = sql_qs.filter(date_solved__gte=start_date, date_solved__lte=end_date)
        apt_qs = apt_qs.filter(date__gte=start_date, date__lte=end_date)
        tasks_qs = tasks_qs.filter(task_date__gte=start_date, task_date__lte=end_date)
        sessions_qs = sessions_qs.filter(session_date__gte=start_date, session_date__lte=end_date)
        mocks_qs = mocks_qs.filter(interview_date__gte=start_date, interview_date__lte=end_date)

    # DSA trend by date
    dsa_by_date = (
        problems_qs.exclude(date_solved__isnull=True)
        .values('date_solved')
        .annotate(cnt=Count('id'))
        .order_by('date_solved')
    )
    dsa_labels = [row['date_solved'].strftime('%b %d') for row in dsa_by_date]
    dsa_counts = [row['cnt'] for row in dsa_by_date]

    # Subject completion
    subj_labels = []
    subj_pcts = []
    for code, label in Topic.SUBJECT_CHOICES:
        total_t = Topic.objects.filter(category=Topic.CATEGORY_SUBJECT, parent_subject=code).count()
        done_t = SubjectProgress.objects.filter(
            student=user,
            topic__parent_subject=code,
            status__in=[SubjectProgress.STATUS_COMPLETED, SubjectProgress.STATUS_REVISED],
        ).count()
        subj_labels.append(label)
        subj_pcts.append(int(round((done_t / total_t) * 100)) if total_t > 0 else 0)

    # Aptitude accuracy by date
    apt_ordered = apt_qs.order_by('date', 'created_at')
    apt_labels = [a.date.strftime('%b %d') for a in apt_ordered]
    apt_acc = [float(a.accuracy_percentage) for a in apt_ordered]

    # Study hours consistency by date
    study_by_date = (
        tasks_qs.values('task_date')
        .annotate(mins=Sum('duration_minutes'))
        .order_by('task_date')
    )
    study_labels = [row['task_date'].strftime('%b %d') for row in study_by_date]
    study_hours = [round((row['mins'] or 0) / 60.0, 2) for row in study_by_date]

    # Applications summary
    app_labels = [label for _, label in Application.STATUS_CHOICES]
    app_counts = [apps_qs.filter(status=code).count() for code, _ in Application.STATUS_CHOICES]

    # Mock interview ratings
    mocks_ordered = mocks_qs.order_by('interview_date')
    mock_labels = [m.interview_date.strftime('%b %d') for m in mocks_ordered]
    mock_ratings = [m.self_rating for m in mocks_ordered]

    charts_data = {
        'dsa': {'labels': dsa_labels, 'counts': dsa_counts},
        'subjects': {'labels': subj_labels, 'pcts': subj_pcts},
        'aptitude': {'labels': apt_labels, 'acc': apt_acc},
        'study': {'labels': study_labels, 'hours': study_hours},
        'apps': {'labels': app_labels, 'counts': app_counts},
        'mocks': {'labels': mock_labels, 'ratings': mock_ratings},
    }

    total_study_mins = (tasks_qs.aggregate(m=Sum('duration_minutes'))['m'] or 0) + (
        sessions_qs.aggregate(m=Sum('duration_minutes'))['m'] or 0
    )
    summary = {
        'dsa_solved': problems_qs.count(),
        'sql_solved': sql_qs.count(),
        'apt_tests': apt_qs.count(),
        'apt_avg': round(float(apt_qs.aggregate(a=Avg('accuracy_percentage'))['a'] or 0), 1),
        'study_hours': round(total_study_mins / 60.0, 1),
        'mocks_count': mocks_qs.count(),
        'mock_avg': round(float(mocks_qs.aggregate(a=Avg('performance_score'))['a'] or 0), 1),
        'apps_total': apps_qs.count(),
        'offers': apps_qs.filter(status=Application.STATUS_SELECTED).count(),
    }

    return render(
        request,
        'analytics/overview.html',
        {
            'range_key': range_key,
            'readiness': readiness,
            'summary': summary,
            'charts_json': json.dumps(charts_data),
        },
    )


@student_required
def export_csv_view(request):
    user = request.user
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="preptrack_report_{user.username}.csv"'
    writer = csv.writer(response)

    readiness = calculate_readiness_score(user)
    writer.writerow(['PrepTrack Student Preparation Report', user.display_name, user.email])
    writer.writerow(['Overall Readiness Score (%)', readiness['total_score']])
    writer.writerow(['DSA Score', readiness['dsa_score'], 'Subjects Score', readiness['subjects_score'], 'Aptitude Score', readiness['aptitude_score']])
    writer.writerow([])

    writer.writerow(['--- DSA Problems ---'])
    writer.writerow(['Title', 'Platform', 'Topic', 'Difficulty', 'Status', 'Date Solved', 'Time (min)'])
    for p in Problem.objects.filter(student=user).select_related('topic'):
        writer.writerow([
            p.title,
            p.get_platform_display(),
            p.topic.name if p.topic else '',
            p.get_difficulty_display(),
            p.get_status_display(),
            p.date_solved or '',
            p.time_taken_minutes or '',
        ])

    writer.writerow([])
    writer.writerow(['--- Aptitude Logs ---'])
    writer.writerow(['Test Name', 'Category', 'Correct', 'Total', 'Accuracy (%)', 'Date'])
    for a in AptitudeLog.objects.filter(student=user).select_related('category'):
        writer.writerow([
            a.test_name,
            a.category.name if a.category else '',
            a.correct_answers,
            a.total_questions,
            a.accuracy_percentage,
            a.date,
        ])

    writer.writerow([])
    writer.writerow(['--- Company Applications ---'])
    writer.writerow(['Company', 'Role', 'CTC', 'Status', 'Applied Date'])
    for app in Application.objects.filter(student=user).select_related('company'):
        writer.writerow([
            app.company.name,
            app.company.job_role,
            app.company.package_ctc,
            app.get_status_display(),
            app.applied_date or '',
        ])

    return response
