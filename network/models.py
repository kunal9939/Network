from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    pass


class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    content = models.CharField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}: '{self.content}' on {self.created_at.date()} at {self.created_at.time()}"


class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="follower")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["follower", "following"],
                name="unique_follower_following"
            )
        ]

    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"


class Likes(models.Model):
    person = models.ForeignKey(User, on_delete=models.CASCADE, related_name="liked")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="liked_by")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["person", "post"],
                name="unique_like_post"
            )
        ]

    def __str__(self):
        return f"{self.person.username} liked {self.post.content}"