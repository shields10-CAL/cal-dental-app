from django.urls import include, path
from django.http import HttpResponse

urlpatterns = [
    path("healthz", lambda request: HttpResponse("ok", content_type="text/plain")),
    path("", include("office.urls")),
]
