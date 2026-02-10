# CVthèque - Module CV Parsing & Scoring

Application complète de **parsing** et **scoring** de CVs selon le cahier des charges du projet CVthèque.

## 📋 Description

Ce module permet de :
- ✅ **Parser** des CVs au format JSON ou XML
- ✅ **Extraire** les informations clés (compétences, formations, expériences, etc.)
- ✅ **Scorer** les CVs selon 7 dimensions vectorielles
- ✅ **Comparer** et **classer** les candidats objectivement
- ✅ **Visualiser** les résultats avec des graphiques interactifs

## 🏗️ Architecture

```
projet-option/
├── app.py                      # Application Streamlit principale
├── modules/
│   ├── __init__.py
│   ├── cv_parser.py           # Module de parsing
│   ├── cv_scorer.py           # Module de scoring
│   └── utils.py               # Fonctions utilitaires
├── data/
│   ├── exemple_cv_1.json      # Exemple CV JSON 1
│   ├── exemple_cv_2.json      # Exemple CV JSON 2
│   └── exemple_cv_3.xml       # Exemple CV XML
├── requirements.txt           # Dépendances Python
└── README.md                  # Ce fichier
```

## 🚀 Installation

### 1. Cloner le projet

```bash
cd "C:\Users\ka903\Desktop\Projet option"
```

### 2. Créer un environnement virtuel (déjà créé)

```bash
# L'environnement .venv est déjà configuré
```

### 3. Installer les dépendances

```bash
& ".venv/Scripts/python.exe" -m pip install -r requirements.txt
```

### 4. Télécharger le modèle spaCy (optionnel, pour NLP avancé)

```bash
& ".venv/Scripts/python.exe" -m spacy download fr_core_news_sm
```

## 📱 Utilisation

### Lancer l'application

```bash
& ".venv/Scripts/python.exe" -m streamlit run app.py
```

L'application s'ouvrira dans votre navigateur par défaut à l'adresse : `http://localhost:8501`

### Fonctionnalités

#### 1️⃣ **Page d'accueil**
- Vue d'ensemble du module
- Architecture et flux de traitement
- Dimensions de scoring

#### 2️⃣ **Upload & Parsing**
- Uploader des fichiers JSON/XML
- Saisie manuelle de CVs
- Utiliser des exemples pré-configurés
- Extraction automatique des entités

#### 3️⃣ **Scoring & Analyse**
- Calcul du vecteur de scoring (7 dimensions)
- Visualisation radar du profil
- Score global et pondéré
- Export des résultats

#### 4️⃣ **Comparaison**
- Tableau récapitulatif de tous les CVs
- Graphiques de comparaison
- Classement automatique
- Top 3 candidats

#### 5️⃣ **Documentation**
- Guide d'utilisation
- Spécifications techniques
- Exemples d'API

## 📊 Dimensions de Scoring

Le scoring se base sur 7 dimensions pondérées :

| Dimension | Poids | Description |
|-----------|-------|-------------|
| 🎓 **Formation** | 15% | Niveau de diplôme et prestige |
| 💼 **Expérience** | 25% | Années d'expérience et progression |
| ⚡ **Compétences Tech** | 30% | Maîtrise des technologies |
| 🤝 **Compétences Soft** | 10% | Leadership, travail d'équipe |
| 🌍 **Langues** | 5% | Multilinguisme |
| 📜 **Certifications** | 10% | Certifications professionnelles |
| 📊 **Stabilité** | 5% | Cohérence du parcours |

**Score Final** = Somme pondérée des dimensions (0-100)

## 📝 Format des Données

### Format JSON (entrée)

```json
{
  "cv_id": "uuid-12345",
  "contenu_texte": "Texte complet du CV...",
  "sections_detectees": {
    "informations_personnelles": "...",
    "experiences": "...",
    "formations": "...",
    "competences": "..."
  }
}
```

### Format de Sortie

```json
{
  "cv_id": "uuid-12345",
  "parsing": {
    "informations_personnelles": {...},
    "formations": [...],
    "experiences": [...],
    "competences_techniques": [...]
  },
  "scoring": {
    "vecteur": {
      "formation": 85.5,
      "experience": 72.0,
      ...
    },
    "score_global": 81.2,
    "score_pondere": 79.5
  }
}
```

## 🛠️ Technologies Utilisées

- **Python 3.13** - Langage principal
- **Streamlit** - Interface web interactive
- **Plotly** - Visualisations interactives
- **Pandas** - Manipulation de données
- **NumPy** - Calculs vectoriels
- **spaCy** - NLP (optionnel)

## 📦 Modules

### `cv_parser.py`
Module de parsing des CVs :
- Extraction d'entités (NLP)
- Support JSON et XML
- Normalisation des données
- Score de confiance

### `cv_scorer.py`
Module de scoring vectoriel :
- 7 dimensions d'évaluation
- Calcul pondéré
- Comparaison de CVs
- Classement automatique

### `utils.py`
Fonctions utilitaires :
- Graphiques radar
- Export JSON
- Validation des données
- Formatage d'affichage

## 🎯 Exemples d'Utilisation

### Parser un CV

```python
from modules.cv_parser import CVParser

parser = CVParser()
parsed = parser.parse_from_json(cv_data)
print(parsed['parsing']['informations_personnelles'])
```

### Scorer un CV

```python
from modules.cv_scorer import CVScorer

scorer = CVScorer()
scored = scorer.score_cv(parsed_cv)
print(f"Score: {scored['scoring']['score_pondere']}/100")
```

### Comparer des CVs

```python
ranked = scorer.compare_cvs(list_of_scored_cvs)
for cv in ranked[:3]:  # Top 3
    print(f"Rang {cv['rang']}: Score {cv['scoring']['score_pondere']}")
```

## 📚 Documentation

Consultez la section **Documentation** dans l'application pour :
- Guide détaillé d'utilisation
- Spécifications de l'API
- Architecture technique
- Exemples de code

## 🔧 Configuration

Les poids des dimensions peuvent être modifiés dans `modules/cv_scorer.py` :

```python
POIDS = {
    'formation': 0.15,
    'experience': 0.25,
    'competences_techniques': 0.30,
    # ...
}
```

## 🐛 Dépannage

### Erreur d'import de modules
```bash
# Vérifier que vous êtes dans le bon répertoire
cd "C:\Users\ka903\Desktop\Projet option"

# Réinstaller les dépendances
& ".venv/Scripts/python.exe" -m pip install -r requirements.txt
```

### Port déjà utilisé
```bash
# Utiliser un port différent
& ".venv/Scripts/python.exe" -m streamlit run app.py --server.port 8502
```

## 📄 Licence

Projet académique - École Centrale Casablanca & Forvis Mazars

## 👥 Auteurs

Groupe 6 - Projet CVthèque - Module Parsing & Scoring

## 📧 Contact

Pour toute question, consultez la documentation dans l'application ou contactez l'équipe projet.

---

**Version:** 1.0  
**Date:** Février 2026  
**Status:** ✅ Production Ready
