from django.db import models

class AuditLog(models.Model):
    id_audit     = models.AutoField(primary_key=True, db_column='ID_AUDIT')
    nom_table    = models.CharField(max_length=50, db_column='NOM_TABLE')
    action       = models.CharField(max_length=10, db_column='ACTION')
    id_enreg     = models.IntegerField(null=True, blank=True, db_column='ID_ENREG')
    ancienne_val = models.CharField(max_length=500, null=True, blank=True, db_column='ANCIENNE_VAL')
    nouvelle_val = models.CharField(max_length=500, null=True, blank=True, db_column='NOUVELLE_VAL')
    date_action  = models.DateField(null=True, blank=True, db_column='DATE_ACTION')
    user_oracle  = models.CharField(max_length=60, null=True, blank=True, db_column='USER_ORACLE')

    class Meta:
        managed = False
        db_table = 'AUDIT_LOG'
        ordering = ['-date_action', '-id_audit']

    def __str__(self):
        return f"{self.action} on {self.nom_table}"
