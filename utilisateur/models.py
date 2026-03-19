from django.db import models

class Utilisateur(models.Model):
    id_user      = models.AutoField(primary_key=True, db_column='ID_USER')
    login        = models.CharField(max_length=50, unique=True, db_column='LOGIN')
    mot_de_passe = models.CharField(max_length=255, db_column='MOT_DE_PASSE')
    role         = models.CharField(max_length=20, db_column='ROLE')
    actif        = models.SmallIntegerField(default=0, db_column='ACTIF')
    email        = models.CharField(max_length=255, null=True, blank=True, db_column='EMAIL')
    nom          = models.CharField(max_length=60, null=True, blank=True, db_column='NOM')
    prenom       = models.CharField(max_length=60, null=True, blank=True, db_column='PRENOM')
    id_etudiant  = models.IntegerField(null=True, blank=True, db_column='ID_ETUDIANT')
    id_encadreur = models.IntegerField(null=True, blank=True, db_column='ID_ENCADREUR')

    ROLE_CHOICES = {
        'admin': 'Administrateur',
        'encadreur': 'Encadreur',
        'etudiant': 'Étudiant',
        'jury': 'Jury',
        'entreprise': 'Entreprise',
    }

    class Meta:
        managed = False
        db_table = 'UTILISATEUR'

    def get_role_display(self):
        return self.ROLE_CHOICES.get(self.role, self.role.title())

    def __str__(self):
        return self.login
