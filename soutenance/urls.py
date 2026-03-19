from django.urls import path
from . import views
urlpatterns = [
    path('',                       views.soutenance_list,   name='soutenance_list'),
    path('<int:pk>/',              views.soutenance_detail, name='soutenance_detail'),
    path('new/',                   views.soutenance_create, name='soutenance_create'),
    path('<int:pk>/ouvrir/',       views.soutenance_ouvrir, name='soutenance_ouvrir'),
    path('<int:pk>/fermer/',       views.soutenance_fermer, name='soutenance_fermer'),
    path('<int:pk>/delete/',       views.soutenance_delete, name='soutenance_delete'),
    path('<int:sout_pk>/eval/new/',views.evaluation_create, name='evaluation_create'),
]
