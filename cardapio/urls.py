from django.urls import path

from . import views

urlpatterns = [
    path("", views.pagina),
    path("api/pratos/", views.pratos),
    path("api/pratos/<int:id>/", views.prato_detalhe),
]
