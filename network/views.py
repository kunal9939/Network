import json
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Exists, OuterRef
from django.core.paginator import Paginator

from .models import User, Post, Follow, Likes

# Helper functions
def isLiked(request, posts):
    # Don't understand 3
    # Is there a Like object where the person is the current user and the post is the current post?
    posts = posts.annotate(
        is_liked=Exists(
            Likes.objects.filter(
                person=request.user,
                post=OuterRef("pk")
            )
        )
    )

    return posts


def paginate(request, posts):
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page", 1)

    page_obj = paginator.get_page(page_number)
    return page_obj


# URL routes
def index(request):
    return redirect("show_post")


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


@login_required
def new_post(request):
    if request.method != "POST":
        return render(request, "network/index.html")

    user = request.user
    content = request.POST["content"]

    post = Post(user=user, content=content)
    post.save()

    return redirect("show_post")


def show_post(request):
    posts = Post.objects.all().order_by("-created_at").annotate(likes = Count("liked_by"))

    if request.user.is_authenticated:
        posts = isLiked(request, posts)

    posts = paginate(request, posts)
    return render(request, "network/index.html", {
        "posts": posts
    })


def show_profile(request, user_id):
    try:
        user_profile = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return render(request, "network/index.html", {
            "no_user": True
        })

    following = user_profile.following.count()
    follower = user_profile.follower.count()
    posts = Post.objects.filter(user=user_profile).order_by("-created_at").annotate(likes = Count("liked_by"))
    followed = False

    if request.user.is_authenticated:
        if Follow.objects.filter(follower=request.user, following=user_profile).exists():
            followed = True

        posts = isLiked(request, posts)

    posts = paginate(request, posts)
    return render(request, "network/index.html", {
        "user_profile": user_profile,
        "following": following,
        "follower": follower,
        "posts": posts,
        "followed": followed
    })


# All the new learnings are in this function.
def following(request):
    # Don't understand 1
    # So it gives us the IDs of all users the current user follows.
    # flat=True removes the braces around the user IDs
    followedUser = request.user.following.values_list(
        "following", flat=True
    )

    # Don't understand 2
    # Give me all posts where the post's user in followedUser.
    posts = Post.objects.filter(
        user__in = followedUser
    ).order_by("-created_at")

    posts = posts.annotate(likes=Count("liked_by"))
    posts = isLiked(request, posts)
    posts = paginate(request, posts)

    return render(request, "network/index.html", {
        "posts": posts,
        "following_page": True
    })


# API
@csrf_exempt
def follow(request, user_id):
    if request.method == "PUT":
        follower = request.user

        try:
            following = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return JsonResponse({
                "error": "Username does not exist."
            }, status=404)
        
        if Follow.objects.filter(follower=follower, following=following).exists():
            return JsonResponse({
                "error": "Already follwing this Username"
            }, status=400)

        Follow.objects.create(follower=follower, following=following)
        return HttpResponse(status=204)

    return JsonResponse({
        "error": "PUT method is required."
    }, status=405)


@csrf_exempt
def unfollow(request, user_id):
    if request.method == "PUT":
        follower = request.user

        try:
            following = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return JsonResponse({
                "error": "Username not found."
            }, status=404)

        try:
            followed = Follow.objects.get(follower=follower, following=following)
        except Follow.DoesNotExist:
            return JsonResponse({
                "error": "This username is not followed."
            }, status=404)


        followed.delete()
        return HttpResponse(status=204)

    return JsonResponse({
        "error": "PUT request is requred."
    }, status=405)


@csrf_exempt
def like(request, post_id):
    if request.method == "PUT":
        person = request.user

        try:
            post = Post.objects.get(pk=post_id)
        except Post.DoesNotExist:
            return JsonResponse({
                "error": "Post not found."
            }, status=404)
        
        if Likes.objects.filter(person=person, post=post).exists():
            return JsonResponse({
                "error": "Post is already Liked."
            }, status=400)

        Likes.objects.create(person=person, post=post)
        return HttpResponse(status=204)        

    return JsonResponse({
        "error": "PUT request is required."
    }, status=405)


@csrf_exempt
def unlike(request, post_id):
    if request.method == "PUT":
        person = request.user

        try:
            post = Post.objects.get(pk=post_id)
        except Post.DoesNotExist:
            return JsonResponse({
                "error": "Post not found."
            }, status=404)

        try:
            liked = Likes.objects.get(person=person, post=post)
        except Likes.DoesNotExist:
            return JsonResponse({
                "error": "Like does not exit for this Post."
            }, status=404)


        liked.delete()
        return HttpResponse(status=204)

    return JsonResponse({
        "error": "PUT request is requred."
    }, status=405)


@csrf_exempt
def edit(request, post_id):
    if request.method == "PUT":
        try:
            post = Post.objects.get(user=request.user, pk=post_id)
        except Post.DoesNotExist:
            return JsonResponse({
                "error": "Post not found."
            }, status=404)

        data = json.loads(request.body)
        post.content = data["content"]
        post.save()
        
        return HttpResponse(status=204)

    else:
        return JsonResponse({
            "error": "PUT request is required."
        }, status=405)