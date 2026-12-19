from django.urls import path
from . import views

app_name = "workshops"

urlpatterns = [
    path("", views.catalog_view, name="catalog"),
    path("workshops/<int:pk>/", views.workshop_detail_view, name="workshop_detail"),
    path("register/", views.register_view, name="register"),
    path(
        "register/success/<str:registration_id>/",
        views.register_success_view,
        name="register_success",
    ),
    path(
        "registration-status/",
        views.registration_status_view,
        name="registration_status",
    ),
]
