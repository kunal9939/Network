
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("new_post", views.new_post, name="new_post"),
    path("show_post", views.show_post, name="show_post"),
    path("show_profile<int:user_id>", views.show_profile, name="show_profile"),

]
