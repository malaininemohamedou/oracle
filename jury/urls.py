from django.urls import path
from . import views
urlpatterns = [
    path('',                views.jury_list,   name='jury_list'),
    path('new/',            views.jury_create, name='jury_create'),
    path('<int:pk>/delete/',views.jury_delete, name='jury_delete'),
]
