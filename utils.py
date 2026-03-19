"""
utils.py  –  helpers partagés par toutes les apps
"""
from django.db import connection


# ── Séquences Oracle ──────────────────────────────────────────────────────────
SEQ_MAP = {
    'ETUDIANT':   'seq_etudiant',
    'ENCADREUR':  'seq_encadreur',
    'ENTREPRISE': 'seq_entreprise',
    'STAGE':      'seq_stage',
    'SOUTENANCE': 'seq_soutenance',
    'JURY':       'seq_jury',
    'EVALUATION': 'seq_evaluation',
    'UTILISATEUR':'seq_user',
    'AUDIT_LOG':  'seq_audit',
}


def next_val(seq_name: str) -> int:
    """Retourne le prochain entier d'une séquence Oracle."""
    with connection.cursor() as cur:
        cur.execute(f"SELECT {seq_name}.NEXTVAL FROM DUAL")
        return cur.fetchone()[0]


def next_pk(table_name: str) -> int:
    """Raccourci : prochain PK pour une table connue."""
    seq = SEQ_MAP.get(table_name.upper())
    if not seq:
        raise ValueError(f"Séquence inconnue pour la table {table_name!r}")
    return next_val(seq)


# ── Parseur d'erreurs Oracle → messages lisibles ──────────────────────────────
_ORA_MESSAGES = {
    'ORA-00001': "Cet enregistrement existe déjà (contrainte d'unicité).",
    'ORA-01400': "Un champ obligatoire est vide.",
    'ORA-02291': "La référence vers un enregistrement parent est invalide.",
    'ORA-02292': "Impossible de supprimer : des enregistrements dépendants existent.",
    'ORA-20001': "Matricule ou email déjà existant.",
    'ORA-20002': "Stage introuvable.",
    'ORA-20003': "Ce stage n'est pas validé. Impossible de planifier une soutenance.",
    'ORA-20004': "Cet encadreur a déjà évalué cette soutenance.",
    'ORA-20005': "Utilisateur introuvable.",
    'ORA-20010': "Cet étudiant a déjà un stage actif (proposé ou en cours).",
    'ORA-20011': "Le stage n'est pas validé. Impossible de planifier une soutenance.",
    'ORA-20012': "Conflit : cet encadreur est déjà dans un jury à cette date et heure.",
    'ORA-20013': "Le stage référencé n'existe pas.",
    'ORA-20014': "La date de soutenance doit être dans le futur.",
    'ORA-20015': "Un stage ne peut pas avoir plus de 2 encadreurs.",
    'ORA-20016': "Impossible de retirer cet encadreur : une soutenance est en cours ou terminée.",
    'ORA-20017': "Impossible de modifier une évaluation après la clôture de la soutenance.",
    'ORA-20018': "Évaluation impossible : la soutenance n'est pas en cours.",
    'ORA-20019': "Évaluation impossible : cet encadreur n'est pas membre du jury.",
    'ORA-20020': "Cet encadreur n'est pas membre du jury de cette soutenance.",
    'ORA-20021': "Seul le président du jury peut effectuer cette action.",
    'ORA-20022': "La soutenance doit être planifiée pour être ouverte.",
    'ORA-20023': "La soutenance doit être en cours pour être fermée.",
    'ORA-20030': "Évaluation impossible : la soutenance n'est pas en cours.",
    'ORA-20031': "Évaluation impossible : cet encadreur n'est pas membre du jury.",
}


def ora_message(exc) -> str:
    """Extrait un message lisible depuis une exception Oracle."""
    msg = str(exc)
    for code, friendly in _ORA_MESSAGES.items():
        if code in msg:
            return friendly
    # Fallback : extrait juste le premier ORA-xxxxx
    import re
    m = re.search(r'ORA-\d+: (.+?)(?:\n|ORA-|$)', msg)
    if m:
        return m.group(1).strip()
    return msg.split('\n')[0]
