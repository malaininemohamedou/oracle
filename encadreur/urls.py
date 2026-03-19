from django.urls import path
from . import views
urlpatterns = [
    path('',                 views.encadreur_list,   name='encadreur_list'),
    path('<int:pk>/',        views.encadreur_detail, name='encadreur_detail'),
    path('new/',             views.encadreur_create, name='encadreur_create'),
    path('<int:pk>/edit/',   views.encadreur_edit,   name='encadreur_edit'),
    path('<int:pk>/delete/', views.encadreur_delete, name='encadreur_delete'),
]
