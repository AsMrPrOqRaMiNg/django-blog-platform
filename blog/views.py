from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import F, Q
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CommentForm, ContactForm, PostForm
from .models import Category, Comment, Post, Tag


class HomeView(ListView):
    model = Post
    template_name = "blog/home.html"
    context_object_name = "posts"
    paginate_by = 6

    def get_queryset(self):
        queryset = Post.objects.select_related("author", "category").prefetch_related("tags")
        query = self.request.GET.get("q", "").strip()
        category = self.request.GET.get("category", "").strip()
        tag = self.request.GET.get("tag", "").strip()
        if query:
            queryset = queryset.filter(Q(title__icontains=query) | Q(content__icontains=query))
        if category:
            queryset = queryset.filter(category__slug=category)
        if tag:
            queryset = queryset.filter(tags__slug=tag)
        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_posts"] = Post.objects.filter(is_featured=True).select_related(
            "author", "category"
        )[:3]
        context["categories"] = Category.objects.all()
        context["tags"] = Tag.objects.all()
        return context


class PostDetailView(DetailView):
    model = Post
    template_name = "blog/post_detail.html"
    context_object_name = "post"

    def get_queryset(self):
        return Post.objects.select_related("author", "category").prefetch_related("tags")

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        Post.objects.filter(pk=self.object.pk).update(views_count=F("views_count") + 1)
        self.object.views_count += 1
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comment_form"] = CommentForm()
        context["comments"] = self.object.comments.filter(
            parent__isnull=True
        ).select_related("author").prefetch_related("replies__author")
        related = Post.objects.exclude(pk=self.object.pk)
        if self.object.category_id:
            related = related.filter(category_id=self.object.category_id)
        else:
            related = related.none()
        context["related_posts"] = related.select_related("author")[:3]
        context["liked"] = (
            self.request.user.is_authenticated
            and self.object.likes.filter(pk=self.request.user.pk).exists()
        )
        return context


class OwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().author_id == self.request.user.pk

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return HttpResponseForbidden("Bu əməliyyata icazəniz yoxdur.")
        return super().handle_no_permission()


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = "blog/post_form.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Yazınız uğurla dərc edildi.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("post_detail", kwargs={"slug": self.object.slug})


class PostUpdateView(OwnerRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = "blog/post_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Yazı uğurla yeniləndi.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("post_detail", kwargs={"slug": self.object.slug})


class PostDeleteView(OwnerRequiredMixin, DeleteView):
    model = Post
    template_name = "blog/post_confirm_delete.html"
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        messages.success(self.request, "Yazı silindi.")
        return super().form_valid(form)


@login_required
@require_POST
def toggle_like(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.likes.filter(pk=request.user.pk).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    return JsonResponse({"liked": liked, "count": post.likes.count()})


@login_required
@require_POST
def add_comment(request, slug):
    post = get_object_or_404(Post, slug=slug)
    form = CommentForm(request.POST)
    parent_id = request.POST.get("parent")
    parent = None
    if parent_id:
        parent = get_object_or_404(Comment, pk=parent_id, post=post)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.parent = parent
        comment.save()
        messages.success(request, "Şərhiniz əlavə edildi.")
    else:
        messages.error(request, "Şərh boş ola bilməz.")
    return redirect(f"{reverse('post_detail', kwargs={'slug': slug})}#comments")


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(Comment.objects.select_related("post"), pk=pk)
    if comment.author_id != request.user.pk:
        return HttpResponseForbidden("Bu şərhi silməyə icazəniz yoxdur.")
    slug = comment.post.slug
    comment.delete()
    messages.success(request, "Şərh silindi.")
    return redirect(f"{reverse('post_detail', kwargs={'slug': slug})}#comments")


def about(request):
    return render(request, "blog/about.html")


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Mesajınız göndərildi. Bizimlə əlaqə saxladığınız üçün təşəkkür edirik!")
        return redirect("contact")
    return render(request, "blog/contact.html", {"form": form})
