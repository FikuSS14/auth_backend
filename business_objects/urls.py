from django.urls import path
from . import views

urlpatterns = [
    path("objects/", views.list_objects, name="list_objects"),
    path("objects/<int:obj_id>/", views.update_object, name="update_object"),
]
