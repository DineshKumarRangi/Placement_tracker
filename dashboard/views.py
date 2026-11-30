import json
from datetime import timedelta

from django.db.models import Avg, Count, Q, Sum
from django.shortcuts import render
from django.utils import timezone

from accounts.models import User
from companies.models import Application, Company, InterviewRound
from core.decorators import admin_required, student_required
from core.services import calculate_readiness_score, calculate_study_streak
from interviews.models import MockInterview
from planner.models import StudySession, StudyTask
from preparation.models import AptitudeLog, Problem, SQLQuestion, SubjectProgress, Topic
from resources.models import Announcement


@student_required
def student_dashboard_view(request):
    user = request.user
    today = timezone.localdate()

    # Core KPIs
    solved_statuses = [Problem.STATUS_SOLVED, Problem.STATUS_REVISION]
    dsa_solved_count = Problem.objects.filter(student=user, status__in=solved_statuses).count()

    total_subject_topics = Topic.objects.filter(category=Topic.CATEGORY_SUBJECT).count()
    completed_subject_topics = SubjectProgress.objects.filter(
        student=user,
        status__in=[SubjectProgress.STATUS_COMPLETED, SubjectProgress.STATUS_REVISED],
    ).count()
    subject_completion_pct = (
        int(round((completed_subject_topics / total_subject_topics) * 100))
        if total_subject_topics > 0
        else 0
    )

    apt_stats = AptitudeLog.objects.filter(student=user).aggregate(
        total_tests=Count('id'),
        avg_accuracy=Avg('accuracy_percentage'),
    )
    apt_tests_count = apt_stats['total_tests'] or 0
    apt_avg_accuracy = round(float(apt_stats['avg_accuracy'] or 0), 1)

    active_apps_count = Application.objects.filter(
        student=user,
        status__in=[
            Application.STATUS_INTERESTED,
            Application.STATUS_APPLIED,
            Application.STATUS_OA,
            Application.STATUS_TECHNICAL,
            Application.STATUS_HR,
        ],
    ).count()

    sql_total_count = SQLQuestion.objects.filter(student=user).count()
    sql_solved_count = SQLQuestion.objects.filter(student=user, status__in=solved_statuses).count()

    mock_interviews_count = MockInterview.objects.filter(student=user).count()
    readiness = calculate_readiness_score(user)
    streak_days = calculate_study_streak(user)

    upcoming_interviews = (
        InterviewRound.objects.filter(
            application__student=user,
            round_date__gte=today,
            result=InterviewRound.RESULT_PENDING,
        )
        .select_related('application__company')
        .order_by('round_date')[:4]
    )

    weak_topics = [
        sp for sp in SubjectProgress.objects.filter(student=user).select_related('topic')
        if sp.is_weak_topic
    ][:5]

    suggestions = []
    if readiness['dsa_score'] < 50:
        suggestions.append('Solve 2-3 Medium DSA problems daily to boost your DSA score.')
    if readiness.get('sql_score', 0) < 60:
        suggestions.append('Practice SQL Window Functions & Joins in the SQL Preparation module.')
    if readiness['subjects_score'] < 60:
        suggestions.append('Complete pending Core CS topics (OS, DBMS, CN) to raise your foundation.')
    if readiness['interview_resume_score'] < 60:
        suggestions.append('Schedule a mock interview and complete all 9 resume checklist items.')
    if not suggestions:
        suggestions.append('Great momentum! Keep revising weak topics and applying to target companies.')

    # Upcoming deadlines (next 14 days)
    upcoming_deadlines = (
        Application.objects.filter(
            student=user,
            company__application_deadline__gte=today,
            company__application_deadline__lte=today + timedelta(days=14),
        )
        .exclude(status=Application.STATUS_REJECTED)
        .select_related('company')
        .order_by('company__application_deadline')[:5]
    )

    # Today's study tasks
    todays_tasks = StudyTask.objects.filter(student=user, task_date=today).order_by('is_completed', '-priority')[:6]

    # Recent announcements
    announcements = Announcement.objects.filter(is_active=True)[:3]

    # Recent activities (last few items across modules)
    recent_activities = []
    for p in Problem.objects.filter(student=user).order_by('-updated_at')[:4]:
        recent_activities.append(
            {
                'icon': 'code-2',
                'color': 'indigo',
                'title': f"{p.title} ({p.get_status_display()})",
                'meta': f"{p.get_platform_display()} · {p.get_difficulty_display()}",
                'timestamp': p.updated_at,
            }
        )
    for a in AptitudeLog.objects.filter(student=user).order_by('-created_at')[:3]:
        recent_activities.append(
            {
                'icon': 'brain',
                'color': 'violet',
                'title': f"Aptitude: {a.test_name}",
                'meta': f"{a.accuracy_percentage}% accuracy ({a.correct_answers}/{a.total_questions})",
                'timestamp': a.created_at,
            }
        )
    for m in MockInterview.objects.filter(student=user).order_by('-created_at')[:3]:
        recent_activities.append(
            {
                'icon': 'mic',
                'color': 'emerald',
                'title': f"Mock: {m.get_interview_type_display()}",
                'meta': f"Self-rating {m.self_rating}/5",
                'timestamp': m.created_at,
            }
        )
    recent_activities.sort(key=lambda x: x['timestamp'], reverse=True)
    recent_activities = recent_activities[:6]

    # Chart 1: Weekly preparation activity (last 7 days)
    week_labels = []
    week_problems = []
    week_study_hours = []
    for offset in range(6, -1, -1):
        d = today - timedelta(days=offset)
        week_labels.append(d.strftime('%a'))
        week_problems.append(
            Problem.objects.filter(student=user, date_solved=d, status__in=solved_statuses).count()
        )
        task_mins = (
            StudyTask.objects.filter(student=user, task_date=d, is_completed=True).aggregate(
                s=Sum('duration_minutes')
            )['s']
            or 0
        )
        sess_mins = (
            StudySession.objects.filter(student=user, session_date=d, is_completed=True).aggregate(
                s=Sum('duration_minutes')
            )['s']
            or 0
        )
        week_study_hours.append(round((task_mins + sess_mins) / 60.0, 2))

    # Chart 2: DSA difficulty distribution
    diff_counts = {
        'Easy': Problem.objects.filter(student=user, difficulty=Problem.DIFFICULTY_EASY, status__in=solved_statuses).count(),
        'Medium': Problem.objects.filter(student=user, difficulty=Problem.DIFFICULTY_MEDIUM, status__in=solved_statuses).count(),
        'Hard': Problem.objects.filter(student=user, difficulty=Problem.DIFFICULTY_HARD, status__in=solved_statuses).count(),
    }

    # Chart 3: Subject-wise preparation progress
    subject_labels = []
    subject_pcts = []
    for code, label in Topic.SUBJECT_CHOICES:
        total_t = Topic.objects.filter(category=Topic.CATEGORY_SUBJECT, parent_subject=code).count()
        done_t = SubjectProgress.objects.filter(
            student=user,
            topic__parent_subject=code,
            status__in=[SubjectProgress.STATUS_COMPLETED, SubjectProgress.STATUS_REVISED],
        ).count()
        pct = int(round((done_t / total_t) * 100)) if total_t > 0 else 0
        subject_labels.append(label)
        subject_pcts.append(pct)

    # Chart 4: Application status distribution
    app_labels = []
    app_counts = []
    for code, label in Application.STATUS_CHOICES:
        cnt = Application.objects.filter(student=user, status=code).count()
        app_labels.append(label)
        app_counts.append(cnt)

    charts_data = {
        'weekly': {
            'labels': week_labels,
            'problems': week_problems,
            'hours': week_study_hours,
        },
        'difficulty': {
            'labels': list(diff_counts.keys()),
            'counts': list(diff_counts.values()),
        },
        'subjects': {
            'labels': subject_labels,
            'percentages': subject_pcts,
        },
        'applications': {
            'labels': app_labels,
            'counts': app_counts,
        },
    }

    return render(
        request,
        'dashboard/student_dashboard.html',
        {
            'dsa_solved_count': dsa_solved_count,
            'sql_solved_count': sql_solved_count,
            'sql_total_count': sql_total_count,
            'subject_completion_pct': subject_completion_pct,
            'apt_tests_count': apt_tests_count,
            'apt_avg_accuracy': apt_avg_accuracy,
            'active_apps_count': active_apps_count,
            'mock_interviews_count': mock_interviews_count,
            'readiness': readiness,
            'streak_days': streak_days,
            'upcoming_deadlines': upcoming_deadlines,
            'upcoming_interviews': upcoming_interviews,
            'weak_topics': weak_topics,
            'suggestions': suggestions,
            'todays_tasks': todays_tasks,
            'announcements': announcements,
            'recent_activities': recent_activities,
            'charts_json': json.dumps(charts_data),
        },
    )


@admin_required
def admin_dashboard_view(request):
    students_qs = User.objects.filter(role=User.ROLE_STUDENT, is_superuser=False)
    total_students = students_qs.count()
    active_students = students_qs.filter(is_active=True).count()
    total_companies = Company.objects.filter(is_official_drive=True).count()
    total_applications = Application.objects.count()
    total_offers = Application.objects.filter(status=Application.STATUS_OFFERED).count()
    total_problems_solved = Problem.objects.filter(
        status__in=[Problem.STATUS_SOLVED, Problem.STATUS_REVISION]
    ).count()

    recent_students = students_qs.select_related('student_profile').order_by('-date_joined')[:6]
    recent_drives = Company.objects.filter(is_official_drive=True).order_by('-created_at')[:5]

    return render(
        request,
        'dashboard/admin_dashboard.html',
        {
            'total_students': total_students,
            'active_students': active_students,
            'total_companies': total_companies,
            'total_applications': total_applications,
            'total_offers': total_offers,
            'total_problems_solved': total_problems_solved,
            'recent_students': recent_students,
            'recent_drives': recent_drives,
        },
    )
