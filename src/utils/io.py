"""Utilitaires pour les entrées/sorties."""

import shutil
from datetime import datetime
from pathlib import Path

import pandas as pd


def read_csv_safe(
    filepath: Path,
    sep: str = ";",
    encoding: str = "utf-8"
) -> pd.DataFrame | None:
    """
    Lit un fichier CSV de manière sécurisée.
    
    Args:
        filepath: Chemin du fichier CSV
        sep: Séparateur de colonnes
        encoding: Encodage du fichier
    
    Returns:
        DataFrame ou None en cas d'erreur
    """
    try:
        df = pd.read_csv(
            filepath,
            sep=sep,
            encoding=encoding,
            dtype=str,
            on_bad_lines="warn",
        )
        return df
    except FileNotFoundError:
        print(f"ERREUR: Fichier non trouvé: {filepath}")
        return None
    except Exception as e:
        print(f"ERREUR: Impossible de lire {filepath}: {e}")
        return None


def save_csv(
    df: pd.DataFrame,
    filepath: Path,
    encoding: str = "utf-8"
) -> bool:
    """
    Sauvegarde un DataFrame en CSV.
    
    Args:
        df: DataFrame à sauvegarder
        filepath: Chemin de destination
        encoding: Encodage du fichier
    
    Returns:
        True si succès, False sinon
    """
    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(filepath, index=False, encoding=encoding)
        return True
    except Exception as e:
        print(f"ERREUR: Impossible de sauvegarder {filepath}: {e}")
        return False


def read_text_file(filepath: Path, encoding: str = "utf-8") -> list[str]:
    """
    Lit un fichier texte et retourne les lignes.
    
    Args:
        filepath: Chemin du fichier
        encoding: Encodage du fichier
    
    Returns:
        Liste des lignes (vide en cas d'erreur)
    """
    try:
        with open(filepath, "r", encoding=encoding) as f:
            return f.readlines()
    except Exception as e:
        print(f"ATTENTION: Erreur lecture {filepath.name}: {e}")
        return []


def write_text_file(
    filepath: Path,
    lines: list[str],
    encoding: str = "utf-8"
) -> bool:
    """
    Écrit des lignes dans un fichier texte.
    
    Args:
        filepath: Chemin du fichier
        lines: Lignes à écrire
        encoding: Encodage du fichier
    
    Returns:
        True si succès, False sinon
    """
    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding=encoding) as f:
            for line in lines:
                f.write(line if line.endswith("\n") else line + "\n")
        return True
    except Exception as e:
        print(f"ERREUR: Impossible d'écrire {filepath}: {e}")
        return False


def move_file(
    source: Path,
    dest_dir: Path,
    add_timestamp: bool = True
) -> Path | None:
    """
    Déplace un fichier vers un répertoire de destination.
    
    Args:
        source: Fichier source
        dest_dir: Répertoire de destination
        add_timestamp: Ajouter un timestamp au nom du fichier
    
    Returns:
        Chemin de destination ou None en cas d'erreur
    """
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        if add_timestamp:
            today = datetime.now().strftime("%Y-%m-%d")
            dest_name = f"{source.stem}_archived_{today}{source.suffix}"
        else:
            dest_name = source.name
        
        dest_path = dest_dir / dest_name
        shutil.move(str(source), str(dest_path))
        return dest_path
    except Exception as e:
        print(f"ATTENTION: Erreur déplacement {source.name}: {e}")
        return None
