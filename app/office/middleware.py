from django.shortcuts import redirect
from django.urls import reverse

class RequirePasswordChange:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (request.user.is_authenticated and request.user.must_change_password
                and request.path not in (reverse("password_change"), reverse("logout"), "/healthz")):
            return redirect("password_change")
        response = self.get_response(request)
        if request.user.is_authenticated:
            response["Cache-Control"] = "private, no-store"
        return response
