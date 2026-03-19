from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Utilisateur
from etudiant.models import Etudiant
from encadreur.models import Encadreur
from functools import wraps
from utils import ora_message


# ═══════════════════════════════════════════════════════════════════════════════
#  DÉCORATEURS D'ACCÈS
# ═══════════════════════════════════════════════════════════════════════════════

def login_required(f):
    @wraps(f)
    def wrapper(request, *a, **kw):
        if not request.session.get('user_id'):
            messages.error(request, "❌ Connexion requise.")
            return redirect('login')
        return f(request, *a, **kw)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(request, *a, **kw):
        if not request.session.get('user_id'):
            return redirect('login')
        if request.session.get('role') != 'admin':
            messages.error(request, "❌ Accès réservé à l'administrateur.")
            return redirect('dashboard')
        return f(request, *a, **kw)
    return wrapper


def encadreur_or_admin(f):
    @wraps(f)
    def wrapper(request, *a, **kw):
        if not request.session.get('user_id'):
            return redirect('login')
        if request.session.get('role') not in ('admin', 'encadreur'):
            messages.error(request, "❌ Accès non autorisé.")
            return redirect('dashboard')
        return f(request, *a, **kw)
    return wrapper


# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS SESSION
# ═══════════════════════════════════════════════════════════════════════════════

def get_role(request):
    return request.session.get('role', '')

def get_id_etudiant(request):
    return request.session.get('id_etudiant')

def get_id_encadreur(request):
    return request.session.get('id_encadreur')


# ═══════════════════════════════════════════════════════════════════════════════
#  LOGIN / LOGOUT
# ═══════════════════════════════════════════════════════════════════════════════

def login_view(request):
    if request.session.get('user_id'):
        return redirect('dashboard')
    if request.method == 'POST':
        login = request.POST.get('login', '').strip()
        pwd   = request.POST.get('password', '').strip()
        if not login or not pwd:
            messages.error(request, "❌ Identifiant et mot de passe requis.")
        else:
            try:
                user = Utilisateur.objects.get(login=login)
                if user.actif != 1:
                    messages.error(request, "⚠️ Compte désactivé. Contactez l'administrateur.")
                elif user.mot_de_passe != pwd:
                    messages.error(request, "❌ Mot de passe incorrect.")
                else:
                    request.session['user_id']      = user.id_user
                    request.session['login']        = user.login
                    request.session['role']         = user.role
                    request.session['id_etudiant']  = user.id_etudiant
                    request.session['id_encadreur'] = user.id_encadreur
                    messages.success(request, f"✅ Connecté avec succès.")
                    return redirect('dashboard')
            except Utilisateur.DoesNotExist:
                messages.error(request, "❌ Identifiant introuvable.")
            except Exception as ex:
                messages.error(request, f"❌ Erreur : {ex}")
    return render(request, 'login.html')


@login_required
def logout_view(request):
    login = request.session.get('login', '')
    request.session.flush()
    messages.info(request, f"👋 Au revoir, {login}.")
    return redirect('login')


# ═══════════════════════════════════════════════════════════════════════════════
#  DASHBOARD  –  contenu adapté au rôle
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def dashboard_view(request):
    role = get_role(request)

    # ── ADMIN ────────────────────────────────────────────────────────────────
    if role == 'admin':
        from etudiant.models import Etudiant
        from encadreur.models import Encadreur
        from stage.models import Stage
        from soutenance.models import Soutenance
        from entreprise.models import Entreprise
        ctx = {
            'nb_etudiants'   : Etudiant.objects.count(),
            'nb_encadreurs'  : Encadreur.objects.count(),
            'nb_stages'      : Stage.objects.count(),
            'nb_soutenances' : Soutenance.objects.count(),
            'nb_entreprises' : Entreprise.objects.count(),
            'stages_by_statut': {
                s: Stage.objects.filter(statut=s).count()
                for s in ['propose', 'en_cours', 'valide', 'refuse']
            },
            'soutenances_recentes': Soutenance.objects.select_related(
                'id_stage__id_etudiant'
            ).order_by('-date_soutenance')[:6],
        }
        return render(request, 'dashboard_admin.html', ctx)

    # ── ENCADREUR ────────────────────────────────────────────────────────────
    elif role == 'encadreur':
        from stage.models import Stage
        from soutenance.models import Soutenance
        from jury.models import Jury
        from etudiant.models import Etudiant

        id_enc = get_id_encadreur(request)

        # Stages supervisés
        from django.db import connection as _c
        with _c.cursor() as cur:
            cur.execute("SELECT ID_STAGE FROM STAGE_ENCADREUR WHERE ID_ENCADREUR=%s", [int(id_enc)])
            se_ids = [r[0] for r in cur.fetchall()]
        stages  = Stage.objects.filter(id_stage__in=se_ids).select_related('id_etudiant', 'id_entreprise')

        # Étudiants supervisés
        et_ids  = stages.values_list('id_etudiant_id', flat=True).distinct()
        etudiants = Etudiant.objects.filter(id_etudiant__in=et_ids)

        # Soutenances du jury
        jury_sout_ids = Jury.objects.filter(
            id_encadreur=id_enc
        ).values_list('id_soutenance_id', flat=True)
        soutenances = Soutenance.objects.filter(
            id_soutenance__in=jury_sout_ids
        ).select_related('id_stage__id_etudiant')

        # Est-il président d'une soutenance planifiée ?
        sout_a_ouvrir = Jury.objects.filter(
            id_encadreur=id_enc,
            role_jury='president',
            id_soutenance__statut='planifiee'
        ).select_related('id_soutenance__id_stage__id_etudiant')

        ctx = {
            'nb_stages'       : stages.count(),
            'nb_etudiants'    : etudiants.count(),
            'nb_soutenances'  : soutenances.count(),
            'stages_by_statut': {
                s: stages.filter(statut=s).count()
                for s in ['propose', 'en_cours', 'valide', 'refuse']
            },
            'sout_a_ouvrir'   : sout_a_ouvrir,
            'soutenances_encours': soutenances.filter(statut='en_cours'),
        }
        return render(request, 'dashboard_encadreur.html', ctx)

    # ── ÉTUDIANT ─────────────────────────────────────────────────────────────
    elif role == 'etudiant':
        from stage.models import Stage
        from soutenance.models import Soutenance
        from etudiant.models import Etudiant

        id_et = get_id_etudiant(request)
        try:
            etudiant = Etudiant.objects.get(pk=id_et)
        except Exception:
            etudiant = None

        stage     = Stage.objects.filter(id_etudiant=id_et).select_related('id_entreprise').first()
        soutenance = None
        if stage:
            soutenance = Soutenance.objects.filter(id_stage=stage).first()

        ctx = {
            'etudiant'  : etudiant,
            'stage'     : stage,
            'soutenance': soutenance,
        }
        return render(request, 'dashboard_etudiant.html', ctx)

    return render(request, 'dashboard_admin.html', {})


# ═══════════════════════════════════════════════════════════════════════════════
#  UTILISATEUR CRUD  (admin uniquement)
# ═══════════════════════════════════════════════════════════════════════════════

@admin_required
def user_list(request):
    users = Utilisateur.objects.all().order_by('role', 'login')
    
    # Récupérer les IDs des étudiants et encadreurs liés
    etudiant_ids = [u.id_etudiant for u in users if u.id_etudiant]
    encadreur_ids = [u.id_encadreur for u in users if u.id_encadreur]
    
    # Récupérer les objets liés
    etudiants = {e.id_etudiant: e for e in Etudiant.objects.filter(id_etudiant__in=etudiant_ids)}
    encadreurs = {e.id_encadreur: e for e in Encadreur.objects.filter(id_encadreur__in=encadreur_ids)}
    
    # Attacher les objets liés aux utilisateurs
    for user in users:
        if user.id_etudiant:
            user.etudiant_obj = etudiants.get(user.id_etudiant)
        if user.id_encadreur:
            user.encadreur_obj = encadreurs.get(user.id_encadreur)
    
    # Filtres
    role_filter = request.GET.get('role', '').strip()
    statut_filter = request.GET.get('statut', '').strip()
    email_filter = request.GET.get('email', '').strip()
    login_filter = request.GET.get('login', '').strip()
    
    if role_filter:
        users = [u for u in users if u.role == role_filter]
    
    if statut_filter:
        if statut_filter == 'actif':
            users = [u for u in users if u.actif == 1]
        elif statut_filter == 'inactif':
            users = [u for u in users if u.actif == 0]
    
    if email_filter:
        users = [u for u in users if u.email and email_filter.lower() in u.email.lower()]
    
    if login_filter:
        users = [u for u in users if login_filter.lower() in u.login.lower()]
    
    ctx = {
        'users': users,
        'role_filter': role_filter,
        'statut_filter': statut_filter,
        'email_filter': email_filter,
        'login_filter': login_filter,
    }
    return render(request, 'admin/user_list.html', ctx)


@admin_required
def user_toggle(request, pk):
    u = get_object_or_404(Utilisateur, pk=pk)

    # Empêcher de désactiver son propre compte
    if u.id_user == request.session.get('user_id'):
        messages.error(request, "❌ Vous ne pouvez pas désactiver votre propre compte.")
        return redirect('user_list')
    
    # Empêcher de désactiver le dernier administrateur actif
    if u.role == 'admin' and u.actif == 1:
        active_admins = Utilisateur.objects.filter(role='admin', actif=1).count()
        if active_admins == 1:
            messages.error(request, "❌ Impossible de désactiver le dernier administrateur actif.")
            return redirect('user_list')

    try:
        u.actif = 0 if u.actif else 1
        u.save(update_fields=['actif'])
        
        status = '✅ activé' if u.actif else '⚠️ désactivé'
        messages.success(request, f"Compte '{u.login}' {status}.")
    except Exception as ex:
        messages.error(request, f"❌ Erreur : {ora_message(ex)}")
    
    return redirect('user_list')


@admin_required
def user_edit(request, pk):
    u = get_object_or_404(Utilisateur, pk=pk)
    is_own_account = u.id_user == request.session.get('user_id')
    is_restricted_role = u.role in ('etudiant', 'encadreur')
    
    # Infos sur les liens étudiants/encadreurs
    related_info = None
    if u.role == 'etudiant' and u.id_etudiant:
        try:
            et = Etudiant.objects.get(id_etudiant=u.id_etudiant)
            related_info = f"Lié à l'étudiant: {et.nom} {et.prenom} (ID: {et.id_etudiant})"
        except:
            pass
    elif u.role == 'encadreur' and u.id_encadreur:
        try:
            enc = Encadreur.objects.get(id_encadreur=u.id_encadreur)
            related_info = f"Lié à l'encadreur: {enc.nom} {enc.prenom} (ID: {enc.id_encadreur})"
        except:
            pass
    
    if request.method == 'POST':
        try:
            # Le rôle ne peut plus être modifié
            # u.role = request.POST.get('role', u.role)
            
            # Pour les comptes étudiant/encadreur, ne permettre que le changement de mot de passe
            if not is_restricted_role:
                u.email = request.POST.get('email', u.email or '').strip() or None
                u.nom = request.POST.get('nom', u.nom or '').strip() or None
                u.prenom = request.POST.get('prenom', u.prenom or '').strip() or None
            
            pwd = request.POST.get('mot_de_passe', '').strip()
            if pwd:
                confirm = request.POST.get('confirm_mot_de_passe', '').strip()
                if confirm and pwd != confirm:
                    messages.error(request, "❌ Les mots de passe ne correspondent pas.")
                    return render(request, 'admin/user_edit.html', {
                        'obj': u,
                        'is_own_account': is_own_account,
                        'is_restricted_role': is_restricted_role,
                        'related_info': related_info,
                    })
                u.mot_de_passe = pwd
            u.save()
            messages.success(request, f"✅ Compte '{u.login}' mis à jour.")
            return redirect('user_list')
        except Exception as ex:
            messages.error(request, f"❌ Erreur : {ora_message(ex)}")
    
    return render(request, 'admin/user_edit.html', {
        'obj': u,
        'is_own_account': is_own_account,
        'is_restricted_role': is_restricted_role,
        'related_info': related_info,
    })


@login_required
def user_change_password(request, pk):
    u = get_object_or_404(Utilisateur, pk=pk)
    # Only allow changing own password
    if u.id_user != request.session.get('user_id'):
        messages.error(request, "❌ Vous ne pouvez changer que votre propre mot de passe.")
        return redirect('dashboard')
    
    # Get related object
    related_obj = None
    if u.role == 'etudiant' and u.id_etudiant:
        try:
            related_obj = Etudiant.objects.get(pk=u.id_etudiant)
        except:
            pass
    elif u.role == 'encadreur' and u.id_encadreur:
        try:
            related_obj = Encadreur.objects.get(pk=u.id_encadreur)
        except:
            pass
    
    if request.method == 'POST':
        pwd = request.POST.get('mot_de_passe', '').strip()
        confirm = request.POST.get('confirm_mot_de_passe', '').strip()
        if not pwd:
            messages.error(request, "❌ Mot de passe requis.")
        elif pwd != confirm:
            messages.error(request, "❌ Les mots de passe ne correspondent pas.")
        else:
            u.mot_de_passe = pwd
            u.save(update_fields=['mot_de_passe'])
            messages.success(request, "✅ Mot de passe changé avec succès.")
            return redirect('dashboard')
    
    return render(request, 'admin/user_change_password.html', {'obj': u, 'related_obj': related_obj})


@admin_required
def user_delete(request, pk):
    u = get_object_or_404(Utilisateur, pk=pk)

    # Empêcher la suppression de son propre compte
    if u.id_user == request.session.get('user_id'):
        messages.error(request, "❌ Vous ne pouvez pas supprimer votre propre compte.")
        return redirect('user_list')
    
    # Empêcher la suppression du dernier administrateur actif
    if u.role == 'admin' and u.actif == 1:
        active_admins = Utilisateur.objects.filter(role='admin', actif=1).count()
        if active_admins == 1:
            messages.error(request, "❌ Impossible de supprimer le dernier administrateur actif.")
            return redirect('user_list')
    
    # Empêcher la suppression directe des comptes étudiants et encadreurs liés
    if u.role == 'etudiant' and u.id_etudiant:
        messages.error(request, 
            f"⚠️ Impossible de supprimer directement ce compte étudiant. "
            f"Son compte se supprimera automatiquement quand l'étudiant sera supprimé.")
        return redirect('user_list')
    
    if u.role == 'encadreur' and u.id_encadreur:
        messages.error(request, 
            f"⚠️ Impossible de supprimer directement ce compte encadreur. "
            f"Son compte se supprimera automatiquement quand l'encadreur sera supprimé.")
        return redirect('user_list')
    
    # Suppression des comptes qui n'ont pas de lien (admin, jury, etc.)
    if request.method == 'POST':
        try:
            login = u.login
            u.delete()
            messages.success(request, f"✅ Utilisateur '{login}' supprimé.")
        except Exception as ex:
            messages.error(request, f"❌ Erreur lors de la suppression : {ora_message(ex)}")
    
    return redirect('user_list')


# ═══════════════════════════════════════════════════════════════════════════════
#  CRÉER UN UTILISATEUR – affiche les candidats (étudiants/encadreurs sans compte)
# ═══════════════════════════════════════════════════════════════════════════════

@admin_required
def user_create_prompt(request):
    """Affiche le prompt pour créer un administrateur."""
    return render(request, 'admin/user_create_prompt.html')


@admin_required
def user_create(request):
    """Crée un compte administrateur."""
    from etudiant.models import Etudiant
    from encadreur.models import Encadreur
    
    # Déterminer le rôle depuis GET ou POST
    role_param = request.GET.get('role', request.POST.get('role', '')).strip()
    
    if request.method == 'POST':
        login = request.POST.get('login', '').strip()
        pwd = request.POST.get('mot_de_passe', '').strip()
        role = request.POST.get('role', '').strip()
        email = request.POST.get('email', '').strip()
        nom = request.POST.get('nom', '').strip()
        prenom = request.POST.get('prenom', '').strip()
        
        errors = []
        if not login:
            errors.append("❌ Login obligatoire.")
        if not pwd:
            errors.append("❌ Mot de passe obligatoire.")
        if not role:
            errors.append("❌ Rôle obligatoire.")
        
        # Validation du rôle : seulement admin
        if role != 'admin':
            errors.append("❌ Seul le rôle administrateur est autorisé.")
        
        # Vérifier que le login est unique
        if Utilisateur.objects.filter(login=login).exists():
            errors.append(f"❌ Le login '{login}' est déjà utilisé.")
        
        # Pour admin : email, nom, prenom obligatoires
        if not email:
            errors.append("❌ Email obligatoire pour un administrateur.")
        if not nom:
            errors.append("❌ Nom obligatoire pour un administrateur.")
        if not prenom:
            errors.append("❌ Prénom obligatoire pour un administrateur.")
        
        # Créer l'utilisateur si pas d'erreurs
        if errors:
            for e in errors:
                messages.error(request, e)
        else:
            try:
                from utils import next_pk
                user = Utilisateur(
                    id_user=next_pk('UTILISATEUR'),
                    login=login,
                    mot_de_passe=pwd,
                    role=role,
                    email=email,
                    nom=nom,
                    prenom=prenom,
                    actif=1  # Admin actif par défaut
                )
                user.save()
                messages.success(request, f"✅ Compte administrateur '{login}' créé et activé.")
                return redirect('user_list')
            except Exception as ex:
                messages.error(request, f"❌ Erreur: {ora_message(ex)}")
    
    # GET : afficher le formulaire
    return render(request, 'admin/user_create.html', {
        'role_param': role_param,
    })
