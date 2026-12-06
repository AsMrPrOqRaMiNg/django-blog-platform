from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Category, Comment, ContactMessage, Post, Tag, az_slugify

User = get_user_model()


class BlogPlatformTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username="muellif", password="test-pass-12345")
        self.reader = User.objects.create_user(username="oxucu", password="test-pass-12345")
        self.post = Post.objects.create(
            title="Əla yazı",
            author=self.author,
            summary="Qısa xülasə",
            content="<p>Salam <script>alert('x')</script></p>",
        )

    def test_azerbaijani_slug_and_duplicate_counter(self):
        self.assertEqual(az_slugify("Əla Ürək, Şəhər"), "ela-urek-seher")
        duplicate = Post.objects.create(
            title=self.post.title,
            author=self.author,
            summary="Digər xülasə",
            content="Məzmun",
        )
        self.assertEqual(self.post.slug, "ela-yazi")
        self.assertEqual(duplicate.slug, "ela-yazi-2")

    def test_detail_increments_view_count_and_renders_sanitized_content(self):
        response = self.client.get(reverse("post_detail", args=[self.post.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["post"].views_count, 1)
        self.assertNotContains(response, "<script>alert")
        self.assertContains(response, "<p>Salam")

    def test_like_endpoint_toggles_for_authenticated_user(self):
        self.client.force_login(self.reader)
        url = reverse("post_like", args=[self.post.slug])
        first = self.client.post(url)
        second = self.client.post(url)
        self.assertEqual(first.json(), {"liked": True, "count": 1})
        self.assertEqual(second.json(), {"liked": False, "count": 0})

    def test_only_author_can_edit_post(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("post_edit", args=[self.post.slug]))
        self.assertEqual(response.status_code, 403)

    def test_home_and_about_render(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("about")).status_code, 200)

    def test_reply_and_comment_ownership(self):
        root = Comment.objects.create(post=self.post, author=self.author, body="İlkin şərh")
        self.client.force_login(self.reader)
        reply_response = self.client.post(
            reverse("comment_add", args=[self.post.slug]),
            {"body": "Cavab", "parent": root.pk},
        )
        self.assertEqual(reply_response.status_code, 302)
        reply = Comment.objects.get(body="Cavab")

        self.client.force_login(self.author)
        forbidden = self.client.post(reverse("comment_delete", args=[reply.pk]))
        self.assertEqual(forbidden.status_code, 403)
        self.client.force_login(self.reader)
        allowed = self.client.post(reverse("comment_delete", args=[reply.pk]))
        self.assertEqual(allowed.status_code, 302)
        self.assertFalse(Comment.objects.filter(pk=reply.pk).exists())

    def test_contact_form_saves_message(self):
        response = self.client.post(
            reverse("contact"),
            {
                "name": "Aysel",
                "email": "aysel@example.com",
                "subject": "Salam",
                "message": "Təklifim var.",
            },
        )
        self.assertRedirects(response, reverse("contact"))
        self.assertTrue(ContactMessage.objects.filter(subject="Salam").exists())

    def test_pagination_preserves_search_category_and_tag_filters(self):
        category = Category.objects.create(name="Texnologiya")
        tag = Tag.objects.create(name="Django")
        self.post.category = category
        self.post.save()
        self.post.tags.add(tag)
        for index in range(6):
            post = Post.objects.create(
                title=f"Əla nəticə {index}",
                author=self.author,
                category=category,
                summary="Xülasə",
                content="Məzmun",
            )
            post.tags.add(tag)

        response = self.client.get(
            reverse("home"),
            {"q": "Əla", "category": category.slug, "tag": tag.slug},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].paginator.count, 7)
        self.assertContains(
            response,
            f"q=%C6%8Fla&amp;category={category.slug}&amp;tag={tag.slug}&amp;page=2",
        )
