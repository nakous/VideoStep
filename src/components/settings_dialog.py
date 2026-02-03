"""
Dialog des paramètres de l'application
Fenêtre modale avec tabs: Général, AI, Export
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QLineEdit, QPushButton, QComboBox, QSpinBox,
    QDoubleSpinBox, QFormLayout, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ..core.settings_manager import settings
from ..utils.constants import COLORS


class SettingsDialog(QDialog):
    """Dialog des paramètres avec tabs"""
    
    settings_changed = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Paramètres")
        self.setMinimumSize(500, 400)
        self.setModal(True)
        
        self._setup_ui()
        self._apply_styles()
        self._load_current_settings()
    
    def _setup_ui(self):
        """Configure l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setObjectName("settingsHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 15, 20, 15)
        
        title = QLabel("⚙️ Paramètres")
        title.setObjectName("settingsTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        layout.addWidget(header)
        
        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setObjectName("settingsTabs")
        
        # Tab Général
        self.tab_general = self._create_general_tab()
        self.tabs.addTab(self.tab_general, "🏠 Général")
        
        # Tab AI
        self.tab_ai = self._create_ai_tab()
        self.tabs.addTab(self.tab_ai, "🤖 AI")
        
        # Tab Export
        self.tab_export = self._create_export_tab()
        self.tabs.addTab(self.tab_export, "📹 Export")
        
        layout.addWidget(self.tabs)
        
        # Boutons footer
        footer = QFrame()
        footer.setObjectName("settingsFooter")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(20, 15, 20, 15)
        
        self.btn_reset = QPushButton("🔄 Réinitialiser")
        self.btn_reset.setObjectName("btnSecondary")
        self.btn_reset.clicked.connect(self._on_reset)
        footer_layout.addWidget(self.btn_reset)
        
        footer_layout.addStretch()
        
        self.btn_cancel = QPushButton("Annuler")
        self.btn_cancel.setObjectName("btnSecondary")
        self.btn_cancel.clicked.connect(self.reject)
        footer_layout.addWidget(self.btn_cancel)
        
        self.btn_save = QPushButton("💾 Sauvegarder")
        self.btn_save.setObjectName("btnPrimary")
        self.btn_save.clicked.connect(self._on_save)
        footer_layout.addWidget(self.btn_save)
        
        layout.addWidget(footer)
    
    def _create_general_tab(self) -> QWidget:
        """Crée le tab Général"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Info
        info_label = QLabel("Les paramètres généraux seront disponibles dans une future version.")
        info_label.setObjectName("infoLabel")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # Durée capture (pour l'instant on le met ici)
        form = QFormLayout()
        form.setSpacing(15)
        
        self.capture_duration_spin = QDoubleSpinBox()
        self.capture_duration_spin.setRange(0.5, 10.0)
        self.capture_duration_spin.setSingleStep(0.5)
        self.capture_duration_spin.setSuffix(" secondes")
        self.capture_duration_spin.setToolTip("Durée d'affichage des captures d'écran dans la vidéo finale")
        form.addRow("Durée des captures:", self.capture_duration_spin)
        
        layout.addLayout(form)
        layout.addStretch()
        
        return tab
    
    def _create_ai_tab(self) -> QWidget:
        """Crée le tab AI"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Description
        desc = QLabel(
            "Configurez votre clé API OpenAI pour activer les fonctionnalités d'intelligence artificielle.\n"
            "La clé est stockée localement sur votre machine."
        )
        desc.setObjectName("infoLabel")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        # Formulaire
        form = QFormLayout()
        form.setSpacing(15)
        
        # API Key avec masquage
        api_key_layout = QHBoxLayout()
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("sk-...")
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setMinimumWidth(300)
        api_key_layout.addWidget(self.api_key_input)
        
        self.btn_toggle_key = QPushButton("Voir")
        self.btn_toggle_key.setFixedSize(50, 35)
        self.btn_toggle_key.setCheckable(True)
        self.btn_toggle_key.setObjectName("btnToggleKey")
        self.btn_toggle_key.setToolTip("Afficher/Masquer la clé")
        self.btn_toggle_key.clicked.connect(self._toggle_api_key_visibility)
        api_key_layout.addWidget(self.btn_toggle_key)
        
        form.addRow("API Key OpenAI:", api_key_layout)
        
        # Modèle
        self.model_combo = QComboBox()
        self.model_combo.addItems(["gpt-5", "gpt-5-turbo", "gpt-4o", "gpt-4-turbo", "gpt-4"])
        form.addRow("Modèle:", self.model_combo)
        
        layout.addLayout(form)
        
        # Bouton test
        test_layout = QHBoxLayout()
        self.btn_test_api = QPushButton("🔗 Tester la connexion")
        self.btn_test_api.setObjectName("btnSecondary")
        self.btn_test_api.clicked.connect(self._test_api_connection)
        test_layout.addWidget(self.btn_test_api)
        test_layout.addStretch()
        layout.addLayout(test_layout)
        
        layout.addStretch()
        
        return tab
    
    def _create_export_tab(self) -> QWidget:
        """Crée le tab Export"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Info
        info_label = QLabel("Les paramètres d'export seront disponibles dans une future version.")
        info_label.setObjectName("infoLabel")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # Paramètres basiques
        form = QFormLayout()
        form.setSpacing(15)
        
        self.export_format_combo = QComboBox()
        self.export_format_combo.addItems(["mp4", "webm", "avi"])
        form.addRow("Format:", self.export_format_combo)
        
        self.export_fps_spin = QSpinBox()
        self.export_fps_spin.setRange(15, 60)
        self.export_fps_spin.setSuffix(" fps")
        form.addRow("Images par seconde:", self.export_fps_spin)
        
        layout.addLayout(form)
        layout.addStretch()
        
        return tab
    
    def _apply_styles(self):
        """Applique les styles"""
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            
            #settingsHeader {{
                background-color: {COLORS['surface']};
                border-bottom: 1px solid {COLORS['secondary']};
            }}
            
            #settingsTitle {{
                font-size: 18px;
                font-weight: bold;
                color: {COLORS['text']};
            }}
            
            #settingsFooter {{
                background-color: {COLORS['surface']};
                border-top: 1px solid {COLORS['secondary']};
            }}
            
            #settingsTabs {{
                background-color: {COLORS['background']};
            }}
            
            #settingsTabs::pane {{
                border: none;
                background-color: {COLORS['background']};
            }}
            
            #settingsTabs::tab-bar {{
                alignment: left;
            }}
            
            QTabBar::tab {{
                background-color: {COLORS['surface']};
                color: {COLORS['text_secondary']};
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }}
            
            QTabBar::tab:selected {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            
            QTabBar::tab:hover {{
                background-color: {COLORS['secondary']};
            }}
            
            #infoLabel {{
                color: {COLORS['text_secondary']};
                font-size: 12px;
                padding: 10px;
                background-color: {COLORS['surface']};
                border-radius: 5px;
            }}
            
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
                padding: 8px;
                font-size: 13px;
            }}
            
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
                border-color: {COLORS['primary']};
            }}
            
            QComboBox::drop-down {{
                border: none;
                padding-right: 10px;
            }}
            
            QComboBox QAbstractItemView {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                selection-background-color: {COLORS['primary']};
            }}
            
            QLabel {{
                color: {COLORS['text']};
            }}
            
            #btnPrimary {{
                background-color: {COLORS['primary']};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-weight: bold;
            }}
            
            #btnPrimary:hover {{
                background-color: {COLORS['primary_dark']};
            }}
            
            #btnSecondary {{
                background-color: {COLORS['secondary']};
                color: {COLORS['text']};
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
            }}
            
            #btnSecondary:hover {{
                background-color: {COLORS['surface']};
            }}
            
            #btnToggleKey {{
                background-color: {COLORS['secondary']};
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
                font-size: 16px;
            }}
            
            #btnToggleKey:hover {{
                background-color: {COLORS['surface']};
                border-color: {COLORS['primary']};
            }}
            
            #btnToggleKey:checked {{
                background-color: {COLORS['primary']};
                border-color: {COLORS['primary']};
            }}
        """)
    
    def _load_current_settings(self):
        """Charge les valeurs actuelles dans les champs"""
        # Général
        self.capture_duration_spin.setValue(settings.get("general", "capture_duration", 2.0))
        
        # AI
        self.api_key_input.setText(settings.get("ai", "openai_api_key", ""))
        model = settings.get("ai", "model", "gpt-4")
        index = self.model_combo.findText(model)
        if index >= 0:
            self.model_combo.setCurrentIndex(index)
        
        # Export
        format_ = settings.get("export", "format", "mp4")
        index = self.export_format_combo.findText(format_)
        if index >= 0:
            self.export_format_combo.setCurrentIndex(index)
        self.export_fps_spin.setValue(settings.get("export", "fps", 30))
    
    def _toggle_api_key_visibility(self):
        """Bascule la visibilité de la clé API"""
        if self.btn_toggle_key.isChecked():
            self.api_key_input.setEchoMode(QLineEdit.Normal)
            self.btn_toggle_key.setText("Cacher")
        else:
            self.api_key_input.setEchoMode(QLineEdit.Password)
            self.btn_toggle_key.setText("Voir")
    
    def _test_api_connection(self):
        """Teste la connexion à l'API OpenAI"""
        api_key = self.api_key_input.text().strip()
        
        if not api_key:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer une clé API")
            return
        
        if not api_key.startswith("sk-"):
            QMessageBox.warning(self, "Erreur", "La clé API doit commencer par 'sk-'")
            return
        
        # Test basique (vérifier le format)
        # TODO: Faire un vrai appel API pour tester
        QMessageBox.information(
            self, 
            "Test API", 
            "La clé API semble valide (format correct).\n\n"
            "Un test de connexion réel sera implémenté prochainement."
        )
    
    def _on_save(self):
        """Sauvegarde les paramètres"""
        # Général
        settings.set("general", "capture_duration", self.capture_duration_spin.value())
        
        # AI
        settings.set("ai", "openai_api_key", self.api_key_input.text().strip())
        settings.set("ai", "model", self.model_combo.currentText())
        
        # Export
        settings.set("export", "format", self.export_format_combo.currentText())
        settings.set("export", "fps", self.export_fps_spin.value())
        
        self.settings_changed.emit()
        QMessageBox.information(self, "Succès", "Paramètres sauvegardés!")
        self.accept()
    
    def _on_reset(self):
        """Réinitialise les paramètres"""
        reply = QMessageBox.question(
            self,
            "Réinitialiser",
            "Voulez-vous vraiment réinitialiser tous les paramètres aux valeurs par défaut?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            settings.reset_to_defaults()
            self._load_current_settings()
            QMessageBox.information(self, "Succès", "Paramètres réinitialisés!")
