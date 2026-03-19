from django.db import models

class Entreprise(models.Model):
    id_entreprise = models.AutoField(primary_key=True, db_column='ID_ENTREPRISE')
    nom           = models.CharField(max_length=100, db_column='NOM')
    adresse       = models.CharField(max_length=200, null=True, blank=True, db_column='ADRESSE')
    telephone     = models.CharField(max_length=20,  null=True, blank=True, db_column='TELEPHONE')
    email         = models.CharField(max_length=100, null=True, blank=True, db_column='EMAIL')

    class Meta:
        managed  = False
        db_table = 'ENTREPRISE'

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.pk:
            from utils import next_pk
            self.id_entreprise = next_pk('ENTREPRISE')
        super().save(*args, **kwargs)
