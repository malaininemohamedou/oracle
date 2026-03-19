from django.db import models

class Encadreur(models.Model):
    id_encadreur   = models.AutoField(primary_key=True, db_column='ID_ENCADREUR')
    nom            = models.CharField(max_length=60,  db_column='NOM')
    prenom         = models.CharField(max_length=60,  db_column='PRENOM')
    email          = models.CharField(max_length=100, unique=True, db_column='EMAIL')
    type_encadreur = models.CharField(max_length=20,  db_column='TYPE_ENCADREUR')
    TYPE_CHOICES   = [('academique','Académique'),('professionnel','Professionnel')]

    class Meta:
        managed  = False
        db_table = 'ENCADREUR'

    def __str__(self):
        return f"{self.nom} {self.prenom}"

    def save(self, *args, **kwargs):
        if not self.pk:
            from utils import next_pk
            self.id_encadreur = next_pk('ENCADREUR')
        super().save(*args, **kwargs)
