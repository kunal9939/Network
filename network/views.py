import logging

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Count, Exists, OuterRef
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Follow, Likes, Post, User
from .permissions import IsPostOwner
from .serializers import PostEditSerializer

logger = logging.getLogger(__name__)


# Helper functions
def annotate_is_liked(request, posts):
    """Annotate a Post queryset with whether the current user liked each post."""
    return posts.annotate(
        is_liked=Exists(
            Likes.objects.filter(
                person=request.user,
                post=OuterRef("pk"),
            )
        )
    )


def paginate(request, posts, per_page=10):
    """Paginate a queryset based on the 'page' query parameter."""
    paginator = Paginator(posts, per_page)
    page_number = request.GET.get("page", 1)
    return paginator.get_page(page_number)


# Original Django page routes
def index(request):
    """Redirect root URL to the main posts feed."""
    return redirect("show_post")


def login_view(request):
    """Authenticate and log in an existing user."""
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        return render(request, "network/login.html", {
            "message": "Invalid username and/or password."
        })
    return render(request, "network/login.html")


def logout_view(request):
    """Log out the current user and redirect to the feed."""
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    """Register a new user account and log them in."""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirmation = request.POST.get("confirmation", "")

        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })

        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    return render(request, "network/register.html")


@login_required
def new_post(request):
    """Create a new post for the authenticated user."""
    if request.method != "POST":
        return redirect("show_post")

    content = request.POST.get("content", "").strip()
    if not content:
        logger.warning("User %s attempted to submit an empty post.", request.user.username)
        return redirect("show_post")

    Post.objects.create(user=request.user, content=content)
    return redirect("show_post")


def show_post(request):
    """Render the paginated global feed ordered by newest posts first."""
    posts = (
        Post.objects.select_related("user")
        .order_by("-created_at")
        .annotate(likes=Count("liked_by"))
    )

    if request.user.is_authenticated:
        posts = annotate_is_liked(request, posts)

    posts = paginate(request, posts)
    return render(request, "network/index.html", {"posts": posts})


def show_profile(request, user_id):
    """Render a user's profile page with follower counts and paginated posts."""
    try:
        user_profile = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return render(request, "network/index.html", {"no_user": True})

    following_count = user_profile.following.count()
    follower_count = user_profile.follower.count()
    posts = (
        Post.objects.filter(user=user_profile)
        .select_related("user")
        .order_by("-created_at")
        .annotate(likes=Count("liked_by"))
    )
    followed = False

    if request.user.is_authenticated:
        followed = Follow.objects.filter(
            follower=request.user, following=user_profile
        ).exists()
        posts = annotate_is_liked(request, posts)

    posts = paginate(request, posts)
    return render(request, "network/index.html", {
        "user_profile": user_profile,
        "following": following_count,
        "follower": follower_count,
        "posts": posts,
        "followed": followed,
    })


@login_required
def following(request):
    """Render a paginated feed of posts from users the current user follows."""
    followed_users = request.user.following.values_list("following", flat=True)
    posts = (
        Post.objects.filter(user__in=followed_users)
        .select_related("user")
        .order_by("-created_at")
        .annotate(likes=Count("liked_by"))
    )
    posts = annotate_is_liked(request, posts)
    posts = paginate(request, posts)

    return render(request, "network/index.html", {
        "posts": posts,
        "following_page": True,
    })


# DRF API endpoints
@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def follow(request, user_id):
    """Follow a target user."""
    try:
        target_user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return Response({"error": "User does not exist."}, status=status.HTTP_404_NOT_FOUND)

    if target_user == request.user:
        return Response({"error": "You cannot follow yourself."}, status=status.HTTP_400_BAD_REQUEST)

    if Follow.objects.filter(follower=request.user, following=target_user).exists():
        return Response({"error": "Already following this user."}, status=status.HTTP_400_BAD_REQUEST)

    Follow.objects.create(follower=request.user, following=target_user)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def unfollow(request, user_id):
    """Unfollow a target user."""
    try:
        target_user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return Response({"error": "User not found."}, status=status.HTTP_404_NOT_FOUND)

    try:
        follow_rel = Follow.objects.get(follower=request.user, following=target_user)
    except Follow.DoesNotExist:
        return Response({"error": "This user is not followed."}, status=status.HTTP_404_NOT_FOUND)

    follow_rel.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def like(request, post_id):
    """Like a post."""
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return Response({"error": "Post not found."}, status=status.HTTP_404_NOT_FOUND)

    if Likes.objects.filter(person=request.user, post=post).exists():
        return Response({"error": "Post is already liked."}, status=status.HTTP_400_BAD_REQUEST)

    Likes.objects.create(person=request.user, post=post)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def unlike(request, post_id):
    """Remove a like from a post."""
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return Response({"error": "Post not found."}, status=status.HTTP_404_NOT_FOUND)

    try:
        liked = Likes.objects.get(person=request.user, post=post)
    except Likes.DoesNotExist:
        return Response({"error": "Like does not exist for this post."}, status=status.HTTP_404_NOT_FOUND)

    liked.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def edit(request, post_id):
    """Edit the content of an existing post owned by the authenticated user."""
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return Response({"error": "Post not found."}, status=status.HTTP_404_NOT_FOUND)

    permission = IsPostOwner()
    if not permission.has_object_permission(request, None, post):
        logger.warning(
            "Unauthorized edit attempt by %s on post %d.",
            request.user.username,
            post_id,
        )
        return Response({"error": permission.message}, status=status.HTTP_403_FORBIDDEN)

    serializer = PostEditSerializer(post, data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    serializer.save()
    return Response(status=status.HTTP_204_NO_CONTENT)