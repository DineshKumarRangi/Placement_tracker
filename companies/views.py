from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from companies.forms import ApplicationUpdateForm, CompanyApplicationForm, InterviewRoundForm
from companies.models import Application, ApplicationStageHistory, Company, InterviewRound
from core.decorators import student_required


@student_required
def application_list_view(request):
    user = request.user
    applications = (
        Application.objects.filter(student=user)
        .select_related('company', 'resume')
        .prefetch_related('rounds')
    )

    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    if q:
        applications = applications.filter(
            Q(company__name__icontains=q) | Q(company__job_role__icontains=q)
        )
    if status_filter:
        applications = applications.filter(status=status_filter)

    if request.method == 'POST':
        form = CompanyApplicationForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            company = Company.objects.create(
                name=cd['name'],
                job_role=cd['job_role'],
                package_ctc=cd['package_ctc'],
                location=cd['location'],
                required_skills=cd.get('required_skills', ''),
                min_cgpa=cd.get('min_cgpa'),
                max_backlogs=cd.get('max_backlogs'),
                application_open_date=cd.get('application_open_date'),
                application_deadline=cd['application_deadline'],
                drive_date=cd['drive_date'],
                is_official_drive=False,
                created_by=user,
            )
            app = Application.objects.create(
                student=user,
                company=company,
                status=cd['status'],
                applied_date=timezone.localdate() if cd['status'] != Application.STATUS_INTERESTED else None,
                notes=cd['notes'],
            )
            ApplicationStageHistory.objects.create(
                application=app,
                from_stage='',
                to_stage=app.status,
                note='Application created',
            )
            messages.success(request, f'Added application for {company.name}.')
            return redirect('companies:application_list')
    else:
        form = CompanyApplicationForm()

    # Kanban columns
    kanban_columns = []
    for code, label in Application.STATUS_CHOICES:
        items = [a for a in applications if a.status == code]
        kanban_columns.append({'code': code, 'label': label, 'items': items, 'count': len(items)})

    # Official admin drives not yet tracked by student
    tracked_company_ids = set(applications.values_list('company_id', flat=True))
    official_drives = Company.objects.filter(is_official_drive=True).exclude(
        id__in=tracked_company_ids
    )

    # Upcoming deadline calendar items
    today = timezone.localdate()
    deadline_events = (
        applications.filter(company__application_deadline__gte=today)
        .exclude(status=Application.STATUS_REJECTED)
        .order_by('company__application_deadline')
    )

    view_mode = request.GET.get('view', 'kanban')

    return render(
        request,
        'companies/application_list.html',
        {
            'applications': applications,
            'kanban_columns': kanban_columns,
            'official_drives': official_drives,
            'deadline_events': deadline_events,
            'form': form,
            'view_mode': view_mode,
            'status_choices': Application.STATUS_CHOICES,
            'q': q,
            'status_filter': status_filter,
        },
    )


@student_required
@require_POST
def apply_official_drive_view(request, company_id):
    company = get_object_or_404(Company, pk=company_id, is_official_drive=True)
    app, created = Application.objects.get_or_create(
        student=request.user,
        company=company,
        defaults={
            'status': Application.STATUS_INTERESTED,
        },
    )
    if created:
        messages.success(request, f'Added {company.name} ({company.job_role}) to your tracker.')
    else:
        messages.info(request, f'You are already tracking {company.name}.')
    return redirect('companies:application_list')


@student_required
def application_detail_view(request, pk):
    application = get_object_or_404(
        Application.objects.select_related('company', 'resume').prefetch_related('rounds', 'stage_history'),
        pk=pk,
        student=request.user,
    )
    if request.method == 'POST':
        if 'update_app' in request.POST:
            old_status = application.status
            app_form = ApplicationUpdateForm(request.POST, instance=application, student=request.user)
            round_form = InterviewRoundForm()
            if app_form.is_valid():
                updated_app = app_form.save()
                if old_status != updated_app.status:
                    ApplicationStageHistory.objects.create(
                        application=updated_app,
                        from_stage=old_status,
                        to_stage=updated_app.status,
                        note='Updated via application detail',
                    )
                messages.success(request, 'Application updated.')
                return redirect('companies:application_detail', pk=application.pk)
        elif 'add_round' in request.POST:
            app_form = ApplicationUpdateForm(instance=application, student=request.user)
            round_form = InterviewRoundForm(request.POST)
            if round_form.is_valid():
                rnd = round_form.save(commit=False)
                rnd.application = application
                rnd.save()
                messages.success(request, f'Added {rnd.get_round_type_display()} round.')
                return redirect('companies:application_detail', pk=application.pk)
    else:
        app_form = ApplicationUpdateForm(instance=application, student=request.user)
        round_form = InterviewRoundForm()

    return render(
        request,
        'companies/application_detail.html',
        {
            'application': application,
            'app_form': app_form,
            'round_form': round_form,
            'stage_history': application.stage_history.all(),
        },
    )


@student_required
@require_POST
def application_status_update_view(request, pk):
    application = get_object_or_404(Application, pk=pk, student=request.user)
    new_status = request.POST.get('status')
    valid_statuses = dict(Application.STATUS_CHOICES)
    if new_status in valid_statuses:
        old_status = application.status
        application.status = new_status
        if new_status == Application.STATUS_APPLIED and not application.applied_date:
            application.applied_date = timezone.localdate()
        application.save()
        if old_status != new_status:
            ApplicationStageHistory.objects.create(
                application=application,
                from_stage=old_status,
                to_stage=new_status,
                note='Stage moved on Kanban board',
            )
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': True, 'status': new_status})
        messages.success(request, f'Moved {application.company.name} to {valid_statuses[new_status]}.')
    return redirect('companies:application_list')


@student_required
@require_POST
def application_delete_view(request, pk):
    application = get_object_or_404(Application, pk=pk, student=request.user)
    name = application.company.name
    application.delete()
    messages.success(request, f'Removed {name} from your applications.')
    return redirect('companies:application_list')


@student_required
@require_POST
def round_delete_view(request, pk):
    rnd = get_object_or_404(InterviewRound, pk=pk, application__student=request.user)
    app_pk = rnd.application_id
    rnd.delete()
    messages.success(request, 'Interview round deleted.')
    return redirect('companies:application_detail', pk=app_pk)
