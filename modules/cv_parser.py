"""
Module CV Parsing
Extraction et structuration des informations des CVs
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
import xml.etree.ElementTree as ET


class CVParser:
    """Parser pour extraire et structurer les informations des CVs"""
    
    def __init__(self):
        self.competences_keywords = {
            'langages': ['python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin'],
            'frameworks': ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'laravel', 'rails'],
            'databases': ['mysql', 'postgresql', 'mongodb', 'oracle', 'redis', 'cassandra', 'elasticsearch'],
            'tools': ['docker', 'kubernetes', 'git', 'jenkins', 'gitlab', 'aws', 'azure', 'gcp'],
        }
        
        self.niveaux_langues = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'natif', 'courant', 'intermediaire', 'debutant']
        
    def parse_from_json(self, json_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse un CV depuis des données JSON"""
        try:
            cv_id = json_data.get('cv_id', '')
            contenu_texte = json_data.get('contenu_texte', '')
            sections = json_data.get('sections_detectees', {})
            
            # Extraction des informations
            infos_personnelles = self._extract_personal_info(
                sections.get('informations_personnelles', ''),
                contenu_texte
            )
            
            formations = self._extract_formations(
                sections.get('formations', ''),
                contenu_texte
            )
            
            experiences = self._extract_experiences(
                sections.get('experiences', ''),
                contenu_texte
            )
            
            competences_techniques = self._extract_competences(
                sections.get('competences', ''),
                contenu_texte
            )
            
            langues = self._extract_langues(contenu_texte)
            
            certifications = self._extract_certifications(contenu_texte)
            
            # Structure de sortie
            result = {
                'cv_id': cv_id,
                'parsing': {
                    'informations_personnelles': infos_personnelles,
                    'formations': formations,
                    'experiences': experiences,
                    'competences_techniques': competences_techniques,
                    'langues': langues,
                    'certifications': certifications
                },
                'metadata_parsing': {
                    'confiance_globale': self._calculate_confidence(
                        infos_personnelles, formations, experiences, competences_techniques
                    ),
                    'date_parsing': datetime.now().isoformat()
                }
            }
            
            return result
            
        except Exception as e:
            return {
                'cv_id': json_data.get('cv_id', 'unknown'),
                'error': str(e),
                'metadata_parsing': {
                    'confiance_globale': 0.0,
                    'date_parsing': datetime.now().isoformat()
                }
            }
    
    def parse_from_xml(self, xml_content: str) -> Dict[str, Any]:
        """Parse un CV depuis des données XML"""
        try:
            root = ET.fromstring(xml_content)
            
            # Conversion XML vers structure JSON
            json_data = {
                'cv_id': root.find('cv_id').text if root.find('cv_id') is not None else '',
                'contenu_texte': root.find('contenu_texte').text if root.find('contenu_texte') is not None else '',
                'sections_detectees': {}
            }
            
            sections = root.find('sections_detectees')
            if sections is not None:
                for section in sections:
                    json_data['sections_detectees'][section.tag] = section.text or ''
            
            return self.parse_from_json(json_data)
            
        except Exception as e:
            return {
                'cv_id': 'unknown',
                'error': f'XML parsing error: {str(e)}',
                'metadata_parsing': {
                    'confiance_globale': 0.0,
                    'date_parsing': datetime.now().isoformat()
                }
            }
    
    def _extract_personal_info(self, section_text: str, full_text: str) -> Dict[str, Any]:
        """Extrait les informations personnelles"""
        info = {}
        
        # Extraction du nom/prénom
        name_match = re.search(r'([A-Z][a-z]+)\s+([A-Z][a-z]+)', section_text or full_text)
        if name_match:
            info['prenom'] = name_match.group(1)
            info['nom'] = name_match.group(2)
        
        # Extraction email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', section_text or full_text)
        if email_match:
            info['email'] = email_match.group(0)
        
        # Extraction téléphone
        phone_match = re.search(r'\+?\d{1,3}[\s\.-]?\d{1,4}[\s\.-]?\d{1,4}[\s\.-]?\d{1,4}', section_text or full_text)
        if phone_match:
            info['telephone'] = phone_match.group(0)
        
        # Extraction localisation
        location_patterns = [
            r'([A-Z][a-z]+),?\s*(France|Maroc|Belgique|Suisse|Canada)',
            r'(Paris|Lyon|Marseille|Casablanca|Rabat|Bruxelles)',
        ]
        for pattern in location_patterns:
            location_match = re.search(pattern, section_text or full_text)
            if location_match:
                info['localisation'] = location_match.group(0)
                break
        
        return info
    
    def _extract_formations(self, section_text: str, full_text: str) -> List[Dict[str, Any]]:
        """Extrait les formations"""
        formations = []
        text = section_text or full_text
        
        # Patterns pour les diplômes
        diplome_patterns = [
            r'(Master|Licence|Bachelor|Doctorat|MBA|DUT|BTS|Ingénieur)\s+([A-Za-zéèêàâ\s]+)',
            r'(Bac\+\d)\s+([A-Za-zéèêàâ\s]+)',
        ]
        
        for pattern in diplome_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                formation = {
                    'diplome': match.group(0).strip(),
                    'etablissement': self._find_establishment(text, match.start()),
                    'date_debut': '',
                    'date_fin': self._find_year_near(text, match.start())
                }
                formations.append(formation)
        
        return formations[:5]  # Limiter à 5 formations
    
    def _extract_experiences(self, section_text: str, full_text: str) -> List[Dict[str, Any]]:
        """Extrait les expériences professionnelles"""
        experiences = []
        text = section_text or full_text
        
        # Patterns pour les postes
        poste_patterns = [
            r'(Développeur|Ingénieur|Chef de projet|Manager|Consultant|Architecte|Analyste|Designer)\s+([A-Za-z\s]+)',
        ]
        
        for pattern in poste_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Recherche des technologies mentionnées près du poste
                context = text[max(0, match.start()-100):min(len(text), match.end()+200)]
                technologies = self._find_technologies_in_text(context)
                
                # Calcul de la durée
                duree_mois = self._calculate_duration(context)
                
                experience = {
                    'poste': match.group(0).strip(),
                    'entreprise': self._find_company_name(context),
                    'duree_mois': duree_mois,
                    'technologies': technologies
                }
                experiences.append(experience)
        
        return experiences[:10]  # Limiter à 10 expériences
    
    def _extract_competences(self, section_text: str, full_text: str) -> List[Dict[str, str]]:
        """Extrait les compétences techniques"""
        competences = []
        text = (section_text or full_text).lower()
        
        # Recherche des compétences dans le texte
        all_keywords = []
        for category, keywords in self.competences_keywords.items():
            all_keywords.extend(keywords)
        
        found_competences = set()
        for keyword in all_keywords:
            if keyword in text:
                found_competences.add(keyword)
        
        # Estimation du niveau
        for comp in sorted(found_competences):
            niveau = self._estimate_skill_level(comp, text)
            competences.append({
                'nom': comp.capitalize(),
                'niveau': niveau
            })
        
        return competences[:15]  # Limiter à 15 compétences
    
    def _extract_langues(self, text: str) -> List[Dict[str, str]]:
        """Extrait les langues parlées"""
        langues = []
        text_lower = text.lower()
        
        langues_list = ['français', 'anglais', 'espagnol', 'allemand', 'arabe', 'chinois', 'italien']
        
        for langue in langues_list:
            if langue in text_lower:
                niveau = 'intermediaire'
                # Recherche du niveau
                for niv in self.niveaux_langues:
                    pattern = f'{langue}[^.]*{niv}'
                    if re.search(pattern, text_lower):
                        niveau = niv
                        break
                
                langues.append({
                    'langue': langue.capitalize(),
                    'niveau': niveau
                })
        
        return langues
    
    def _extract_certifications(self, text: str) -> List[Dict[str, str]]:
        """Extrait les certifications"""
        certifications = []
        
        cert_patterns = [
            r'(AWS|Azure|GCP|Google Cloud)\s+(Certified|Certificate)\s+([A-Za-z\s]+)',
            r'(PMP|SCRUM|Agile|ITIL|CISCO|Oracle)\s+(Certified|Certificate|Certification)',
        ]
        
        for pattern in cert_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                date = self._find_year_near(text, match.start())
                certifications.append({
                    'nom': match.group(0).strip(),
                    'date': date
                })
        
        return certifications[:5]
    
    # Fonctions utilitaires
    
    def _find_establishment(self, text: str, position: int) -> str:
        """Trouve l'établissement près d'une position"""
        context = text[max(0, position-100):min(len(text), position+100)]
        establishments = ['Université', 'Ecole', 'Institut', 'College']
        for est in establishments:
            match = re.search(f'{est}[^,\n]*', context, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        return ''
    
    def _find_year_near(self, text: str, position: int) -> str:
        """Trouve une année près d'une position"""
        context = text[max(0, position-50):min(len(text), position+50)]
        year_match = re.search(r'(19|20)\d{2}', context)
        return year_match.group(0) if year_match else ''
    
    def _find_technologies_in_text(self, text: str) -> List[str]:
        """Trouve les technologies mentionnées dans un texte"""
        text_lower = text.lower()
        technologies = []
        
        for category, keywords in self.competences_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    technologies.append(keyword.capitalize())
        
        return list(set(technologies))[:5]
    
    def _find_company_name(self, text: str) -> str:
        """Trouve le nom d'une entreprise dans le texte"""
        # Recherche de patterns communs
        patterns = [
            r'chez\s+([A-Z][A-Za-z0-9\s]+)',
            r'@\s*([A-Z][A-Za-z0-9\s]+)',
            r'pour\s+([A-Z][A-Za-z0-9\s]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                company = match.group(1).strip()
                # Nettoyer le nom
                company = re.sub(r'\s+(depuis|du|au|à).*', '', company)
                return company[:50]
        
        return 'Non spécifié'
    
    def _calculate_duration(self, text: str) -> int:
        """Calcule la durée d'une expérience en mois"""
        # Recherche de patterns de durée
        patterns = [
            r'(\d+)\s+ans?',
            r'(\d+)\s+mois',
            r'(19|20)\d{2}\s*-\s*(19|20)\d{2}',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if 'an' in pattern:
                    return int(match.group(1)) * 12
                elif 'mois' in pattern:
                    return int(match.group(1))
                else:  # années
                    try:
                        start = int(text[match.start():match.start()+4])
                        end = int(text[match.end()-4:match.end()])
                        return (end - start) * 12
                    except:
                        pass
        
        return 12  # Valeur par défaut
    
    def _estimate_skill_level(self, skill: str, text: str) -> str:
        """Estime le niveau d'une compétence"""
        text_lower = text.lower()
        skill_context = text_lower[max(0, text_lower.find(skill)-50):
                                   min(len(text_lower), text_lower.find(skill)+50)]
        
        if any(word in skill_context for word in ['expert', 'avancé', 'senior', 'maitre']):
            return 'avance'
        elif any(word in skill_context for word in ['intermédiaire', 'moyen', 'confirme']):
            return 'intermediaire'
        else:
            return 'debutant'
    
    def _calculate_confidence(self, infos: Dict, formations: List, 
                            experiences: List, competences: List) -> float:
        """Calcule le score de confiance du parsing"""
        score = 0.0
        
        if infos.get('email'):
            score += 0.2
        if infos.get('nom') and infos.get('prenom'):
            score += 0.2
        if formations:
            score += 0.2
        if experiences:
            score += 0.2
        if competences:
            score += 0.2
        
        return round(score, 2)
