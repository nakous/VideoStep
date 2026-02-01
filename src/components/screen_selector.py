"""
Composant de sélection d'écran avec miniatures
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QFrame, QSizePolicy
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QPixmap, QImage, QFont

import mss

from ..utils.constants import COLORS


class ScreenThumbnail(QFrame):
    """Miniature cliquable d'un écran"""
    
    clicked = Signal(int)  # monitor_index
    
    def __init__(self, monitor_index: int, monitor_info: dict, thumbnail: QPixmap):
        super().__init__()
        self.monitor_index = monitor_index
        self.monitor_info = monitor_info
        self.is_selected = False
        
        self._setup_ui(thumbnail)
        self.setCursor(Qt.PointingHandCursor)
    
    def _setup_ui(self, thumbnail: QPixmap):
        """Configure l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(5)
        
        # Miniature
        self.thumbnail_label = QLabel()
        scaled_thumbnail = thumbnail.scaled(
            160, 90,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.thumbnail_label.setPixmap(scaled_thumbnail)
        self.thumbnail_label.setAlignment(Qt.AlignCenter)
        self.thumbnail_label.setFixedSize(160, 90)
        layout.addWidget(self.thumbnail_label)
        
        # Nom de l'écran
        width = self.monitor_info['width']
        height = self.monitor_info['height']
        
        if self.monitor_index == 1:
            name = f"🖥️ Écran Principal"
        else:
            name = f"🖥️ Écran {self.monitor_index}"
        
        self.name_label = QLabel(name)
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        layout.addWidget(self.name_label)
        
        # Résolution
        self.resolution_label = QLabel(f"{width} × {height}")
        self.resolution_label.setAlignment(Qt.AlignCenter)
        self.resolution_label.setObjectName("resolutionLabel")
        layout.addWidget(self.resolution_label)
        
        self._update_style()
    
    def _update_style(self):
        """Met à jour le style selon la sélection"""
        if self.is_selected:
            self.setStyleSheet(f"""
                ScreenThumbnail {{
                    background-color: {COLORS['surface']};
                    border: 3px solid {COLORS['primary']};
                    border-radius: 10px;
                }}
                #resolutionLabel {{
                    color: {COLORS['text_secondary']};
                    font-size: 11px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                ScreenThumbnail {{
                    background-color: {COLORS['surface']};
                    border: 2px solid {COLORS['secondary']};
                    border-radius: 10px;
                }}
                ScreenThumbnail:hover {{
                    border-color: {COLORS['primary']};
                }}
                #resolutionLabel {{
                    color: {COLORS['text_secondary']};
                    font-size: 11px;
                }}
            """)
    
    def set_selected(self, selected: bool):
        """Définit l'état de sélection"""
        self.is_selected = selected
        self._update_style()
    
    def mousePressEvent(self, event):
        """Gère le clic"""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.monitor_index)


class ScreenSelector(QWidget):
    """Widget de sélection d'écran avec miniatures"""
    
    screen_selected = Signal(int, dict)  # monitor_index, monitor_info
    
    def __init__(self):
        super().__init__()
        self.monitors = []
        self.thumbnails = []
        self.selected_index = 1  # Écran principal par défaut
        
        self._setup_ui()
        self._detect_screens()
    
    def _setup_ui(self):
        """Configure l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # Titre
        title = QLabel("🖥️ Sélectionnez l'écran à enregistrer :")
        title.setObjectName("formLabel")
        layout.addWidget(title)
        
        # Conteneur pour les miniatures
        self.thumbnails_container = QWidget()
        self.thumbnails_layout = QHBoxLayout(self.thumbnails_container)
        self.thumbnails_layout.setContentsMargins(0, 0, 0, 0)
        self.thumbnails_layout.setSpacing(15)
        self.thumbnails_layout.setAlignment(Qt.AlignLeft)
        
        layout.addWidget(self.thumbnails_container)
        
        # Définir une hauteur minimum pour tout le sélecteur
        self.setMinimumHeight(180)
    
    def _detect_screens(self):
        """Détecte tous les écrans disponibles et capture les miniatures"""
        try:
            with mss.mss() as sct:
                # monitors[0] est l'écran virtuel (tous les écrans combinés)
                # monitors[1], [2], etc. sont les écrans individuels
                self.monitors = list(sct.monitors[1:])  # Exclure l'écran virtuel
                
                print(f"Écrans détectés: {len(self.monitors)}")
                for idx, mon in enumerate(self.monitors):
                    print(f"  Écran {idx + 1}: {mon}")
                
                for i, monitor in enumerate(self.monitors, start=1):
                    # Capturer une miniature de l'écran
                    screenshot = sct.grab(monitor)
                    
                    # Convertir en QPixmap via les bytes raw BGRA
                    img_bytes = screenshot.rgb  # RGB bytes
                    width = screenshot.width
                    height = screenshot.height
                    
                    qimage = QImage(
                        img_bytes,
                        width, height,
                        width * 3,
                        QImage.Format_RGB888
                    ).copy()  # .copy() pour éviter les problèmes de mémoire
                    
                    pixmap = QPixmap.fromImage(qimage)
                    
                    # Créer la miniature
                    thumbnail = ScreenThumbnail(i, monitor, pixmap)
                    thumbnail.clicked.connect(self._on_thumbnail_clicked)
                    
                    self.thumbnails_layout.addWidget(thumbnail)
                    self.thumbnails.append(thumbnail)
                
                # Sélectionner le premier écran par défaut
                if self.thumbnails:
                    self.thumbnails[0].set_selected(True)
                    
        except Exception as e:
            import traceback
            print(f"Erreur détection écrans: {e}")
            traceback.print_exc()
            # Créer un écran par défaut en cas d'erreur
            self._create_default_screen()
    
    def _create_default_screen(self):
        """Crée une entrée par défaut si la détection échoue"""
        default_monitor = {
            'left': 0, 'top': 0,
            'width': 1920, 'height': 1080
        }
        self.monitors = [default_monitor]
        
        # Créer une miniature placeholder
        placeholder = QPixmap(200, 120)
        placeholder.fill(Qt.darkGray)
        
        thumbnail = ScreenThumbnail(1, default_monitor, placeholder)
        thumbnail.clicked.connect(self._on_thumbnail_clicked)
        thumbnail.set_selected(True)
        
        self.thumbnails_layout.addWidget(thumbnail)
        self.thumbnails.append(thumbnail)
    
    def _on_thumbnail_clicked(self, monitor_index: int):
        """Callback quand une miniature est cliquée"""
        self.selected_index = monitor_index
        
        # Mettre à jour la sélection visuelle
        for thumb in self.thumbnails:
            thumb.set_selected(thumb.monitor_index == monitor_index)
        
        # Émettre le signal avec les infos du moniteur
        if 0 < monitor_index <= len(self.monitors):
            monitor_info = self.monitors[monitor_index - 1]
            self.screen_selected.emit(monitor_index, monitor_info)
    
    def get_selected_monitor(self) -> tuple:
        """Retourne l'index et les infos du moniteur sélectionné"""
        if 0 < self.selected_index <= len(self.monitors):
            return self.selected_index, self.monitors[self.selected_index - 1]
        return 1, self.monitors[0] if self.monitors else {'left': 0, 'top': 0, 'width': 1920, 'height': 1080}
    
    def refresh_screens(self):
        """Rafraîchit la liste des écrans"""
        # Nettoyer les miniatures existantes
        for thumb in self.thumbnails:
            thumb.deleteLater()
        self.thumbnails.clear()
        self.monitors.clear()
        
        # Re-détecter les écrans
        self._detect_screens()
    
    def has_multiple_screens(self) -> bool:
        """Retourne True s'il y a plusieurs écrans"""
        return len(self.monitors) > 1
