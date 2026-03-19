from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from utilisateur.views import login_required, admin_required
from .models import Entreprise
from utils import ora_message

@login_required
def entreprise_list(request):
    q = request.GET.get("q","").strip()
    ent = Entreprise.objects.all().order_by("nom")
    if q:
        ent = ent.filter(nom__icontains=q)
    return render(request,"entreprise/list.html",{"entreprises":ent,"q":q})

@admin_required
def entreprise_create(request):
    if request.method == "POST":
        nom = request.POST.get("nom","").strip()
        if not nom:
            messages.error(request,"Le nom de l'entreprise est obligatoire.")
        else:
            try:
                Entreprise.objects.create(
                    nom=nom,
                    adresse=request.POST.get("adresse","").strip() or None,
                    telephone=request.POST.get("telephone","").strip() or None,
                    email=request.POST.get("email","").strip() or None,
                )
                messages.success(request,f"Entreprise «{nom}» ajoutée.")
                return redirect("entreprise_list")
            except Exception as ex:
                messages.error(request, ora_message(ex))
    return render(request,"entreprise/form.html",{"action":"Créer","obj":None,"post":request.POST})

@admin_required
def entreprise_edit(request, pk):
    e = get_object_or_404(Entreprise, pk=pk)
    if request.method == "POST":
        try:
            e.nom=request.POST.get("nom",e.nom).strip()
            e.adresse=request.POST.get("adresse",e.adresse or "").strip() or None
            e.telephone=request.POST.get("telephone",e.telephone or "").strip() or None
            e.email=request.POST.get("email",e.email or "").strip() or None
            e.save()
            messages.success(request,"Entreprise mise à jour.")
            return redirect("entreprise_list")
        except Exception as ex:
            messages.error(request, ora_message(ex))
    return render(request,"entreprise/form.html",{"action":"Modifier","obj":e,"post":request.POST})

@admin_required
def entreprise_delete(request, pk):
    e = get_object_or_404(Entreprise, pk=pk)
    # Vérifier si l'entreprise a des stages associés
    from stage.models import Stage
    if Stage.objects.filter(id_entreprise=pk).exists():
        messages.error(request, "Impossible de supprimer : cette entreprise possède des stages.")
        return redirect("entreprise_list")
    if request.method == "POST":
        try:
            e.delete()
            messages.success(request,f"Entreprise {e} supprimée.")
        except Exception as ex:
            messages.error(request, ora_message(ex))
        return redirect("entreprise_list")
    return render(request,"entreprise/confirm_delete.html",{"obj":e})
