from django.db import models

from users.models import User

import uuid


class Blog(models.Model):

    # ==========================================
    # Primary Key
    # ==========================================

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    # ==========================================
    # Author
    # ==========================================

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blogs",
        limit_choices_to={
            "role__in": ["USER", "THERAPIST"]
        },
    )

    # ==========================================
    # Blog Information
    # ==========================================

    title = models.CharField(
        max_length=255,
    )

    slug = models.SlugField(
        max_length=300,
        unique=True,
        blank=True,
    )

    excerpt = models.TextField(
        max_length=500,
        blank=True,
        null=True,
    )

    content = models.TextField()

    # ==========================================
    # Featured Image
    # ==========================================

    featured_image = models.ImageField(
        upload_to="blogs/",
        blank=True,
        null=True,
    )

    # ==========================================
    # Category
    # ==========================================

    category = models.CharField(
        max_length=100,
        blank=True,
        null=True,
    )

    # ==========================================
    # Tags
    # ==========================================

    tags = models.JSONField(
        default=list,
        blank=True,
    )

    # ==========================================
    # Statistics
    # ==========================================

    views = models.PositiveIntegerField(
        default=0,
    )

    # ==========================================
    # Publication
    # ==========================================

    published_at = models.DateTimeField(
        auto_now_add=True,
    )

    # ==========================================
    # Timestamps
    # ==========================================

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    # ==========================================
    # Meta
    # ==========================================

    class Meta:
        ordering = ["-created_at"]

    # ==========================================
    # String
    # ==========================================

    def __str__(self):
        return self.title