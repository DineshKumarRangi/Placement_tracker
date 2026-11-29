from django.shortcuts import redirect, render


def home_view(request):
    """Redirect authenticated users to their role-specific dashboard; show landing page otherwise."""
    if request.user.is_authenticated:
        if request.user.is_admin_role:
            return redirect('dashboard:admin_home')
        return redirect('dashboard:student_home')
    return render(request, 'core/landing.html')
