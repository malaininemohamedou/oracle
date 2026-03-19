from django.shortcuts import render
from utilisateur.views import admin_required
from .models import AuditLog


@admin_required
def audit_list(request):
    table  = request.GET.get('table', '').strip()
    action = request.GET.get('action', '').strip()
    logs   = AuditLog.objects.all()
    if table:  logs = logs.filter(nom_table=table)
    if action: logs = logs.filter(action=action)
    logs    = logs[:200]
    tables  = AuditLog.objects.values_list('nom_table', flat=True).distinct().order_by('nom_table')
    return render(request, 'audit_log/list.html', {
        'logs': logs, 'tables': tables,
        'table': table, 'action': action,
    })
