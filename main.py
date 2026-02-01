"""
Enregistreur d'écran intelligent avec Python
Point d'entrée de l'application
"""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from src.utils.constants import WINDOW_TITLE, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, COLORS
from src.core.project_manager import ProjectManager
from src.screens.home_screen import HomeScreen
from src.screens.recording_screen import RecordingScreen
from src.screens.editor_screen import EditorScreen


class MainWindow(QMainWindow):
    """Fenêtre principale de l'application"""
    
    def __init__(self):
        super().__init__()
        
        self.project_manager = ProjectManager()
        
        self._setup_window()
        self._setup_screens()
        self._connect_signals()
    
    def _setup_window(self):
        """Configure la fenêtre principale"""
        self.setWindowTitle(WINDOW_TITLE)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        
        # Style de la fenêtre
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {COLORS['background']};
            }}
        """)
    
    def _setup_screens(self):
        """Configure les écrans"""
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Écran 0 - Accueil
        self.home_screen = HomeScreen()
        self.stack.addWidget(self.home_screen)
        
        # Écran 1 - Enregistrement
        self.recording_screen = RecordingScreen(self.project_manager)
        self.stack.addWidget(self.recording_screen)
        
        # Écran 2 - Édition
        self.editor_screen = EditorScreen(self.project_manager)
        self.stack.addWidget(self.editor_screen)
        
        # Afficher l'accueil par défaut
        self.stack.setCurrentIndex(0)
    
    def _connect_signals(self):
        """Connecte les signaux entre écrans"""
        # Écran Accueil
        self.home_screen.new_project_clicked.connect(self._show_recording_screen)
        self.home_screen.load_project_clicked.connect(self._load_project)
        
        # Écran Enregistrement
        self.recording_screen.back_clicked.connect(self._show_home_screen)
        self.recording_screen.recording_finished.connect(self._show_editor_screen)
        
        # Écran Édition
        self.editor_screen.back_clicked.connect(self._show_home_screen)
    
    def _show_home_screen(self):
        """Affiche l'écran d'accueil"""
        self.recording_screen.reset()
        self.stack.setCurrentIndex(0)
    
    def _show_recording_screen(self):
        """Affiche l'écran d'enregistrement"""
        self.recording_screen.reset()
        self.stack.setCurrentIndex(1)
    
    def _show_editor_screen(self):
        """Affiche l'écran d'édition"""
        self.editor_screen.load_project()
        self.stack.setCurrentIndex(2)
    
    def _load_project(self, path: str):
        """Charge un projet existant"""
        project = self.project_manager.load_project(path)
        
        if project:
            self._show_editor_screen()
        else:
            QMessageBox.warning(
                self,
                "Erreur",
                "Impossible de charger le projet.\nAssurez-vous que le dossier contient un fichier project.json valide."
            )


def main():
    """Point d'entrée principal"""
    # Activer le High DPI
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Créer et afficher la fenêtre
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
