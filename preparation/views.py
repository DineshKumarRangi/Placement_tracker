import json

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.decorators import student_required
from preparation.forms import AptitudeLogForm, ProblemForm, SubjectProgressForm
from preparation.models import (
    AptitudeCategory,
    AptitudeLog,
    CuratedProblem,
    Problem,
    SubjectProgress,
    Topic,
)


@student_required
def problem_list_view(request):
    user = request.user
    problems = Problem.objects.filter(student=user).select_related('topic')

    # Filters
    q = request.GET.get('q', '').strip()
    topic_id = request.GET.get('topic', '')
    difficulty = request.GET.get('difficulty', '')
    platform = request.GET.get('platform', '')
    status = request.GET.get('status', '')
    revision_only = request.GET.get('revision', '')

    if q:
        problems = problems.filter(Q(title__icontains=q) | Q(notes__icontains=q))
    if topic_id:
        problems = problems.filter(topic_id=topic_id)
    if difficulty:
        problems = problems.filter(difficulty=difficulty)
    if platform:
        problems = problems.filter(platform=platform)
    if status:
        problems = problems.filter(status=status)
    if revision_only == '1':
        problems = problems.filter(needs_revision=True)

    sort_by = request.GET.get('sort', '-updated_at')
    allowed_sorts = {
        '-updated_at': '-updated_at',
        'title': 'title',
        'difficulty': 'difficulty',
        '-date_solved': '-date_solved',
    }
    problems = problems.order_by(allowed_sorts.get(sort_by, '-updated_at'))

    paginator = Paginator(problems, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    # Add problem form
    if request.method == 'POST':
        form = ProblemForm(request.POST, student=user)
        if form.is_valid():
            prob = form.save(commit=False)
            prob.student = user
            prob.save()
            messages.success(request, f'Added "{prob.title}" to your DSA tracker.')
            return redirect('preparation:problem_list')
    else:
        form = ProblemForm(student=user)

    # Stats
    all_user_problems = Problem.objects.filter(student=user)
    solved_statuses = [Problem.STATUS_SOLVED, Problem.STATUS_REVISION]
    total_count = all_user_problems.count()
    solved_count = all_user_problems.filter(status__in=solved_statuses).count()
    revision_count = all_user_problems.filter(needs_revision=True).count()
    solved_today_count = all_user_problems.filter(
        date_solved=timezone.localdate(), status__in=solved_statuses
    ).count()

    diff_stats = {
        'easy': all_user_problems.filter(difficulty=Problem.DIFFICULTY_EASY, status__in=solved_statuses).count(),
        'medium': all_user_problems.filter(difficulty=Problem.DIFFICULTY_MEDIUM, status__in=solved_statuses).count(),
        'hard': all_user_problems.filter(difficulty=Problem.DIFFICULTY_HARD, status__in=solved_statuses).count(),
    }

    dsa_topics = Topic.objects.filter(category=Topic.CATEGORY_DSA)
    topic_progress = []
    for t in dsa_topics:
        t_total = all_user_problems.filter(topic=t).count()
        t_solved = all_user_problems.filter(topic=t, status__in=solved_statuses).count()
        if t_total > 0:
            topic_progress.append(
                {
                    'topic': t,
                    'total': t_total,
                    'solved': t_solved,
                    'pct': int(round((t_solved / t_total) * 100)),
                }
            )

    curated_problems = CuratedProblem.objects.select_related('topic').all()[:12]
    existing_urls = set(all_user_problems.values_list('url', flat=True))

    return render(
        request,
        'preparation/problem_list.html',
        {
            'problems': page_obj,
            'page_obj': page_obj,
            'sort_by': sort_by,
            'form': form,
            'dsa_topics': dsa_topics,
            'total_count': total_count,
            'solved_count': solved_count,
            'revision_count': revision_count,
            'solved_today_count': solved_today_count,
            'diff_stats': diff_stats,
            'topic_progress': topic_progress,
            'curated_problems': curated_problems,
            'existing_urls': existing_urls,
            'filters': {
                'q': q,
                'topic': topic_id,
                'difficulty': difficulty,
                'platform': platform,
                'status': status,
                'revision': revision_only,
            },
            'platform_choices': Problem.PLATFORM_CHOICES,
            'difficulty_choices': Problem.DIFFICULTY_CHOICES,
            'status_choices': Problem.STATUS_CHOICES,
        },
    )


@student_required
def problem_edit_view(request, pk):
    problem = get_object_or_404(Problem, pk=pk, student=request.user)
    if request.method == 'POST':
        form = ProblemForm(request.POST, instance=problem, student=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Updated "{problem.title}".')
            return redirect('preparation:problem_list')
    else:
        form = ProblemForm(instance=problem, student=request.user)
    return render(request, 'preparation/problem_form.html', {'form': form, 'problem': problem})


@student_required
@require_POST
def problem_delete_view(request, pk):
    problem = get_object_or_404(Problem, pk=pk, student=request.user)
    title = problem.title
    problem.delete()
    messages.success(request, f'Deleted "{title}".')
    return redirect('preparation:problem_list')


@student_required
@require_POST
def problem_toggle_revision_view(request, pk):
    problem = get_object_or_404(Problem, pk=pk, student=request.user)
    problem.needs_revision = not problem.needs_revision
    problem.save()
    return redirect('preparation:problem_list')


@student_required
@require_POST
def import_curated_problem_view(request, pk):
    curated = get_object_or_404(CuratedProblem, pk=pk)
    if Problem.objects.filter(student=request.user, url=curated.url).exists():
        messages.info(request, f'"{curated.title}" is already in your DSA tracker.')
    else:
        Problem.objects.create(
            student=request.user,
            title=curated.title,
            url=curated.url,
            platform=curated.platform,
            topic=curated.topic,
            difficulty=curated.difficulty,
            status=Problem.STATUS_TODO,
            notes=curated.description,
        )
        messages.success(request, f'Imported "{curated.title}" into your DSA tracker.')
    return redirect('preparation:problem_list')


@student_required
def subject_list_view(request):
    user = request.user
    topics = Topic.objects.filter(category=Topic.CATEGORY_SUBJECT)
    progress_map = {
        sp.topic_id: sp for sp in SubjectProgress.objects.filter(student=user).select_related('topic')
    }

    subjects_data = []
    weak_topics = []
    for code, label in Topic.SUBJECT_CHOICES:
        sub_topics = [t for t in topics if t.parent_subject == code]
        rows = []
        done_count = 0
        for t in sub_topics:
            sp = progress_map.get(t.id)
            status = sp.status if sp else SubjectProgress.STATUS_NOT_STARTED
            confidence = sp.confidence_rating if sp else 3
            notes = sp.notes if sp else ''
            if status in [SubjectProgress.STATUS_COMPLETED, SubjectProgress.STATUS_REVISED]:
                done_count += 1
            if sp and sp.is_weak_topic:
                weak_topics.append({'topic': t, 'subject': label, 'confidence': confidence})
            rows.append(
                {
                    'topic': t,
                    'progress': sp,
                    'status': status,
                    'confidence': confidence,
                    'notes': notes,
                }
            )
        total = len(sub_topics)
        pct = int(round((done_count / total) * 100)) if total > 0 else 0
        subjects_data.append(
            {
                'code': code,
                'label': label,
                'rows': rows,
                'total': total,
                'done': done_count,
                'pct': pct,
            }
        )

    return render(
        request,
        'preparation/subject_list.html',
        {
            'subjects_data': subjects_data,
            'weak_topics': weak_topics,
            'status_choices': SubjectProgress.STATUS_CHOICES,
        },
    )


@student_required
@require_POST
def subject_update_view(request, topic_id):
    topic = get_object_or_404(Topic, pk=topic_id, category=Topic.CATEGORY_SUBJECT)
    sp, _ = SubjectProgress.objects.get_or_create(student=request.user, topic=topic)
    form = SubjectProgressForm(request.POST, instance=sp)
    if form.is_valid():
        form.save()
        messages.success(request, f'Updated progress for "{topic.name}".')
    else:
        messages.error(request, 'Invalid subject progress input.')
    return redirect('preparation:subject_list')


@student_required
def aptitude_list_view(request):
    user = request.user
    logs = AptitudeLog.objects.filter(student=user).select_related('category')
    category_id = request.GET.get('category', '')
    if category_id:
        logs = logs.filter(category_id=category_id)

    if request.method == 'POST':
        form = AptitudeLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.student = user
            log.save()
            messages.success(request, f'Logged "{log.test_name}" ({log.accuracy_percentage}% accuracy).')
            return redirect('preparation:aptitude_list')
    else:
        form = AptitudeLogForm()

    categories = AptitudeCategory.objects.all()
    all_logs = AptitudeLog.objects.filter(student=user)
    stats = all_logs.aggregate(
        total_tests=Count('id'),
        avg_accuracy=Avg('accuracy_percentage'),
        avg_time=Avg('time_taken_minutes'),
    )

    # Trend chart data (chronological)
    trend_logs = list(all_logs.order_by('date', 'created_at')[:20])
    chart_data = {
        'labels': [f"{l.date.strftime('%b %d')} ({l.test_name[:12]})" for l in trend_logs],
        'accuracy': [float(l.accuracy_percentage) for l in trend_logs],
    }

    paginator = Paginator(logs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'preparation/aptitude_list.html',
        {
            'logs': page_obj,
            'page_obj': page_obj,
            'form': form,
            'categories': categories,
            'selected_category': category_id,
            'stats': stats,
            'chart_json': json.dumps(chart_data),
        },
    )


@student_required
@require_POST
def aptitude_delete_view(request, pk):
    log = get_object_or_404(AptitudeLog, pk=pk, student=request.user)
    log.delete()
    messages.success(request, 'Aptitude log deleted.')
    return redirect('preparation:aptitude_list')
