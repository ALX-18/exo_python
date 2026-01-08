"""Utilitaires pour la gestion des chemins."""

from pathlib import Path


def get_project_root() -> Path:
    """Retourne le chemin racine du projet."""
    return Path(__file__).parent.parent.parent


def ensure_dir(path: Path) -> Path:
    """Crée un répertoire s'il n'existe pas et retourne le chemin."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def find_files_recursive(
    base_path: Path, 
    pattern: str, 
    exclude_patterns: list[str] | None = None
) -> list[Path]:
    """
    Trouve tous les fichiers correspondant au pattern récursivement.
    
    Args:
        base_path: Répertoire de base pour la recherche
        pattern: Pattern glob (ex: "*.log", "*.csv")
        exclude_patterns: Liste de patterns à exclure (ex: ["__MACOSX", "._"])
    
    Returns:
        Liste des chemins de fichiers trouvés
    """
    if exclude_patterns is None:
        exclude_patterns = []
    
    files = []
    for path in base_path.rglob(pattern):
        # Vérifier les exclusions
        skip = False
        for exclude in exclude_patterns:
            if exclude in str(path) or path.name.startswith(exclude):
                skip = True
                break
        
        if not skip:
            files.append(path)
    
    return sorted(files)
