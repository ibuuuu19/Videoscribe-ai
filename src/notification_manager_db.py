"""
Module de gestion des notifications — Version PostgreSQL.

Mêmes fonctions que notification_manager.py mais utilise PostgreSQL (Supabase).

Usage:
    from src.notification_manager_db import notify, get_notifications
"""

import logging

from src.core.db import db_cursor

_log = logging.getLogger("videoscribe.notifs")


def _get_user_id(username):
    """Retourne l'ID de l'utilisateur (ou None). Tolère une différence de casse / d'espaces."""
    name = (username or "").strip()
    if not name:
        return None
    with db_cursor() as cur:
        cur.execute("SELECT id FROM users WHERE username = %s", (name,))
        row = cur.fetchone()
        if not row:
            cur.execute("SELECT id FROM users WHERE lower(username) = lower(%s) LIMIT 1", (name,))
            row = cur.fetchone()
        return row[0] if row else None


def notify(username, icon, text):
    """Ajoute une notification pour un utilisateur. Renvoie True si elle a été enregistrée."""
    user_id = _get_user_id(username)
    if not user_id:
        _log.warning("notification ignorée : utilisateur introuvable (%r)", username)
        return False

    with db_cursor() as cur:
        cur.execute(
            """
            INSERT INTO notifications (user_id, icon, text, read)
            VALUES (%s, %s, %s, FALSE)
            """,
            (user_id, icon, text),
        )
    return True


def get_notifications(username):
    """
    Notifications d'un utilisateur, la plus récente en premier.
    Format identique à la version JSON : id, icon, text, date, read.
    L'id est maintenant unique (id de la ligne) : deux notifications créées
    dans la même milliseconde ne se confondent plus.
    """
    user_id = _get_user_id(username)
    if not user_id:
        return []

    with db_cursor() as cur:
        cur.execute(
            """
            SELECT id, icon, text, read, created_at
            FROM notifications
            WHERE user_id = %s
            ORDER BY created_at DESC, id DESC
            """,
            (user_id,),
        )
        rows = cur.fetchall()

    return [
        {
            "id": int(row[0]),
            "icon": row[1] or "info",
            "text": row[2] or "",
            "date": row[4].strftime("%d/%m/%Y %H:%M") if row[4] else "",
            "read": row[3],
        }
        for row in rows
    ]


def unread_count(username):
    """Compte les notifications non lues."""
    user_id = _get_user_id(username)
    if not user_id:
        return 0

    with db_cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM notifications WHERE user_id = %s AND read = FALSE", (user_id,))
        row = cur.fetchone()
        return row[0] if row else 0


def mark_all_read(username):
    """Marque toutes les notifications comme lues."""
    user_id = _get_user_id(username)
    if not user_id:
        return False

    with db_cursor() as cur:
        cur.execute("UPDATE notifications SET read = TRUE WHERE user_id = %s AND read = FALSE", (user_id,))
    return True