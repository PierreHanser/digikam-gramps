#!/usr/bin/env python
# 🐍 utilitaire pour établir des correspondances entre
# les nom issus de digikam et ceux issus de gramps

import sys
from thefuzz import fuzz, process
import gramps_date_extractor


DEBUG = False

# dictionnaire, clé: nom digikam, valeur : nom gramps
all_matches = {}

# dictionnaire, clé: nom gramps, valeur : dictionnaire(naissance,mort)
all_gramps_dates = {}


def _match_name_with_gramps(name: str) -> dict[str, str]:
    """
    Fonction interne
    Prend une liste de noms et retourne un dictionnaire avec les dates extraites de Gramps.
    """
    global all_gramps_dates

    listeGramps = all_gramps_dates.keys()
    if DEBUG:
        print(listeGramps)
    matches = {}
    exact_matches = 0
    fuzzy_matches = 0
    if 1:
        proposal = process.extract(name, listeGramps, limit=1, scorer=fuzz.token_sort_ratio)
        if proposal[0][1] != 100:
            # print(proposal)
            print(f"  Digikam: {name} <-> Gramps: {proposal[0][0]}  score: {proposal[0][1]}")
            fuzzy_matches += 1
        else:
            exact_matches += 1
        matches[name] = proposal[0][0]
    if DEBUG:
        print(f"Exact matches: {exact_matches}, Fuzzy matches: {fuzzy_matches}")

    return matches[name]


def initialise_matches(liste_input):
    """
    préparatifs
    """
    global all_matches, all_gramps_dates

    # une fois pour toutes
    if all_gramps_dates == {}:
        print("HERE")
        all_gramps_dates = gramps_date_extractor.get_dates_versus_name_dict()

    # pré_initialisation des correspondances, pas forcément complète
    for item_input in liste_input:
        if item_input not in all_matches.keys():
            all_matches[item_input] = _match_name_with_gramps(item_input)


def get_gramps_dates(input_name: str) -> dict[str, str] | None:
    """
    """
    global all_matches
    initialise_matches((input_name,))

    if input_name in all_matches.keys():
        return all_gramps_dates[all_matches[input_name]]

    else:
        return None


def cherche_match(input_name: str) -> str | None:
    """
    """
    initialise_matches((input_name,))

    if input_name in all_matches.keys():
        return all_matches[input_name]
    return None


if __name__ == "__main__":

    print(get_gramps_dates("Prenom1 Nom1"))
    print(get_gramps_dates("Prenom2 Nom2"))
    print(get_gramps_dates("inexistant"))

    print(cherche_match("Prenom1 Nom1"))
    print(cherche_match("Prenom2 Nom2"))

    print(all_matches)

    sys.exit(0)
