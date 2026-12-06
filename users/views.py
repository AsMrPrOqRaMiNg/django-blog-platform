from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, View
from django.core.paginator import Paginator

from .forms import ProfileForm, RegisterForm, UserProfileForm
from .models import Profile

User = get_user_model()


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "users/register.html"
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        messages.success(self.request, "Qeydiyyat tamamlandı. İndi hesabınıza daxil ola bilərsiniz.")
        return super().form_valid(form)


class ProfileView(View):
    template_name = "users/profile.html"

    def get(self, request, username):
        profile_user = get_object_or_404(User, username=username)
        profile, _ = Profile.objects.get_or_create(user=profile_user)
        posts = profile_user.posts.select_related("category").order_by("-created_at")
        page_obj = Paginator(posts, 6).get_page(request.GET.get("page"))
        return render(
            request,
            self.template_name,
            {
                "profile_user": profile_user,
                "profile": profile,
                "posts": page_obj.object_list,
                "page_obj": page_obj,
            },
        )


class ProfileEditView(LoginRequiredMixin, View):
    template_name = "users/profile_edit.html"

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return render(
            request,
            self.template_name,
            {
                "user_form": UserProfileForm(instance=request.user),
                "profile_form": ProfileForm(instance=profile),
            },
        )

    def post(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        user_form = UserProfileForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profiliniz yeniləndi.")
            return redirect("profile", username=request.user.username)
        return render(
            request,
            self.template_name,
            {"user_form": user_form, "profile_form": profile_form},
        )
