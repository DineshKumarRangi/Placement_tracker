import csv

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import StudentProfile, User
from companies.models import Application, Company
from core.decorators import admin_required, student_required
from core.services import calculate_readiness_score
from preparation.models import AptitudeCategory, AptitudeLog, CuratedProblem, Problem, Topic
from resources.forms import (
    AnnouncementForm,
    AptitudeCategoryForm,
    CuratedProblemForm,
    OfficialCompanyForm,
    ResourceForm,
    TopicForm,
)
from resources.models import Announcement, Resource


@student_required
def student_resources_view(request):
    category = request.GET.get('category', '')
    resources = Resource.objects.all()
    if category:
        resources = resources.filter(category=category)

    profile = StudentProfile.objects.filter(user=request.user).first()
    announcements = Announcement.objects.filter(is_active=True)
    if profile:
        if profile.branch:
            announcements = announcements.filter(
                Q(target_branch='') | Q(target_branch__iexact=profile.branch)
            )
        if profile.graduation_year:
            announcements = announcements.filter(
                Q(target_grad_year__isnull=True) | Q(target_grad_year=profile.graduation_year)
            )

    return render(
        request,
        'resources/student_resources.html',
        {
            'resources': resources,
            'announcements': announcements,
            'selected_category': category,
            'category_choices': Resource.CATEGORY_CHOICES,
        },
    )


# ---------------- ADMIN PORTAL ----------------


@admin_required
def admin_students_view(request):
    q = request.GET.get('q', '').strip()
    branch = request.GET.get('branch', '').strip()
    grad_year = request.GET.get('grad_year', '').strip()
    status = request.GET.get('status', '').strip()

    students = User.objects.filter(role=User.ROLE_STUDENT, is_superuser=False).select_related(
        'student_profile'
    )
    if q:
        students = students.filter(
            Q(username__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
        )
    if branch:
        students = students.filter(student_profile__branch__icontains=branch)
    if grad_year.isdigit():
        students = students.filter(student_profile__graduation_year=int(grad_year))
    if status == 'active':
        students = students.filter(is_active=True)
    elif status == 'inactive':
        students = students.filter(is_active=False)

    paginator = Paginator(students.order_by('-date_joined'), 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    branches = (
        StudentProfile.objects.exclude(branch='')
        .values_list('branch', flat=True)
        .distinct()
        .order_by('branch')
    )
    grad_years = (
        StudentProfile.objects.exclude(graduation_year__isnull=True)
        .values_list('graduation_year', flat=True)
        .distinct()
        .order_by('graduation_year')
    )

    return render(
        request,
        'resources/admin_students.html',
        {
            'students': page_obj,
            'page_obj': page_obj,
            'q': q,
            'selected_branch': branch,
            'selected_grad_year': grad_year,
            'selected_status': status,
            'branches': branches,
            'grad_years': grad_years,
        },
    )


@admin_required
def admin_student_detail_view(request, pk):
    student = get_object_or_404(User, pk=pk, role=User.ROLE_STUDENT, is_superuser=False)
    profile, _ = StudentProfile.objects.get_or_create(user=student)
    readiness = calculate_readiness_score(student)
    solved_count = Problem.objects.filter(
        student=student, status__in=[Problem.STATUS_SOLVED, Problem.STATUS_REVISION]
    ).count()
    apt_avg = AptitudeLog.objects.filter(student=student).aggregate(a=Avg('accuracy_percentage'))['a']
    applications = Application.objects.filter(student=student).select_related('company')

    return render(
        request,
        'resources/admin_student_detail.html',
        {
            'student': student,
            'profile': profile,
            'readiness': readiness,
            'solved_count': solved_count,
            'apt_avg': round(float(apt_avg or 0), 1),
            'applications': applications,
        },
    )


@admin_required
@require_POST
def admin_student_toggle_active_view(request, pk):
    student = get_object_or_404(User, pk=pk, role=User.ROLE_STUDENT, is_superuser=False)
    student.is_active = not student.is_active
    student.save()
    state = 'activated' if student.is_active else 'deactivated'
    messages.success(request, f'Account for {student.display_name} has been {state}.')
    return redirect('resources:admin_students')


@admin_required
def admin_topics_view(request):
    if request.method == 'POST':
        if 'add_topic' in request.POST:
            topic_form = TopicForm(request.POST)
            cat_form = AptitudeCategoryForm()
            if topic_form.is_valid():
                topic_form.save()
                messages.success(request, 'Topic added.')
                return redirect('resources:admin_topics')
        elif 'add_apt_cat' in request.POST:
            topic_form = TopicForm()
            cat_form = AptitudeCategoryForm(request.POST)
            if cat_form.is_valid():
                cat_form.save()
                messages.success(request, 'Aptitude category added.')
                return redirect('resources:admin_topics')
    else:
        topic_form = TopicForm()
        cat_form = AptitudeCategoryForm()

    dsa_topics = Topic.objects.filter(category=Topic.CATEGORY_DSA)
    subject_topics = Topic.objects.filter(category=Topic.CATEGORY_SUBJECT)
    apt_categories = AptitudeCategory.objects.all()

    return render(
        request,
        'resources/admin_topics.html',
        {
            'topic_form': topic_form,
            'cat_form': cat_form,
            'dsa_topics': dsa_topics,
            'subject_topics': subject_topics,
            'apt_categories': apt_categories,
        },
    )


@admin_required
@require_POST
def admin_topic_delete_view(request, pk):
    topic = get_object_or_404(Topic, pk=pk)
    topic.delete()
    messages.success(request, 'Topic deleted.')
    return redirect('resources:admin_topics')


@admin_required
@require_POST
def admin_apt_cat_delete_view(request, pk):
    cat = get_object_or_404(AptitudeCategory, pk=pk)
    cat.delete()
    messages.success(request, 'Aptitude category deleted.')
    return redirect('resources:admin_topics')


@admin_required
def admin_curated_problems_view(request):
    if request.method == 'POST':
        form = CuratedProblemForm(request.POST)
        if form.is_valid():
            cp = form.save(commit=False)
            cp.created_by = request.user
            cp.save()
            messages.success(request, f'Added curated problem "{cp.title}".')
            return redirect('resources:admin_curated_problems')
    else:
        form = CuratedProblemForm()

    problems = CuratedProblem.objects.select_related('topic').all()
    return render(
        request,
        'resources/admin_curated_problems.html',
        {'form': form, 'problems': problems},
    )


@admin_required
@require_POST
def admin_curated_problem_delete_view(request, pk):
    cp = get_object_or_404(CuratedProblem, pk=pk)
    cp.delete()
    messages.success(request, 'Curated problem removed.')
    return redirect('resources:admin_curated_problems')


@admin_required
def admin_companies_view(request):
    if request.method == 'POST':
        form = OfficialCompanyForm(request.POST)
        if form.is_valid():
            comp = form.save(commit=False)
            comp.is_official_drive = True
            comp.created_by = request.user
            comp.save()
            messages.success(request, f'Published company drive: {comp.name}.')
            return redirect('resources:admin_companies')
    else:
        form = OfficialCompanyForm()

    companies = Company.objects.filter(is_official_drive=True).annotate(
        applicant_count=Count('applications')
    )
    return render(
        request,
        'resources/admin_companies.html',
        {'form': form, 'companies': companies},
    )


@admin_required
@require_POST
def admin_company_delete_view(request, pk):
    comp = get_object_or_404(Company, pk=pk, is_official_drive=True)
    comp.delete()
    messages.success(request, 'Company drive removed.')
    return redirect('resources:admin_companies')


@admin_required
def admin_resources_view(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST)
        if form.is_valid():
            res = form.save(commit=False)
            res.created_by = request.user
            res.save()
            messages.success(request, 'Learning resource published.')
            return redirect('resources:admin_resources')
    else:
        form = ResourceForm()

    resources = Resource.objects.all()
    return render(
        request,
        'resources/admin_resources.html',
        {'form': form, 'resources': resources},
    )


@admin_required
@require_POST
def admin_resource_delete_view(request, pk):
    res = get_object_or_404(Resource, pk=pk)
    res.delete()
    messages.success(request, 'Resource deleted.')
    return redirect('resources:admin_resources')


@admin_required
def admin_announcements_view(request):
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            ann = form.save(commit=False)
            ann.created_by = request.user
            ann.save()
            messages.success(request, 'Announcement posted.')
            return redirect('resources:admin_announcements')
    else:
        form = AnnouncementForm()

    announcements = Announcement.objects.all()
    return render(
        request,
        'resources/admin_announcements.html',
        {'form': form, 'announcements': announcements},
    )


@admin_required
@require_POST
def admin_announcement_delete_view(request, pk):
    ann = get_object_or_404(Announcement, pk=pk)
    ann.delete()
    messages.success(request, 'Announcement deleted.')
    return redirect('resources:admin_announcements')


@admin_required
def admin_reports_view(request):
    branch = request.GET.get('branch', '').strip()
    grad_year = request.GET.get('grad_year', '').strip()

    students = User.objects.filter(role=User.ROLE_STUDENT, is_superuser=False).select_related(
        'student_profile'
    )
    if branch:
        students = students.filter(student_profile__branch__icontains=branch)
    if grad_year.isdigit():
        students = students.filter(student_profile__graduation_year=int(grad_year))

    rows = []
    for st in students:
        readiness = calculate_readiness_score(st)
        solved = Problem.objects.filter(
            student=st, status__in=[Problem.STATUS_SOLVED, Problem.STATUS_REVISION]
        ).count()
        apps = Application.objects.filter(student=st).count()
        offers = Application.objects.filter(student=st, status=Application.STATUS_OFFERED).count()
        rows.append(
            {
                'student': st,
                'profile': getattr(st, 'student_profile', None),
                'readiness': readiness['total_score'],
                'solved': solved,
                'apps': apps,
                'offers': offers,
            }
        )

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="preptrack_admin_placement_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Student', 'Email', 'Branch', 'Grad Year', 'CGPA', 'Readiness %', 'DSA Solved', 'Applications', 'Offers'])
        for r in rows:
            p = r['profile']
            writer.writerow([
                r['student'].display_name,
                r['student'].email,
                p.branch if p else '',
                p.graduation_year if p else '',
                p.cgpa if p else '',
                r['readiness'],
                r['solved'],
                r['apps'],
                r['offers'],
            ])
        return response

    branches = (
        StudentProfile.objects.exclude(branch='')
        .values_list('branch', flat=True)
        .distinct()
        .order_by('branch')
    )
    grad_years = (
        StudentProfile.objects.exclude(graduation_year__isnull=True)
        .values_list('graduation_year', flat=True)
        .distinct()
        .order_by('graduation_year')
    )

    return render(
        request,
        'resources/admin_reports.html',
        {
            'rows': rows,
            'branches': branches,
            'grad_years': grad_years,
            'selected_branch': branch,
            'selected_grad_year': grad_year,
        },
    )


@admin_required
def admin_settings_view(request):
    """Admin portal settings: update own profile or securely create a new Admin account."""
    from accounts.forms import UserBasicForm

    created_admin = False
    if request.method == 'POST':
        if 'update_profile' in request.POST:
            user_form = UserBasicForm(request.POST, instance=request.user)
            if user_form.is_valid():
                user_form.save()
                messages.success(request, 'Administrator profile updated.')
                return redirect('resources:admin_settings')
        elif 'create_admin' in request.POST:
            user_form = UserBasicForm(instance=request.user)
            uname = request.POST.get('new_username', '').strip()
            email = request.POST.get('new_email', '').strip().lower()
            pw = request.POST.get('new_password', '')
            if not uname or not email or len(pw) < 8:
                messages.error(request, 'Username, valid email, and password (min 8 chars) are required.')
            elif User.objects.filter(Q(username=uname) | Q(email__iexact=email)).exists():
                messages.error(request, 'A user with that username or email already exists.')
            else:
                new_admin = User.objects.create_user(
                    username=uname,
                    email=email,
                    password=pw,
                    role=User.ROLE_ADMIN,
                    is_staff=True,
                )
                messages.success(request, f'Created administrator account "{new_admin.username}".')
                return redirect('resources:admin_settings')
    else:
        user_form = UserBasicForm(instance=request.user)

    admins = User.objects.filter(Q(role=User.ROLE_ADMIN) | Q(is_superuser=True)).order_by('username')
    return render(
        request,
        'resources/admin_settings.html',
        {
            'user_form': user_form,
            'admins': admins,
            'created_admin': created_admin,
        },
    )
