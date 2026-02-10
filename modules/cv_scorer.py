"""
Module CV Scoring
Évaluation vectorielle des CVs selon des critères multidimensionnels
"""

import numpy as np
from typing import Dict, List, Any
from datetime import datetime


class CVScorer:
    """Scorer pour évaluer les CVs sous forme vectorielle"""
    
    # Poids des dimensions selon le cahier des charges (par défaut)
    POIDS_DEFAUT = {
        'formation': 0.15,
        'experience': 0.25,
        'competences_techniques': 0.30,
        'competences_soft': 0.10,
        'langues': 0.05,
        'certifications': 0.10,
        'stabilite': 0.05
    }
    
    def __init__(self, poids_personnalises: Dict[str, float] = None):
        """Initialise le scorer avec des poids optionnels
        
        Args:
            poids_personnalises: Dictionnaire des poids personnalisés (optionnel)
        """
        if poids_personnalises:
            # Valider que la somme fait 1.0
            total = sum(poids_personnalises.values())
            if abs(total - 1.0) > 0.01:
                # Normaliser automatiquement si nécessaire
                self.poids = {k: v/total for k, v in poids_personnalises.items()}
            else:
                self.poids = poids_personnalises.copy()
        else:
            self.poids = self.POIDS_DEFAUT.copy()
        self.diplomes_niveaux = {
            'doctorat': 10,
            'phd': 10,
            'master': 8.5,
            'mba': 8.5,
            'ingénieur': 8,
            'licence': 7,
            'bachelor': 7,
            'bac+3': 7,
            'bac+4': 7.5,
            'bac+5': 8.5,
            'dut': 6,
            'bts': 6,
            'bac+2': 6,
            'bac': 4
        }
        
        self.niveaux_competences = {
            'expert': 10,
            'avance': 8.5,
            'avancé': 8.5,
            'intermediaire': 6,
            'intermédiaire': 6,
            'debutant': 3,
            'débutant': 3
        }
        
        self.niveaux_langues = {
            'natif': 10,
            'c2': 9.5,
            'c1': 8.5,
            'b2': 7,
            'b1': 5.5,
            'a2': 4,
            'a1': 2.5,
            'courant': 8.5,
            'intermediaire': 6,
            'debutant': 3
        }
    
    def score_cv(self, parsed_cv: Dict[str, Any]) -> Dict[str, Any]:
        """Score un CV parsé et retourne le vecteur de scoring"""
        try:
            parsing = parsed_cv.get('parsing', {})
            
            # Calcul de chaque dimension
            score_formation = self._score_formation(parsing.get('formations', []))
            score_experience = self._score_experience(parsing.get('experiences', []))
            score_comp_tech = self._score_competences_techniques(
                parsing.get('competences_techniques', [])
            )
            score_comp_soft = self._score_competences_soft(parsing)
            score_langues = self._score_langues(parsing.get('langues', []))
            score_certifications = self._score_certifications(
                parsing.get('certifications', [])
            )
            score_stabilite = self._score_stabilite(parsing.get('experiences', []))
            
            # Construction du vecteur
            vecteur = {
                'formation': round(score_formation, 1),
                'experience': round(score_experience, 1),
                'competences_techniques': round(score_comp_tech, 1),
                'competences_soft': round(score_comp_soft, 1),
                'langues': round(score_langues, 1),
                'certifications': round(score_certifications, 1),
                'stabilite': round(score_stabilite, 1)
            }
            
            # Score final = moyenne simple de toutes les dimensions (1-10)
            score_final = round(np.mean(list(vecteur.values())), 1)
            
            result = {
                'cv_id': parsed_cv.get('cv_id', ''),
                'scoring': {
                    'vecteur': vecteur,
                    'score_final': score_final,
                    'poids_utilises': self.poids.copy()
                },
                'metadata_scoring': {
                    'date_scoring': datetime.now().isoformat(),
                    'version': '2.0',
                    'echelle': '1-10',
                    'methode': 'moyenne_simple'
                }
            }
            
            return result
            
        except Exception as e:
            return {
                'cv_id': parsed_cv.get('cv_id', 'unknown'),
                'error': str(e),
                'scoring': {
                    'vecteur': {},
                    'score_final': 1.0
                }
            }
    
    def _score_formation(self, formations: List[Dict[str, Any]]) -> float:
        """Score la formation (1-10)"""
        if not formations:
            return 2.0
        
        scores = []
        for formation in formations:
            diplome = formation.get('diplome', '').lower()
            
            # Recherche du niveau de diplôme
            score = 5.0  # Score par défaut
            for key, value in self.diplomes_niveaux.items():
                if key in diplome:
                    score = value
                    break
            
            # Bonus pour établissements prestigieux
            etablissement = formation.get('etablissement', '').lower()
            if any(word in etablissement for word in ['centrale', 'polytechnique', 'mines', 'ponts', 'ensias', 'insea', 'iscae']):
                score = min(score * 1.1, 10)
            elif any(word in etablissement for word in ['université', 'university', 'faculté']):
                score = min(score * 1.05, 10)
            
            scores.append(min(score, 10))
        
        # Retourner le meilleur diplôme
        return max(scores)
    
    def _score_experience(self, experiences: List[Dict[str, Any]]) -> float:
        """Score l'expérience professionnelle (1-10)"""
        if not experiences:
            return 1.0
        
        # Calcul de l'expérience totale en mois
        total_mois = sum(exp.get('duree_mois', 0) for exp in experiences)
        
        # Score basé sur l'expérience totale
        if total_mois < 12:  # < 1 an
            score = 2
        elif total_mois < 24:  # 1-2 ans
            score = 4
        elif total_mois < 36:  # 2-3 ans
            score = 5.5
        elif total_mois < 60:  # 3-5 ans
            score = 7
        elif total_mois < 120:  # 5-10 ans
            score = 8.5
        else:  # > 10 ans
            score = 9.5
        
        # Bonus pour diversité des expériences
        if len(experiences) >= 3:
            score += 5
        
        # Bonus pour technologies modernes
        all_techs = []
        for exp in experiences:
            all_techs.extend(exp.get('technologies', []))
        
        modern_techs = ['react', 'vue', 'angular', 'docker', 'kubernetes', 'aws', 'azure', 'python']
        modern_count = sum(1 for tech in all_techs if any(mt in tech.lower() for mt in modern_techs))
        
        if modern_count >= 3:
            score += 0.5
        
        return min(score, 10.0)
    
    def _score_competences_techniques(self, competences: List[Dict[str, str]]) -> float:
        """Score les compétences techniques (1-10)"""
        if not competences:
            return 1.5
        
        scores = []
        for comp in competences:
            niveau = comp.get('niveau', 'debutant').lower()
            score = self.niveaux_competences.get(niveau, 5)
            scores.append(score)
        
        # Score basé sur la moyenne des compétences
        if scores:
            base_score = np.mean(scores)
        else:
            base_score = 3
        
        # Bonus pour nombre de compétences
        if len(competences) >= 10:
            base_score = min(base_score * 1.1, 10)
        elif len(competences) >= 5:
            base_score = min(base_score * 1.05, 10)
        
        return min(base_score, 10.0)
    
    def _score_competences_soft(self, parsing: Dict[str, Any]) -> float:
        """Score les compétences soft (1-10)"""
        # Basé sur la diversité du profil et les expériences
        score = 5.0  # Score de base
        
        experiences = parsing.get('experiences', [])
        formations = parsing.get('formations', [])
        
        # Bonus pour expérience variée
        if len(experiences) >= 3:
            score += 1
        
        # Bonus pour formation continue
        if len(formations) >= 2:
            score += 1
        
        # Bonus pour leadership (détection dans les postes)
        for exp in experiences:
            poste = exp.get('poste', '').lower()
            if any(word in poste for word in ['chef', 'manager', 'lead', 'directeur', 'responsable']):
                score += 1.5
                break
        
        return min(score, 10.0)
    
    def _score_langues(self, langues: List[Dict[str, str]]) -> float:
        """Score les langues (1-10)"""
        if not langues:
            return 3.0
        
        scores = []
        for langue in langues:
            niveau = langue.get('niveau', 'debutant').lower()
            score = self.niveaux_langues.get(niveau, 4)
            scores.append(score)
        
        # Score basé sur la meilleure langue + bonus pour multilinguisme
        base_score = max(scores) if scores else 3
        
        # Bonus pour chaque langue supplémentaire
        if len(langues) >= 3:
            base_score = min(base_score + 1.5, 10)
        elif len(langues) >= 2:
            base_score = min(base_score + 1, 10)
        
        return min(base_score, 10.0)
    
    def _score_certifications(self, certifications: List[Dict[str, str]]) -> float:
        """Score les certifications (1-10)"""
        if not certifications:
            return 3.0
        
        # Score de base par certification
        base_score = min(len(certifications) * 2, 7)
        
        # Bonus pour certifications reconnues
        cert_names = ' '.join([c.get('nom', '').lower() for c in certifications])
        
        if any(word in cert_names for word in ['aws', 'azure', 'gcp', 'google cloud']):
            base_score = min(base_score + 1.5, 10)
        
        if any(word in cert_names for word in ['pmp', 'scrum', 'agile']):
            base_score = min(base_score + 1, 10)
        
        return min(base_score, 10.0)
    
    def _score_stabilite(self, experiences: List[Dict[str, Any]]) -> float:
        """Score la stabilité du parcours (1-10)"""
        if not experiences or len(experiences) < 2:
            return 7.0
        
        # Calcul de la durée moyenne par expérience
        durees = [exp.get('duree_mois', 12) for exp in experiences]
        moyenne_duree = np.mean(durees)
        
        # Score basé sur la durée moyenne
        if moyenne_duree < 6:  # < 6 mois en moyenne
            score = 4
        elif moyenne_duree < 12:  # 6-12 mois
            score = 6
        elif moyenne_duree < 24:  # 1-2 ans
            score = 7.5
        elif moyenne_duree < 36:  # 2-3 ans
            score = 9
        else:  # > 3 ans
            score = 9.5
        
        # Pénalité pour trop d'expériences courtes
        short_exp = sum(1 for d in durees if d < 12)
        if short_exp > len(experiences) / 2:
            score *= 0.8
        
        return min(score, 10.0)
    
    def compare_cvs(self, scored_cvs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Compare plusieurs CVs et les classe"""
        # Tri par score final décroissant (moyenne 1-10)
        sorted_cvs = sorted(
            scored_cvs,
            key=lambda x: x.get('scoring', {}).get('score_final', 1),
            reverse=True
        )
        
        # Ajout du rang
        for i, cv in enumerate(sorted_cvs, 1):
            cv['rang'] = i
        
        return sorted_cvs
