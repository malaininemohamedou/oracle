from django.db import models

class Etudiant(models.Model):
    id_etudiant         = models.AutoField(primary_key=True, db_column='ID_ETUDIANT')
    matricule           = models.CharField(max_length=20, unique=True, db_column='MATRICULE')
    nom                 = models.CharField(max_length=60, db_column='NOM')
    prenom              = models.CharField(max_length=60, db_column='PRENOM')
    email               = models.CharField(max_length=100, unique=True, db_column='EMAIL')
    filiere             = models.CharField(max_length=80, db_column='FILIERE')
    niveau              = models.CharField(max_length=20, db_column='NIVEAU')
    annee_universitaire = models.CharField(max_length=9, db_column='ANNEE_UNIVERSITAIRE')

    NIVEAU_CHOICES = [('L1','L1'),('L2','L2'),('L3','L3'),('M1','M1'),('M2','M2'),('Doctorat','Doctorat')]

    class Meta:
        managed = False
        db_table = 'ETUDIANT'

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"
