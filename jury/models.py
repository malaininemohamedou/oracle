from django.db import models
from soutenance.models import Soutenance
from encadreur.models import Encadreur

class Jury(models.Model):
    id_jury       = models.AutoField(primary_key=True, db_column='ID_JURY')
    id_soutenance = models.ForeignKey(Soutenance, on_delete=models.CASCADE, db_column='ID_SOUTENANCE')
    id_encadreur  = models.ForeignKey(Encadreur,  on_delete=models.CASCADE, db_column='ID_ENCADREUR')
    role_jury     = models.CharField(max_length=15, db_column='ROLE_JURY')
    ROLE_CHOICES  = [('president','Président'),('rapporteur','Rapporteur'),('membre','Membre')]

    class Meta:
        managed  = False
        db_table = 'JURY'
        unique_together = (('id_soutenance','id_encadreur'),)

    def __str__(self):
        return f"Jury #{self.id_jury}"

    def save(self, *args, **kwargs):
        if not self.pk:
            from utils import next_pk
            self.id_jury = next_pk('JURY')
        super().save(*args, **kwargs)
