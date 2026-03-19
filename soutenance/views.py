from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import connection
from django.db.models import Q
from utilisateur.views import login_required, admin_required, get_role, get_id_encadreur
from .models import Soutenance, Evaluation
from stage.models import Stage
from utils import ora_message


def _jury_role(id_soutenance, id_encadreur):
    """Retourne le rôle jury de cet encadreur, ou None."""
    if not id_encadreur:
        return None
    from jury.models import Jury
    try:
        j = Jury.objects.get(id_soutenance=id_soutenance, id_encadreur=int(id_encadreur))
        return j.role_jury
    except Exception:
        return None


def _soutenance_active(id_stage):
    """True si ce stage a une soutenance en_cours ou soutenue."""
    return Soutenance.objects.filter(
        id_stage=id_stage, statut__in=['en_cours', 'soutenue']
    ).exists()


# ─────────────────────────────────────────────────────────────────────────────
@login_required
def soutenance_list(request):
    role  = get_role(request)
    souts = Soutenance.objects.select_related(
        'id_stage__id_etudiant', 'id_stage__id_entreprise'
    ).order_by('-date_soutenance')

    if role == 'etudiant':
        souts = souts.filter(id_stage__id_etudiant=request.session.get('id_etudiant'))
    elif role == 'encadreur':
        from jury.models import Jury
        jury_ids = Jury.objects.filter(
            id_encadreur=get_id_encadreur(request)
        ).values_list('id_soutenance_id', flat=True)
        souts = souts.filter(id_soutenance__in=jury_ids)

    # Filtres
    etudiant_filter = request.GET.get('etudiant', '').strip()
    sujet_filter = request.GET.get('sujet', '').strip()
    salle_filter = request.GET.get('salle', '').strip()
    statut_filter = request.GET.get('statut', '').strip()
    decision_filter = request.GET.get('decision', '').strip()

    if etudiant_filter:
        souts = souts.filter(
            Q(id_stage__id_etudiant__nom__icontains=etudiant_filter) |
            Q(id_stage__id_etudiant__prenom__icontains=etudiant_filter) |
            Q(id_stage__id_etudiant__matricule__icontains=etudiant_filter)
        ).distinct()

    if sujet_filter:
        souts = souts.filter(id_stage__sujet__icontains=sujet_filter)
    
    if salle_filter:
        souts = souts.filter(salle__icontains=salle_filter)
    
    if statut_filter:
        souts = souts.filter(statut=statut_filter)
    
    if decision_filter:
        souts = souts.filter(decision=decision_filter)

    ctx = {
        'soutenances': souts,
        'role': role,
        'etudiant_filter': etudiant_filter,
        'sujet_filter': sujet_filter,
        'salle_filter': salle_filter,
        'statut_filter': statut_filter,
        'decision_filter': decision_filter,
    }
    return render(request, 'soutenance/list.html', ctx)


# ─────────────────────────────────────────────────────────────────────────────
@login_required
def soutenance_detail(request, pk):
    so    = get_object_or_404(Soutenance, pk=pk)
    role  = get_role(request)
    id_enc = get_id_encadreur(request)

    # ── Contrôle d'accès ─────────────────────────────────────────────────────
    if role == 'etudiant':
        if str(so.id_stage.id_etudiant_id) != str(request.session.get('id_etudiant')):
            messages.error(request, "Accès non autorisé.")
            return redirect('dashboard')

    role_jury = None
    if role == 'encadreur':
        role_jury = _jury_role(pk, id_enc)
        if role_jury is None:
            messages.error(request, "Vous n'êtes pas membre du jury de cette soutenance.")
            return redirect('soutenance_list')

    from jury.models import Jury
    jury_list = Jury.objects.filter(id_soutenance=so).select_related('id_encadreur')
    evals     = Evaluation.objects.filter(id_soutenance=so)

    deja_evalue = False
    if id_enc:
        deja_evalue = evals.filter(id_encadreur=int(id_enc)).exists()

    # ── Droits d'action — SEULEMENT le président du jury ─────────────────────
    #    L'admin ne peut PAS ouvrir/fermer directement
    peut_ouvrir = (
        role == 'encadreur' and
        role_jury == 'president' and
        so.statut == 'planifiee'
    )
    peut_fermer = (
        role == 'encadreur' and
        role_jury == 'president' and
        so.statut == 'en_cours'
    )
    peut_evaluer = (
        role == 'encadreur' and
        role_jury is not None and
        so.statut == 'en_cours' and
        not deja_evalue
    )
    # Admin peut supprimer uniquement si pas encore commencée
    peut_supprimer = (
        role == 'admin' and
        so.statut == 'planifiee'
    )

    ctx = {
        'soutenance'    : so,
        'jury'          : jury_list,
        'evaluations'   : evals,
        'role_jury'     : role_jury,
        'deja_evalue'   : deja_evalue,
        'peut_ouvrir'   : peut_ouvrir,
        'peut_fermer'   : peut_fermer,
        'peut_evaluer'  : peut_evaluer,
        'peut_supprimer': peut_supprimer,
        'id_enc_session': str(id_enc) if id_enc else '',
    }
    return render(request, 'soutenance/detail.html', ctx)


# ─────────────────────────────────────────────────────────────────────────────
@admin_required
def soutenance_create(request):
    stages_avec_sout = Soutenance.objects.values_list('id_stage_id', flat=True)
    stages_dispo     = Stage.objects.filter(
        statut='valide'
    ).exclude(id_stage__in=stages_avec_sout).select_related('id_etudiant')

    # Pré-sélection depuis une page stage
    preselect_stage = request.GET.get('stage_id', '')

    if request.method == 'POST':
        id_stage = request.POST.get('id_stage', '').strip()
        salle    = request.POST.get('salle', '').strip()
        dt       = request.POST.get('date_soutenance', '').strip()

        errors = []
        if not id_stage: errors.append("Choisissez un stage.")
        if not salle:    errors.append("La salle est obligatoire.")
        if not dt:       errors.append("La date et l'heure sont obligatoires.")

        if errors:
            for e in errors: messages.error(request, e)
        elif Soutenance.objects.filter(id_stage_id=id_stage).exists():
            messages.error(request, "Ce stage possède déjà une soutenance planifiée.")
        else:
            try:
                import datetime as _dt
                dt_str  = dt.replace('T', ' ')
                dp      = dt_str.split(' ')[0].split('-')
                tp      = dt_str.split(' ')[1].split(':') if ' ' in dt_str else ['0','0']
                dt_obj  = _dt.datetime(int(dp[0]), int(dp[1]), int(dp[2]),
                                       int(tp[0]), int(tp[1]), 0)
                with connection.cursor() as cur:
                    cur.callproc(
                        'PKG_STAGES.planifier_soutenance',
                        [int(id_stage), dt_obj, salle]
                    )
                messages.success(request, "Soutenance planifiée avec succès.")
                return redirect('soutenance_list')
            except Exception as ex:
                messages.error(request, ora_message(ex))

    return render(request, 'soutenance/form.html', {
        'stages': stages_dispo,
        'post': request.POST,
        'preselect_stage': preselect_stage,
    })


# ─────────────────────────────────────────────────────────────────────────────
@login_required
def soutenance_ouvrir(request, pk):
    """Seul le président du jury peut ouvrir."""
    if request.method != 'POST':
        return redirect('soutenance_detail', pk=pk)

    role   = get_role(request)
    id_enc = get_id_encadreur(request)

    if role != 'encadreur' or not id_enc:
        messages.error(request, "Seul un encadreur membre du jury peut effectuer cette action.")
        return redirect('soutenance_detail', pk=pk)

    role_jury = _jury_role(pk, id_enc)
    if role_jury != 'president':
        messages.error(request, "Seul le président du jury peut ouvrir la soutenance.")
        return redirect('soutenance_detail', pk=pk)

    try:
        with connection.cursor() as cur:
            cur.callproc('PKG_STAGES.ouvrir_soutenance', [int(pk), int(id_enc)])
        messages.success(request, "Soutenance ouverte — les évaluations peuvent commencer.")
    except Exception as ex:
        messages.error(request, ora_message(ex))
    return redirect('soutenance_detail', pk=pk)


# ─────────────────────────────────────────────────────────────────────────────
@login_required
def soutenance_fermer(request, pk):
    """Seul le président du jury peut fermer."""
    if request.method != 'POST':
        return redirect('soutenance_detail', pk=pk)

    role   = get_role(request)
    id_enc = get_id_encadreur(request)

    if role != 'encadreur' or not id_enc:
        messages.error(request, "Seul un encadreur membre du jury peut effectuer cette action.")
        return redirect('soutenance_detail', pk=pk)

    role_jury = _jury_role(pk, id_enc)
    if role_jury != 'president':
        messages.error(request, "Seul le président du jury peut fermer la soutenance.")
        return redirect('soutenance_detail', pk=pk)

    try:
        with connection.cursor() as cur:
            cur.callproc('PKG_STAGES.fermer_soutenance', [int(pk), int(id_enc)])
        messages.success(request, "Soutenance fermée — note finale calculée.")
    except Exception as ex:
        messages.error(request, ora_message(ex))
    return redirect('soutenance_detail', pk=pk)


# ─────────────────────────────────────────────────────────────────────────────
@login_required
def evaluation_create(request, sout_pk):
    if request.method != 'POST':
        return redirect('soutenance_detail', pk=sout_pk)

    role   = get_role(request)
    id_enc = get_id_encadreur(request)

    if role != 'encadreur' or not id_enc:
        messages.error(request, "Seuls les membres du jury peuvent évaluer.")
        return redirect('soutenance_detail', pk=sout_pk)

    note = request.POST.get('note', '').strip()
    rem  = request.POST.get('remarque', '').strip()

    if not note:
        messages.error(request, "La note est obligatoire.")
        return redirect('soutenance_detail', pk=sout_pk)

    try:
        with connection.cursor() as cur:
            cur.callproc(
                'PKG_STAGES.enregistrer_evaluation',
                [int(sout_pk), int(id_enc), float(note), rem or None]
            )
        messages.success(request, f"Évaluation ({note}/20) enregistrée.")
    except Exception as ex:
        messages.error(request, ora_message(ex))
    return redirect('soutenance_detail', pk=sout_pk)


# ─────────────────────────────────────────────────────────────────────────────
@admin_required
def soutenance_delete(request, pk):
    so = get_object_or_404(Soutenance, pk=pk)
    if so.statut in ('en_cours', 'soutenue'):
        messages.error(request, "Impossible de supprimer une soutenance en cours ou terminée.")
        return redirect('soutenance_detail', pk=pk)
    if request.method == 'POST':
        try:
            so.delete()
            messages.success(request, "Soutenance supprimée.")
            return redirect('soutenance_list')
        except Exception as ex:
            messages.error(request, ora_message(ex))
            return redirect('soutenance_detail', pk=pk)
    return render(request, 'soutenance/confirm_delete.html', {'obj': so})
