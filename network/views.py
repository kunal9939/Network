from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required


from .models import User, Post, Follow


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
    posts = Post.objects.all().order_by("-created_at")
    return render(request, "network/index.html", {
        "posts": posts
    })


def show_profile(request, user_id):
    user_profile = User.objects.get(pk=user_id)
    following = user_profile.following.count()
    follower = user_profile.follower.count()
    posts = Post.objects.filter(user=user_profile).order_by("-created_at")

    return render(request, "network/index.html", {
        "username": user_profile.username,
        "following": following,
        "follower": follower,
        "posts": posts
    })
    