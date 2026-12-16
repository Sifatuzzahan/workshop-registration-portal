from django.urls import path

from . import views

app_name = "workshops"

urlpatterns = [
    path("", views.workshop_list, name="workshop_list"),
    path("workshops/<int:pk>/", views.workshop_detail, name="workshop_detail"),
    path("register/", views.register, name="register"),
    path("register/success/<str:registration_id>/", views.registration_success,
         name="registration_success"),
    path("registration-status/", views.registration_status, name="registration_status"),
]
