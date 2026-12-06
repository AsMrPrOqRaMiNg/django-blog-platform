from django.urls import path

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("post/create/", views.PostCreateView.as_view(), name="post_create"),
    path("post/<slug:slug>/", views.PostDetailView.as_view(), name="post_detail"),
    path("post/<slug:slug>/edit/", views.PostUpdateView.as_view(), name="post_edit"),
    path("post/<slug:slug>/delete/", views.PostDeleteView.as_view(), name="post_delete"),
    path("post/<slug:slug>/like/", views.toggle_like, name="post_like"),
    path("post/<slug:slug>/comment/", views.add_comment, name="comment_add"),
    path("comment/<int:pk>/delete/", views.delete_comment, name="comment_delete"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
]
