# Projet Final - Nettoyage CSV et Collecte de Logs

Projet Python pour le nettoyage de fichiers CSV et la collecte d'erreurs depuis des fichiers de logs.

## Prérequis

- Python >= 3.10
- [uv](https://github.com/astral-sh/uv) (gestionnaire de paquets)

## Installation

```bash
# Cloner ou copier le projet
cd projet_final

# Installer les dépendances
uv sync
```

## Utilisation

```bash
uv run python src/main.py --input data/data.csv --logs raw_logs --out output
```

### Options

| Option | Description | Défaut |
|--------|-------------|--------|
| `--input`, `-i` | Fichier CSV d'entrée | `data/data.csv` |
| `--logs`, `-l` | Répertoire des logs | `raw_logs` |
| `--out`, `-o` | Répertoire de sortie | `output` |
| `--no-archive` | Ne pas archiver les logs traités | - |

## Structure du projet

```
projet_final/
├── pyproject.toml      # Configuration du projet
├── uv.lock             # Verrouillage des dépendances
├── .venv/              # Environnement virtuel
├── README.md
├── data/
│   └── data.csv        # Données CSV à nettoyer
├── raw_logs/
│   └── *.log           # Fichiers de logs à analyser
├── output/             # Généré par le script
│   ├── clean_data.csv
│   └── errors_YYYY-MM-DD.log
├── archive/            # Logs traités (généré)
└── src/
    ├── main.py         # Point d'entrée
    └── utils/
        ├── io.py       # Utilitaires I/O
        └── paths.py    # Utilitaires chemins
```

## Fonctionnalités

### Nettoyage CSV

- Lecture avec séparateur `;` et encodage UTF-8
- Conversion des types (entiers, floats, dates, booléens)
- Gestion des formats européens (montants avec virgule)
- Gestion des valeurs manquantes (NaN, N/A, espaces, etc.)
- Validation des âges (1-120 ans)
- Suppression des lignes vides et des doublons

### Collecte de logs

- Recherche récursive des fichiers `.log`
- Extraction des lignes contenant `ERROR`
- Centralisation dans un rapport daté
- Archivage des fichiers traités avec timestamp

## Exemple

```bash
# Exécution standard
uv run python src/main.py

# Avec options personnalisées
uv run python src/main.py -i mes_donnees.csv -l logs/ -o resultats/

# Sans archivage des logs
uv run python src/main.py --no-archive
```
