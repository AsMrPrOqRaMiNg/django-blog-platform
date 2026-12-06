import bleach
from django.contrib.auth import get_user_model
from django.db import models
from django.utils.text import slugify

User = get_user_model()


def az_slugify(value):
    replacements = str.maketrans({
        "ə": "e", "ü": "u", "ö": "o", "ğ": "g",
        "ı": "i", "ş": "s", "ç": "c",
    })
    return slugify(str(value).casefold().translate(replacements))


def _unique_slug(instance, value, queryset):
    base_slug = az_slugify(value) or "yazi"
    slug = base_slug
    counter = 2
    while queryset.filter(slug=slug).exclude(pk=instance.pk).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug


class Category(models.Model):
    name = models.CharField("Ad", max_length=100)
    slug = models.SlugField("Slug", unique=True, max_length=120, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Kateqoriya"
        verbose_name_plural = "Kateqoriyalar"

    def save(self, *args, **kwargs):
        if self._state.adding or not self.slug:
            self.slug = _unique_slug(self, self.slug or self.name, Category.objects)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField("Ad", max_length=60)
    slug = models.SlugField("Slug", unique=True, max_length=80, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Teq"
        verbose_name_plural = "Teqlər"

    def save(self, *args, **kwargs):
        if self._state.adding or not self.slug:
            self.slug = _unique_slug(self, self.slug or self.name, Tag.objects)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Post(models.Model):
    title = models.CharField("Başlıq", max_length=200)
    slug = models.SlugField("Slug", unique=True, max_length=220, blank=True)
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="posts", verbose_name="Müəllif"
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="posts", verbose_name="Kateqoriya",
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="posts", verbose_name="Teqlər")
    summary = models.TextField("Xülasə")
    content = models.TextField("Məzmun")
    cover_image = models.ImageField(
        "Üz qabığı", upload_to="post_covers/", blank=True, null=True
    )
    views_count = models.PositiveIntegerField("Baxış sayı", default=0)
    likes = models.ManyToManyField(User, blank=True, related_name="liked_posts", verbose_name="Bəyənənlər")
    is_featured = models.BooleanField("Seçilmiş yazı", default=False)
    created_at = models.DateTimeField("Yaradılma tarixi", auto_now_add=True)
    updated_at = models.DateTimeField("Yenilənmə tarixi", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Yazı"
        verbose_name_plural = "Yazılar"

    def save(self, *args, **kwargs):
        if self._state.adding or not self.slug:
            self.slug = _unique_slug(self, self.slug or self.title, Post.objects)
        self.content = bleach.clean(
            self.content,
            tags={
                "a", "abbr", "b", "blockquote", "br", "code", "div", "em",
                "h2", "h3", "h4", "hr", "i", "li", "ol", "p", "pre",
                "s", "span", "strong", "sub", "sup", "u", "ul",
            },
            attributes={"a": ["href", "title"]},
            protocols={"http", "https", "mailto"},
            strip=True,
        )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Comment(models.Model):
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name="comments", verbose_name="Yazı"
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="comments", verbose_name="Müəllif"
    )
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True,
        related_name="replies", verbose_name="Cavab verilən şərh",
    )
    body = models.TextField("Şərh")
    created_at = models.DateTimeField("Yaradılma tarixi", auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Şərh"
        verbose_name_plural = "Şərhlər"

    def __str__(self):
        return f"{self.author}: {self.body[:40]}"


class ContactMessage(models.Model):
    name = models.CharField("Ad", max_length=120)
    email = models.EmailField("E-poçt")
    subject = models.CharField("Mövzu", max_length=200)
    message = models.TextField("Mesaj")
    is_read = models.BooleanField("Oxunub", default=False)
    created_at = models.DateTimeField("Göndərilmə tarixi", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Əlaqə müraciəti"
        verbose_name_plural = "Əlaqə müraciətləri"

    def __str__(self):
        return self.subject
