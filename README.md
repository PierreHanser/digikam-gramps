- digikam_imageId2path.py
  
  Retourne le chemin complet d'une image gérée par digikam, à partir de son id.
  Gère les points de montage des albums même si ce n'est pas '/'
  
- gramps_date_extractor.py

  Retourne un dictionnaire avec pour clef, les noms des gens présent dans GRAMPS
  et pour valeur un dictionnaire avec 2 clefs: 'naissance' et 'mort'
  
- digikam_gramps_matcher.py

  Recupere les dates de naissance et de mort de gramps pour une personne,
  apres un fuzzy matching avec leur nom dans digikam

- digikam_people_list.py

  liste les tags 'people' dans digikam avec leur nombre de photos associées,
  pour certains noms, vérifie avec les dates issues de gramps que la date des
  photos est raisonnable.


