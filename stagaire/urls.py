from django.urls import path, include

urlpatterns = [
    path('', include('utilisateur.urls')),
    path('etudiant/', include('etudiant.urls')),
    path('encadreur/', include('encadreur.urls')),
    path('stage/', include('stage.urls')),
    path('entreprise/', include('entreprise.urls')),
    path('soutenance/', include('soutenance.urls')),
    path('jury/', include('jury.urls')),
    path('audit/', include('audit_log.urls')),
]
