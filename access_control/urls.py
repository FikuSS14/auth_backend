# access_control/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("roles/", views.list_roles, name="list_roles"),
    path("assign-role/", views.assign_role, name="assign_role"),
    path("remove-role/", views.remove_role, name="remove_role"),
]
