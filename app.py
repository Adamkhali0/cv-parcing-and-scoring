"""
Application Streamlit - CV Parsing & Scoring
Module de parsing et scoring de CVs selon le cahier des charges CVthèque
"""

import streamlit as st
import json
from datetime import datetime
import pandas as pd

# Import des modules
from modules.cv_parser import CVParser
from modules.cv_scorer import CVScorer
from modules.utils import (
    format_json_output, create_radar_chart, create_comparison_chart,
    create_dimension_comparison, create_score_distribution,
    export_to_json, parse_uploaded_file, create_summary_table,
    format_cv_card, validate_input_structure
)


# Configuration de la page
st.set_page_config(
    page_title="CVthèque - Parsing & Scoring",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #636EFA;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #444;
        margin-top: 2rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialise les variables de session"""
    if 'parsed_cvs' not in st.session_state:
        st.session_state.parsed_cvs = []
    if 'scored_cvs' not in st.session_state:
        st.session_state.scored_cvs = []
    if 'parser' not in st.session_state:
        st.session_state.parser = CVParser()
    if 'scorer' not in st.session_state:
        st.session_state.scorer = CVScorer()
    if 'poids_personnalises' not in st.session_state:
        st.session_state.poids_personnalises = CVScorer.POIDS_DEFAUT.copy()
    if 'utiliser_poids_personnalises' not in st.session_state:
        st.session_state.utiliser_poids_personnalises = False


def main():
    """Fonction principale de l'application"""
    init_session_state()
    
    # En-tête
    st.markdown('<div class="main-header">📄 CVthèque - Parsing & Scoring</div>', 
                unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/resume.png", width=80)
        st.title("Navigation")
        
        page = st.radio(
            "Choisir une page:",
            ["🏠 Accueil", "📤 Upload & Parsing", "📊 Scoring & Analyse", 
             "📈 Comparaison", "📋 Documentation"],
            index=0
        )
        
        st.markdown("---")
        st.info("""
        **Module CV Parsing & Scoring**
        
        Ce module permet de :
        - Parser des CVs (JSON/XML)
        - Scorer selon 7 dimensions (échelle 1-10)
        - Comparer les candidats
        - Score final = moyenne des dimensions
        """)
        
        # Statistiques
        if st.session_state.parsed_cvs:
            st.metric("CVs Parsés", len(st.session_state.parsed_cvs))
        if st.session_state.scored_cvs:
            st.metric("CVs Scorés", len(st.session_state.scored_cvs))
    
    # Routage des pages
    if page == "🏠 Accueil":
        page_accueil()
    elif page == "📤 Upload & Parsing":
        page_upload_parsing()
    elif page == "📊 Scoring & Analyse":
        page_scoring()
    elif page == "📈 Comparaison":
        page_comparaison()
    elif page == "📋 Documentation":
        page_documentation()


def page_accueil():
    """Page d'accueil"""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🎯 Bienvenue dans le Module CV Parsing & Scoring")
        
        st.markdown("""
        <div class="info-box">
        Cette application permet d'analyser et d'évaluer automatiquement des CVs 
        selon une approche vectorielle multidimensionnelle.
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🔄 Flux de Traitement")
        
        st.markdown("""
        ```
        1. 📥 Réception des données (JSON/XML)
              ↓
        2. 🔍 Parsing & Extraction d'entités
              ↓
        3. 📊 Scoring vectoriel (7 dimensions)
              ↓
        4. 📈 Analyse & Comparaison
              ↓
        5. 💾 Export des résultats
        ```
        """)
        
        st.markdown("### 📐 Dimensions de Scoring")
        
        # Utiliser les poids actuellement configurés dans le scorer
        poids_actuels = st.session_state.scorer.poids
        
        if st.session_state.utiliser_poids_personnalises:
            st.info("⚙️ Mode poids personnalisés actif")
        
        cols = st.columns(2)
        with cols[0]:
            st.markdown(f"""
            - 🎓 **Formation** ({poids_actuels['formation']*10:.1f}/10)
            - 💼 **Expérience** ({poids_actuels['experience']*10:.1f}/10)
            - ⚡ **Compétences Tech** ({poids_actuels['competences_techniques']*10:.1f}/10)
            - 🤝 **Compétences Soft** ({poids_actuels['competences_soft']*10:.1f}/10)
            """)
        with cols[1]:
            st.markdown(f"""
            - 🌍 **Langues** ({poids_actuels['langues']*10:.1f}/10)
            - 📜 **Certifications** ({poids_actuels['certifications']*10:.1f}/10)
            - 📊 **Stabilité** ({poids_actuels['stabilite']*10:.1f}/10)
            """)

        
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info("**📤 Étape 1**\n\nUploader vos CVs au format JSON ou XML")
        with col2:
            st.info("**📊 Étape 2**\n\nLancer le parsing et le scoring")
        with col3:
            st.info("**📈 Étape 3**\n\nAnalyser et comparer les résultats")


def page_upload_parsing():
    """Page d'upload et de parsing"""
    st.markdown("### 📤 Upload & Parsing de CVs")
    
    tab1, tab2, tab3 = st.tabs(["📁 Upload Fichier", "✍️ Saisie Manuelle", "📋 Exemple"])
    
    with tab1:
        st.markdown("#### Uploader un fichier CV (JSON ou XML)")
        
        uploaded_file = st.file_uploader(
            "Choisir un fichier",
            type=['json', 'xml'],
            help="Formats acceptés: JSON, XML"
        )
        
        if uploaded_file:
            file_type = uploaded_file.name.split('.')[-1].lower()
            content = uploaded_file.read().decode('utf-8')
            
            st.success(f"✅ Fichier chargé: {uploaded_file.name}")
            
            # Afficher le contenu
            with st.expander("📄 Voir le contenu du fichier"):
                st.code(content, language=file_type)
            
            if st.button("🔍 Lancer le Parsing", type="primary"):
                with st.spinner("Parsing en cours..."):
                    if file_type == 'json':
                        data = json.loads(content)
                        is_valid, msg = validate_input_structure(data)
                        
                        if is_valid:
                            parsed = st.session_state.parser.parse_from_json(data)
                            st.session_state.parsed_cvs.append(parsed)
                            st.success("✅ Parsing terminé avec succès!")
                            
                            # Afficher les résultats
                            display_parsing_results(parsed)
                        else:
                            st.error(f"❌ Structure invalide: {msg}")
                    
                    elif file_type == 'xml':
                        parsed = st.session_state.parser.parse_from_xml(content)
                        st.session_state.parsed_cvs.append(parsed)
                        st.success("✅ Parsing terminé avec succès!")
                        display_parsing_results(parsed)
    
    with tab2:
        st.markdown("#### Saisir les données manuellement")
        
        cv_id = st.text_input("CV ID", value=f"cv-{datetime.now().strftime('%Y%m%d%H%M%S')}")
        
        contenu_texte = st.text_area(
            "Contenu du CV",
            height=300,
            placeholder="Coller ici le texte du CV...\n\nExemple:\nJean Dupont\nDéveloppeur Full Stack\n\nEXPÉRIENCE:\n- Développeur chez TechCorp (2020-2024)\n..."
        )
        
        if st.button("🔍 Parser ce CV", type="primary"):
            if contenu_texte:
                data = {
                    'cv_id': cv_id,
                    'contenu_texte': contenu_texte,
                    'sections_detectees': {}
                }
                
                with st.spinner("Parsing en cours..."):
                    parsed = st.session_state.parser.parse_from_json(data)
                    st.session_state.parsed_cvs.append(parsed)
                    st.success("✅ Parsing terminé!")
                    display_parsing_results(parsed)
            else:
                st.warning("⚠️ Veuillez saisir le contenu du CV")
    
    with tab3:
        st.markdown("#### 📋 Exemple de structure JSON")
        
        exemple = {
            "cv_id": "uuid-12345",
            "contenu_texte": "Jean Dupont\nDéveloppeur Full Stack\n\nEXPERIENCE:\nDéveloppeur Full Stack chez TechCorp (2020-2024)\nTechnologies: Python, React, PostgreSQL\n\nFORMATION:\nMaster Informatique, Université Paris-Saclay (2018-2020)\n\nCOMPÉTENCES:\nPython (avancé), JavaScript (intermédiaire), Docker, AWS\n\nLANGUES:\nFrançais (natif), Anglais (C1)\n\nCERTIFICATIONS:\nAWS Certified Developer (2024)",
            "sections_detectees": {
                "informations_personnelles": "Jean Dupont, jean.dupont@email.com, +33 6 12 34 56 78",
                "experiences": "Développeur Full Stack chez TechCorp (2020-2024)",
                "formations": "Master Informatique, Université Paris-Saclay",
                "competences": "Python, React, PostgreSQL, Docker, AWS"
            }
        }
        
        st.code(json.dumps(exemple, indent=2, ensure_ascii=False), language='json')
        
        if st.button("📥 Utiliser cet exemple"):
            with st.spinner("Parsing de l'exemple..."):
                parsed = st.session_state.parser.parse_from_json(exemple)
                st.session_state.parsed_cvs.append(parsed)
                st.success("✅ Exemple parsé avec succès!")
                st.rerun()


def display_parsing_results(parsed_cv):
    """Affiche les résultats du parsing"""
    st.markdown("---")
    st.markdown("### 📊 Résultats du Parsing")
    
    parsing = parsed_cv.get('parsing', {})
    metadata = parsed_cv.get('metadata_parsing', {})
    
    # Métriques
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        formations_count = len(parsing.get('formations', []))
        st.metric("🎓 Formations", formations_count)
    
    with col2:
        experiences_count = len(parsing.get('experiences', []))
        st.metric("💼 Expériences", experiences_count)
    
    with col3:
        competences_count = len(parsing.get('competences_techniques', []))
        st.metric("⚡ Compétences", competences_count)
    
    with col4:
        confiance = metadata.get('confiance_globale', 0)
        st.metric("✅ Confiance", f"{confiance*100:.0f}%")
    
    # Détails
    with st.expander("👤 Informations Personnelles"):
        infos = parsing.get('informations_personnelles', {})
        if infos:
            st.json(infos)
        else:
            st.info("Aucune information personnelle extraite")
    
    with st.expander("🎓 Formations"):
        formations = parsing.get('formations', [])
        if formations:
            st.json(formations)
        else:
            st.info("Aucune formation extraite")
    
    with st.expander("💼 Expériences"):
        experiences = parsing.get('experiences', [])
        if experiences:
            st.json(experiences)
        else:
            st.info("Aucune expérience extraite")
    
    with st.expander("⚡ Compétences Techniques"):
        competences = parsing.get('competences_techniques', [])
        if competences:
            st.json(competences)
        else:
            st.info("Aucune compétence extraite")
    
    # Export
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Exporter en JSON"):
            filename = f"parsed_{parsed_cv['cv_id']}.json"
            export_to_json(parsed_cv, filename)
            st.success(f"✅ Exporté vers {filename}")
    
    with col2:
        st.download_button(
            "📥 Télécharger JSON",
            data=format_json_output(parsed_cv),
            file_name=f"parsed_{parsed_cv['cv_id']}.json",
            mime="application/json"
        )


def page_scoring():
    """Page de scoring et analyse"""
    st.markdown("### 📊 Scoring & Analyse des CVs")
    
    if not st.session_state.parsed_cvs:
        st.warning("⚠️ Aucun CV parsé. Veuillez d'abord parser des CVs dans l'onglet 'Upload & Parsing'.")
        return
    
    st.info(f"📋 {len(st.session_state.parsed_cvs)} CV(s) parsé(s) disponible(s)")
    
    # ======= CONFIGURATION DES POIDS (PARTIE PRINCIPALE) =======
    st.markdown("---")
    st.markdown("### ⚙️ Configuration des Poids de Scoring")
    st.info("💡 **Important**: Configurez les poids (0-10 recommandé, mais peut dépasser). Les poids seront normalisés automatiquement. Le score final sera la moyenne des 7 dimensions (échelle 1-10).")
    
    with st.expander("🎯 Personnaliser les poids des dimensions", expanded=True):
        utiliser_personnalises = st.checkbox(
            "Utiliser des poids personnalisés",
            value=st.session_state.utiliser_poids_personnalises,
            key="checkbox_poids_scoring"
        )
        
        if utiliser_personnalises:
            st.session_state.utiliser_poids_personnalises = True
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown("**Ajustez les poids (échelle 0-10, peut dépasser si besoin)**")
                
                poids_bruts = {}
                poids_bruts['formation'] = st.slider(
                    "🎓 Formation",
                    min_value=0.0,
                    max_value=10.0,
                    value=st.session_state.poids_personnalises['formation'] * 10,
                    step=0.5,
                    key="slider_formation_page"
                )
                
                poids_bruts['experience'] = st.slider(
                    "💼 Expérience",
                    min_value=0.0,
                    max_value=10.0,
                    value=st.session_state.poids_personnalises['experience'] * 10,
                    step=0.5,
                    key="slider_experience_page"
                )
                
                poids_bruts['competences_techniques'] = st.slider(
                    "⚡ Compétences Techniques",
                    min_value=0.0,
                    max_value=10.0,
                    value=st.session_state.poids_personnalises['competences_techniques'] * 10,
                    step=0.5,
                    key="slider_comp_tech_page"
                )
                
                poids_bruts['competences_soft'] = st.slider(
                    "🤝 Compétences Soft",
                    min_value=0.0,
                    max_value=10.0,
                    value=st.session_state.poids_personnalises['competences_soft'] * 10,
                    step=0.5,
                    key="slider_comp_soft_page"
                )
                
                poids_bruts['langues'] = st.slider(
                    "🌍 Langues",
                    min_value=0.0,
                    max_value=10.0,
                    value=st.session_state.poids_personnalises['langues'] * 10,
                    step=0.5,
                    key="slider_langues_page"
                )
                
                poids_bruts['certifications'] = st.slider(
                    "📜 Certifications",
                    min_value=0.0,
                    max_value=10.0,
                    value=st.session_state.poids_personnalises['certifications'] * 10,
                    step=0.5,
                    key="slider_certifications_page"
                )
                
                poids_bruts['stabilite'] = st.slider(
                    "📊 Stabilité",
                    min_value=0.0,
                    max_value=10.0,
                    value=st.session_state.poids_personnalises['stabilite'] * 10,
                    step=0.5,
                    key="slider_stabilite_page"
                )
            
            with col2:
                st.markdown("**Résumé des poids**")
                total_brut = sum(poids_bruts.values())
                
                for dim, val in poids_bruts.items():
                    st.metric(dim.replace('_', ' ').title(), f"{val:.1f}")
                
                st.markdown("---")
                # Afficher le total (information uniquement)
                if total_brut <= 10:
                    st.success(f"✅ Total\n{total_brut:.1f}/10")
                else:
                    st.info(f"ℹ️ Total\n{total_brut:.1f}/10\n(sera normalisé)")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("💾 Appliquer les poids", type="primary", use_container_width=True):
                    if total_brut <= 0:
                        st.error("❌ Le total doit être supérieur à 0!")
                    else:
                        # Normaliser les poids pour que la somme = 1.0
                        poids_normalises = {k: v/total_brut for k, v in poids_bruts.items()}
                        st.session_state.poids_personnalises = poids_normalises
                        st.session_state.scorer = CVScorer(poids_personnalises=poids_normalises)
                        st.success("✅ Poids appliqués et normalisés!")
                        st.rerun()
            
            with col_b:
                if st.button("🔄 Réinitialiser", use_container_width=True):
                    st.session_state.poids_personnalises = CVScorer.POIDS_DEFAUT.copy()
                    st.session_state.scorer = CVScorer()
                    st.session_state.utiliser_poids_personnalises = False
                    st.success("✅ Poids réinitialisés!")
                    st.rerun()
        else:
            st.session_state.utiliser_poids_personnalises = False
            if st.session_state.scorer.poids != CVScorer.POIDS_DEFAUT:
                st.session_state.scorer = CVScorer()
            
            st.info("📊 Utilisation des poids par défaut: Formation 1.5, Expérience 2.5, Compétences Tech 3, Compétences Soft 1, Langues 0.5, Certifications 1, Stabilité 0.5")
    
    # ======= SÉLECTION ET SCORING =======
    st.markdown("---")
    st.markdown("### 🎯 Lancer le Scoring")
    
    # Sélection du CV à scorer
    cv_options = [f"{cv.get('cv_id', 'unknown')}" for cv in st.session_state.parsed_cvs]
    selected_cv_id = st.selectbox("Sélectionner un CV à scorer:", cv_options)
    
    selected_cv = next(
        (cv for cv in st.session_state.parsed_cvs if cv.get('cv_id') == selected_cv_id),
        None
    )
    
    if selected_cv:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if st.button("🎯 Lancer le Scoring", type="primary"):
                with st.spinner("Calcul du scoring..."):
                    # Combiner parsing et scoring
                    scored_cv = st.session_state.scorer.score_cv(selected_cv)
                    scored_cv['parsing'] = selected_cv.get('parsing', {})
                    
                    # Vérifier si déjà dans la liste
                    existing_idx = next(
                        (i for i, cv in enumerate(st.session_state.scored_cvs) 
                         if cv.get('cv_id') == scored_cv.get('cv_id')),
                        None
                    )
                    
                    if existing_idx is not None:
                        st.session_state.scored_cvs[existing_idx] = scored_cv
                    else:
                        st.session_state.scored_cvs.append(scored_cv)
                    
                    st.success("✅ Scoring terminé!")
                    st.rerun()
        
        with col2:
            if st.button("🎯 Scorer TOUS les CVs"):
                with st.spinner("Scoring de tous les CVs..."):
                    for cv in st.session_state.parsed_cvs:
                        scored_cv = st.session_state.scorer.score_cv(cv)
                        scored_cv['parsing'] = cv.get('parsing', {})
                        
                        existing_idx = next(
                            (i for i, scv in enumerate(st.session_state.scored_cvs) 
                             if scv.get('cv_id') == scored_cv.get('cv_id')),
                            None
                        )
                        
                        if existing_idx is not None:
                            st.session_state.scored_cvs[existing_idx] = scored_cv
                        else:
                            st.session_state.scored_cvs.append(scored_cv)
                    
                    st.success(f"✅ {len(st.session_state.parsed_cvs)} CV(s) scoré(s)!")
                    st.rerun()
    
    # Afficher les résultats des CVs scorés
    if st.session_state.scored_cvs:
        st.markdown("---")
        st.markdown("### 📈 CVs Scorés")
        
        # Sélection pour affichage détaillé
        scored_cv_options = [f"{cv.get('cv_id', 'unknown')}" for cv in st.session_state.scored_cvs]
        selected_scored_id = st.selectbox("Afficher le détail de:", scored_cv_options)
        
        selected_scored = next(
            (cv for cv in st.session_state.scored_cvs if cv.get('cv_id') == selected_scored_id),
            None
        )
        
        if selected_scored:
            display_scoring_results(selected_scored)


def display_scoring_results(scored_cv):
    """Affiche les résultats du scoring"""
    scoring = scored_cv.get('scoring', {})
    vecteur = scoring.get('vecteur', {})
    score_final = scoring.get('score_final', 1.0)
    
    # Scores globaux
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Afficher le score final avec couleur
        if score_final >= 8:
            st.success(f"⭐ **Score Final**\n# {score_final:.1f}/10")
        elif score_final >= 6:
            st.info(f"📊 **Score Final**\n# {score_final:.1f}/10")
        else:
            st.warning(f"📊 **Score Final**\n# {score_final:.1f}/10")
    
    with col2:
        parsing = scored_cv.get('parsing', {})
        infos = parsing.get('informations_personnelles', {})
        nom = f"{infos.get('prenom', '')} {infos.get('nom', '')}".strip() or 'N/A'
        st.metric("👤 Candidat", nom)
    
    with col3:
        if st.session_state.scored_cvs:
            ranked = st.session_state.scorer.compare_cvs(st.session_state.scored_cvs)
            rank = next(
                (cv.get('rang', '-') for cv in ranked if cv.get('cv_id') == scored_cv.get('cv_id')),
                '-'
            )
            st.metric("🏆 Rang", f"#{rank}")
    
    with col4:
        metadata = scoring.get('metadata_scoring', {})
        st.metric("📅 Version", metadata.get('version', '2.0'))
        st.caption(f"Échelle: {metadata.get('echelle', '1-10')}")
        st.caption(f"Méthode: Moyenne")
    
    # Graphique radar
    st.markdown("---")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### 📊 Profil Vectoriel (Échelle 1-10)")
        fig = create_radar_chart(vecteur, title="Vecteur de Scoring")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 📈 Détail des Scores")
        for dim, score in vecteur.items():
            # Utiliser l'échelle 1-10 pour la barre de progression
            st.progress(score / 10, text=f"{dim.replace('_', ' ').title()}: {score:.1f}/10")
    
    # Afficher les poids utilisés
    if st.session_state.utiliser_poids_personnalises:
        st.markdown("---")
        with st.expander("ℹ️ Poids personnalisés utilisés pour ce scoring"):
            poids_utilises = scoring.get('poids_utilises', st.session_state.poids_personnalises)
            poids_df = pd.DataFrame({
                'Dimension': [dim.replace('_', ' ').title() for dim in poids_utilises.keys()],
                'Poids (normalisé)': [f"{v:.3f}" for v in poids_utilises.values()],
                'Poids (échelle 0-10)': [f"{v*10:.1f}" for v in poids_utilises.values()]
            })
            st.dataframe(poids_df, use_container_width=True, hide_index=True)
    
    # Détails par dimension
    st.markdown("---")
    st.markdown("### 🔍 Analyse Détaillée")
    
    cols = st.columns(3)
    
    with cols[0]:
        st.markdown("#### 🎓 Formation")
        st.metric("Score", f"{vecteur.get('formation', 1):.1f}/10")
        formations = parsing.get('formations', [])
        if formations:
            for form in formations[:3]:
                st.markdown(f"- {form.get('diplome', 'N/A')}")
    
    with cols[1]:
        st.markdown("#### 💼 Expérience")
        st.metric("Score", f"{vecteur.get('experience', 1):.1f}/10")
        experiences = parsing.get('experiences', [])
        if experiences:
            total_mois = sum(exp.get('duree_mois', 0) for exp in experiences)
            annees = total_mois / 12
            st.markdown(f"**Total:** {annees:.1f} an(s)")
            for exp in experiences[:3]:
                st.markdown(f"- {exp.get('poste', 'N/A')}")
    
    with cols[2]:
        st.markdown("#### ⚡ Compétences")
        st.metric("Score", f"{vecteur.get('competences_techniques', 1):.1f}/10")
        competences = parsing.get('competences_techniques', [])
        if competences:
            for comp in competences[:5]:
                st.markdown(f"- {comp.get('nom', 'N/A')} ({comp.get('niveau', 'N/A')})")
    
    # Export
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.download_button(
            "📥 Télécharger le Scoring (JSON)",
            data=format_json_output(scored_cv),
            file_name=f"scored_{scored_cv.get('cv_id')}.json",
            mime="application/json"
        )
    
    with col2:
        with st.expander("📄 Voir le JSON complet"):
            st.json(scored_cv)


def page_comparaison():
    """Page de comparaison des CVs"""
    st.markdown("### 📈 Comparaison des CVs")
    
    if not st.session_state.scored_cvs:
        st.warning("⚠️ Aucun CV scoré. Veuillez d'abord scorer des CVs.")
        return
    
    st.info(f"📊 {len(st.session_state.scored_cvs)} CV(s) disponible(s) pour comparaison")
    
    # Classement
    ranked_cvs = st.session_state.scorer.compare_cvs(st.session_state.scored_cvs)
    
    # Tableau récapitulatif
    st.markdown("### 📋 Tableau Récapitulatif")
    df = create_summary_table(ranked_cvs)
    
    if not df.empty:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Score Global": st.column_config.ProgressColumn(
                    "Score Global",
                    format="%.1f",
                    min_value=0,
                    max_value=100,
                ),
                "Score Pondéré": st.column_config.ProgressColumn(
                    "Score Pondéré",
                    format="%.1f",
                    min_value=0,
                    max_value=100,
                ),
            }
        )
    
    # Graphiques de comparaison
    st.markdown("---")
    st.markdown("### 📊 Visualisations")
    
    tab1, tab2, tab3 = st.tabs(["📊 Scores Globaux", "📈 Par Dimension", "📉 Distribution"])
    
    with tab1:
        fig = create_comparison_chart(ranked_cvs)
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        fig = create_dimension_comparison(ranked_cvs)
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        fig = create_score_distribution(ranked_cvs)
        st.plotly_chart(fig, use_container_width=True)
    
    # Top 3
    st.markdown("---")
    st.markdown("### 🏆 Top 3 Candidats")
    
    top3 = ranked_cvs[:3]
    cols = st.columns(3)
    
    for i, (col, cv) in enumerate(zip(cols, top3), 1):
        with col:
            medal = ["🥇", "🥈", "🥉"][i-1]
            st.markdown(f"#### {medal} #{i}")
            st.markdown(format_cv_card(cv))
    
    # Export
    st.markdown("---")
    if st.button("💾 Exporter tous les résultats"):
        filename = f"cvs_scored_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        export_to_json({
            'cvs': ranked_cvs,
            'date_export': datetime.now().isoformat(),
            'total_cvs': len(ranked_cvs)
        }, filename)
        st.success(f"✅ Exporté vers {filename}")


def page_documentation():
    """Page de documentation"""
    st.markdown("### 📋 Documentation")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📖 Vue d'ensemble",
        "🔍 Parsing",
        "📊 Scoring",
        "⚙️ API"
    ])
    
    with tab1:
        st.markdown("""
        ## 📖 Vue d'ensemble du Module
        
        Le module **CV Parsing & Scoring** est conçu pour analyser et évaluer automatiquement 
        des CVs selon une approche vectorielle multidimensionnelle.
        
        ### 🎯 Objectifs
        
        - **Parsing**: Extraire et structurer les informations des CVs
        - **Scoring**: Évaluer chaque CV selon 7 dimensions
        - **Comparaison**: Classer les candidats objectivement
        
        ### 🔄 Processus
        
        1. **Réception**: Données JSON/XML du module précédent
        2. **Parsing**: Extraction des entités (NLP)
        3. **Scoring**: Calcul vectoriel multidimensionnel
        4. **Analyse**: Comparaison et classement
        5. **Export**: Résultats structurés
        
        ### 📊 Architecture
        
        ```
        Input (JSON/XML) → Parser → Scorer → Output (Vecteur + Score)
        ```
        """)
    
    with tab2:
        st.markdown("""
        ## 🔍 Module Parsing
        
        ### Entités Extraites
        
        | Catégorie | Éléments |
        |-----------|----------|
        | 👤 **Informations Personnelles** | Nom, prénom, email, téléphone, localisation |
        | 🎓 **Formation** | Diplômes, établissements, dates, mentions |
        | 💼 **Expériences** | Postes, entreprises, durées, technologies |
        | ⚡ **Compétences** | Langages, frameworks, outils, niveau |
        | 🌍 **Langues** | Langues parlées, niveaux (A1-C2) |
        | 📜 **Certifications** | Nom, organisme, date, validité |
        
        ### Structure de Sortie
        
        ```json
        {
          "cv_id": "uuid-12345",
          "parsing": {
            "informations_personnelles": {...},
            "formations": [...],
            "experiences": [...],
            "competences_techniques": [...],
            "langues": [...],
            "certifications": [...]
          },
          "metadata_parsing": {
            "confiance_globale": 0.92,
            "date_parsing": "2025-12-05T11:00:00Z"
          }
        }
        ```
        """)
    
    with tab3:
        st.markdown("""
        ## 📊 Module Scoring
        
        ### Dimensions du Vecteur
        
        | Dimension | Poids | Description |
        |-----------|-------|-------------|
        | 🎓 **Formation** | 15% | Niveau de diplôme et prestige établissement |
        | 💼 **Expérience** | 25% | Années d'expérience et progression |
        | ⚡ **Compétences Tech** | 30% | Maîtrise des technologies |
        | 🤝 **Compétences Soft** | 10% | Leadership, travail d'équipe |
        | 🌍 **Langues** | 5% | Multilinguisme |
        | 📜 **Certifications** | 10% | Certifications professionnelles |
        | 📊 **Stabilité** | 5% | Cohérence du parcours |
        
        ### Calcul des Scores (Échelle 1-10)
        
        - **Score Final**: Moyenne simple des 7 dimensions
        - **Vecteur**: [S1, S2, S3, S4, S5, S6, S7] où chaque Si ∈ [1, 10]
        - Les poids servent uniquement à déterminer l'importance relative pour l'analyse
        
        ### Exemple
        
        ```python
        vecteur = {
          "formation": 8.5,
          "experience": 7.2,
          "competences_techniques": 9.0,
          "competences_soft": 6.5,
          "langues": 8.0,
          "certifications": 7.0,
          "stabilite": 8.8
        }
        
        score_final = 7.9  # Moyenne de toutes les dimensions
        ```
        """)
    
    with tab4:
        st.markdown("""
        ## ⚙️ Utilisation Programmatique
        
        ### Parser un CV
        
        ```python
        from modules.cv_parser import CVParser
        
        parser = CVParser()
        
        # Depuis JSON
        parsed = parser.parse_from_json(json_data)
        
        # Depuis XML
        parsed = parser.parse_from_xml(xml_content)
        ```
        
        ### Scorer un CV
        
        ```python
        from modules.cv_scorer import CVScorer
        
        scorer = CVScorer()
        scored = scorer.score_cv(parsed_cv)
        
        print(scored['scoring']['score_pondere'])
        ```
        
        ### Comparer des CVs
        
        ```python
        ranked = scorer.compare_cvs(list_of_scored_cvs)
        
        for cv in ranked[:5]:  # Top 5
            print(f"Rang {cv['rang']}: {cv['scoring']['score_pondere']}")
        ```
        
        ### Technologies Utilisées
        
        - **Streamlit**: Interface utilisateur
        - **Python**: Langage principal
        - **Plotly**: Visualisations
        - **NumPy**: Calculs vectoriels
        - **Pandas**: Manipulation de données
        """)


if __name__ == "__main__":
    main()
