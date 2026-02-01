"""
Gestionnaire de projet - Sauvegarde et chargement des projets
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class MediaElement:
    """Représente un élément média (vidéo ou capture)"""
    id: int
    type: str  # "video" ou "capture"
    filename: str
    duration: float  # en secondes
    action: str = ""  # description de l'action (clic, raccourci)
    action_position: tuple = None  # (x, y) pour les clics
    description: str = ""  # text_xxx saisi par l'utilisateur
    timestamp: float = 0.0  # moment dans la timeline
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "filename": self.filename,
            "duration": self.duration,
            "action": self.action,
            "action_position": self.action_position,
            "description": self.description,
            "timestamp": self.timestamp
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "MediaElement":
        return cls(
            id=data["id"],
            type=data["type"],
            filename=data["filename"],
            duration=data["duration"],
            action=data.get("action", ""),
            action_position=tuple(data["action_position"]) if data.get("action_position") else None,
            description=data.get("description", ""),
            timestamp=data.get("timestamp", 0.0)
        )


@dataclass
class Project:
    """Représente un projet complet"""
    name: str
    path: str
    created_at: str = ""
    modified_at: str = ""
    total_duration: float = 0.0
    elements: List[MediaElement] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        self.modified_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "path": self.path,
            "created_at": self.created_at,
            "modified_at": self.modified_at,
            "total_duration": self.total_duration,
            "elements": [e.to_dict() for e in self.elements]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        project = cls(
            name=data["name"],
            path=data["path"],
            created_at=data.get("created_at", ""),
            modified_at=data.get("modified_at", "")
        )
        project.total_duration = data.get("total_duration", 0.0)
        project.elements = [MediaElement.from_dict(e) for e in data.get("elements", [])]
        return project
    
    def add_element(self, element: MediaElement):
        """Ajoute un élément et recalcule la durée totale"""
        self.elements.append(element)
        self.recalculate_timeline()
    
    def remove_element(self, element_id: int):
        """Supprime un élément par son ID"""
        self.elements = [e for e in self.elements if e.id != element_id]
        self.recalculate_timeline()
    
    def reorder_elements(self, new_order: List[int]):
        """Réordonne les éléments selon une nouvelle liste d'IDs"""
        element_map = {e.id: e for e in self.elements}
        self.elements = [element_map[id] for id in new_order if id in element_map]
        self.recalculate_timeline()
    
    def recalculate_timeline(self):
        """Recalcule les timestamps et la durée totale"""
        current_time = 0.0
        for element in self.elements:
            element.timestamp = current_time
            current_time += element.duration
        self.total_duration = current_time
        self.modified_at = datetime.now().isoformat()


class ProjectManager:
    """Gestionnaire pour sauvegarder et charger les projets"""
    
    def __init__(self):
        self.current_project: Optional[Project] = None
    
    def create_project(self, name: str, path: str) -> Project:
        """Crée un nouveau projet"""
        # Créer le dossier du projet
        project_path = os.path.join(path, name)
        os.makedirs(project_path, exist_ok=True)
        
        self.current_project = Project(name=name, path=project_path)
        self.save_project()
        return self.current_project
    
    def save_project(self) -> bool:
        """Sauvegarde le projet actuel"""
        if not self.current_project:
            return False
        
        project_file = os.path.join(self.current_project.path, "project.json")
        try:
            with open(project_file, "w", encoding="utf-8") as f:
                json.dump(self.current_project.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Erreur de sauvegarde: {e}")
            return False
    
    def load_project(self, project_path: str) -> Optional[Project]:
        """Charge un projet depuis un dossier"""
        project_file = os.path.join(project_path, "project.json")
        
        if not os.path.exists(project_file):
            return None
        
        try:
            with open(project_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.current_project = Project.from_dict(data)
            return self.current_project
        except Exception as e:
            print(f"Erreur de chargement: {e}")
            return None
    
    def get_next_sequence_number(self) -> int:
        """Retourne le prochain numéro de séquence disponible"""
        if not self.current_project or not self.current_project.elements:
            return 1
        return max(e.id for e in self.current_project.elements) + 1
    
    def get_video_path(self, sequence_number: int) -> str:
        """Retourne le chemin complet pour une vidéo"""
        filename = f"video_{sequence_number:03d}.mp4"
        return os.path.join(self.current_project.path, filename)
    
    def get_capture_path(self, sequence_number: int) -> str:
        """Retourne le chemin complet pour une capture"""
        filename = f"capture_{sequence_number:03d}.png"
        return os.path.join(self.current_project.path, filename)
