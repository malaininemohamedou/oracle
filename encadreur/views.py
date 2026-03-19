from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from utilisateur.views import login_required, admin_required, get_role
from .models import Encadreur
from utils import ora_message


def _has_active_soutenance_for_encadreur(encadreur_pk):
    """True si l'encadreur est dans un jury avec soutenance active."""
    from jury.models import Jury
    from soutenance.models import Soutenance
    jury_sout_ids = Jury.objects.filter(id_encadreur=encadreur_pk).values_list('id_soutenance_id', flat=True)
    return Soutenance.objects.filter(
        id_soutenance__in=jury_sout_ids, statut__in=['en_cours', 'soutenue']
    ).exists()


@login_required
def encadreur_list(request):
    role = get_role(request)
    nom   = request.GET.get('nom', '').strip()
    email = request.GET.get('email', '').strip()

    if role == 'encadreur':
        # L'encadreur voit UNIQUEMENT les encadreurs dans ses mêmes jurys
        id_enc = request.session.get('id_encadreur')
        from jury.models import Jury
        sout_ids = Jury.objects.filter(id_encadreur=id_enc).values_list('id_soutenance_id', flat=True)
        enc_ids  = Jury.objects.filter(id_soutenance__in=sout_ids).values_list('id_encadreur_id', flat=True).distinct()
        enc = Encadreur.objects.filter(id_encadreur__in=enc_ids).order_by('nom', 'prenom')
        if nom:
            enc = enc.filter(Q(nom__icontains=nom) | Q(prenom__icontains=nom))
        if email:
            enc = enc.filter(email__icontains=email)
        return render(request, 'encadreur/list.html', {
            'encadreurs': enc,
            'nom': nom,
            'email': email,
            'role': role,
        })

    # Admin : tous
    enc = Encadreur.objects.all().order_by('nom', 'prenom')
    if nom:
        enc = enc.filter(Q(nom__icontains=nom) | Q(prenom__icontains=nom))
    if email:
        enc = enc.filter(email__icontains=email)
    return render(request, 'encadreur/list.html', {
        'encadreurs': enc,
        'nom': nom,
        'email': email,
        'role': role,
    })


@login_required
def encadreur_detail(request, pk):
    role = get_role(request)
    # Encadreur : vérifie qu'il partage un jury avec cet encadreur
    if role == 'encadreur':
        id_enc = request.session.get('id_encadreur')
        from jury.models import Jury
        sout_ids = Jury.objects.filter(id_encadreur=id_enc).values_list('id_soutenance_id', flat=True)
        enc_ids  = list(Jury.objects.filter(id_soutenance__in=sout_ids).values_list('id_encadreur_id', flat=True))
        if int(pk) not in enc_ids and str(pk) != str(id_enc):
            messages.error(request, "Accès non autorisé.")
            return redirect('encadreur_list')

    e  = get_object_or_404(Encadreur, pk=pk)
    
    from stage.models import Stage as _Stage
    from django.db import connection as _c
    with _c.cursor() as cur:
        cur.execute("SELECT ID_STAGE, ROLE FROM STAGE_ENCADREUR WHERE ID_ENCADREUR=%s",[int(pk)])
        se_raw = cur.fetchall()
    stage_ids = [r[0] for r in se_raw]
    stages_map = {s.id_stage: s for s in _Stage.objects.filter(id_stage__in=stage_ids)}
    se = [{'id_stage': stages_map[r[0]], 'role': r[1]} for r in se_raw if r[0] in stages_map]
    sout_active = _has_active_soutenance_for_encadreur(pk)
    return render(request, 'encadreur/detail.html', {
        'encadreur': e, 'affectations': se,
        'peut_modifier' : role == 'admin' and not sout_active,
        'peut_supprimer': role == 'admin' and not sout_active,
    })


@admin_required
def encadreur_create(request):
    if request.method == 'POST':
        nom   = request.POST.get('nom', '').strip()
        prenom= request.POST.get('prenom', '').strip()
        email = request.POST.get('email', '').strip()
        type_e= request.POST.get('type_encadreur', '').strip()
        if not all([nom, prenom, email, type_e]):
            messages.error(request, "Tous les champs sont obligatoires.")
        else:
            try:
                Encadreur.objects.create(nom=nom, prenom=prenom, email=email, type_encadreur=type_e)
                messages.success(request, f"Encadreur {nom} {prenom} ajouté.")
                return redirect('encadreur_list')
            except Exception as ex:
                messages.error(request, ora_message(ex))
    return render(request, 'encadreur/form.html', {'action': 'Créer', 'obj': None})


@admin_required
def encadreur_edit(request, pk):
    e = get_object_or_404(Encadreur, pk=pk)
    if _has_active_soutenance_for_encadreur(pk):
        messages.error(request, "Impossible de modifier : cet encadreur est dans un jury actif.")
        return redirect('encadreur_detail', pk=pk)
    if request.method == 'POST':
        try:
            e.nom=request.POST.get('nom',e.nom).strip()
            e.prenom=request.POST.get('prenom',e.prenom).strip()
            e.email=request.POST.get('email',e.email).strip()
            e.type_encadreur=request.POST.get('type_encadreur',e.type_encadreur)
            e.save()
            messages.success(request, "Encadreur mis à jour.")
            return redirect('encadreur_list')
        except Exception as ex:
            messages.error(request, ora_message(ex))
    return render(request, 'encadreur/form.html', {'action': 'Modifier', 'obj': e})


@admin_required
def encadreur_delete(request, pk):
    e = get_object_or_404(Encadreur, pk=pk)
    # Vérifier si l'encadreur est affecté à des stages
    from stage.models import get_stage_encadreurs
    if get_stage_encadreurs(pk):  # Si la liste n'est pas vide
        messages.error(request, "Impossible de supprimer : cet encadreur est affecté à des stages.")
        return redirect('encadreur_list')
    if _has_active_soutenance_for_encadreur(pk):
        messages.error(request, "Impossible de supprimer : cet encadreur est dans un jury actif.")
        return redirect('encadreur_list')
    if request.method == 'POST':
        try:
            e.delete()
            messages.success(request, "Encadreur supprimé.")
            return redirect('encadreur_list')
        except Exception as ex:
            messages.error(request, ora_message(ex))
            return redirect('encadreur_list')
    return render(request, 'encadreur/confirm_delete.html', {'obj': e})
