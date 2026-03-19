from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import connection
from django.db.models import Q
from utilisateur.views import login_required, admin_required, get_role, get_id_etudiant, get_id_encadreur
from .models import Stage, get_stage_encadreurs, add_stage_encadreur, remove_stage_encadreur
from etudiant.models import Etudiant
from entreprise.models import Entreprise
from encadreur.models import Encadreur
from utils import ora_message


# ── Helpers ───────────────────────────────────────────────────────────────────

def _has_active_soutenance(stage_pk):
    """True si ce stage a une soutenance en_cours ou soutenue."""
    from soutenance.models import Soutenance
    return Soutenance.objects.filter(
        id_stage=stage_pk, statut__in=['en_cours', 'soutenue']
    ).exists()


def _stages_for_user(request):
    role = get_role(request)
    if role == 'etudiant':
        return Stage.objects.filter(id_etudiant=get_id_etudiant(request))
    elif role == 'encadreur':
        # Récupère les stage_ids via SQL (évite StageEncadreur ORM)
        id_enc = get_id_encadreur(request)
        with connection.cursor() as cur:
            cur.execute(
                "SELECT ID_STAGE FROM STAGE_ENCADREUR WHERE ID_ENCADREUR = %s",
                [int(id_enc)]
            )
            se_ids = [r[0] for r in cur.fetchall()]
        return Stage.objects.filter(id_stage__in=se_ids)
    return Stage.objects.all()


# ═══════════════════════════════════════════════════════════════════════════════
#  LISTE
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def stage_list(request):
    statut = request.GET.get('statut', '')
    q      = request.GET.get('q', '').strip()
    etudiant_filter = request.GET.get('etudiant', '').strip()
    entreprise_filter = request.GET.get('entreprise', '').strip()
    periode_filter = request.GET.get('periode', '').strip()
    
    stages = _stages_for_user(request)
    
    if statut:
        stages = stages.filter(statut=statut)
    if q:
        stages = stages.filter(sujet__icontains=q)
    
    if etudiant_filter:
        stages = stages.filter(
            Q(id_etudiant__nom__icontains=etudiant_filter) |
            Q(id_etudiant__prenom__icontains=etudiant_filter) |
            Q(id_etudiant__matricule__icontains=etudiant_filter)
        ).distinct()
    
    if entreprise_filter:
        stages = stages.filter(id_entreprise__nom__icontains=entreprise_filter)
    
    if periode_filter:
        # Parse period filter: "2025.2026" -> extract year "2025", or just "2025"
        try:
            # Extract the first 4-digit year from the string
            import re
            match = re.search(r'\d{4}', periode_filter)
            if match:
                year = int(match.group())
                if 1000 <= year <= 9999:  # Valid year range
                    stages = stages.filter(date_debut__year=year)
        except (ValueError, AttributeError):
            pass  # Invalid format, ignore filter
    
    stages = stages.select_related('id_etudiant', 'id_entreprise').order_by('-id_stage')
    
    ctx = {
        'stages': stages, 
        'statut': statut, 
        'q': q, 
        'etudiant_filter': etudiant_filter,
        'entreprise_filter': entreprise_filter,
        'periode_filter': periode_filter,
        'role': get_role(request)
    }
    return render(request, 'stage/list.html', ctx)


# ═══════════════════════════════════════════════════════════════════════════════
#  DÉTAIL
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def stage_detail(request, pk):
    role = get_role(request)
    s    = get_object_or_404(Stage, pk=pk)

    # ── Contrôle d'accès ──────────────────────────────────────────────────────
    if role == 'etudiant' and str(s.id_etudiant_id) != str(get_id_etudiant(request)):
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')

    if role == 'encadreur':
        id_enc = get_id_encadreur(request)
        with connection.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM STAGE_ENCADREUR WHERE ID_STAGE=%s AND ID_ENCADREUR=%s",
                [int(pk), int(id_enc)]
            )
            if cur.fetchone()[0] == 0:
                messages.error(request, "Vous n'êtes pas encadreur de ce stage.")
                return redirect('stage_list')

    # ── Encadreurs via SQL ────────────────────────────────────────────────────
    se_rows   = get_stage_encadreurs(pk)          # [{'id_encadreur': X, 'role': Y}, ...]
    enc_ids   = [r['id_encadreur'] for r in se_rows]
    encadreurs = list(Encadreur.objects.filter(id_encadreur__in=enc_ids))

    # Enrichit chaque ligne avec l'objet Encadreur
    enc_map = {e.id_encadreur: e for e in encadreurs}
    stage_encadreurs = [
        {'encadreur': enc_map.get(r['id_encadreur']), 'role': r['role'],
         'id_encadreur': r['id_encadreur']}
        for r in se_rows
        if enc_map.get(r['id_encadreur'])
    ]

    from soutenance.models import Soutenance
    sout        = Soutenance.objects.filter(id_stage=s).first()
    sout_active = _has_active_soutenance(s.id_stage)
    nb_enc      = len(se_rows)

    return render(request, 'stage/detail.html', {
        'stage'           : s,
        'stage_encadreurs': stage_encadreurs,
        'encadreurs'      : encadreurs,
        'soutenance'      : sout,
        'role'            : role,
        'sout_active'     : sout_active,
        'nb_enc'          : nb_enc,
        'peut_modifier'   : role == 'admin' and s.statut != 'valide' and not sout_active,
        'peut_supprimer'  : role == 'admin' and s.statut != 'valide' and not sout_active,
        'peut_valider'    : role == 'admin' and s.statut not in ('valide', 'refuse'),
        'peut_planifier'  : role == 'admin' and s.statut == 'valide' and not sout,
        'peut_add_enc'    : role == 'admin' and s.statut in ('propose', 'en_cours') and not sout_active and nb_enc < 2,
        'peut_remove_enc' : role == 'admin' and s.statut in ('propose', 'en_cours') and not sout_active,
    })


# ═══════════════════════════════════════════════════════════════════════════════
#  CRUD STAGE
# ═══════════════════════════════════════════════════════════════════════════════

@admin_required
def stage_create(request):
    etudiants   = Etudiant.objects.all().order_by('nom', 'prenom')
    entreprises = Entreprise.objects.all().order_by('nom')
    encadreurs  = Encadreur.objects.all().order_by('nom', 'prenom')
    if request.method == 'POST':
        sujet = request.POST.get('sujet', '').strip()
        dd    = request.POST.get('date_debut', '').strip()
        df    = request.POST.get('date_fin', '').strip()
        stat  = request.POST.get('statut', 'propose')
        id_et = request.POST.get('id_etudiant', '')
        id_en = request.POST.get('id_entreprise', '')
        enc_princ = request.POST.get('encadreur_principal', '')
        enc_sec = request.POST.get('encadreur_secondaire', '')
        errors = []
        if not sujet: errors.append("Le sujet est obligatoire.")
        if not dd:    errors.append("La date de début est obligatoire.")
        if not df:    errors.append("La date de fin est obligatoire.")
        if not id_et: errors.append("Choisissez un étudiant.")
        if not id_en: errors.append("Choisissez une entreprise.")
        if enc_princ and enc_sec and enc_princ == enc_sec:
            errors.append("L'encadreur principal et secondaire doivent être différents.")
        if errors:
            for e in errors: messages.error(request, e)
        else:
            try:
                stage = Stage.objects.create(
                    sujet=sujet, date_debut=dd, date_fin=df, statut=stat,
                    id_etudiant=Etudiant.objects.get(pk=id_et),
                    id_entreprise=Entreprise.objects.get(pk=id_en),
                )
                # Ajouter les encadreurs sélectionnés
                if enc_princ:
                    add_stage_encadreur(stage.id_stage, int(enc_princ), 'principal')
                if enc_sec:
                    add_stage_encadreur(stage.id_stage, int(enc_sec), 'secondaire')
                messages.success(request, "Stage créé.")
                return redirect('stage_list')
            except Exception as ex:
                messages.error(request, ora_message(ex))
    return render(request, 'stage/form.html', {
        'action': 'Créer', 'obj': None,
        'etudiants': etudiants, 'entreprises': entreprises, 'encadreurs': encadreurs,
        'selected_principal': None, 'selected_secondaire': None,
    })


@admin_required
def stage_edit(request, pk):
    s = get_object_or_404(Stage, pk=pk)
    if s.statut == 'valide':
        messages.error(request, "Un stage validé ne peut pas être modifié.")
        return redirect('stage_detail', pk=pk)
    if _has_active_soutenance(pk):
        messages.error(request, "Impossible : une soutenance est en cours ou terminée.")
        return redirect('stage_detail', pk=pk)
    etudiants   = Etudiant.objects.all().order_by('nom', 'prenom')
    entreprises = Entreprise.objects.all().order_by('nom')
    encadreurs  = Encadreur.objects.all().order_by('nom', 'prenom')
    if request.method == 'POST':
        try:
            s.sujet         = request.POST.get('sujet', s.sujet).strip()
            s.date_debut    = request.POST.get('date_debut', s.date_debut)
            s.date_fin      = request.POST.get('date_fin', s.date_fin)
            s.statut        = request.POST.get('statut', s.statut)
            s.id_etudiant   = Etudiant.objects.get(pk=request.POST.get('id_etudiant', s.id_etudiant_id))
            s.id_entreprise = Entreprise.objects.get(pk=request.POST.get('id_entreprise', s.id_entreprise_id))
            s.save()
            # Gérer les encadreurs
            enc_princ = request.POST.get('encadreur_principal', '')
            enc_sec = request.POST.get('encadreur_secondaire', '')
            if enc_princ and enc_sec and enc_princ == enc_sec:
                messages.error(request, "L'encadreur principal et secondaire doivent être différents.")
            else:
                # Supprimer les encadreurs existants
                se_rows = get_stage_encadreurs(pk)
                for r in se_rows:
                    remove_stage_encadreur(pk, r['id_encadreur'])
                # Ajouter les nouveaux
                if enc_princ:
                    add_stage_encadreur(pk, int(enc_princ), 'principal')
                if enc_sec:
                    add_stage_encadreur(pk, int(enc_sec), 'secondaire')
                messages.success(request, "Stage mis à jour.")
            return redirect('stage_detail', pk=pk)
        except Exception as ex:
            messages.error(request, ora_message(ex))
    se_rows = get_stage_encadreurs(pk)
    selected_principal = next((r['id_encadreur'] for r in se_rows if r['role'] == 'principal'), None)
    selected_secondaire = next((r['id_encadreur'] for r in se_rows if r['role'] == 'secondaire'), None)
    return render(request, 'stage/form.html', {
        'action': 'Modifier', 'obj': s,
        'etudiants': etudiants, 'entreprises': entreprises, 'encadreurs': encadreurs,
        'selected_principal': selected_principal, 'selected_secondaire': selected_secondaire,
    })


@admin_required
def stage_delete(request, pk):
    s = get_object_or_404(Stage, pk=pk)
    # Seuls les stages refusés peuvent être supprimés
    if s.statut != 'refuse':
        messages.error(request, f"❌ Seuls les stages refusés peuvent être supprimés. Statut actuel: {dict(Stage.STATUT_CHOICES).get(s.statut, s.statut)}")
        return redirect('stage_detail', pk=pk)
    if _has_active_soutenance(pk):
        messages.error(request, "⚠️ Impossible : une soutenance est en cours ou terminée.")
        return redirect('stage_detail', pk=pk)
    if request.method == 'POST':
        try:
            s.delete()
            messages.success(request, "✅ Stage supprimé.")
            return redirect('stage_list')
        except Exception as ex:
            messages.error(request, f"❌ Erreur : {ora_message(ex)}")
            return redirect('stage_detail', pk=pk)
    return render(request, 'stage/confirm_delete.html', {'obj': s})


@admin_required
def stage_valider(request, pk):
    if request.method == 'POST':
        try:
            with connection.cursor() as cur:
                cur.callproc('PKG_STAGES.valider_stage', [int(pk)])
            messages.success(request, "Stage validé avec succès.")
        except Exception as ex:
            messages.error(request, ora_message(ex))
    return redirect('stage_detail', pk=pk)


# ═══════════════════════════════════════════════════════════════════════════════
#  GESTION DES ENCADREURS (propose / en_cours seulement)
# ═══════════════════════════════════════════════════════════════════════════════

@admin_required
def stage_encadreur_add(request, pk):
    s       = get_object_or_404(Stage, pk=pk)
    se_rows = get_stage_encadreurs(pk)
    nb_enc  = len(se_rows)

    if s.statut not in ('propose', 'en_cours'):
        messages.error(request, f"Impossible : statut « {s.statut} ».")
        return redirect('stage_detail', pk=pk)
    if _has_active_soutenance(pk):
        messages.error(request, "Impossible : soutenance en cours ou terminée.")
        return redirect('stage_detail', pk=pk)
    if nb_enc >= 2:
        messages.error(request, "Maximum 2 encadreurs par stage.")
        return redirect('stage_detail', pk=pk)

    affectes_ids  = [r['id_encadreur'] for r in se_rows]
    enc_dispo     = Encadreur.objects.exclude(id_encadreur__in=affectes_ids).order_by('nom', 'prenom')
    a_principal   = any(r['role'] == 'principal' for r in se_rows)

    if request.method == 'POST':
        id_enc = request.POST.get('id_encadreur', '').strip()
        role   = request.POST.get('role', 'principal').strip()
        if not id_enc:
            messages.error(request, "Choisissez un encadreur.")
        elif role not in ('principal', 'secondaire'):
            messages.error(request, "Rôle invalide.")
        elif role == 'principal' and a_principal:
            messages.error(request, "Ce stage a déjà un encadreur principal.")
        else:
            try:
                add_stage_encadreur(pk, id_enc, role)
                messages.success(request, "Encadreur ajouté.")
                return redirect('stage_detail', pk=pk)
            except Exception as ex:
                messages.error(request, ora_message(ex))

    return render(request, 'stage/encadreur_add.html', {
        'stage': s, 'encadreurs': enc_dispo,
        'nb_affectes': nb_enc, 'a_principal': a_principal,
    })


@admin_required
def stage_encadreur_remove(request, pk, enc_pk):
    s = get_object_or_404(Stage, pk=pk)

    if s.statut not in ('propose', 'en_cours'):
        messages.error(request, f"Impossible : statut « {s.statut} ».")
        return redirect('stage_detail', pk=pk)
    if _has_active_soutenance(pk):
        messages.error(request, "Impossible : soutenance en cours ou terminée.")
        return redirect('stage_detail', pk=pk)

    # Vérifier que cet encadreur est bien affecté
    se_rows = get_stage_encadreurs(pk)
    se_row  = next((r for r in se_rows if r['id_encadreur'] == int(enc_pk)), None)
    if not se_row:
        messages.error(request, "Cet encadreur n'est pas affecté à ce stage.")
        return redirect('stage_detail', pk=pk)

    enc = get_object_or_404(Encadreur, pk=enc_pk)

    if request.method == 'POST':
        try:
            remove_stage_encadreur(pk, enc_pk)
            messages.success(request, f"{enc.nom} {enc.prenom} retiré du stage.")
        except Exception as ex:
            messages.error(request, ora_message(ex))
        return redirect('stage_detail', pk=pk)

    return render(request, 'stage/encadreur_remove.html', {
        'stage': s, 'encadreur': enc, 'role': se_row['role'],
    })
