import os

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.decorators import student_required
from interviews.forms import MockInterviewForm, ResumeForm
from interviews.models import MockInterview, Resume


@student_required
def mock_list_view(request):
    user = request.user
    mocks = MockInterview.objects.filter(student=user)

    if request.method == 'POST':
        form = MockInterviewForm(request.POST)
        if form.is_valid():
            mock = form.save(commit=False)
            mock.student = user
            mock.save()
            messages.success(request, 'Mock interview logged successfully.')
            return redirect('interviews:mock_list')
    else:
        form = MockInterviewForm()

    avg_rating = mocks.aggregate(avg=Avg('self_rating'))['avg']
    avg_score = mocks.aggregate(avg=Avg('performance_score'))['avg']
    tech_avg = mocks.filter(
        interview_type__in=[
            MockInterview.TYPE_TECHNICAL,
            MockInterview.TYPE_DSA,
            MockInterview.TYPE_SYSTEM_DESIGN,
            MockInterview.TYPE_CORE_CS,
        ]
    ).aggregate(avg=Avg('performance_score'))['avg']
    hr_avg = mocks.filter(
        interview_type__in=[MockInterview.TYPE_HR, MockInterview.TYPE_MANAGERIAL]
    ).aggregate(avg=Avg('performance_score'))['avg']
    passed_count = mocks.filter(outcome=MockInterview.OUTCOME_PASSED).count()

    return render(
        request,
        'interviews/mock_list.html',
        {
            'mocks': mocks,
            'form': form,
            'total_mocks': mocks.count(),
            'avg_rating': round(float(avg_rating or 0), 1),
            'avg_score': round(float(avg_score or 0), 1),
            'tech_avg': round(float(tech_avg or 0), 1),
            'hr_avg': round(float(hr_avg or 0), 1),
            'passed_count': passed_count,
        },
    )


@student_required
def mock_edit_view(request, pk):
    mock = get_object_or_404(MockInterview, pk=pk, student=request.user)
    if request.method == 'POST':
        form = MockInterviewForm(request.POST, instance=mock)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mock interview updated.')
            return redirect('interviews:mock_list')
    else:
        form = MockInterviewForm(instance=mock)
    return render(request, 'interviews/mock_form.html', {'form': form, 'mock': mock})


@student_required
@require_POST
def mock_delete_view(request, pk):
    mock = get_object_or_404(MockInterview, pk=pk, student=request.user)
    mock.delete()
    messages.success(request, 'Mock interview deleted.')
    return redirect('interviews:mock_list')


@student_required
def resume_list_view(request):
    user = request.user
    resumes = Resume.objects.filter(student=user).select_related('checklist')

    if request.method == 'POST':
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.student = user
            if resume.is_active:
                Resume.objects.filter(student=user, is_active=True).update(is_active=False)
            resume.save()
            form.save_checklist(resume)
            messages.success(request, f'Uploaded "{resume.version_name}" (v{resume.version_number}).')
            return redirect('interviews:resume_list')
    else:
        next_ver = (resumes.first().version_number + 1) if resumes.exists() else 1
        form = ResumeForm(initial={'version_number': next_ver, 'is_active': True})

    active_resume = resumes.filter(is_active=True).first() or resumes.first()
    overall_readiness = active_resume.readiness_percentage if active_resume else 0

    return render(
        request,
        'interviews/resume_list.html',
        {
            'resumes': resumes,
            'form': form,
            'active_resume': active_resume,
            'overall_readiness': overall_readiness,
        },
    )


@student_required
def resume_edit_view(request, pk):
    resume = get_object_or_404(Resume.objects.select_related('checklist'), pk=pk, student=request.user)
    if request.method == 'POST':
        form = ResumeForm(request.POST, request.FILES, instance=resume)
        if form.is_valid():
            updated = form.save(commit=False)
            if updated.is_active:
                Resume.objects.filter(student=request.user, is_active=True).exclude(pk=resume.pk).update(
                    is_active=False
                )
            updated.save()
            form.save_checklist(updated)
            messages.success(request, 'Resume checklist updated.')
            return redirect('interviews:resume_list')
    else:
        form = ResumeForm(instance=resume)
    return render(request, 'interviews/resume_form.html', {'form': form, 'resume': resume})


@student_required
@require_POST
def resume_delete_view(request, pk):
    resume = get_object_or_404(Resume, pk=pk, student=request.user)
    if resume.file and os.path.isfile(resume.file.path):
        os.remove(resume.file.path)
    resume.delete()
    messages.success(request, 'Resume deleted.')
    return redirect('interviews:resume_list')


@login_required
def resume_download_view(request, pk):
    if request.user.is_admin_role:
        resume = get_object_or_404(Resume, pk=pk)
    else:
        resume = get_object_or_404(Resume, pk=pk, student=request.user)
    if not resume.file or not os.path.isfile(resume.file.path):
        raise Http404('Resume file not found.')
    return FileResponse(open(resume.file.path, 'rb'), content_type='application/pdf', filename=resume.filename)
