
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("posts", views.create_post, name="create"),
    path("post/update/<int:post_id>", views.update_post, name="update_post"),
    path("post/delete/<int:post_id>", views.delete_post, name="delete_post"),
    path("profile/<int:user_id>", views.profile, name="profile"),
    path("post/likes/<int:post_id>", views.likes, name="likes"),
    path("follow/<int:user_id>", views.follow, name="follow"),
    path("following/<int:user_id>", views.following, name="following"),
]
