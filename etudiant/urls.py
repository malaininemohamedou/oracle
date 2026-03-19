from django.urls import path
from . import views
urlpatterns = [
    path('',                  views.etudiant_list,   name='etudiant_list'),
    path('<int:pk>/',         views.etudiant_detail, name='etudiant_detail'),
    path('new/',              views.etudiant_create, name='etudiant_create'),
    path('<int:pk>/edit/',    views.etudiant_edit,   name='etudiant_edit'),
    path('<int:pk>/delete/',  views.etudiant_delete, name='etudiant_delete'),
]
