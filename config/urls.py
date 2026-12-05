"""URL configuration: the home page, the blog, and a styled 404."""

from django.urls import path

from homepage import views

urlpatterns = [
    path("", views.home, name="home"),
    path("blog/", views.blog_index, name="blog"),
    path("blog/<slug:slug>/", views.blog_post, name="post"),
]

handler404 = "homepage.views.page_not_found"
