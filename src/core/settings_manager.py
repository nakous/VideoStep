"""
Gestionnaire des paramètres de l'application
Stockage local en JSON avec chargement automatique
"""

import os
import json
from typing import Any, Optional


class SettingsManager:
    """Singleton pour gérer les paramètres de l'application"""
    
    _instance = None
    _settings = None
    _settings_path = None
    
    # Valeurs par défaut
    DEFAULT_SETTINGS = {
        "general": {
            "language": "fr",
            "theme": "dark",
            "capture_duration": 2.0
        },
        "ai": {
            "openai_api_key": "",
            "model": "gpt-5"
        },
        "export": {
            "format": "mp4",
            "resolution": "1080p",
            "fps": 30,
            "codec": "h264"
        }
    }
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialise le gestionnaire"""
        # Chemin du fichier settings dans le dossier de l'app
        app_data = os.path.join(os.path.expanduser("~"), "Videos", "VideoStep")
        os.makedirs(app_data, exist_ok=True)
        
        self._settings_path = os.path.join(app_data, "settings.json")
        self._load_settings()
    
    def _load_settings(self):
        """Charge les paramètres depuis le fichier JSON"""
        if os.path.exists(self._settings_path):
            try:
                with open(self._settings_path, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Fusionner avec les valeurs par défaut (pour les nouvelles clés)
                    self._settings = self._merge_settings(self.DEFAULT_SETTINGS.copy(), loaded)
                    print(f"[Settings] Chargé depuis {self._settings_path}")
            except Exception as e:
                print(f"[Settings] Erreur chargement: {e}")
                self._settings = self.DEFAULT_SETTINGS.copy()
        else:
            self._settings = self.DEFAULT_SETTINGS.copy()
            self._save_settings()
            print(f"[Settings] Créé avec valeurs par défaut")
    
    def _merge_settings(self, default: dict, loaded: dict) -> dict:
        """Fusionne les settings chargés avec les valeurs par défaut"""
        result = default.copy()
        for key, value in loaded.items():
            if key in result:
                if isinstance(value, dict) and isinstance(result[key], dict):
                    result[key] = self._merge_settings(result[key], value)
                else:
                    result[key] = value
        return result
    
    def _save_settings(self):
        """Sauvegarde les paramètres dans le fichier JSON"""
        try:
            with open(self._settings_path, 'w', encoding='utf-8') as f:
                json.dump(self._settings, f, indent=2, ensure_ascii=False)
            print(f"[Settings] Sauvegardé dans {self._settings_path}")
            return True
        except Exception as e:
            print(f"[Settings] Erreur sauvegarde: {e}")
            return False
    
    # === Méthodes publiques ===
    
    def get(self, category: str, key: str, default: Any = None) -> Any:
        """Récupère une valeur de paramètre"""
        try:
            return self._settings.get(category, {}).get(key, default)
        except:
            return default
    
    def set(self, category: str, key: str, value: Any) -> bool:
        """Définit une valeur de paramètre"""
        if category not in self._settings:
            self._settings[category] = {}
        self._settings[category][key] = value
        return self._save_settings()
    
    def get_category(self, category: str) -> dict:
        """Récupère toute une catégorie de paramètres"""
        return self._settings.get(category, {}).copy()
    
    def set_category(self, category: str, values: dict) -> bool:
        """Définit toute une catégorie de paramètres"""
        self._settings[category] = values
        return self._save_settings()
    
    def get_all(self) -> dict:
        """Récupère tous les paramètres"""
        return self._settings.copy()
    
    def reset_to_defaults(self) -> bool:
        """Réinitialise tous les paramètres aux valeurs par défaut"""
        self._settings = self.DEFAULT_SETTINGS.copy()
        return self._save_settings()
    
    # === Raccourcis pratiques ===
    
    @property
    def openai_api_key(self) -> str:
        return self.get("ai", "openai_api_key", "")
    
    @openai_api_key.setter
    def openai_api_key(self, value: str):
        self.set("ai", "openai_api_key", value)
    
    @property
    def capture_duration(self) -> float:
        return self.get("general", "capture_duration", 2.0)
    
    @capture_duration.setter
    def capture_duration(self, value: float):
        self.set("general", "capture_duration", value)


# Instance globale
settings = SettingsManager()
