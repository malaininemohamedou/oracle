from django.urls import path
from . import views

urlpatterns = [
    path('',                                   views.stage_list,             name='stage_list'),
    path('<int:pk>/',                          views.stage_detail,           name='stage_detail'),
    path('new/',                               views.stage_create,           name='stage_create'),
    path('<int:pk>/edit/',                     views.stage_edit,             name='stage_edit'),
    path('<int:pk>/delete/',                   views.stage_delete,           name='stage_delete'),
    path('<int:pk>/valider/',                  views.stage_valider,          name='stage_valider'),
    # Gestion des encadreurs
    path('<int:pk>/encadreur/add/',            views.stage_encadreur_add,    name='stage_encadreur_add'),
    path('<int:pk>/encadreur/<int:enc_pk>/remove/', views.stage_encadreur_remove, name='stage_encadreur_remove'),
]
