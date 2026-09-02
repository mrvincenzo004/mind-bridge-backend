from rest_framework import serializers

from .models import Blog


class BlogSerializer(serializers.ModelSerializer):

    class Meta:
        model = Blog

        fields = [
            "id",
            "author",
            "title",
            "slug",
            "excerpt",
            "content",
            "featured_image",
            "category",
            "tags",
            "views",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "author",
            "slug",
            "views",
            "created_at",
            "updated_at",
        ]


class BlogListSerializer(serializers.ModelSerializer):

    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Blog

        fields = [
            "id",
            "author_name",
            "title",
            "slug",
            "excerpt",
            "content",
            "featured_image",
            "category",
            "tags",
            "views",
            "published_at",
            "created_at",
            "updated_at",
        ]

    def get_author_name(self, obj):
        return "Anonymous User"