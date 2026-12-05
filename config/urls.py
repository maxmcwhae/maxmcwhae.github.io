"""URL configuration. The site has one page; the 404 handler renders the styled page."""

from django.urls import path

from homepage import views

urlpatterns = [path("", views.home, name="home")]

handler404 = "homepage.views.page_not_found"
