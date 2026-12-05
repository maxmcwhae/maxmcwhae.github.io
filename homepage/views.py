from django.http import Http404
from django.shortcuts import render

from .blog import get_posts
from .content import get_site


def home(request):
    return render(request, "homepage/home.html", {"site": get_site()})


def blog_index(request):
    return render(request, "homepage/blog_index.html", {"site": get_site(), "posts": get_posts()})


def blog_post(request, slug):
    post = next((p for p in get_posts() if p.slug == slug), None)
    if post is None:
        raise Http404(slug)
    return render(request, "homepage/blog_post.html", {"site": get_site(), "post": post})


def page_not_found(request, exception):
    return render(request, "homepage/404.html", {"site": get_site()}, status=404)
