from rest_framework import serializers

from .models import Post


class PostEditSerializer(serializers.ModelSerializer):
    """Validates and updates post content for the edit API endpoint."""

    content = serializers.CharField(max_length=5000, allow_blank=False, trim_whitespace=True)

    class Meta:
        model = Post
        fields = ["content"]