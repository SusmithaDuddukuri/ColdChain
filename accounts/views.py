from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from core.models import ChangeLog

from .forms import DetailsForm, ProfileForm, SignInForm, SignUpForm, StyledPasswordChangeForm
from .models import Profile


class SignInView(LoginView):
    authentication_form = SignInForm
    redirect_authenticated_user = True


class SignOutView(LogoutView):
    pass


class ChangePasswordView(PasswordChangeView):
    form_class = StyledPasswordChangeForm
    success_url = reverse_lazy("profile")

    def form_valid(self, form):
        messages.success(self.request, "Your password was changed.")
        return super().form_valid(form)


@login_not_required
def sign_up(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}! Your account is ready.")
        return redirect("dashboard")
    return render(request, "registration/signup.html", {"form": form})


def profile(request):
    details, _ = Profile.objects.get_or_create(user=request.user)
    history = ChangeLog.objects.filter(user=request.user)
    return render(request, "registration/profile.html", {
        "details": details,
        "change_total": history.count(),
        "created_total": history.filter(action="created").count(),
        "updated_total": history.filter(action__in=["updated", "status changed"]).count(),
        "recent": history[:8],
    })


def profile_edit(request):
    details, _ = Profile.objects.get_or_create(user=request.user)
    old_photo = details.photo.name
    post, files = request.POST or None, request.FILES or None
    form = ProfileForm(post, instance=request.user)
    extra = DetailsForm(post, files, instance=details)
    if request.method == "POST":
        valid = [form.is_valid(), extra.is_valid()]
        if all(valid):
            form.save()
            saved = extra.save(commit=False)
            if extra.cleaned_data["remove_photo"] and "photo" not in request.FILES:
                saved.photo = ""
            saved.save()
            if old_photo and old_photo != saved.photo.name:
                saved.photo.storage.delete(old_photo)
            messages.success(request, "Profile saved.")
            return redirect("profile")
    return render(request, "registration/profile_edit.html", {"form": form, "extra": extra})


def avatar(request):
    """Serve only the signed-in person's own photo."""
    details = Profile.objects.filter(user=request.user).first()
    if details is None or not details.photo:
        raise Http404("No photo")
    return FileResponse(details.photo.open("rb"))
