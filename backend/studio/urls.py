from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health, name="health"),
    path("styles/", views.styles, name="styles"),
    path("transfer/", views.transfer, name="transfer"),
]

