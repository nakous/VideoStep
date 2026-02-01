"""
Composant Timeline personnalisé
"""

from PySide6.QtWidgets import (
    QWidget, QScrollArea, QHBoxLayout, QVBoxLayout, QLabel,
    QMenu, QSizePolicy, QFrame
)
from PySide6.QtCore import Signal, Qt, QMimeData, QPoint, QTimer
from PySide6.QtGui import QPainter, QColor, QFont, QDrag, QPen, QBrush, QPixmap

from ..utils.constants import COLORS, CAPTURE_DURATION, ZOOM_DEFAULT, ZOOM_MIN, ZOOM_MAX
from ..core.project_manager import MediaElement


class TimelineItem(QWidget):
    """Un élément individuel sur la timeline"""
    
    clicked = Signal(object)  # MediaElement
    context_menu_requested = Signal(object, QPoint)  # MediaElement, position
    drag_started = Signal(object)  # MediaElement
    
    def __init__(self, element: MediaElement, pixels_per_second: float = 50):
        super().__init__()
        self.element = element
        self.pixels_per_second = pixels_per_second
        self.is_selected = False
        self.drag_start_pos = None
        
        self._setup_ui()
        self.setAcceptDrops(True)
    
    def _setup_ui(self):
        """Configure l'interface de l'élément"""
        # Calculer la largeur basée sur la durée
        width = int(self.element.duration * self.pixels_per_second)
        width = max(width, 50)  # Minimum 50px
        
        self.setFixedWidth(width)
        self.setMinimumHeight(40)
        self.setCursor(Qt.PointingHandCursor)
        
        # Tooltip
        if self.element.type == "video":
            self.setToolTip(f"{self.element.filename}\nDurée: {self.element.duration:.1f}s")
        else:
            self.setToolTip(f"{self.element.filename}\nAction: {self.element.action}")
    
    def paintEvent(self, event):
        """Dessine l'élément"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Couleur selon le type
        if self.element.type == "video":
            color = QColor(COLORS['video'])
        else:
            color = QColor(COLORS['capture'])
        
        # Fond
        if self.is_selected:
            painter.setBrush(QBrush(color.lighter(130)))
            painter.setPen(QPen(QColor(COLORS['primary']), 2))
        else:
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(color.darker(120), 1))
        
        painter.drawRoundedRect(1, 1, self.width() - 2, self.height() - 2, 5, 5)
        
        # Texte
        painter.setPen(QColor("white"))
        font = QFont("Segoe UI", 8)
        painter.setFont(font)
        
        # Nom du fichier (tronqué si nécessaire)
        text = self.element.filename
        if len(text) > 15:
            text = text[:12] + "..."
        
        painter.drawText(5, 15, text)
        
        # Durée ou action
        if self.element.type == "video":
            info = f"{self.element.duration:.1f}s"
        else:
            info = self.element.action[:15] if self.element.action else ""
        
        painter.drawText(5, 30, info)
    
    def mousePressEvent(self, event):
        """Gère le clic"""
        if event.button() == Qt.LeftButton:
            self.drag_start_pos = event.pos()
            self.clicked.emit(self.element)
        elif event.button() == Qt.RightButton:
            self.context_menu_requested.emit(self.element, event.globalPos())
    
    def mouseMoveEvent(self, event):
        """Gère le drag"""
        if not self.drag_start_pos:
            return
        
        # Vérifier si on a assez bougé pour démarrer un drag
        if (event.pos() - self.drag_start_pos).manhattanLength() < 10:
            return
        
        # Créer le drag
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(str(self.element.id))
        drag.setMimeData(mime_data)
        
        # Créer une image de prévisualisation
        pixmap = QPixmap(self.size())
        self.render(pixmap)
        drag.setPixmap(pixmap)
        drag.setHotSpot(event.pos())
        
        self.drag_started.emit(self.element)
        drag.exec_(Qt.MoveAction)
    
    def mouseReleaseEvent(self, event):
        """Fin du clic"""
        self.drag_start_pos = None
    
    def set_selected(self, selected: bool):
        """Définit l'état de sélection"""
        self.is_selected = selected
        self.update()
    
    def update_scale(self, pixels_per_second: float):
        """Met à jour l'échelle"""
        self.pixels_per_second = pixels_per_second
        width = int(self.element.duration * pixels_per_second)
        width = max(width, 50)
        self.setFixedWidth(width)


class TimelineRow(QWidget):
    """Une ligne de la timeline"""
    
    item_clicked = Signal(object)
    item_context_menu = Signal(object, QPoint)
    item_dropped = Signal(int, int)  # from_id, to_index
    
    def __init__(self, label: str):
        super().__init__()
        self.label = label
        self.items = []
        self.pixels_per_second = 50
        self.dragging_element_id = None
        
        self._setup_ui()
        self.setAcceptDrops(True)
    
    def _setup_ui(self):
        """Configure l'interface"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignLeft)
        
        self.setMinimumHeight(45)
    
    def add_item(self, element: MediaElement):
        """Ajoute un élément à la ligne"""
        item = TimelineItem(element, self.pixels_per_second)
        item.clicked.connect(self.item_clicked.emit)
        item.context_menu_requested.connect(self.item_context_menu.emit)
        item.drag_started.connect(self._on_drag_started)
        
        self.layout().addWidget(item)
        self.items.append(item)
    
    def _on_drag_started(self, element: MediaElement):
        """Callback quand un drag commence"""
        self.dragging_element_id = element.id
    
    def dragEnterEvent(self, event):
        """Accepte le drag"""
        if event.mimeData().hasText():
            event.acceptProposedAction()
    
    def dragMoveEvent(self, event):
        """Gère le mouvement pendant le drag"""
        event.acceptProposedAction()
    
    def dropEvent(self, event):
        """Gère le drop"""
        if not event.mimeData().hasText():
            return
        
        try:
            from_id = int(event.mimeData().text())
        except ValueError:
            return
        
        # Trouver l'index de destination basé sur la position X
        drop_x = event.pos().x()
        to_index = 0
        
        cumulative_x = 0
        for i, item in enumerate(self.items):
            item_center = cumulative_x + item.width() / 2
            if drop_x > item_center:
                to_index = i + 1
            cumulative_x += item.width() + 2  # +2 pour le spacing
        
        self.item_dropped.emit(from_id, to_index)
        event.acceptProposedAction()
    
    def clear_items(self):
        """Supprime tous les éléments"""
        for item in self.items:
            item.deleteLater()
        self.items.clear()
    
    def set_scale(self, pixels_per_second: float):
        """Met à jour l'échelle de tous les éléments"""
        self.pixels_per_second = pixels_per_second
        for item in self.items:
            item.update_scale(pixels_per_second)
    
    def select_item(self, element_id: int):
        """Sélectionne un élément par son ID"""
        for item in self.items:
            item.set_selected(item.element.id == element_id)


class PlaybackCursor(QFrame):
    """Curseur de lecture visuel sur la timeline"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(2)
        self.setStyleSheet(f"background-color: {COLORS['error']}; border: none;")
        self.raise_()
    
    def set_position(self, x: int):
        """Définit la position X du curseur"""
        self.move(x, 0)


class Timeline(QWidget):
    """Widget Timeline complet avec 3 lignes"""
    
    element_selected = Signal(object)  # MediaElement
    element_deleted = Signal(int)  # element_id
    elements_reordered = Signal(list)  # new_order (list of element ids)
    cursor_position_changed = Signal(float)  # position in seconds
    
    def __init__(self):
        super().__init__()
        self.zoom_level = ZOOM_DEFAULT
        self.pixels_per_second = 50
        self.selected_element = None
        self.elements_list = []  # Référence aux éléments chargés
        self.total_duration = 0
        self.current_time = 0
        
        self._setup_ui()
        self._apply_styles()
    
    def _setup_ui(self):
        """Configure l'interface"""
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
        content_layout.setSpacing(5)
        
        # Ligne 1: Vid/Img
        row1_container = QHBoxLayout()
        row1_label = QLabel("Vid/Img")
        row1_label.setFixedWidth(80)
        row1_label.setObjectName("rowLabel")
        row1_container.addWidget(row1_label)
        
        self.row_media = TimelineRow("Vid/Img")
        self.row_media.item_clicked.connect(self._on_item_clicked)
        self.row_media.item_context_menu.connect(self._on_context_menu)
        self.row_media.item_dropped.connect(self._on_item_dropped)
        row1_container.addWidget(self.row_media)
        row1_container.addStretch()
        content_layout.addLayout(row1_container)
        
        # Ligne 2: Action
        row2_container = QHBoxLayout()
        row2_label = QLabel("Action")
        row2_label.setFixedWidth(80)
        row2_label.setObjectName("rowLabel")
        row2_container.addWidget(row2_label)
        
        self.row_action = TimelineRow("Action")
        self.row_action.item_clicked.connect(self._on_item_clicked)
        self.row_action.item_context_menu.connect(self._on_context_menu)
        self.row_action.item_dropped.connect(self._on_item_dropped)
        row2_container.addWidget(self.row_action)
        row2_container.addStretch()
        content_layout.addLayout(row2_container)
        
        # Ligne 3: Description
        row3_container = QHBoxLayout()
        row3_label = QLabel("Description")
        row3_label.setFixedWidth(80)
        row3_label.setObjectName("rowLabel")
        row3_container.addWidget(row3_label)
        
        self.row_description = TimelineRow("Description")
        self.row_description.item_clicked.connect(self._on_item_clicked)
        self.row_description.item_context_menu.connect(self._on_context_menu)
        self.row_description.item_dropped.connect(self._on_item_dropped)
        row3_container.addWidget(self.row_description)
        row3_container.addStretch()
        content_layout.addLayout(row3_container)
        
        self.scroll.setWidget(self.content)
        main_layout.addWidget(self.scroll)
        
        # Curseur de lecture
        self.playback_cursor = PlaybackCursor(self.content)
        self.playback_cursor.setFixedHeight(150)
        self.playback_cursor.move(90, 10)  # Position initiale (après les labels)
    
    def _apply_styles(self):
        """Applique les styles"""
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
    
    def load_elements(self, elements: list):
        """Charge les éléments dans la timeline"""
        self.row_media.clear_items()
        self.row_action.clear_items()
        self.row_description.clear_items()
        
        self.elements_list = elements
        self.total_duration = sum(e.duration for e in elements)
        
        for element in elements:
            self.row_media.add_item(element)
            
            # Créer des éléments factices pour action et description
            # (synchronisés avec la ligne media)
            self.row_action.add_item(element)
            self.row_description.add_item(element)
    
    def _on_item_clicked(self, element: MediaElement):
        """Callback quand un élément est cliqué"""
        self.selected_element = element
        
        # Mettre à jour la sélection visuelle
        self.row_media.select_item(element.id)
        self.row_action.select_item(element.id)
        self.row_description.select_item(element.id)
        
        self.element_selected.emit(element)
    
    def select_element(self, element: MediaElement):
        """Sélectionne un élément (utilisé par le lecteur lors de la lecture continue)"""
        self.selected_element = element
        
        # Mettre à jour la sélection visuelle
        self.row_media.select_item(element.id)
        self.row_action.select_item(element.id)
        self.row_description.select_item(element.id)
    
    def _on_item_dropped(self, from_id: int, to_index: int):
        """Callback quand un élément est déplacé par drag & drop"""
        # Trouver l'élément source et sa position actuelle
        from_index = -1
        for i, elem in enumerate(self.elements_list):
            if elem.id == from_id:
                from_index = i
                break
        
        if from_index == -1 or from_index == to_index:
            return
        
        # Ajuster l'index si on déplace vers la droite
        if to_index > from_index:
            to_index -= 1
        
        # Réordonner la liste
        element = self.elements_list.pop(from_index)
        self.elements_list.insert(to_index, element)
        
        # Émettre le nouvel ordre (liste des IDs)
        new_order = [e.id for e in self.elements_list]
        self.elements_reordered.emit(new_order)
        
        # Recharger l'affichage
        self.load_elements(self.elements_list)
    
    def _on_context_menu(self, element: MediaElement, pos: QPoint):
        """Affiche le menu contextuel"""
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
        """Supprime un élément"""
        self.element_deleted.emit(element.id)
    
    def _move_element(self, element: MediaElement, direction: int):
        """Déplace un élément vers la gauche ou la droite"""
        # Trouver l'index actuel
        current_index = -1
        for i, elem in enumerate(self.elements_list):
            if elem.id == element.id:
                current_index = i
                break
        
        if current_index == -1:
            return
        
        new_index = current_index + direction
        
        # Vérifier les limites
        if new_index < 0 or new_index >= len(self.elements_list):
            return
        
        # Échanger les positions
        self.elements_list[current_index], self.elements_list[new_index] = \
            self.elements_list[new_index], self.elements_list[current_index]
        
        # Émettre le nouvel ordre
        new_order = [e.id for e in self.elements_list]
        self.elements_reordered.emit(new_order)
        
        # Recharger l'affichage
        self.load_elements(self.elements_list)
    
    def set_cursor_position(self, time_seconds: float):
        """Définit la position du curseur de lecture"""
        self.current_time = time_seconds
        
        # Calculer la position en pixels (90px pour le label + marge)
        x_pos = 90 + int(time_seconds * self.pixels_per_second)
        self.playback_cursor.set_position(x_pos)
        
        # Auto-scroll si le curseur sort de la vue
        viewport_width = self.scroll.viewport().width()
        scroll_pos = self.scroll.horizontalScrollBar().value()
        
        if x_pos - scroll_pos > viewport_width - 50:
            self.scroll.horizontalScrollBar().setValue(x_pos - 100)
        elif x_pos - scroll_pos < 50:
            self.scroll.horizontalScrollBar().setValue(max(0, x_pos - 100))
    
    def get_total_duration(self) -> float:
        """Retourne la durée totale de la timeline"""
        return self.total_duration
    
    def zoom_in(self):
        """Zoom avant"""
        self.zoom_level = min(self.zoom_level * 1.2, ZOOM_MAX)
        self._update_scale()
    
    def zoom_out(self):
        """Zoom arrière"""
        self.zoom_level = max(self.zoom_level / 1.2, ZOOM_MIN)
        self._update_scale()
    
    def _update_scale(self):
        """Met à jour l'échelle de la timeline"""
        self.pixels_per_second = 50 * self.zoom_level
        self.row_media.set_scale(self.pixels_per_second)
        self.row_action.set_scale(self.pixels_per_second)
        self.row_description.set_scale(self.pixels_per_second)
        
        # Mettre à jour la position du curseur
        self.set_cursor_position(self.current_time)
