from django.db import models
from stage.models import Stage

class Soutenance(models.Model):
    id_soutenance   = models.AutoField(primary_key=True, db_column='ID_SOUTENANCE')
    date_soutenance = models.DateTimeField(db_column='DATE_SOUTENANCE')
    salle           = models.CharField(max_length=30, db_column='SALLE')
    
    STATUT_CHOICES = [
        ('planifiee','Planifiée'),('en_cours','En cours'),
        ('soutenue','Soutenue'),('annulee','Annulée')
    ]
    
    statut          = models.CharField(max_length=20, choices=STATUT_CHOICES, default='planifiee', db_column='STATUT')
    note_finale     = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, db_column='NOTE_FINALE')
    decision        = models.CharField(max_length=10, null=True, blank=True, db_column='DECISION')
    id_stage        = models.OneToOneField(Stage, on_delete=models.CASCADE, db_column='ID_STAGE')

    class Meta:
        managed  = False
        db_table = 'SOUTENANCE'

    def __str__(self):
        return f"Soutenance #{self.id_soutenance}"

    def save(self, *args, **kwargs):
        if not self.pk:
            from utils import next_pk
            self.id_soutenance = next_pk('SOUTENANCE')
        super().save(*args, **kwargs)


class Evaluation(models.Model):
    id_evaluation = models.AutoField(primary_key=True, db_column='ID_EVALUATION')
    id_soutenance = models.ForeignKey(Soutenance, on_delete=models.CASCADE, db_column='ID_SOUTENANCE')
    id_encadreur  = models.IntegerField(db_column='ID_ENCADREUR')
    note          = models.DecimalField(max_digits=4, decimal_places=2, db_column='NOTE')
    remarque      = models.TextField(null=True, blank=True, db_column='REMARQUE')

    class Meta:
        managed  = False
        db_table = 'EVALUATION'
        unique_together = (('id_soutenance','id_encadreur'),)

    def save(self, *args, **kwargs):
        if not self.pk:
            from utils import next_pk
            self.id_evaluation = next_pk('EVALUATION')
        super().save(*args, **kwargs)
