#!/usr/bin/env python
"""
Module pour extraire les dates de naissance et de décès des personnes dans Gramps.
Cela peut servir pour vérifier qu'une photo est bien datée dans Digikam,
en comparant la date de la photo avec les dates de naissance et de décès
des personnes présentes sur la photo.
Le match entre digikam et gramps se base sur le nom complet de la personne (prénom + nom).
Si un prénom usuel est présent, il remplacera le prénom officiel dans le nom complet.
Auteur : Pierre Hanser + IA
Date : 2026-12-09
"""

from pathlib import Path
import sys
from gramps.gen.db.utils import make_database

# Veut-on garder les personnes n'ayant aucune date de naissance ou de décès ?
# (True = on ne garde que les personnes avec au moins une date)
# En fait, il vaut mieux un match exact, sans aucunes dates,
# que de se retrouver avec un match flou sur un nom qui n'a rien à voir.
RETURN_ONLY_DATED_PERSON = False

DEBUG = False

def get_event_date(db, event_ref) -> str | None:
    """
    Fonction interne.
    Retourne la date formatée d'un événement (naissance ou décès) ou None.
    """
    if not event_ref:
        return None
    event = db.get_event_from_handle(event_ref.ref)
    if not event:
        return None
    date_obj = event.get_date_object()
    # print(dir(date_obj))
    formatted = str(date_obj)
    return formatted or None


def extraire_personnes(db_dir: str, backend: str = "sqlite") -> dict:
    """
    Fonction interne.
    Extrait un dictionnaire de la forme :
        { 'Prénom Nom' : {'naissance' : ..., 'mort' : ...} }.
    """
    db = make_database(backend)
    db.load(db_dir)

    resultat = {}
    try:
        for handle in db.iter_person_handles():
            person = db.get_person_from_handle(handle)
            if not person:
                continue
            # print(person)

            name = person.get_primary_name()
            prenom = name.get_first_name().strip()
            nom = name.get_surname().strip()
            call = name.get_call_name().strip()
            # print(f"Nom complet: {prenom} {nom}, prénom: {prenom}, nom: {nom}, call: {call}")
            if call:
                prenom = call
            cle = f"{prenom} {nom}".strip() or person.get_gramps_id()

            # print(cle)

            # Évite d'écraser un homonyme en ajoutant l'identifiant Gramps si besoin
            if cle in resultat:
                cle = f"{cle} ({person.get_gramps_id()})"

            naissance = get_event_date(db, person.get_birth_ref())
            mort = get_event_date(db, person.get_death_ref())

            if RETURN_ONLY_DATED_PERSON and not (naissance or mort):
                continue

            resultat[cle] = {
                "naissance": naissance,
                "mort": mort,
            }
    finally:
        db.close()

    return resultat


def get_dates_versus_name_dict() -> dict:
    """
    Fonction publique:
    Retourne le dictionnaire de la forme { 'Prénom Nom' : {'naissance' : ..., 'mort' : ...} }.
    """

    chemin_base = str(
        Path.home() / "snap" / "gramps" / "current" / ".local" / "share" / "gramps" / "grampsdb" / "69ce7441")
    print("Gramps database:", chemin_base)

    all_personnes = extraire_personnes(chemin_base, backend="sqlite")

    return all_personnes


def get_gramps_names_list():
    """
    Fonction publique:
    Retourne une liste de tous les noms de personnes dans la base de données Gramps.
    """
    all_personnes = get_dates_versus_name_dict()

    all_names = []

    for nom_personnes, dates_personnes in list(all_personnes.items()):
        all_names.append(nom_personnes)

    return all_names


if __name__ == "__main__":

    # rien que pour des tests:
    personnes = get_dates_versus_name_dict()

    for nom_complet, dates in list(personnes.items()):
        print(f"{nom_complet:<45} -> {dates}")

    names = get_gramps_names_list()
    print(f"Il y a {len(names)} noms dans la liste de noms.")

    sys.exit(0)
