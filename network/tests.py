from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Follow, Likes, Post, User


class ModelConstraintTests(TestCase):
    """Verify database-level integrity constraints on Follow and Likes."""

    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="password123")
        self.bob = User.objects.create_user(username="bob", password="password123")
        self.post = Post.objects.create(user=self.alice, content="Hello world")

    def test_duplicate_follow_raises_integrity_error(self):
        Follow.objects.create(follower=self.alice, following=self.bob)
        with self.assertRaises(IntegrityError):
            Follow.objects.create(follower=self.alice, following=self.bob)

    def test_self_follow_raises_integrity_error(self):
        with self.assertRaises(IntegrityError):
            Follow.objects.create(follower=self.alice, following=self.alice)

    def test_duplicate_like_raises_integrity_error(self):
        Likes.objects.create(person=self.alice, post=self.post)
        with self.assertRaises(IntegrityError):
            Likes.objects.create(person=self.alice, post=self.post)


class FeedAndAuthViewTests(TestCase):
    """Test post creation, pagination, following feed, and query efficiency."""

    def setUp(self):
        self.client = Client()
        self.alice = User.objects.create_user(username="alice", password="password123")

    def test_new_post_requires_login(self):
        response = self.client.post(reverse("new_post"), {"content": "Test"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Post.objects.count(), 0)

    def test_empty_post_is_ignored(self):
        self.client.force_login(self.alice)
        self.client.post(reverse("new_post"), {"content": "   "})
        self.assertEqual(Post.objects.count(), 0)

    def test_following_feed_requires_login(self):
        response = self.client.get(reverse("following"))
        self.assertEqual(response.status_code, 302)

    def test_pagination_limits_to_ten_posts_per_page(self):
        Post.objects.bulk_create([
            Post(user=self.alice, content=f"Post {i}") for i in range(15)
        ])
        response = self.client.get(reverse("show_post"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["posts"]), 10)

        page2 = self.client.get(f"{reverse('show_post')}?page=2")
        self.assertEqual(len(page2.context["posts"]), 5)

    def test_show_post_feed_avoids_n_plus_one_queries(self):
        Post.objects.bulk_create([
            Post(user=self.alice, content=f"Post {i}") for i in range(15)
        ])
        with self.assertNumQueries(2):
            response = self.client.get(reverse("show_post"))
        self.assertEqual(response.status_code, 200)


class DrfApiEndpointTests(APITestCase):
    """Test DRF follow, unfollow, like, unlike, and edit endpoints."""

    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="password123")
        self.bob = User.objects.create_user(username="bob", password="password123")
        self.post = Post.objects.create(user=self.alice, content="Original content")

    def test_unauthenticated_api_request_is_rejected(self):
        response = self.client.put(reverse("like", args=[self.post.pk]))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_follow_and_unfollow_flow(self):
        self.client.force_authenticate(user=self.alice)

        res = self.client.put(reverse("follow", args=[self.bob.pk]))
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(Follow.objects.filter(follower=self.alice, following=self.bob).exists())

        dup = self.client.put(reverse("follow", args=[self.bob.pk]))
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

        unfollow_res = self.client.put(reverse("unfollow", args=[self.bob.pk]))
        self.assertEqual(unfollow_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Follow.objects.filter(follower=self.alice, following=self.bob).exists())

    def test_cannot_follow_self_via_api(self):
        self.client.force_authenticate(user=self.alice)
        res = self.client.put(reverse("follow", args=[self.alice.pk]))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_like_and_unlike_flow(self):
        self.client.force_authenticate(user=self.bob)

        res = self.client.put(reverse("like", args=[self.post.pk]))
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Likes.objects.filter(post=self.post).count(), 1)

        unlike_res = self.client.put(reverse("unlike", args=[self.post.pk]))
        self.assertEqual(unlike_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Likes.objects.filter(post=self.post).count(), 0)

    def test_owner_can_edit_post(self):
        self.client.force_authenticate(user=self.alice)
        res = self.client.put(
            reverse("edit", args=[self.post.pk]),
            data={"content": "Updated content"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.post.refresh_from_db()
        self.assertEqual(self.post.content, "Updated content")

    def test_non_owner_cannot_edit_post(self):
        self.client.force_authenticate(user=self.bob)
        res = self.client.put(
            reverse("edit", args=[self.post.pk]),
            data={"content": "Hacked"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_edit_rejects_empty_content(self):
        self.client.force_authenticate(user=self.alice)
        res = self.client.put(
            reverse("edit", args=[self.post.pk]),
            data={"content": "   "},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)