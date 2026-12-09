#!/bin/env python
"""
Module pour convertir un imageId de Digikam en chemin absolu.
Les informations dans la base de données de Digikam ne suffisent pas
pour retrouver le chemin absolu d'une photo si l'album est sur une partition
montée sur un point de montage autre que '/' (ex : /home, /media, /mnt, etc.).
Ce module utilise l'UUID de la partition pour retrouver le point de montage
et reconstituer le chemin absolu de la photo.
Auteur: Pierre Hanser + IA
Date: 2026-12-09
"""
import os
import sqlite3
import sys
from pathlib import Path
import subprocess           # pour les tests uniquement

try:
    HOME = Path.home()
except Exception as e:
    print(f"[ERREUR] Impossible de déterminer le répertoire personnel : {e}")
    sys.exit(1)

# --- À PERSONNALISER ---------------------------------------------------------
MAIN_DB      = HOME / Path(".digikam/digikam4.db")
DEBUG = False
# -----------------------------------------------------------------------------

# Dictionnaire pour stocker les points de montage des albums :
# clé= albumRoot id, valeur = path de l'album selon le point de montage actuel.
# Rempli une fois pour toutes.
ALBUM_ROOTS = {}


def sql(conn, query, params=()):
    """Exécute une requête et renvoie toutes les lignes."""
    cur = conn.execute(query, params)
    return cur.fetchall()


def get_mount_point_by_uuid(uuid: str) -> Path | None:
    """Retourne le point de montage d'une partition à partir de son UUID, ou None."""

    if DEBUG:
        print(f"Recherche du point de montage pour l'UUID: {uuid}")
    uuid = uuid.replace("volumeid:?uuid=", "")                  # Nettoyage si nécessaire
    uuid = uuid.split("&")[0].strip()                                      # Supprime les espaces
    by_uuid_link = Path("/dev/disk/by-uuid") / uuid
    if not by_uuid_link.exists():
        return None

    # Résout le lien symbolique (ex: /dev/disk/by-uuid/... → /dev/nvme0n1p2)
    target_dev = os.path.realpath(by_uuid_link)

    with open("/proc/mounts", "r", encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) < 2:
                continue
            mounted_dev, mount_point = parts[0], parts[1]

            # Résout aussi le périphérique côté /proc/mounts (utile avec /dev/mapper, etc.)
            if os.path.realpath(mounted_dev) == target_dev:
                # Décode les séquences d'échappement octales (ex: \040 pour un espace)
                return Path(mount_point.encode("utf-8").decode("unicode_escape"))
    return None


def fill_album_roots() -> None:
    """Remplit le dictionnaire ALBUM_ROOTS """

    if ALBUM_ROOTS != {}:
        if DEBUG:
            print("ALBUM_ROOTS est déjà rempli.")
        return

    with sqlite3.connect(MAIN_DB) as conn:
        res = sql(conn, """
            SELECT DISTINCT 
            AlbumRoots.id,
            AlbumRoots.specificPath,
            AlbumRoots.identifier
            FROM AlbumRoots
        """)
    for row in res:
        id_albumRoot  = row[0]
        specific_path = row[1]
        partition     = row[2]
        mount_point = get_mount_point_by_uuid(partition)
        if mount_point:
            # On enlève le slash initial de specific_path pour ne pas écraser le mount_point
            ALBUM_ROOTS[id_albumRoot] = mount_point / specific_path[1:]
            if DEBUG:
                print(f"UUID: {partition} -> Mount point: {mount_point}")
        else:
            print(f"[ERREUR] Impossible de trouver le point de montage pour l'UUID: {partition}")
    if DEBUG:
        print(f"ALBUM_ROOTS: {ALBUM_ROOTS}")


def path_from_album(albumRoot_id: int, photo_path: str, photo_name: str) -> Path:
    """
    Construit le chemin absolu d'une photo à partir de AlbumRoots.id, photo_path et photo_name.
    Attention, photo_path commence par un slash '/'. Il faut l'enlever sinon la partie
    root_path disparait.
    """
    fill_album_roots()  # Assure que ALBUM_ROOTS est rempli avant de continuer

    if DEBUG:
        print(f"albumRoot: {albumRoot_id} rel_path_1: {photo_path} filename_1: {photo_name}")
    root_path = ALBUM_ROOTS[albumRoot_id]
    if not root_path:
        print(f"no mount point for albumRoot {albumRoot_id} rel_path_1: {photo_path} filename_1: {photo_name}")
        sys.exit(1)
    res = root_path / photo_path[1:] / photo_name
    return res


def path_from_imageId(image_id: int) -> Path:
    """
    Construit le chemin absolu d'une photo à partir de son imageId.
    """
    fill_album_roots()  # Assure que ALBUM_ROOTS est rempli avant de continuer

    with sqlite3.connect(MAIN_DB) as conn:
        res = sql(conn, """
            SELECT 
            Albums.albumRoot, 
            Albums.relativePath, 
            Images.name
            FROM Images
            JOIN Albums ON Images.album = Albums.id
            WHERE Images.id = ?
        """, (image_id,))
    if not res:
        print(f"[ERREUR] Aucune image trouvée pour l'imageId: {image_id}")
        sys.exit(1)

    albumRoot_id, relative_path, name = res[0]
    return path_from_album(albumRoot_id, relative_path, name)


if __name__ == "__main__":

    # --- TESTS -------------------------------------------------------------------
    DEBUG = True

    print("d'abord une image dans un album sur une partition montée sur '/'")
    path = path_from_imageId(53477)
    subprocess.run(['ls', '-l', path])

    print("ensuite une image dans un album sur une partition montée sur '/home'")
    path = path_from_imageId(134783)
    subprocess.run(['ls', '-l', path])

    print("✅  Test terminé.")
    sys.exit(0)
