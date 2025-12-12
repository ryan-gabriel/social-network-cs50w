from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator, EmptyPage
from .models import Post

from .models import User


from django.core.paginator import Paginator

def index(request):
    posts = Post.objects.all().order_by("-created_at")
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page", 1)

    try:
        page_obj = paginator.page(page_number)
    except EmptyPage:
        return render(request, "network/index.html", {
            "not_found": True
        })

    return render(request, "network/index.html", {
        "posts": page_obj,
        "has_next": page_obj.has_next() if page_obj else False,
        "has_previous": page_obj.has_previous() if page_obj else False,
        "next_page": page_obj.next_page_number() if page_obj and page_obj.has_next() else None,
        "previous_page": page_obj.previous_page_number() if page_obj and page_obj.has_previous() else None,
        "page_number": int(page_number),
        "total_pages": paginator.num_pages,
    })



def login_view(request):
    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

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

        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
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
    else:
        return render(request, "network/register.html")

def create_post(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    if request.method == "POST":
        content = request.POST["content"]
        if not content:
            return render(request, "network/create.html", {
                "message": "Content cannot be empty."
            })
        user = request.user
        post = Post(user=user, content=content)
        post.save()
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/create.html")

@csrf_exempt
def update_post(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Authentication required'})

    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Post not found'})

    if post.user != request.user:
        return JsonResponse({'success': False, 'error': 'Unauthorized access'})

    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if not content: 
            return JsonResponse({'success': False, 'error': 'Content cannot be empty'})

        post.content = content
        post.save()
        return JsonResponse({'success': True, 'content': post.content})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})


def delete_post(request, post_id):
    if not request.user.is_authenticated:
        return reverse("login")

    post = get_object_or_404(Post, id=post_id)

    if request.method == "POST":
        post.delete()
        return reverse("index")

    return render(request, "network/confirm_delete.html", {
        "post": post
    })

    
def profile(request, user_id):
    try:
        profile_user = User.objects.get(id=user_id)
        posts = Post.objects.filter(user=profile_user).order_by("-created_at")
    except User.DoesNotExist:
        profile_user = None
        posts = None

    return render(request, "network/profile.html", {
        "profile_user": profile_user,
        "posts": posts
    })

def likes(request, post_id):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Post Does not Exist'})

    if request.method == "POST":
        if request.user in post.likes.all():
            post.likes.remove(request.user)
        else:
            post.likes.add(request.user)
        post.save()
        return JsonResponse({'success': True, 'likes_count': post.likes.count(), 'liked' : request.user in post.likes.all()})

def follow(request, user_id):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return HttpResponseRedirect(reverse("index"))

    if request.method == "POST":
        if request.user in user.followers.all():
            user.followers.remove(request.user)
        else:
            user.followers.add(request.user)
        user.save()
        return HttpResponseRedirect(reverse("profile", args=[user_id]))

def following(request, user_id):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    try:
        user = User.objects.get(id=user_id)
        user_followings = user.following.all()
        posts = Post.objects.filter(user__in=user_followings).order_by("-created_at")
    except User.DoesNotExist:
        user = None
        posts = None


    return render(request, "network/index.html", {
        "posts": posts,
        "user": user,
        "type" : "following",
    })