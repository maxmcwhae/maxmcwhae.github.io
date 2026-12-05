from django.shortcuts import render

from .content import get_site


def home(request):
    return render(request, "homepage/home.html", {"site": get_site()})


def page_not_found(request, exception):
    return render(request, "homepage/404.html", {"site": get_site()}, status=404)
