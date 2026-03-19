from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import connection
from django.db.models import Q
from utilisateur.views import login_required, admin_required, get_role, get_id_etudiant
from .models import Etudiant
from utils import ora_message

NIVEAUX = ['L1', 'L2', 'L3', 'M1', 'M2', 'Doctorat']


def _has_active_soutenance_for_etudiant(etudiant_pk):
    """True si l'étudiant a un stage avec soutenance active."""
    from soutenance.models import Soutenance
    return Soutenance.objects.filter(
        id_stage__id_etudiant=etudiant_pk,
        statut__in=['en_cours', 'soutenue']
    ).exists()


def _can_access(request, etudiant_pk):
    role = get_role(request)
    if role == 'admin': return True
    if role == 'etudiant': return str(get_id_etudiant(request)) == str(etudiant_pk)
    if role == 'encadreur':
        from stage.models import Stage
        id_enc = request.session.get('id_encadreur')
        from django.db import connection as _c2
        with _c2.cursor() as _cur:
            _cur.execute("SELECT ID_STAGE FROM STAGE_ENCADREUR WHERE ID_ENCADREUR=%s",[int(id_enc)])
            se_ids = [r[0] for r in _cur.fetchall()]
        et_ids = list(Stage.objects.filter(id_stage__in=se_ids).values_list('id_etudiant_id', flat=True))
        return int(etudiant_pk) in et_ids
    return False


@login_required
def etudiant_list(request):
    role = get_role(request)
    matricule = request.GET.get('matricule', '').strip()
    nom       = request.GET.get('nom', '').strip()
    filiere   = request.GET.get('filiere', '').strip()
    niveau    = request.GET.get('niveau', '').strip()
    email     = request.GET.get('email', '').strip()

    if role == 'etudiant':
        id_et = get_id_etudiant(request)
        return redirect('etudiant_detail', pk=id_et) if id_et else redirect('dashboard')

    if role == 'encadreur':
        from stage.models import Stage
        id_enc  = request.session.get('id_encadreur')
        from django.db import connection as _c3
        with _c3.cursor() as _cur:
            _cur.execute("SELECT ID_STAGE FROM STAGE_ENCADREUR WHERE ID_ENCADREUR=%s",[int(id_enc)])
            se_ids = [r[0] for r in _cur.fetchall()]
        et_ids  = Stage.objects.filter(id_stage__in=se_ids).values_list('id_etudiant_id', flat=True).distinct()
        ets     = Etudiant.objects.filter(id_etudiant__in=et_ids).order_by('nom', 'prenom')
        if matricule:
            ets = ets.filter(matricule__icontains=matricule)
        if nom:
            ets = ets.filter(Q(nom__icontains=nom) | Q(prenom__icontains=nom))
        if filiere:
            ets = ets.filter(filiere__icontains=filiere)
        if niveau:
            ets = ets.filter(niveau__icontains=niveau)
        if email:
            ets = ets.filter(email__icontains=email)
        return render(request, 'etudiant/list.html', {
            'etudiants': ets,
            'matricule': matricule,
            'nom': nom,
            'filiere': filiere,
            'niveau': niveau,
            'email': email,
        })

    ets = Etudiant.objects.all().order_by('nom', 'prenom')
    if matricule:
        ets = ets.filter(matricule__icontains=matricule)
    if nom:
        ets = ets.filter(Q(nom__icontains=nom) | Q(prenom__icontains=nom))
    if filiere:
        ets = ets.filter(filiere__icontains=filiere)
    if niveau:
        ets = ets.filter(niveau__icontains=niveau)
    if email:
        ets = ets.filter(email__icontains=email)

    return render(request, 'etudiant/list.html', {
        'etudiants': ets,
        'matricule': matricule,
        'nom': nom,
        'filiere': filiere,
        'niveau': niveau,
        'email': email,
    })


@login_required
def etudiant_detail(request, pk):
    if not _can_access(request, pk):
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    e      = get_object_or_404(Etudiant, pk=pk)
    from stage.models import Stage
    stages = Stage.objects.filter(id_etudiant=e).select_related('id_entreprise')
    sout_active = _has_active_soutenance_for_etudiant(pk)
    return render(request, 'etudiant/detail.html', {
        'etudiant': e, 'stages': stages,
        'peut_modifier' : get_role(request) == 'admin' and not sout_active,
        'peut_supprimer': get_role(request) == 'admin' and not sout_active,
    })


@admin_required
def etudiant_create(request):
    if request.method == 'POST':
        mat=request.POST.get('matricule','').strip().upper()
        nom=request.POST.get('nom','').strip()
        prenom=request.POST.get('prenom','').strip()
        email=request.POST.get('email','').strip()
        fil=request.POST.get('filiere','').strip()
        niv=request.POST.get('niveau','').strip()
        ann=request.POST.get('annee_universitaire','').strip()
        errors=[]
        if not mat:            errors.append("Matricule obligatoire.")
        if not nom:            errors.append("Nom obligatoire.")
        if not prenom:         errors.append("Prénom obligatoire.")
        if not email:          errors.append("Email obligatoire.")
        if not fil:            errors.append("Filière obligatoire.")
        if niv not in NIVEAUX: errors.append(f"Niveau invalide.")
        if not ann:            errors.append("Année universitaire obligatoire.")
        if errors:
            for e in errors: messages.error(request, e)
        else:
            try:
                with connection.cursor() as cur:
                    cur.callproc(
                        'PKG_STAGES.inserer_etudiant',
                        [mat, nom, prenom, email, fil, niv, ann]
                    )
                messages.success(request, f"Étudiant {nom} {prenom} ajouté.")
                return redirect('etudiant_list')
            except Exception as ex:
                messages.error(request, ora_message(ex))
    return render(request,'etudiant/form.html',{'action':'Créer','obj':None,'niveaux':NIVEAUX})


@admin_required
def etudiant_edit(request, pk):
    e = get_object_or_404(Etudiant, pk=pk)
    if _has_active_soutenance_for_etudiant(pk):
        messages.error(request, "Impossible de modifier : cet étudiant a une soutenance en cours ou terminée.")
        return redirect('etudiant_detail', pk=pk)
    if request.method == 'POST':
        try:
            e.nom=request.POST.get('nom',e.nom).strip()
            e.prenom=request.POST.get('prenom',e.prenom).strip()
            e.email=request.POST.get('email',e.email).strip()
            e.filiere=request.POST.get('filiere',e.filiere).strip()
            e.niveau=request.POST.get('niveau',e.niveau)
            e.annee_universitaire=request.POST.get('annee_universitaire',e.annee_universitaire).strip()
            e.save()
            messages.success(request, "Étudiant mis à jour.")
            return redirect('etudiant_detail', pk=pk)
        except Exception as ex:
            messages.error(request, ora_message(ex))
    return render(request,'etudiant/form.html',{'action':'Modifier','obj':e,'niveaux':NIVEAUX})


@admin_required
def etudiant_delete(request, pk):
    e = get_object_or_404(Etudiant, pk=pk)
    # Vérifier si l'étudiant a des stages associés
    from stage.models import Stage
    if Stage.objects.filter(id_etudiant=pk).exists():
        messages.error(request, "Impossible de supprimer : cet étudiant possède des stages.")
        return redirect('etudiant_detail', pk=pk)
    if _has_active_soutenance_for_etudiant(pk):
        messages.error(request, "Impossible de supprimer : cet étudiant a une soutenance en cours ou terminée.")
        return redirect('etudiant_detail', pk=pk)
    if request.method == 'POST':
        try:
            e.delete()
            messages.success(request, "Étudiant supprimé.")
            return redirect('etudiant_list')
        except Exception as ex:
            messages.error(request, ora_message(ex))
            return redirect('etudiant_detail', pk=pk)
    return render(request,'etudiant/confirm_delete.html',{'obj':e})
