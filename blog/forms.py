from django import forms

from .models import Comment, ContactMessage, Post


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = (
            "title", "summary", "content", "category", "tags",
            "cover_image", "is_featured",
        )
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 3}),
            "content": forms.Textarea(attrs={"class": "rich-text", "rows": 14}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        widgets = {"body": forms.Textarea(attrs={"rows": 3})}
        labels = {"body": "Şərhiniz"}


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}
