from datetime import timedelta

from django.db.models import Avg, Sum
from django.utils import timezone

from accounts.models import Goal, StudentProfile
from companies.models import Application, Company, InterviewRound
from interviews.models import MockInterview, Resume
from planner.models import StudySession, StudyTask
from preparation.models import AptitudeLog, Problem, SQLQuestion, SubjectProgress, Topic


def calculate_readiness_score(user):
    """
    Compute overall placement readiness score (0-100) from actual DB records.

    Weights:
    - DSA & Coding (25%): Weighted solved points (Easy=1, Medium=2, Hard=3), 100 pts = 100%
    - SQL Preparation (10%): % of SQL questions solved or attempted
    - Core CS Subjects (25%): % of core subject topics Completed or Revised
    - Aptitude (15%): Average accuracy % across logged tests
    - Interviews & Resume (15%): 50% mock interviews (target 4 mocks) + 50% active resume readiness
    - Consistency & Goals (10%): 50% weekly study hours vs target + 50% average goal completion
    """
    # 1. DSA Score (25%)
    solved_qs = Problem.objects.filter(
        student=user,
        status__in=[Problem.STATUS_SOLVED, Problem.STATUS_REVISION],
    )
    dsa_points = 0
    for p in solved_qs.only('difficulty'):
        if p.difficulty == Problem.DIFFICULTY_EASY:
            dsa_points += 1
        elif p.difficulty == Problem.DIFFICULTY_MEDIUM:
            dsa_points += 2
        else:
            dsa_points += 3
    dsa_score = min(100, int(round((dsa_points / 100.0) * 100)))

    # 2. SQL Score (10%)
    total_sql = SQLQuestion.objects.filter(student=user).count()
    solved_sql = SQLQuestion.objects.filter(
        student=user,
        status__in=[Problem.STATUS_SOLVED, Problem.STATUS_REVISION],
    ).count()
    sql_score = int(round((solved_sql / total_sql) * 100)) if total_sql > 0 else 0

    # 3. Core Subjects Score (25%)
    total_subject_topics = Topic.objects.filter(category=Topic.CATEGORY_SUBJECT).count()
    completed_subject_topics = SubjectProgress.objects.filter(
        student=user,
        status__in=[SubjectProgress.STATUS_COMPLETED, SubjectProgress.STATUS_REVISED],
    ).count()
    subjects_score = (
        int(round((completed_subject_topics / total_subject_topics) * 100))
        if total_subject_topics > 0
        else 0
    )

    # 4. Aptitude Score (15%)
    apt_avg = AptitudeLog.objects.filter(student=user).aggregate(avg=Avg('accuracy_percentage'))['avg']
    aptitude_score = min(100, int(round(float(apt_avg)))) if apt_avg is not None else 0

    # 5. Interviews & Resume Score (15%)
    mock_count = MockInterview.objects.filter(student=user).count()
    mock_pct = min(100, int(round((mock_count / 4.0) * 100)))
    active_resume = Resume.objects.filter(student=user, is_active=True).first()
    if not active_resume:
        active_resume = Resume.objects.filter(student=user).first()
    resume_pct = active_resume.readiness_percentage if active_resume else 0
    interview_resume_score = int(round((mock_pct + resume_pct) / 2.0))

    # 6. Consistency & Goals Score (10%)
    today = timezone.localdate()
    week_start = today - timedelta(days=today.weekday())
    # Include both StudyTask minutes and StudySession minutes
    task_minutes = (
        StudyTask.objects.filter(
            student=user,
            is_completed=True,
            task_date__gte=week_start,
            task_date__lte=today,
        ).aggregate(total=Sum('duration_minutes'))['total']
        or 0
    )
    session_minutes = (
        StudySession.objects.filter(
            student=user,
            is_completed=True,
            session_date__gte=week_start,
            session_date__lte=today,
        ).aggregate(total=Sum('duration_minutes'))['total']
        or 0
    )
    profile = StudentProfile.objects.filter(user=user).first()
    weekly_target_hours = profile.weekly_study_hours_target if profile else 20
    weekly_hours = (task_minutes + session_minutes) / 60.0
    study_pct = min(100, int(round((weekly_hours / max(weekly_target_hours, 1)) * 100)))

    goal_avg = Goal.objects.filter(student=user).aggregate(avg=Avg('completion_percentage'))['avg']
    goals_pct = int(round(float(goal_avg))) if goal_avg is not None else 0
    consistency_goals_score = int(round((study_pct + goals_pct) / 2.0))

    total_score = int(
        round(
            dsa_score * 0.25
            + sql_score * 0.10
            + subjects_score * 0.25
            + aptitude_score * 0.15
            + interview_resume_score * 0.15
            + consistency_goals_score * 0.10
        )
    )

    return {
        'total_score': min(100, max(0, total_score)),
        'dsa_score': dsa_score,
        'sql_score': sql_score,
        'subjects_score': subjects_score,
        'aptitude_score': aptitude_score,
        'interview_resume_score': interview_resume_score,
        'consistency_goals_score': consistency_goals_score,
        'weekly_hours': round(weekly_hours, 1),
        'weekly_target_hours': weekly_target_hours,
    }


def calculate_study_streak(user):
    """Calculate consecutive days with recorded preparation activity."""
    active_dates = set()

    for d in Problem.objects.filter(student=user, date_solved__isnull=False).values_list(
        'date_solved', flat=True
    ):
        active_dates.add(d)

    for d in StudyTask.objects.filter(student=user, is_completed=True).values_list(
        'task_date', flat=True
    ):
        active_dates.add(d)

    for d in AptitudeLog.objects.filter(student=user).values_list('date', flat=True):
        active_dates.add(d)

    for d in MockInterview.objects.filter(student=user).values_list('interview_date', flat=True):
        active_dates.add(d)

    today = timezone.localdate()
    if today in active_dates:
        cursor = today
    elif (today - timedelta(days=1)) in active_dates:
        cursor = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    while cursor in active_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def get_in_app_reminders(user):
    """Build real-time in-app reminders from deadlines, rounds, revisions, and goals."""
    if not user.is_authenticated or user.is_admin_role:
        return []

    today = timezone.localdate()
    horizon = today + timedelta(days=7)
    reminders = []

    # 1. Upcoming company deadlines
    upcoming_apps = Application.objects.filter(
        student=user,
        status__in=[Application.STATUS_INTERESTED, Application.STATUS_APPLIED, Application.STATUS_SHORTLISTED],
        company__application_deadline__gte=today,
        company__application_deadline__lte=horizon,
    ).select_related('company')
    for app in upcoming_apps:
        days_left = (app.company.application_deadline - today).days
        reminders.append(
            {
                'type': 'deadline',
                'title': f"{app.company.name} ({app.company.job_role})",
                'subtitle': 'Deadline today' if days_left == 0 else f'Deadline in {days_left} day(s)',
                'due_date': app.company.application_deadline,
                'severity': 'urgent' if days_left <= 2 else 'warning',
                'url_name': 'companies:application_list',
            }
        )

    # 2. Upcoming interview rounds
    upcoming_rounds = InterviewRound.objects.filter(
        application__student=user,
        result=InterviewRound.RESULT_PENDING,
        round_date__gte=today,
        round_date__lte=horizon,
    ).select_related('application__company')
    for rnd in upcoming_rounds:
        reminders.append(
            {
                'type': 'interview',
                'title': f"{rnd.application.company.name}: {rnd.get_round_type_display()}",
                'subtitle': f"Scheduled for {rnd.round_date.strftime('%b %d')}",
                'due_date': rnd.round_date,
                'severity': 'urgent',
                'url_name': 'companies:application_list',
            }
        )

    # 3. Pending DSA revisions
    revision_count = Problem.objects.filter(student=user, needs_revision=True).count()
    if revision_count > 0:
        reminders.append(
            {
                'type': 'revision',
                'title': f'{revision_count} DSA problem(s) marked for revision',
                'subtitle': 'Review your flagged problems to keep concepts fresh',
                'due_date': today,
                'severity': 'info',
                'url_name': 'preparation:problem_list',
            }
        )

    # 4. Approaching study goals
    due_goals = Goal.objects.filter(
        student=user,
        is_completed=False,
        deadline__gte=today,
        deadline__lte=horizon,
    )
    for goal in due_goals:
        reminders.append(
            {
                'type': 'goal',
                'title': f'Goal: {goal.title}',
                'subtitle': f'{goal.completion_percentage}% complete · Due {goal.deadline.strftime("%b %d")}',
                'due_date': goal.deadline,
                'severity': 'warning',
                'url_name': 'accounts:goals',
            }
        )

    reminders.sort(key=lambda r: r['due_date'])
    return reminders
