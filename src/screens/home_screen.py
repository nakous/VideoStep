"""
Écran 0 - Accueil
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QFileDialog, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont

from ..utils.constants import COLORS, WINDOW_TITLE


class HomeScreen(QWidget):
    """Écran d'accueil avec choix Charger/Nouveau projet"""
    
    # Signaux
    new_project_clicked = Signal()
    load_project_clicked = Signal(str)  # chemin du projet
    
    def __init__(self):
        super().__init__()
        self._setup_ui()
        self._apply_styles()
    
    def _setup_ui(self):
        """Configure l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(30)
        
        # Spacer haut
        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        
        # Titre
        title = QLabel("🎬 Enregistreur d'écran intelligent")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Sous-titre
        subtitle = QLabel("Créez des tutoriels vidéo avec capture automatique des actions")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)
        
        # Spacer
        layout.addSpacerItem(QSpacerItem(20, 60, QSizePolicy.Minimum, QSizePolicy.Fixed))
        
        # Conteneur des boutons
        btn_container = QHBoxLayout()
        btn_container.setSpacing(40)
        
        # Spacer gauche
        btn_container.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        # Bouton Charger projet
        self.btn_load = QPushButton("📂 Charger un projet")
        self.btn_load.setObjectName("btnLoad")
        self.btn_load.setMinimumSize(250, 80)
        self.btn_load.setFont(QFont("Segoe UI", 14))
        self.btn_load.clicked.connect(self._on_load_clicked)
        btn_container.addWidget(self.btn_load)
        
        # Bouton Nouveau projet
        self.btn_new = QPushButton("➕ Nouveau projet")
        self.btn_new.setObjectName("btnNew")
        self.btn_new.setMinimumSize(250, 80)
        self.btn_new.setFont(QFont("Segoe UI", 14))
        self.btn_new.clicked.connect(self._on_new_clicked)
        btn_container.addWidget(self.btn_new)
        
        # Spacer droit
        btn_container.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        layout.addLayout(btn_container)
        
        # Spacer bas
        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        
        # Version
        version = QLabel("v1.0.0")
        version.setAlignment(Qt.AlignCenter)
        version.setObjectName("version")
        layout.addWidget(version)
    
    def _apply_styles(self):
        """Applique les styles CSS"""
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['background']};
            }}
            
            #title {{
                color: {COLORS['text']};
            }}
            
            #subtitle {{
                color: {COLORS['text_secondary']};
            }}
            
            #version {{
                color: {COLORS['text_secondary']};
                font-size: 10px;
            }}
            
            QPushButton {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                border: 2px solid {COLORS['secondary']};
                border-radius: 10px;
                padding: 15px 30px;
            }}
            
            QPushButton:hover {{
                background-color: {COLORS['secondary']};
                border-color: {COLORS['primary']};
            }}
            
            QPushButton:pressed {{
                background-color: {COLORS['primary']};
            }}
            
            #btnNew {{
                border-color: {COLORS['primary']};
            }}
            
            #btnNew:hover {{
                background-color: {COLORS['primary']};
            }}
        """)
    
    def _on_load_clicked(self):
        """Ouvre le dialogue de sélection de projet"""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Sélectionner un dossier de projet",
            "",
            QFileDialog.ShowDirsOnly
        )
        
        if folder:
            self.load_project_clicked.emit(folder)
    
    def _on_new_clicked(self):
        """Émet le signal pour créer un nouveau projet"""
        self.new_project_clicked.emit()
