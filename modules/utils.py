"""
Fonctions utilitaires pour l'application CV Parsing & Scoring
"""

import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, Any, List
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def format_json_output(data: Dict[str, Any], indent: int = 2) -> str:
    """Formatte les données en JSON lisible"""
    return json.dumps(data, indent=indent, ensure_ascii=False)


def create_radar_chart(vecteur: Dict[str, float], title: str = "Profil CV") -> go.Figure:
    """Crée un graphique radar pour le vecteur de scoring (1-10)"""
    categories = list(vecteur.keys())
    values = list(vecteur.values())
    
    # Fermer le radar
    categories_closed = categories + [categories[0]]
    values_closed = values + [values[0]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=categories_closed,
        fill='toself',
        name='Score',
        line_color='rgb(99, 110, 250)',
        fillcolor='rgba(99, 110, 250, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10]
            )
        ),
        showlegend=False,
        title=title,
        height=500
    )
    
    return fig


def create_comparison_chart(scored_cvs: List[Dict[str, Any]]) -> go.Figure:
    """Crée un graphique de comparaison des CVs (1-10)"""
    if not scored_cvs:
        return go.Figure()
    
    # Préparer les données
    cv_ids = []
    scores = []
    
    for cv in scored_cvs[:10]:  # Limiter à 10 CVs
        cv_id = cv.get('cv_id', 'Unknown')[:15]  # Tronquer l'ID
        score = cv.get('scoring', {}).get('score_final', 1)
        cv_ids.append(cv_id)
        scores.append(score)
    
    # Créer le graphique
    fig = go.Figure(data=[
        go.Bar(
            x=cv_ids,
            y=scores,
            marker_color='rgb(99, 110, 250)',
            text=[f"{s:.1f}" for s in scores],
            textposition='outside'
        )
    ])
    
    fig.update_layout(
        title="Comparaison des Scores Finaux (Moyenne 1-10)",
        xaxis_title="CV ID",
        yaxis_title="Score Final",
        yaxis_range=[0, 10],
        height=400
    )
    
    return fig


def create_dimension_comparison(scored_cvs: List[Dict[str, Any]]) -> go.Figure:
    """Crée un graphique de comparaison par dimension"""
    if not scored_cvs:
        return go.Figure()
    
    # Préparer les données
    dimensions = ['formation', 'experience', 'competences_techniques', 
                  'competences_soft', 'langues', 'certifications', 'stabilite']
    
    data = []
    for cv in scored_cvs[:5]:  # Top 5 CVs
        cv_id = cv.get('cv_id', 'Unknown')[:15]
        vecteur = cv.get('scoring', {}).get('vecteur', {})
        
        for dim in dimensions:
            data.append({
                'CV': cv_id,
                'Dimension': dim.replace('_', ' ').title(),
                'Score': vecteur.get(dim, 0)
            })
    
    df = pd.DataFrame(data)
    
    if df.empty:
        return go.Figure()
    
    fig = px.bar(
        df,
        x='Dimension',
        y='Score',
        color='CV',
        barmode='group',
        title="Comparaison par Dimension (Top 5 CVs) - Échelle 1-10",
        height=500
    )
    
    fig.update_layout(yaxis_range=[0, 10])
    
    return fig


def create_score_distribution(scored_cvs: List[Dict[str, Any]]) -> go.Figure:
    """Crée un histogramme de distribution des scores (1-10)"""
    if not scored_cvs:
        return go.Figure()
    
    scores = [cv.get('scoring', {}).get('score_final', 1) for cv in scored_cvs]
    
    fig = go.Figure(data=[
        go.Histogram(
            x=scores,
            nbinsx=20,
            marker_color='rgb(99, 110, 250)',
            opacity=0.7
        )
    ])
    
    fig.update_layout(
        title="Distribution des Scores Finaux (Moyenne 1-10)",
        xaxis_title="Score Final",
        yaxis_title="Nombre de CVs",
        xaxis_range=[0, 10],
        height=400
    )
    
    return fig


def export_to_json(data: Dict[str, Any], filename: str) -> str:
    """Exporte les données en JSON"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return f"✅ Exporté vers {filename}"
    except Exception as e:
        return f"❌ Erreur: {str(e)}"


def parse_uploaded_file(file_content: str, file_type: str) -> Dict[str, Any]:
    """Parse un fichier uploadé (JSON ou XML)"""
    try:
        if file_type == "json":
            return json.loads(file_content)
        elif file_type == "xml":
            # Pour XML, retourner le contenu brut pour le parser
            return {"xml_content": file_content}
        else:
            return {"error": "Type de fichier non supporté"}
    except Exception as e:
        return {"error": f"Erreur de parsing: {str(e)}"}


def create_summary_table(scored_cvs: List[Dict[str, Any]]) -> pd.DataFrame:
    """Crée un tableau récapitulatif des CVs scorés"""
    if not scored_cvs:
        return pd.DataFrame()
    
    data = []
    for cv in scored_cvs:
        cv_id = cv.get('cv_id', 'Unknown')
        scoring = cv.get('scoring', {})
        parsing = cv.get('parsing', {})
        
        # Extraire les infos personnelles
        infos = parsing.get('informations_personnelles', {})
        nom = f"{infos.get('prenom', '')} {infos.get('nom', '')}".strip() or 'N/A'
        
        data.append({
            'CV ID': cv_id[:20],
            'Nom': nom,
            'Score Global': scoring.get('score_global', 0),
            'Score Pondéré': scoring.get('score_pondere', 0),
            'Formation': scoring.get('vecteur', {}).get('formation', 0),
            'Expérience': scoring.get('vecteur', {}).get('experience', 0),
            'Compétences Tech': scoring.get('vecteur', {}).get('competences_techniques', 0),
            'Rang': cv.get('rang', '-')
        })
    
    df = pd.DataFrame(data)
    
    # Trier par score pondéré
    if not df.empty:
        df = df.sort_values('Score Pondéré', ascending=False).reset_index(drop=True)
    
    return df


def format_cv_card(cv: Dict[str, Any]) -> str:
    """Formate un CV pour affichage en carte"""
    parsing = cv.get('parsing', {})
    scoring = cv.get('scoring', {})
    
    infos = parsing.get('informations_personnelles', {})
    nom = f"{infos.get('prenom', '')} {infos.get('nom', '')}".strip() or 'N/A'
    email = infos.get('email', 'N/A')
    
    formations = parsing.get('formations', [])
    experiences = parsing.get('experiences', [])
    competences = parsing.get('competences_techniques', [])
    
    score_global = scoring.get('score_global', 0)
    score_pondere = scoring.get('score_pondere', 0)
    
    card = f"""
### 👤 {nom}
**Email:** {email}

**📊 Scores:**
- Score Global: **{score_global:.1f}**/100
- Score Pondéré: **{score_pondere:.1f}**/100

**🎓 Formation:** {len(formations)} diplôme(s)  
**💼 Expérience:** {len(experiences)} poste(s)  
**⚡ Compétences:** {len(competences)} compétence(s)
"""
    
    return card


def validate_input_structure(data: Dict[str, Any]) -> tuple[bool, str]:
    """Valide la structure des données d'entrée"""
    required_fields = ['cv_id', 'contenu_texte']
    
    for field in required_fields:
        if field not in data:
            return False, f"Champ manquant: {field}"
    
    if not data.get('contenu_texte'):
        return False, "Le contenu texte est vide"
    
    return True, "Structure valide"
