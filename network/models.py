from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q


class User(AbstractUser):
    """Custom user model extending Django's AbstractUser."""
    pass


class Post(models.Model):
    """Represents a user-authored text post."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    content = models.CharField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    def __str__(self):
        return f"{self.user.username}: '{self.content[:30]}' on {self.created_at.date()}"


class Follow(models.Model):
    """Represents a directed follow relationship between two users."""
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="follower")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["follower", "following"],
                name="unique_follower_following",
            ),
            models.CheckConstraint(
                condition=~Q(follower=F("following")),
                name="prevent_self_follow",
            ),
        ]

    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"


class Likes(models.Model):
    """Represents a user liking a specific post."""
    person = models.ForeignKey(User, on_delete=models.CASCADE, related_name="liked")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="liked_by")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["person", "post"],
                name="unique_like_post",
            )
        ]

    def __str__(self):
        return f"{self.person.username} liked post {self.post.pk}"