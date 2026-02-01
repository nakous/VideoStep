"""
Composant Timeline personnalisé - Version 2
Avec miniatures, lignes séparées et édition indépendante
"""

from PySide6.QtWidgets import (
    QWidget, QScrollArea, QHBoxLayout, QVBoxLayout, QLabel,
    QMenu, QSizePolicy, QFrame
)
from PySide6.QtCore import Signal, Qt, QMimeData, QPoint, QTimer
from PySide6.QtGui import QPainter, QColor, QFont, QDrag, QPen, QBrush, QPixmap, QImage

import os
import cv2

from ..utils.constants import COLORS, CAPTURE_DURATION, ZOOM_DEFAULT, ZOOM_MIN, ZOOM_MAX
from ..core.project_manager import MediaElement


class MediaTimelineItem(QWidget):
    """Élément média (vidéo/image) avec miniature"""
    
    clicked = Signal(object, str)  # MediaElement, row_type ("media", "action", "description")
    context_menu_requested = Signal(object, QPoint, str)
    drag_started = Signal(object)
    
    def __init__(self, element: MediaElement, project_path: str, pixels_per_second: float = 50):
        super().__init__()
        self.element = element
        self.project_path = project_path
        self.pixels_per_second = pixels_per_second
        self.is_selected = False
        self.drag_start_pos = None
        self.thumbnail = None
        
        self._setup_ui()
        self._load_thumbnail()
        self.setAcceptDrops(True)
    
    def _setup_ui(self):
        """Configure l'interface"""
        width = int(self.element.duration * self.pixels_per_second)
        width = max(width, 60)
        
        self.setFixedWidth(width)
        self.setFixedHeight(50)
        self.setCursor(Qt.PointingHandCursor)
        
        tooltip = f"{self.element.filename}\nDurée: {self.element.duration:.1f}s"
        if self.element.type == "capture":
            tooltip += f"\nAction: {self.element.action}"
        self.setToolTip(tooltip)
    
    def _load_thumbnail(self):
        """Charge la miniature"""
        file_path = os.path.join(self.project_path, self.element.filename)
        
        if not os.path.exists(file_path):
            return
        
        try:
            if self.element.type == "video":
                # Extraire la première frame
                cap = cv2.VideoCapture(file_path)
                ret, frame = cap.read()
                cap.release()
                
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    h, w, ch = frame_rgb.shape
                    qimg = QImage(frame_rgb.data, w, h, ch * w, QImage.Format_RGB888)
                    self.thumbnail = QPixmap.fromImage(qimg)
            else:
                # Charger l'image directement
                self.thumbnail = QPixmap(file_path)
        except Exception as e:
            print(f"Erreur chargement miniature: {e}")
    
    def paintEvent(self, event):
        """Dessine l'élément avec miniature"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect().adjusted(1, 1, -1, -1)
        
        # Couleur de bordure selon le type
        if self.element.type == "video":
            border_color = QColor(COLORS['video'])
        else:
            border_color = QColor(COLORS['capture'])
        
        # Dessiner la miniature ou un fond coloré
        if self.thumbnail and not self.thumbnail.isNull():
            # Dessiner la miniature
            scaled = self.thumbnail.scaled(
                rect.width(), rect.height(),
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )
            # Centrer et rogner
            x_offset = (scaled.width() - rect.width()) // 2
            y_offset = (scaled.height() - rect.height()) // 2
            cropped = scaled.copy(x_offset, y_offset, rect.width(), rect.height())
            painter.drawPixmap(rect, cropped)
        else:
            # Fond coloré par défaut
            painter.fillRect(rect, border_color)
        
        # Bordure
        if self.is_selected:
            painter.setPen(QPen(QColor("white"), 3))
        else:
            painter.setPen(QPen(border_color.darker(150), 1))
        painter.drawRoundedRect(rect, 4, 4)
        
        # Overlay semi-transparent en bas pour le texte
        overlay_rect = rect.adjusted(0, rect.height() - 18, 0, 0)
        painter.fillRect(overlay_rect, QColor(0, 0, 0, 150))
        
        # Texte
        painter.setPen(QColor("white"))
        font = QFont("Segoe UI", 7)
        painter.setFont(font)
        
        text = f"{self.element.duration:.1f}s"
        painter.drawText(overlay_rect.adjusted(3, 0, -3, 0), Qt.AlignVCenter | Qt.AlignLeft, text)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_start_pos = event.pos()
            self.clicked.emit(self.element, "media")
        elif event.button() == Qt.RightButton:
            self.context_menu_requested.emit(self.element, event.globalPos(), "media")
    
    def mouseMoveEvent(self, event):
        if not self.drag_start_pos:
            return
        if (event.pos() - self.drag_start_pos).manhattanLength() < 10:
            return
        
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(f"media:{self.element.id}")
        drag.setMimeData(mime_data)
        
        pixmap = QPixmap(self.size())
        self.render(pixmap)
        drag.setPixmap(pixmap)
        drag.setHotSpot(event.pos())
        
        self.drag_started.emit(self.element)
        drag.exec_(Qt.MoveAction)
    
    def mouseReleaseEvent(self, event):
        self.drag_start_pos = None
    
    def set_selected(self, selected: bool):
        self.is_selected = selected
        self.update()
    
    def update_scale(self, pixels_per_second: float):
        self.pixels_per_second = pixels_per_second
        width = int(self.element.duration * pixels_per_second)
        width = max(width, 60)
        self.setFixedWidth(width)


class ActionItem(QWidget):
    """Élément Action (sous les images uniquement)"""
    
    clicked = Signal(object, str)
    context_menu_requested = Signal(object, QPoint, str)
    drag_started = Signal(object)
    
    def __init__(self, element: MediaElement, pixels_per_second: float = 50, is_placeholder: bool = False):
        super().__init__()
        self.element = element
        self.pixels_per_second = pixels_per_second
        self.is_placeholder = is_placeholder  # True si c'est un espace vide (sous vidéo)
        self.is_selected = False
        self.drag_start_pos = None
        
        self._setup_ui()
        self.setAcceptDrops(True)
    
    def _setup_ui(self):
        width = int(self.element.duration * self.pixels_per_second)
        width = max(width, 60)
        
        self.setFixedWidth(width)
        self.setFixedHeight(35)
        
        if not self.is_placeholder:
            self.setCursor(Qt.PointingHandCursor)
            self.setToolTip(f"Action: {self.element.action}")
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect().adjusted(1, 1, -1, -1)
        
        if self.is_placeholder:
            # Espace vide - dessiner un fond transparent avec bordure pointillée
            painter.setPen(QPen(QColor(100, 100, 100, 50), 1, Qt.DashLine))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(rect, 4, 4)
        else:
            # Élément action réel
            color = QColor(COLORS['capture']).lighter(120)
            
            if self.is_selected:
                painter.setPen(QPen(QColor("white"), 2))
                painter.setBrush(QBrush(color.lighter(120)))
            else:
                painter.setPen(QPen(color.darker(120), 1))
                painter.setBrush(QBrush(color))
            
            painter.drawRoundedRect(rect, 4, 4)
            
            # Texte de l'action
            painter.setPen(QColor("white"))
            font = QFont("Segoe UI", 8)
            painter.setFont(font)
            
            text = self.element.action if self.element.action else "Action"
            if len(text) > 20:
                text = text[:17] + "..."
            painter.drawText(rect.adjusted(5, 0, -5, 0), Qt.AlignVCenter | Qt.AlignLeft, text)
    
    def mousePressEvent(self, event):
        if self.is_placeholder:
            return
        if event.button() == Qt.LeftButton:
            self.drag_start_pos = event.pos()
            self.clicked.emit(self.element, "action")
        elif event.button() == Qt.RightButton:
            self.context_menu_requested.emit(self.element, event.globalPos(), "action")
    
    def mouseMoveEvent(self, event):
        if self.is_placeholder or not self.drag_start_pos:
            return
        if (event.pos() - self.drag_start_pos).manhattanLength() < 10:
            return
        
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(f"action:{self.element.id}")
        drag.setMimeData(mime_data)
        
        pixmap = QPixmap(self.size())
        self.render(pixmap)
        drag.setPixmap(pixmap)
        drag.setHotSpot(event.pos())
        
        self.drag_started.emit(self.element)
        drag.exec_(Qt.MoveAction)
    
    def mouseReleaseEvent(self, event):
        self.drag_start_pos = None
    
    def set_selected(self, selected: bool):
        if not self.is_placeholder:
            self.is_selected = selected
            self.update()
    
    def update_scale(self, pixels_per_second: float):
        self.pixels_per_second = pixels_per_second
        width = int(self.element.duration * pixels_per_second)
        width = max(width, 60)
        self.setFixedWidth(width)


class DescriptionItem(QWidget):
    """Élément Description (sous les vidéos uniquement)"""
    
    clicked = Signal(object, str)
    context_menu_requested = Signal(object, QPoint, str)
    drag_started = Signal(object)
    
    def __init__(self, element: MediaElement, pixels_per_second: float = 50, is_placeholder: bool = False):
        super().__init__()
        self.element = element
        self.pixels_per_second = pixels_per_second
        self.is_placeholder = is_placeholder  # True si c'est un espace vide (sous image)
        self.is_selected = False
        self.drag_start_pos = None
        
        self._setup_ui()
        self.setAcceptDrops(True)
    
    def _setup_ui(self):
        width = int(self.element.duration * self.pixels_per_second)
        width = max(width, 60)
        
        self.setFixedWidth(width)
        self.setFixedHeight(35)
        
        if not self.is_placeholder:
            self.setCursor(Qt.PointingHandCursor)
            self.setToolTip(f"Description: {self.element.description}")
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect().adjusted(1, 1, -1, -1)
        
        if self.is_placeholder:
            # Espace vide
            painter.setPen(QPen(QColor(100, 100, 100, 50), 1, Qt.DashLine))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(rect, 4, 4)
        else:
            # Élément description réel
            color = QColor(COLORS['video']).lighter(120)
            
            if self.is_selected:
                painter.setPen(QPen(QColor("white"), 2))
                painter.setBrush(QBrush(color.lighter(120)))
            else:
                painter.setPen(QPen(color.darker(120), 1))
                painter.setBrush(QBrush(color))
            
            painter.drawRoundedRect(rect, 4, 4)
            
            # Texte de la description
            painter.setPen(QColor("white"))
            font = QFont("Segoe UI", 8)
            painter.setFont(font)
            
            text = self.element.description if self.element.description else "Description"
            if len(text) > 20:
                text = text[:17] + "..."
            painter.drawText(rect.adjusted(5, 0, -5, 0), Qt.AlignVCenter | Qt.AlignLeft, text)
    
    def mousePressEvent(self, event):
        if self.is_placeholder:
            return
        if event.button() == Qt.LeftButton:
            self.drag_start_pos = event.pos()
            self.clicked.emit(self.element, "description")
        elif event.button() == Qt.RightButton:
            self.context_menu_requested.emit(self.element, event.globalPos(), "description")
    
    def mouseMoveEvent(self, event):
        if self.is_placeholder or not self.drag_start_pos:
            return
        if (event.pos() - self.drag_start_pos).manhattanLength() < 10:
            return
        
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(f"description:{self.element.id}")
        drag.setMimeData(mime_data)
        
        pixmap = QPixmap(self.size())
        self.render(pixmap)
        drag.setPixmap(pixmap)
        drag.setHotSpot(event.pos())
        
        self.drag_started.emit(self.element)
        drag.exec_(Qt.MoveAction)
    
    def mouseReleaseEvent(self, event):
        self.drag_start_pos = None
    
    def set_selected(self, selected: bool):
        if not self.is_placeholder:
            self.is_selected = selected
            self.update()
    
    def update_scale(self, pixels_per_second: float):
        self.pixels_per_second = pixels_per_second
        width = int(self.element.duration * pixels_per_second)
        width = max(width, 60)
        self.setFixedWidth(width)


class PlaybackCursor(QWidget):
    """Curseur de lecture style Clipchamp avec poignée draggable"""
    
    # Signal émis quand on drag le curseur
    position_dragged = Signal(float)  # temps en secondes
    
    def __init__(self, parent=None, pixels_per_second: float = 50, label_offset: int = 90):
        super().__init__(parent)
        self.pixels_per_second = pixels_per_second
        self.label_offset = label_offset  # Décalage pour les labels (Vid/Img, Action, etc.)
        self.is_dragging = False
        self.current_time = 0.0
        self.max_time = float('inf')  # Pas de limite par défaut
        
        self.setFixedWidth(20)  # Largeur pour la poignée
        self.setCursor(Qt.PointingHandCursor)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)
        self.raise_()
    
    def paintEvent(self, event):
        """Dessine le curseur style Clipchamp"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Centre du widget
        center_x = self.width() // 2
        
        # Poignée en haut (triangle/rectangle arrondi)
        handle_width = 14
        handle_height = 16
        handle_x = center_x - handle_width // 2
        
        # Dessiner la poignée (forme arrondie en haut)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor("#FF4444")))  # Rouge vif comme Clipchamp
        
        # Rectangle arrondi pour la poignée
        from PySide6.QtCore import QRectF
        handle_rect = QRectF(handle_x, 0, handle_width, handle_height)
        painter.drawRoundedRect(handle_rect, 3, 3)
        
        # Petit triangle en bas de la poignée
        from PySide6.QtGui import QPolygonF
        from PySide6.QtCore import QPointF
        triangle = QPolygonF([
            QPointF(center_x - 5, handle_height - 2),
            QPointF(center_x + 5, handle_height - 2),
            QPointF(center_x, handle_height + 5)
        ])
        painter.drawPolygon(triangle)
        
        # Ligne verticale rouge
        painter.setPen(QPen(QColor("#FF4444"), 2))
        painter.drawLine(center_x, handle_height + 3, center_x, self.height())
    
    def set_position(self, x: int):
        """Positionne le curseur (x est la position absolue)"""
        # Centrer le widget sur la ligne
        self.move(x - self.width() // 2, 0)
    
    def set_time(self, time_seconds: float):
        """Définit le temps et met à jour la position"""
        # Limiter au temps max si défini
        max_time = getattr(self, 'max_time', float('inf'))
        time_seconds = min(time_seconds, max_time)
        
        self.current_time = time_seconds
        x_pos = self.label_offset + int(time_seconds * self.pixels_per_second)
        self.set_position(x_pos)
    
    def update_scale(self, pixels_per_second: float):
        """Met à jour l'échelle"""
        self.pixels_per_second = pixels_per_second
        self.set_time(self.current_time)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.setCursor(Qt.ClosedHandCursor)
    
    def set_max_time(self, max_time: float):
        """Définit le temps maximum (durée totale de la timeline)"""
        self.max_time = max_time
    
    def mouseMoveEvent(self, event):
        if self.is_dragging:
            # Calculer la nouvelle position globale
            global_pos = self.mapToParent(event.pos())
            new_x = global_pos.x()
            
            # Limiter à la zone de timeline (après les labels)
            new_x = max(self.label_offset, new_x)
            
            # Calculer le temps correspondant
            time_seconds = (new_x - self.label_offset) / self.pixels_per_second
            time_seconds = max(0, time_seconds)
            
            # Limiter au temps max
            max_time = getattr(self, 'max_time', float('inf'))
            if time_seconds > max_time:
                time_seconds = max_time
                new_x = self.label_offset + int(time_seconds * self.pixels_per_second)
            
            self.current_time = time_seconds
            self.set_position(new_x)
            self.position_dragged.emit(time_seconds)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = False
            self.setCursor(Qt.PointingHandCursor)


class Timeline(QWidget):
    """Widget Timeline complet avec 3 lignes et édition séparée"""
    
    # Signaux
    element_selected = Signal(object, str)  # MediaElement, row_type
    element_deleted = Signal(int)
    elements_reordered = Signal(list)
    cursor_position_changed = Signal(float)  # Émis quand l'utilisateur déplace le curseur
    seek_requested = Signal(float)  # Demande de seek au temps spécifié
    
    def __init__(self):
        super().__init__()
        self.zoom_level = ZOOM_DEFAULT
        self.pixels_per_second = 50
        self.selected_element = None
        self.selected_row_type = None
        self.elements_list = []
        self.project_path = ""
        self.total_duration = 0
        self.current_time = 0
        self.label_offset = 90  # Décalage pour les labels de lignes
        
        # Listes des widgets
        self.media_items = []
        self.action_items = []
        self.description_items = []
        
        self._setup_ui()
        self._apply_styles()
    
    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(5)
        
        # Conteneur scrollable
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setObjectName("timelineScroll")
        
        self.content = QWidget()
        content_layout = QVBoxLayout(self.content)
        content_layout.setContentsMargins(10, 10, 10, 10)
        content_layout.setSpacing(3)
        content_layout.setAlignment(Qt.AlignTop)  # Aligner vers le haut
        
        # Ligne 1: Vid/Img
        row1_container = QHBoxLayout()
        row1_label = QLabel("Vid/Img")
        row1_label.setFixedWidth(80)
        row1_label.setObjectName("rowLabel")
        row1_container.addWidget(row1_label)
        
        self.row_media_widget = QWidget()
        self.row_media_layout = QHBoxLayout(self.row_media_widget)
        self.row_media_layout.setContentsMargins(0, 0, 0, 0)
        self.row_media_layout.setSpacing(2)
        self.row_media_layout.setAlignment(Qt.AlignLeft)
        row1_container.addWidget(self.row_media_widget)
        row1_container.addStretch()
        content_layout.addLayout(row1_container)
        
        # Ligne 2: Action
        row2_container = QHBoxLayout()
        row2_label = QLabel("Action")
        row2_label.setFixedWidth(80)
        row2_label.setObjectName("rowLabel")
        row2_container.addWidget(row2_label)
        
        self.row_action_widget = QWidget()
        self.row_action_layout = QHBoxLayout(self.row_action_widget)
        self.row_action_layout.setContentsMargins(0, 0, 0, 0)
        self.row_action_layout.setSpacing(2)
        self.row_action_layout.setAlignment(Qt.AlignLeft)
        row2_container.addWidget(self.row_action_widget)
        row2_container.addStretch()
        content_layout.addLayout(row2_container)
        
        # Ligne 3: Description
        row3_container = QHBoxLayout()
        row3_label = QLabel("Description")
        row3_label.setFixedWidth(80)
        row3_label.setObjectName("rowLabel")
        row3_container.addWidget(row3_label)
        
        self.row_desc_widget = QWidget()
        self.row_desc_layout = QHBoxLayout(self.row_desc_widget)
        self.row_desc_layout.setContentsMargins(0, 0, 0, 0)
        self.row_desc_layout.setSpacing(2)
        self.row_desc_layout.setAlignment(Qt.AlignLeft)
        row3_container.addWidget(self.row_desc_widget)
        row3_container.addStretch()
        content_layout.addLayout(row3_container)
        
        self.scroll.setWidget(self.content)
        main_layout.addWidget(self.scroll)
        
        # Curseur de lecture style Clipchamp
        self.playback_cursor = PlaybackCursor(
            self.content, 
            self.pixels_per_second, 
            self.label_offset
        )
        self.playback_cursor.setFixedHeight(155)  # Hauteur pour couvrir les 3 lignes (50+35+35+espacements+marges)
        self.playback_cursor.set_position(self.label_offset)
        self.playback_cursor.position_dragged.connect(self._on_cursor_dragged)
        
        # Activer les clics sur le contenu pour seek
        self.content.mousePressEvent = self._on_content_clicked
    
    def _apply_styles(self):
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['timeline_bg']};
            }}
            
            #timelineScroll {{
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
            }}
            
            #rowLabel {{
                color: {COLORS['text_secondary']};
                font-size: 11px;
                font-weight: bold;
            }}
        """)
    
    def set_project_path(self, path: str):
        """Définit le chemin du projet pour charger les miniatures"""
        self.project_path = path
    
    def load_elements(self, elements: list):
        """Charge les éléments dans la timeline"""
        # Nettoyer
        self._clear_all()
        
        self.elements_list = elements
        self.total_duration = sum(e.duration for e in elements)
        
        print(f"[Timeline] Total duration: {self.total_duration}s, {len(elements)} elements")
        for e in elements:
            print(f"  - {e.filename}: {e.duration}s")
        
        # Mettre à jour le curseur avec la durée max
        self.playback_cursor.set_max_time(self.total_duration)
        
        for element in elements:
            # Ligne 1: Media (tous les éléments)
            media_item = MediaTimelineItem(element, self.project_path, self.pixels_per_second)
            media_item.clicked.connect(self._on_item_clicked)
            media_item.context_menu_requested.connect(self._on_context_menu)
            self.row_media_layout.addWidget(media_item)
            self.media_items.append(media_item)
            
            # Ligne 2: Action (seulement sous les images, placeholder sous les vidéos)
            is_action_placeholder = (element.type == "video")
            action_item = ActionItem(element, self.pixels_per_second, is_placeholder=is_action_placeholder)
            if not is_action_placeholder:
                action_item.clicked.connect(self._on_item_clicked)
                action_item.context_menu_requested.connect(self._on_context_menu)
            self.row_action_layout.addWidget(action_item)
            self.action_items.append(action_item)
            
            # Ligne 3: Description (seulement sous les vidéos, placeholder sous les images)
            is_desc_placeholder = (element.type == "capture")
            desc_item = DescriptionItem(element, self.pixels_per_second, is_placeholder=is_desc_placeholder)
            if not is_desc_placeholder:
                desc_item.clicked.connect(self._on_item_clicked)
                desc_item.context_menu_requested.connect(self._on_context_menu)
            self.row_desc_layout.addWidget(desc_item)
            self.description_items.append(desc_item)
    
    def _clear_all(self):
        """Supprime tous les éléments"""
        for item in self.media_items:
            item.deleteLater()
        for item in self.action_items:
            item.deleteLater()
        for item in self.description_items:
            item.deleteLater()
        
        self.media_items.clear()
        self.action_items.clear()
        self.description_items.clear()
    
    def _on_item_clicked(self, element: MediaElement, row_type: str):
        """Callback quand un élément est cliqué"""
        self.selected_element = element
        self.selected_row_type = row_type
        
        # Désélectionner tous les éléments
        for item in self.media_items:
            item.set_selected(False)
        for item in self.action_items:
            item.set_selected(False)
        for item in self.description_items:
            item.set_selected(False)
        
        # Sélectionner l'élément cliqué selon la ligne
        for i, item in enumerate(self.media_items):
            if item.element.id == element.id:
                if row_type == "media":
                    item.set_selected(True)
                elif row_type == "action":
                    self.action_items[i].set_selected(True)
                elif row_type == "description":
                    self.description_items[i].set_selected(True)
                break
        
        self.element_selected.emit(element, row_type)
    
    def select_element(self, element: MediaElement):
        """Sélectionne un élément (pour la lecture)"""
        self.selected_element = element
        for item in self.media_items:
            item.set_selected(item.element.id == element.id)
    
    def _on_context_menu(self, element: MediaElement, pos: QPoint, row_type: str):
        """Menu contextuel"""
        menu = QMenu(self)
        
        delete_action = menu.addAction("🗑️ Supprimer")
        delete_action.triggered.connect(lambda: self._delete_element(element))
        
        menu.addSeparator()
        
        move_left = menu.addAction("⬅️ Déplacer à gauche")
        move_left.triggered.connect(lambda: self._move_element(element, -1))
        
        move_right = menu.addAction("➡️ Déplacer à droite")
        move_right.triggered.connect(lambda: self._move_element(element, 1))
        
        menu.exec_(pos)
    
    def _delete_element(self, element: MediaElement):
        self.element_deleted.emit(element.id)
    
    def _move_element(self, element: MediaElement, direction: int):
        current_index = -1
        for i, elem in enumerate(self.elements_list):
            if elem.id == element.id:
                current_index = i
                break
        
        if current_index == -1:
            return
        
        new_index = current_index + direction
        if new_index < 0 or new_index >= len(self.elements_list):
            return
        
        self.elements_list[current_index], self.elements_list[new_index] = \
            self.elements_list[new_index], self.elements_list[current_index]
        
        new_order = [e.id for e in self.elements_list]
        self.elements_reordered.emit(new_order)
        
        self.load_elements(self.elements_list)
    
    def set_cursor_position(self, time_seconds: float):
        """Positionne le curseur de lecture (appelé par le lecteur)"""
        self.current_time = time_seconds
        self.playback_cursor.set_time(time_seconds)
        
        # Auto-scroll
        x_pos = self.label_offset + int(time_seconds * self.pixels_per_second)
        viewport_width = self.scroll.viewport().width()
        scroll_pos = self.scroll.horizontalScrollBar().value()
        
        if x_pos - scroll_pos > viewport_width - 50:
            self.scroll.horizontalScrollBar().setValue(x_pos - 100)
        elif x_pos - scroll_pos < 50:
            self.scroll.horizontalScrollBar().setValue(max(0, x_pos - 100))
    
    def _on_cursor_dragged(self, time_seconds: float):
        """Callback quand l'utilisateur drag le curseur"""
        # Limiter au temps max
        time_seconds = min(time_seconds, self.total_duration)
        self.current_time = time_seconds
        self.seek_requested.emit(time_seconds)
    
    def _on_content_clicked(self, event):
        """Callback quand on clique sur le fond de la timeline"""
        if event.button() == Qt.LeftButton:
            click_x = event.pos().x()
            
            # Vérifier qu'on est dans la zone de timeline (après les labels)
            if click_x >= self.label_offset:
                # Calculer le temps correspondant
                time_seconds = (click_x - self.label_offset) / self.pixels_per_second
                time_seconds = max(0, min(time_seconds, self.total_duration))
                
                self.current_time = time_seconds
                self.playback_cursor.set_time(time_seconds)
                self.seek_requested.emit(time_seconds)
    
    def get_total_duration(self) -> float:
        return self.total_duration
    
    def zoom_in(self):
        self.zoom_level = min(self.zoom_level * 1.2, ZOOM_MAX)
        self._update_scale()
    
    def zoom_out(self):
        self.zoom_level = max(self.zoom_level / 1.2, ZOOM_MIN)
        self._update_scale()
    
    def _update_scale(self):
        self.pixels_per_second = 50 * self.zoom_level
        for item in self.media_items:
            item.update_scale(self.pixels_per_second)
        for item in self.action_items:
            item.update_scale(self.pixels_per_second)
        for item in self.description_items:
            item.update_scale(self.pixels_per_second)
        
        # Mettre à jour l'échelle du curseur
        self.playback_cursor.update_scale(self.pixels_per_second)
