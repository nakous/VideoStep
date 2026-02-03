"""
Écran 0 - Accueil avec menu header
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QFileDialog, QSpacerItem, QSizePolicy, QFrame
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont

from ..utils.constants import COLORS, WINDOW_TITLE
from ..components.settings_dialog import SettingsDialog


class HomeScreen(QWidget):
    """Écran d'accueil avec menu header et choix Charger/Nouveau projet"""
    
    # Signaux
    new_project_clicked = Signal()
    load_project_clicked = Signal(str)  # chemin du projet
    
    def __init__(self):
        super().__init__()
        self._setup_ui()
        self._apply_styles()
    
    def _setup_ui(self):
        """Configure l'interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ===== MENU HEADER =====
        header = QFrame()
        header.setObjectName("menuHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 10, 20, 10)
        header_layout.setSpacing(15)
        
        # Logo/Titre app
        app_title = QLabel("🎬 VideoStep")
        app_title.setObjectName("appTitle")
        app_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        header_layout.addWidget(app_title)
        
        # Séparateur
        header_layout.addSpacing(20)
        
        # Bouton Nouveau
        self.btn_menu_new = QPushButton("📄 Nouveau")
        self.btn_menu_new.setObjectName("menuBtn")
        self.btn_menu_new.clicked.connect(self._on_new_clicked)
        header_layout.addWidget(self.btn_menu_new)
        
        # Bouton Ouvrir
        self.btn_menu_open = QPushButton("📂 Ouvrir")
        self.btn_menu_open.setObjectName("menuBtn")
        self.btn_menu_open.clicked.connect(self._on_load_clicked)
        header_layout.addWidget(self.btn_menu_open)
        
        header_layout.addStretch()
        
        # Bouton Settings
        self.btn_settings = QPushButton("⚙️ Paramètres")
        self.btn_settings.setObjectName("menuBtn")
        self.btn_settings.clicked.connect(self._on_settings_clicked)
        header_layout.addWidget(self.btn_settings)
        
        main_layout.addWidget(header)
        
        # ===== CONTENU PRINCIPAL =====
        content = QWidget()
        layout = QVBoxLayout(content)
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
        
        main_layout.addWidget(content)
    
    def _apply_styles(self):
        """Applique les styles CSS"""
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['background']};
            }}
            
            #menuHeader {{
                background-color: {COLORS['surface']};
                border-bottom: 1px solid {COLORS['secondary']};
            }}
            
            #appTitle {{
                color: {COLORS['text']};
            }}
            
            #menuBtn {{
                background-color: transparent;
                color: {COLORS['text_secondary']};
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
                font-size: 12px;
            }}
            
            #menuBtn:hover {{
                background-color: {COLORS['secondary']};
                color: {COLORS['text']};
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
    
    def _on_settings_clicked(self):
        """Ouvre le dialog des paramètres"""
        dialog = SettingsDialog(self)
        dialog.exec_()
    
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
