"""
Traductions (FR / EN / ES / DE) des fonctions ajoutées : dossiers d'historique, essai + code promo,
examen blanc, pack publication YouTube.

    from src.ui.i18n_new import TN
    TN("n_folder")                      # texte dans la langue active (cfg_lang)
    TN("n_moved_to", name="Business")   # avec variables {name}

TN() cherche d'abord ici, puis dans I18N (src.ui.i18n), puis renvoie le français, puis la clé.
Aucune modification de i18n.py n'est nécessaire.
"""

import streamlit as st

NEW = {
"fr": {
 # Historique / dossiers
 "n_all": "Tout", "n_all_folders": "Tous les dossiers", "n_none": "— Aucun —", "n_folder": "Dossier",
 "n_new_folder": "Nouveau dossier", "n_folder_ph": "Nom du dossier", "n_create_move": "Créer et déplacer",
 "n_folders_locked": "Dossiers — formule Basique", "n_filter": "Filtre",
 "n_moved_to": "Déplacé vers « {name} »", "n_removed_from": "Retiré du dossier", "n_move_fail": "Déplacement impossible",
 "n_folder_limit": "Limite de dossiers atteinte pour votre formule",
 "n_fav_add": "Ajouter aux favoris", "n_fav_del": "Retirer des favoris", "n_yt": "Voir sur YouTube", "n_delete": "Supprimer",
 "n_deleted": "Analyse supprimée", "n_delete_fail": "Suppression impossible pour le moment",
 "n_confirm_del": "Supprimer définitivement cette analyse ?", "n_cancel": "Annuler", "n_yes_del": "Oui, supprimer",
 "n_no_result": "Aucun résultat", "n_no_result_txt": "Aucune analyse ne correspond à ce filtre.",
 "n_empty": "Aucune analyse pour l'instant", "n_empty_txt": "Lancez votre première analyse, elle apparaîtra ici.",
 "n_see_all": "Voir tout", "n_first": "Analyser ma première vidéo",
 # Essai / promo
 "n_trial_btn": "Essayer Premium gratuitement 7 jours", "n_trial_reload": "Rechargez la page pour en profiter.",
 "n_trial_free_only": "L'essai est réservé aux comptes gratuits.", "n_trial_used": "Vous avez déjà utilisé votre essai gratuit.",
 "n_trial_fail": "Activation impossible pour le moment.", "n_trial_ok": "Essai Premium activé pour {days} jours.",
 "n_promo_label": "Code promo", "n_promo_ph": "Ex. BIENVENUE20",
 "n_promo_invalid": "Code promo invalide.", "n_promo_expired": "Ce code a expiré.", "n_promo_unavail": "Ce code n'est plus disponible.",
 "n_promo_used": "Vous avez déjà utilisé ce code.", "n_promo_ok": "Code appliqué : −{pct} %",
 "n_days": "jours",
 "n_x_mock5": "Examen blanc (5 questions)", "n_x_folders3": "Dossiers pour l'historique (3)",
 "n_x_pack": "Pack publication YouTube", "n_x_mock10": "Examen blanc complet (10 questions)",
 "n_x_folders10": "Dossiers pour l'historique (10)", "n_x_folders_inf": "Dossiers illimités",
 # Examen blanc
 "n_mx_title": "Examen blanc chronométré", "n_mx_locked": "Examen blanc — disponible avec la formule Basique (5 questions) ou Premium (10 questions).",
 "n_mx_start": "Commencer ({n} questions · {m} min)", "n_mx_prep": "Préparation de l'examen…",
 "n_mx_fail": "Impossible de générer l'examen pour le moment.", "n_mx_submit": "Valider l'examen",
 "n_mx_score": "Score", "n_mx_late": "Temps dépassé : l'examen a été rendu après la fin du minuteur.",
 "n_mx_yours": "Votre réponse : {a}", "n_mx_right": "Bonne réponse : {a}.", "n_mx_again": "Recommencer",
 "n_mx_timeup": "Temps écoulé — validez vos réponses", "n_mx_prompt": "Crée {n} questions.\nNotes :\n{notes}",
 "n_mx_lang": "français",
 # Pack publication
 "n_pp_title": "Pack publication YouTube", "n_pp_locked": "Description SEO, chapitres, tags et hashtags prêts à coller — disponible avec la formule Premium.",
 "n_pp_go": "Générer mon pack de publication", "n_pp_wait": "Rédaction du pack…", "n_pp_fail": "Génération impossible pour le moment. Réessayez dans un instant.",
 "n_pp_t": "Titre", "n_pp_d": "Description", "n_pp_ch": "Chapitres (à coller dans la description)", "n_pp_h": "Hashtags", "n_pp_g": "Tags",
 "n_pp_dl": "Télécharger (.txt)", "n_pp_lang": "français correct (vrais accents et apostrophes, phrases complètes)",
},
"en": {
 "n_all": "All", "n_all_folders": "All folders", "n_none": "— None —", "n_folder": "Folder",
 "n_new_folder": "New folder", "n_folder_ph": "Folder name", "n_create_move": "Create and move",
 "n_folders_locked": "Folders — Basic plan", "n_filter": "Filter",
 "n_moved_to": "Moved to “{name}”", "n_removed_from": "Removed from folder", "n_move_fail": "Could not move it",
 "n_folder_limit": "Folder limit reached for your plan",
 "n_fav_add": "Add to favorites", "n_fav_del": "Remove from favorites", "n_yt": "Watch on YouTube", "n_delete": "Delete",
 "n_deleted": "Analysis deleted", "n_delete_fail": "Could not delete right now",
 "n_confirm_del": "Permanently delete this analysis?", "n_cancel": "Cancel", "n_yes_del": "Yes, delete",
 "n_no_result": "No results", "n_no_result_txt": "No analysis matches this filter.",
 "n_empty": "No analysis yet", "n_empty_txt": "Run your first analysis and it will show up here.",
 "n_see_all": "See all", "n_first": "Analyze my first video",
 "n_trial_btn": "Try Premium free for 7 days", "n_trial_reload": "Reload the page to enjoy it.",
 "n_trial_free_only": "The trial is for free accounts only.", "n_trial_used": "You have already used your free trial.",
 "n_trial_fail": "Could not activate right now.", "n_trial_ok": "Premium trial activated for {days} days.",
 "n_promo_label": "Promo code", "n_promo_ph": "E.g. WELCOME20",
 "n_promo_invalid": "Invalid promo code.", "n_promo_expired": "This code has expired.", "n_promo_unavail": "This code is no longer available.",
 "n_promo_used": "You have already used this code.", "n_promo_ok": "Code applied: −{pct}%",
 "n_days": "days",
 "n_x_mock5": "Mock exam (5 questions)", "n_x_folders3": "History folders (3)",
 "n_x_pack": "YouTube publishing pack", "n_x_mock10": "Full mock exam (10 questions)",
 "n_x_folders10": "History folders (10)", "n_x_folders_inf": "Unlimited folders",
 "n_mx_title": "Timed mock exam", "n_mx_locked": "Mock exam — available with the Basic plan (5 questions) or Premium (10 questions).",
 "n_mx_start": "Start ({n} questions · {m} min)", "n_mx_prep": "Preparing the exam…",
 "n_mx_fail": "Could not generate the exam right now.", "n_mx_submit": "Submit exam",
 "n_mx_score": "Score", "n_mx_late": "Time exceeded: the exam was submitted after the timer ended.",
 "n_mx_yours": "Your answer: {a}", "n_mx_right": "Correct answer: {a}.", "n_mx_again": "Try again",
 "n_mx_timeup": "Time is up — submit your answers", "n_mx_prompt": "Create {n} questions.\nNotes:\n{notes}",
 "n_mx_lang": "English",
 "n_pp_title": "YouTube publishing pack", "n_pp_locked": "SEO description, chapters, tags and hashtags ready to paste — available with the Premium plan.",
 "n_pp_go": "Generate my publishing pack", "n_pp_wait": "Writing the pack…", "n_pp_fail": "Could not generate it right now. Please try again in a moment.",
 "n_pp_t": "Title", "n_pp_d": "Description", "n_pp_ch": "Chapters (paste into the description)", "n_pp_h": "Hashtags", "n_pp_g": "Tags",
 "n_pp_dl": "Download (.txt)", "n_pp_lang": "correct English (full sentences)",
},
"es": {
 "n_all": "Todo", "n_all_folders": "Todas las carpetas", "n_none": "— Ninguna —", "n_folder": "Carpeta",
 "n_new_folder": "Nueva carpeta", "n_folder_ph": "Nombre de la carpeta", "n_create_move": "Crear y mover",
 "n_folders_locked": "Carpetas — plan Básico", "n_filter": "Filtro",
 "n_moved_to": "Movido a «{name}»", "n_removed_from": "Quitado de la carpeta", "n_move_fail": "No se pudo mover",
 "n_folder_limit": "Límite de carpetas alcanzado para tu plan",
 "n_fav_add": "Añadir a favoritos", "n_fav_del": "Quitar de favoritos", "n_yt": "Ver en YouTube", "n_delete": "Eliminar",
 "n_deleted": "Análisis eliminado", "n_delete_fail": "No se pudo eliminar por ahora",
 "n_confirm_del": "¿Eliminar definitivamente este análisis?", "n_cancel": "Cancelar", "n_yes_del": "Sí, eliminar",
 "n_no_result": "Sin resultados", "n_no_result_txt": "Ningún análisis coincide con este filtro.",
 "n_empty": "Aún no hay análisis", "n_empty_txt": "Lanza tu primer análisis y aparecerá aquí.",
 "n_see_all": "Ver todo", "n_first": "Analizar mi primer vídeo",
 "n_trial_btn": "Prueba Premium gratis 7 días", "n_trial_reload": "Recarga la página para disfrutarlo.",
 "n_trial_free_only": "La prueba es solo para cuentas gratuitas.", "n_trial_used": "Ya usaste tu prueba gratuita.",
 "n_trial_fail": "No se pudo activar por ahora.", "n_trial_ok": "Prueba Premium activada por {days} días.",
 "n_promo_label": "Código promocional", "n_promo_ph": "Ej. BIENVENIDO20",
 "n_promo_invalid": "Código promocional no válido.", "n_promo_expired": "Este código ha caducado.", "n_promo_unavail": "Este código ya no está disponible.",
 "n_promo_used": "Ya usaste este código.", "n_promo_ok": "Código aplicado: −{pct} %",
 "n_days": "días",
 "n_x_mock5": "Examen de práctica (5 preguntas)", "n_x_folders3": "Carpetas del historial (3)",
 "n_x_pack": "Pack de publicación de YouTube", "n_x_mock10": "Examen de práctica completo (10 preguntas)",
 "n_x_folders10": "Carpetas del historial (10)", "n_x_folders_inf": "Carpetas ilimitadas",
 "n_mx_title": "Examen de práctica cronometrado", "n_mx_locked": "Examen de práctica — disponible con el plan Básico (5 preguntas) o Premium (10 preguntas).",
 "n_mx_start": "Empezar ({n} preguntas · {m} min)", "n_mx_prep": "Preparando el examen…",
 "n_mx_fail": "No se pudo generar el examen por ahora.", "n_mx_submit": "Entregar examen",
 "n_mx_score": "Puntuación", "n_mx_late": "Tiempo excedido: el examen se entregó después del cronómetro.",
 "n_mx_yours": "Tu respuesta: {a}", "n_mx_right": "Respuesta correcta: {a}.", "n_mx_again": "Reintentar",
 "n_mx_timeup": "Tiempo agotado — entrega tus respuestas", "n_mx_prompt": "Crea {n} preguntas.\nNotas:\n{notes}",
 "n_mx_lang": "español",
 "n_pp_title": "Pack de publicación de YouTube", "n_pp_locked": "Descripción SEO, capítulos, etiquetas y hashtags listos para pegar — disponible con el plan Premium.",
 "n_pp_go": "Generar mi pack de publicación", "n_pp_wait": "Redactando el pack…", "n_pp_fail": "No se pudo generar por ahora. Inténtalo de nuevo en un momento.",
 "n_pp_t": "Título", "n_pp_d": "Descripción", "n_pp_ch": "Capítulos (pégalos en la descripción)", "n_pp_h": "Hashtags", "n_pp_g": "Etiquetas",
 "n_pp_dl": "Descargar (.txt)", "n_pp_lang": "español correcto (frases completas)",
},
"de": {
 "n_all": "Alle", "n_all_folders": "Alle Ordner", "n_none": "— Keiner —", "n_folder": "Ordner",
 "n_new_folder": "Neuer Ordner", "n_folder_ph": "Ordnername", "n_create_move": "Erstellen und verschieben",
 "n_folders_locked": "Ordner — Basic-Tarif", "n_filter": "Filter",
 "n_moved_to": "Verschoben nach „{name}“", "n_removed_from": "Aus dem Ordner entfernt", "n_move_fail": "Verschieben nicht möglich",
 "n_folder_limit": "Ordnerlimit für Ihren Tarif erreicht",
 "n_fav_add": "Zu Favoriten hinzufügen", "n_fav_del": "Aus Favoriten entfernen", "n_yt": "Auf YouTube ansehen", "n_delete": "Löschen",
 "n_deleted": "Analyse gelöscht", "n_delete_fail": "Löschen derzeit nicht möglich",
 "n_confirm_del": "Diese Analyse endgültig löschen?", "n_cancel": "Abbrechen", "n_yes_del": "Ja, löschen",
 "n_no_result": "Keine Ergebnisse", "n_no_result_txt": "Keine Analyse passt zu diesem Filter.",
 "n_empty": "Noch keine Analyse", "n_empty_txt": "Starten Sie Ihre erste Analyse, sie erscheint hier.",
 "n_see_all": "Alle anzeigen", "n_first": "Mein erstes Video analysieren",
 "n_trial_btn": "Premium 7 Tage kostenlos testen", "n_trial_reload": "Laden Sie die Seite neu, um es zu nutzen.",
 "n_trial_free_only": "Die Testphase gilt nur für kostenlose Konten.", "n_trial_used": "Sie haben Ihre kostenlose Testphase bereits genutzt.",
 "n_trial_fail": "Aktivierung derzeit nicht möglich.", "n_trial_ok": "Premium-Test für {days} Tage aktiviert.",
 "n_promo_label": "Promo-Code", "n_promo_ph": "z. B. WILLKOMMEN20",
 "n_promo_invalid": "Ungültiger Promo-Code.", "n_promo_expired": "Dieser Code ist abgelaufen.", "n_promo_unavail": "Dieser Code ist nicht mehr verfügbar.",
 "n_promo_used": "Sie haben diesen Code bereits verwendet.", "n_promo_ok": "Code angewendet: −{pct} %",
 "n_days": "Tage",
 "n_x_mock5": "Probeprüfung (5 Fragen)", "n_x_folders3": "Verlaufsordner (3)",
 "n_x_pack": "YouTube-Veröffentlichungspaket", "n_x_mock10": "Vollständige Probeprüfung (10 Fragen)",
 "n_x_folders10": "Verlaufsordner (10)", "n_x_folders_inf": "Unbegrenzte Ordner",
 "n_mx_title": "Probeprüfung mit Zeitlimit", "n_mx_locked": "Probeprüfung — verfügbar mit dem Basic-Tarif (5 Fragen) oder Premium (10 Fragen).",
 "n_mx_start": "Starten ({n} Fragen · {m} Min.)", "n_mx_prep": "Prüfung wird vorbereitet…",
 "n_mx_fail": "Die Prüfung konnte nicht erstellt werden.", "n_mx_submit": "Prüfung abgeben",
 "n_mx_score": "Punktzahl", "n_mx_late": "Zeit überschritten: Die Prüfung wurde nach Ablauf des Timers abgegeben.",
 "n_mx_yours": "Ihre Antwort: {a}", "n_mx_right": "Richtige Antwort: {a}.", "n_mx_again": "Nochmal",
 "n_mx_timeup": "Zeit abgelaufen — geben Sie Ihre Antworten ab", "n_mx_prompt": "Erstelle {n} Fragen.\nNotizen:\n{notes}",
 "n_mx_lang": "Deutsch",
 "n_pp_title": "YouTube-Veröffentlichungspaket", "n_pp_locked": "SEO-Beschreibung, Kapitel, Tags und Hashtags zum Einfügen — verfügbar mit dem Premium-Tarif.",
 "n_pp_go": "Mein Veröffentlichungspaket erstellen", "n_pp_wait": "Paket wird geschrieben…", "n_pp_fail": "Derzeit nicht möglich. Bitte gleich erneut versuchen.",
 "n_pp_t": "Titel", "n_pp_d": "Beschreibung", "n_pp_ch": "Kapitel (in die Beschreibung einfügen)", "n_pp_h": "Hashtags", "n_pp_g": "Tags",
 "n_pp_dl": "Herunterladen (.txt)", "n_pp_lang": "korrektes Deutsch (vollständige Sätze)",
},
}


def TN(key: str, **kw) -> str:
    """Traduction d'une clé « n_* » dans la langue active, avec variables {x}. Repli : EN, FR, I18N, la clé."""
    lang = st.session_state.get("cfg_lang", "fr")
    txt = NEW.get(lang, {}).get(key) or NEW["fr"].get(key)
    if txt is None:
        try:
            from src.ui.i18n import T  # type: ignore[import-not-found]
            return T(key)
        except Exception:
            return key
    try:
        return txt.format(**kw) if kw else txt
    except (KeyError, IndexError):
        return txt