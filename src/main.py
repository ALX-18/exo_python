
import argparse
import re
from datetime import datetime
from pathlib import Path

import pandas as pd

from utils.paths import ensure_dir, find_files_recursive, get_project_root
from utils.io import (
    read_csv_safe,
    save_csv,
    read_text_file,
    write_text_file,
    move_file,
)



def parse_boolean(value: str | None) -> bool | None:
    if pd.isna(value):
        return None
    val_str = str(value).strip().lower()
    if val_str in ["true", "1", "oui", "yes", "t r u e"]:
        return True
    elif val_str in ["false", "0", "non", "no", "na", ""]:
        return False
    return None


def parse_amount(value: str | None) -> float | None:
    if pd.isna(value):
        return None
    val_str = str(value).strip()
    
    # Valeurs invalides
    if val_str.lower() in ["", "nan", "n/a", "na", "inf", "--", "—"]:
        return None
    
    val_str = re.sub(r"[€$£]", "", val_str)
    val_str = re.sub(r"\s+", "", val_str)
    val_str = val_str.strip('"')
    
    # Détecter le format (européen vs américain)
    if "," in val_str and "." in val_str:
        last_comma = val_str.rfind(",")
        last_dot = val_str.rfind(".")
        if last_comma > last_dot:
            val_str = val_str.replace(".", "").replace(",", ".")
        else:
            val_str = val_str.replace(",", "")
    elif "," in val_str:
        val_str = val_str.replace(",", ".")
    
    try:
        return float(val_str)
    except ValueError:
        return None


def parse_age(value: str | None) -> int | None:
    """Convertit l'âge en entier, gère les valeurs invalides."""
    if pd.isna(value):
        return None
    val_str = str(value).strip()
    
    if val_str.lower() in ["", "nan", "n/a", "—", "-"]:
        return None
    
    try:
        age = int(float(val_str))
        if age <= 0 or age > 90:
            return None
        return age
    except (ValueError, TypeError):
        return None


def parse_active(value: str | None) -> bool | None:
    if pd.isna(value):
        return None
    val_str = str(value).strip().lower()
    if val_str in ["oui", "1", "yes", "true"]:
        return True
    elif val_str in ["non", "0", "no", "false", ""]:
        return False
    return None


def parse_date(value: str | None) -> pd.Timestamp | None:
    if pd.isna(value):
        return None
    val_str = str(value).strip()
    
    if val_str.lower() in ["", "n/a", "na"]:
        return None
    
    # Essayer la conversion automatique de pandas
    try:
        return pd.to_datetime(val_str, format="mixed", dayfirst=True, errors="coerce")
    except Exception:
        return None


def clean_string(value: str | None, min_length: int = 1) -> str | None:
    if pd.isna(value):
        return None
    val_str = str(value).strip().strip('"')
    if val_str.lower() in ["", "n/a", "na", "o"]:
        return None
    if not val_str or val_str.isspace():
        return None
    if len(val_str) < min_length:
        return None
    return val_str


def clean_name(value: str | None) -> str | None:
    return clean_string(value, min_length=2)


def clean_csv(df: pd.DataFrame) -> pd.DataFrame:
    
    print(f"Colonnes: {list(df.columns)}")
    
    if "id_client" in df.columns:
        df["id_client"] = pd.to_numeric(df["id_client"], errors="coerce").astype("Int64")
    
    if "nom" in df.columns:
        df["nom"] = df["nom"].apply(clean_name)
    
    if "prenom" in df.columns:
        df["prenom"] = df["prenom"].apply(clean_name)
    
    if "age" in df.columns:
        df["age"] = df["age"].apply(parse_age).astype("Int64")
    
    if "date_inscription" in df.columns:
        df["date_inscription"] = df["date_inscription"].apply(parse_date)
    
    if "montant_total_eur" in df.columns:
        df["montant_total_eur"] = df["montant_total_eur"].apply(parse_amount)
    
    if "actif" in df.columns:
        df["actif"] = df["actif"].apply(parse_active)
    
    if "derniere_connexion" in df.columns:
        df["derniere_connexion"] = df["derniere_connexion"].apply(parse_date)
    
    if "newsletter_ok" in df.columns:
        df["newsletter_ok"] = df["newsletter_ok"].apply(parse_boolean)
    
    # Supprimer les lignes où nom ET prénom sont vides
    if "nom" in df.columns and "prenom" in df.columns:
        df = df[~(df["nom"].isna() & df["prenom"].isna())]
    
    # Supprimer les lignes presque entièrement vides (moins de 3 champs remplis)
    cols_to_check = [c for c in df.columns if c != "id_client"]
    if cols_to_check:
        df = df.copy()
        df["_filled_count"] = df[cols_to_check].notna().sum(axis=1)
        df = df[df["_filled_count"] >= 3]
        df = df.drop(columns=["_filled_count"])
    
    df_before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = df_before - len(df)
    if duplicates_removed > 0:
        print(f"Doublons supprimes: {duplicates_removed}")
    
    return df



def extract_errors_from_file(log_file: Path) -> list[str]:
    errors = []
    lines = read_text_file(log_file)
    
    for line in lines:
        if "ERROR" in line.upper():
            errors.append(line.strip())
    
    return errors


def collect_log_errors(
    logs_dir: Path,
    output_dir: Path,
    archive_dir: Path | None = None
) -> tuple[int, int]:
   
    log_files = find_files_recursive(
        logs_dir, 
        "*.log", 
        exclude_patterns=["__MACOSX", "._"]
    )
    
    if not log_files:
        print(f"ERREUR: Aucun fichier .log trouve dans {logs_dir}")
        return 0, 0
    
    print(f"Fichiers .log trouves: {len(log_files)}")
    print()
    
    all_errors = []
    processed_files = []
    
    for log_file in log_files:
        relative_path = log_file.relative_to(logs_dir)
        print(f"Traitement: {relative_path}")
        
        errors = extract_errors_from_file(log_file)
        
        if errors:
            print(f"   -> {len(errors)} erreur(s) trouvee(s)")
            for error in errors:
                all_errors.append(f"[{relative_path}] {error}")
        else:
            print(f"   -> Aucune erreur")
        
        processed_files.append(log_file)
    
    print()
    
    today = datetime.now().strftime("%Y-%m-%d")
    output_file = output_dir / f"errors_{today}.log"
    
    if all_errors:
        header = [
            f"# Rapport d'erreurs - {today}",
            f"# Fichiers analyses: {len(processed_files)}",
            f"# Total erreurs: {len(all_errors)}",
            "#" + "=" * 60,
            "",
        ]
        
        if write_text_file(output_file, header + all_errors):
            print(f"OK: {len(all_errors)} erreurs ecrites dans {output_file}")
    else:
        print("INFO: Aucune erreur trouvee dans les logs")
    
    # Archiver les fichiers traités
    if archive_dir:
        print()
        print("Archivage des fichiers traites...")
        
        for log_file in processed_files:
            relative_path = log_file.relative_to(logs_dir)
            archive_subdir = archive_dir / relative_path.parent
            
            dest = move_file(log_file, archive_subdir, add_timestamp=True)
            if dest:
                print(f"   -> {relative_path} -> {dest.relative_to(archive_dir.parent)}")
    
    return len(all_errors), len(processed_files)



def main():
    parser = argparse.ArgumentParser(
        description="Nettoyage CSV et collecte des erreurs de logs"
    )
    parser.add_argument(
        "--input", "-i",
        type=Path,
        default=Path("data/data.csv"),
        help="Fichier CSV d'entree (defaut: data/data.csv)"
    )
    parser.add_argument(
        "--logs", "-l",
        type=Path,
        default=Path("raw_logs"),
        help="Repertoire des logs (defaut: raw_logs)"
    )
    parser.add_argument(
        "--out", "-o",
        type=Path,
        default=Path("output"),
        help="Repertoire de sortie (defaut: output)"
    )
    parser.add_argument(
        "--no-archive",
        action="store_true",
        help="Ne pas archiver les logs traites"
    )
    
    args = parser.parse_args()
    
    output_dir = ensure_dir(args.out)
    archive_dir = None if args.no_archive else ensure_dir(Path("archive"))
    
    print("=" * 60)
    print("PROJET FINAL - Nettoyage CSV et Collecte Logs")
    print("=" * 60)
    print()
    
    # Partie 1: Nettoyage CSV
    print("-" * 40)
    print("1. NETTOYAGE CSV")
    print("-" * 40)
    
    if args.input.exists():
        df = read_csv_safe(args.input, sep=";", encoding="utf-8")
        
        if df is not None:
            print(f"Fichier charge: {len(df)} lignes, {len(df.columns)} colonnes")
            
            df_clean = clean_csv(df)
            
            output_csv = output_dir / "clean_data.csv"
            if save_csv(df_clean, output_csv):
                print(f"OK: Fichier nettoye sauvegarde: {output_csv}")
                print(f"    Lignes finales: {len(df_clean)}")
    else:
        print(f"INFO: Fichier CSV non trouve: {args.input}")
    
    print()
    
    # Partie 2: Collecte des erreurs de logs
    print("-" * 40)
    print("2. COLLECTE DES ERREURS DE LOGS")
    print("-" * 40)
    
    if args.logs.exists():
        errors_count, files_count = collect_log_errors(
            args.logs,
            output_dir,
            archive_dir
        )
    else:
        print(f"INFO: Repertoire de logs non trouve: {args.logs}")
    
    print()
    print("=" * 60)
    print("Traitement termine!")
    print(f"   - Sortie: {output_dir}/")
    if archive_dir:
        print(f"   - Archives: {archive_dir}/")
    print("=" * 60)


if __name__ == "__main__":
    main()
