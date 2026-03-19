from django.db import models
from etudiant.models import Etudiant
from entreprise.models import Entreprise


class Stage(models.Model):
    id_stage      = models.AutoField(primary_key=True, db_column='ID_STAGE')
    sujet         = models.CharField(max_length=255, db_column='SUJET')
    date_debut    = models.DateField(db_column='DATE_DEBUT')
    date_fin      = models.DateField(db_column='DATE_FIN')
    statut        = models.CharField(max_length=20, default='propose', db_column='STATUT')
    id_etudiant   = models.ForeignKey(Etudiant,   on_delete=models.CASCADE, db_column='ID_ETUDIANT')
    id_entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, db_column='ID_ENTREPRISE')
    STATUT_CHOICES = [('propose','Proposé'),('en_cours','En cours'),('valide','Validé'),('refuse','Refusé')]

    class Meta:
        managed  = False
        db_table = 'STAGE'

    def __str__(self):
        return self.sujet

    def save(self, *args, **kwargs):
        if not self.pk:
            from utils import next_pk
            self.id_stage = next_pk('STAGE')
        super().save(*args, **kwargs)


# ── StageEncadreur : clé composite, pas de PK Django — utiliser get_stage_encadreurs() ──
# NE PAS utiliser StageEncadreur.objects directement (Django cherche une colonne "ID").
# Utiliser les fonctions SQL ci-dessous.

def get_stage_encadreurs(id_stage):
    """Retourne la liste des (id_encadreur, role) pour un stage."""
    from django.db import connection
    with connection.cursor() as cur:
        cur.execute(
            "SELECT ID_ENCADREUR, ROLE FROM STAGE_ENCADREUR WHERE ID_STAGE = %s",
            [int(id_stage)]
        )
        rows = cur.fetchall()
    return [{'id_encadreur': r[0], 'role': r[1]} for r in rows]


def add_stage_encadreur(id_stage, id_encadreur, role):
    """Ajoute un encadreur à un stage."""
    from django.db import connection
    with connection.cursor() as cur:
        cur.execute(
            "INSERT INTO STAGE_ENCADREUR(ID_STAGE, ID_ENCADREUR, ROLE) VALUES (%s, %s, %s)",
            [int(id_stage), int(id_encadreur), role]
        )


def remove_stage_encadreur(id_stage, id_encadreur):
    """Retire un encadreur d'un stage."""
    from django.db import connection
    with connection.cursor() as cur:
        cur.execute(
            "DELETE FROM STAGE_ENCADREUR WHERE ID_STAGE = %s AND ID_ENCADREUR = %s",
            [int(id_stage), int(id_encadreur)]
        )
