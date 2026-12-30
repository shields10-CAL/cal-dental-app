from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path("login/", views.SignIn.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password/change/", views.password_change, name="password_change"),
    path("", views.patients, name="patients"),
    path("patients/new/", views.patient_new, name="patient_new"),
    path("patients/<uuid:pk>/report/", views.report, name="report"),
    path("patients/<uuid:pk>/images/<uuid:image_id>/file/", views.image_file, name="image_file"),
    path("patients/<uuid:pk>/<str:section>/", views.patient, name="patient"),
    path("instructor/", views.instructor, name="instructor"),
    path("instructor/classes/new/", views.class_new, name="class_new"),
    path("instructor/roster/import/", views.roster_import, name="roster_import"),
    path("instructor/students/<int:pk>/", views.student_edit, name="student_edit"),
    path("instructor/office-action/", views.office_action, name="office_action"),
    path("instructor/catalog/", views.catalog, name="catalog"),
    path("instructor/catalog/new/", views.code_edit, name="code_new"),
    path("instructor/catalog/<int:pk>/", views.code_edit, name="code_edit"),
    path("instructor/branding/", views.branding, name="branding"),
]
