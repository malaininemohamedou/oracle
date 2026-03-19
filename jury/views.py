from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from utilisateur.views import login_required, admin_required
from .models import Jury
from soutenance.models import Soutenance
from encadreur.models import Encadreur
from utils import ora_message
from datetime import timedelta


@login_required
def jury_list(request):
    sout_id = request.GET.get('soutenance', '')
    sujet_filter = request.GET.get('sujet', '').strip()
    etudiant_filter = request.GET.get('etudiant', '').strip()
    encadreur_filter = request.GET.get('encadreur', '').strip()
    
    juries  = Jury.objects.select_related(
        'id_soutenance__id_stage__id_etudiant', 'id_encadreur'
    ).order_by('id_soutenance_id')

    if sout_id:
        juries = juries.filter(id_soutenance=sout_id)
    
    if sujet_filter:
        juries = juries.filter(id_soutenance__id_stage__sujet__icontains=sujet_filter)
    
    if etudiant_filter:
        juries = juries.filter(
            Q(id_soutenance__id_stage__id_etudiant__nom__icontains=etudiant_filter) |
            Q(id_soutenance__id_stage__id_etudiant__prenom__icontains=etudiant_filter) |
            Q(id_soutenance__id_stage__id_etudiant__matricule__icontains=etudiant_filter)
        ).distinct()
    
    if encadreur_filter:
        juries = juries.filter(
            Q(id_encadreur__nom__icontains=encadreur_filter) |
            Q(id_encadreur__prenom__icontains=encadreur_filter)
        ).distinct()

    soutenances = Soutenance.objects.select_related(
        'id_stage__id_etudiant'
    ).order_by('-date_soutenance')

    ctx = {
        'juries': juries,
        'soutenances': soutenances,
        'sout_id': sout_id,
        'sujet_filter': sujet_filter,
        'etudiant_filter': etudiant_filter,
        'encadreur_filter': encadreur_filter,
    }
    return render(request, 'jury/list.html', ctx)


@admin_required
def jury_create(request):
    soutenances = Soutenance.objects.filter(
        statut__in=['planifiee', 'en_cours']
    ).select_related('id_stage__id_etudiant').order_by('-date_soutenance')
    encadreurs  = Encadreur.objects.all().order_by('nom', 'prenom')

    # Check for pre-selected soutenance
    preselect_soutenance_id = request.GET.get('soutenance_id')
    preselect_soutenance = None
    has_president = False
    if preselect_soutenance_id:
        try:
            preselect_soutenance = Soutenance.objects.select_related('id_stage__id_etudiant').get(pk=preselect_soutenance_id)
            
            # Check if a president already exists
            has_president = Jury.objects.filter(
                id_soutenance=preselect_soutenance,
                role_jury='president'
            ).exists()
            
            # Filter encadreurs: exclude those with overlapping soutenances
            # Assume soutenance duration is 2 hours
            soutenance_duration = timedelta(hours=2)
            sout_start = preselect_soutenance.date_soutenance
            sout_end = sout_start + soutenance_duration
            
            # Find overlapping soutenances (excluding current)
            overlapping_soutenances = Soutenance.objects.exclude(
                id_soutenance=preselect_soutenance.id_soutenance
            ).filter(
                date_soutenance__lt=sout_end,
                date_soutenance__gte=sout_start - soutenance_duration
            )
            
            # Get encadreurs already in jury of overlapping soutenances
            busy_encadreurs = Jury.objects.filter(
                id_soutenance__in=overlapping_soutenances
            ).values_list('id_encadreur_id', flat=True).distinct()
            
            # Exclude busy encadreurs and those already in this soutenance's jury
            already_in_jury = Jury.objects.filter(
                id_soutenance=preselect_soutenance
            ).values_list('id_encadreur_id', flat=True)
            
            encadreurs = encadreurs.exclude(
                id_encadreur__in=list(busy_encadreurs) + list(already_in_jury)
            )
            
        except Soutenance.DoesNotExist:
            pass

    # Get the next URL (for returning to the referrer)
    next_url = request.GET.get('next') or request.POST.get('next')
    if not next_url:
        next_url = None

    if request.method == 'POST':
        id_sout = request.POST.get('id_soutenance', '').strip()
        id_enc  = request.POST.get('id_encadreur', '').strip()
        role    = request.POST.get('role_jury', '').strip()

        errors = []
        if not id_sout: errors.append("Choisissez une soutenance.")
        if not id_enc:  errors.append("Choisissez un encadreur.")
        if not role:    errors.append("Choisissez un rôle.")

        # Check if soutenance is terminated
        if id_sout:
            try:
                sout = Soutenance.objects.get(pk=id_sout)
                if sout.statut == 'soutenue':
                    errors.append("❌ Impossible d'ajouter un membre : cette soutenance est terminée.")
            except Soutenance.DoesNotExist:
                pass

        # Check if trying to add a president when one already exists
        if id_sout and role == 'president':
            if Jury.objects.filter(id_soutenance_id=id_sout, role_jury='president').exists():
                errors.append("Un président existe déjà dans ce jury.")

        if errors:
            for e in errors: messages.error(request, e)
        else:
            try:
                sout = Soutenance.objects.get(pk=id_sout)
                enc  = Encadreur.objects.get(pk=id_enc)
                Jury.objects.create(id_soutenance=sout, id_encadreur=enc, role_jury=role)
                messages.success(request, f"{enc.nom} {enc.prenom} ajouté au jury en tant que {role}.")
                # Return to the next URL if provided, otherwise go to jury list
                if next_url:
                    return redirect(next_url)
                return redirect('jury_list')
            except Soutenance.DoesNotExist:
                messages.error(request, "Soutenance introuvable.")
            except Encadreur.DoesNotExist:
                messages.error(request, "Encadreur introuvable.")
            except Exception as ex:
                messages.error(request, ora_message(ex))

    return render(request, 'jury/form.html', {
        'soutenances': soutenances,
        'encadreurs': encadreurs,
        'post': request.POST,
        'preselect_soutenance': preselect_soutenance,
        'has_president': has_president,
        'next_url': next_url,
    })


@admin_required
def jury_delete(request, pk):
    j = get_object_or_404(Jury, pk=pk)
    
    # Vérifier que la soutenance n'est pas en cours ou terminée
    if j.id_soutenance.statut in ['en_cours', 'soutenue']:
        messages.error(request, 
            f"❌ Impossible de retirer ce membre. "
            f"La soutenance est actuellement {j.id_soutenance.get_statut_display().lower()}.")
        return redirect('jury_list')
    
    if request.method == 'POST':
        try:
            j.delete()
            messages.success(request, "✅ Membre retiré du jury.")
        except Exception as ex:
            messages.error(request, f"❌ Erreur : {ora_message(ex)}")
        return redirect('jury_list')
    
    return render(request, 'jury/confirm_delete.html', {'obj': j})
