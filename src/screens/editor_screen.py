"""
Écran 2 - Édition et Export
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QLineEdit, QTextEdit, QFileDialog, QMessageBox, QProgressDialog,
    QSplitter, QFrame, QSpacerItem, QSizePolicy, QStackedWidget,
    QSlider, QCheckBox
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont

import os

from ..utils.constants import COLORS
from ..core.project_manager import ProjectManager, MediaElement
from ..core.exporter import VideoExporter
from ..components.timeline import Timeline
from ..components.video_player import MediaPlayer


class EditorScreen(QWidget):
    """Écran d'édition avec timeline et export"""
    
    # Signaux
    back_clicked = Signal()
    project_saved = Signal()
    
    def __init__(self, project_manager: ProjectManager):
        super().__init__()
        self.project_manager = project_manager
        self.exporter = VideoExporter()
        self.selected_element = None
        self.selected_row_type = None
        
        self._setup_ui()
        self._apply_styles()
        self._connect_signals()
    
    def _setup_ui(self):
        """Configure l'interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Header
        header = QHBoxLayout()
        
        self.btn_back = QPushButton("🏠 Accueil")
        self.btn_back.setObjectName("btnBack")
        self.btn_back.clicked.connect(self._on_back_clicked)
        header.addWidget(self.btn_back)
        
        header.addStretch()
        
        title = QLabel("🎬 Éditeur Vidéo")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setObjectName("screenTitle")
        header.addWidget(title)
        
        header.addStretch()
        
        main_layout.addLayout(header)
        
        # Zone principale (80% / 20%)
        splitter = QSplitter(Qt.Horizontal)
        
        # === Colonne gauche (80%) - Lecteur ===
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 10, 10)
        
        self.media_player = MediaPlayer()
        left_layout.addWidget(self.media_player)
        
        splitter.addWidget(left_panel)
        
        # === Colonne droite (20%) - Contrôles ===
        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")
        right_panel.setMinimumWidth(250)
        right_panel.setMaximumWidth(350)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 10, 10, 10)
        right_layout.setSpacing(15)
        
        # Boutons d'action
        self.btn_save = QPushButton("💾 Sauver projet")
        self.btn_save.setObjectName("btnAction")
        self.btn_save.clicked.connect(self._on_save_clicked)
        right_layout.addWidget(self.btn_save)
        
        self.btn_export = QPushButton("🎬 Export MP4")
        self.btn_export.setObjectName("btnExport")
        self.btn_export.clicked.connect(self._on_export_clicked)
        right_layout.addWidget(self.btn_export)
        
        self.btn_quit = QPushButton("🚪 Quitter")
        self.btn_quit.setObjectName("btnAction")
        self.btn_quit.clicked.connect(self._on_quit_clicked)
        right_layout.addWidget(self.btn_quit)
        
        right_layout.addSpacing(20)
        
        # Panneau d'édition de l'élément sélectionné (dynamique)
        edit_label = QLabel("📋 ÉDITION ÉLÉMENT")
        edit_label.setObjectName("sectionTitle")
        right_layout.addWidget(edit_label)
        
        # Info de l'élément sélectionné
        self.element_info_label = QLabel("Aucun élément sélectionné")
        self.element_info_label.setObjectName("fieldValue")
        self.element_info_label.setWordWrap(True)
        right_layout.addWidget(self.element_info_label)
        
        # Panneau empilé pour différents types d'édition
        self.edit_stack = QStackedWidget()
        
        # === Page 0: Aucune sélection ===
        self.page_empty = QWidget()
        empty_layout = QVBoxLayout(self.page_empty)
        empty_label = QLabel("Cliquez sur un élément de la timeline pour l'éditer")
        empty_label.setObjectName("fieldLabel")
        empty_label.setWordWrap(True)
        empty_label.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(empty_label)
        self.edit_stack.addWidget(self.page_empty)
        
        # === Page 1: Édition Vidéo (speed, mute) ===
        self.page_video = QWidget()
        video_layout = QVBoxLayout(self.page_video)
        video_layout.setSpacing(10)
        
        # Vitesse
        speed_label = QLabel("⚡ Vitesse de lecture:")
        speed_label.setObjectName("fieldLabel")
        video_layout.addWidget(speed_label)
        
        speed_row = QHBoxLayout()
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setMinimum(25)  # 0.25x
        self.speed_slider.setMaximum(400)  # 4x
        self.speed_slider.setValue(100)  # 1x
        self.speed_slider.setObjectName("speedSlider")
        self.speed_slider.valueChanged.connect(self._on_speed_changed)
        speed_row.addWidget(self.speed_slider)
        
        self.speed_value_label = QLabel("1.0x")
        self.speed_value_label.setObjectName("fieldValue")
        self.speed_value_label.setFixedWidth(40)
        speed_row.addWidget(self.speed_value_label)
        video_layout.addLayout(speed_row)
        
        # Muet
        self.mute_checkbox = QCheckBox("🔇 Couper le son")
        self.mute_checkbox.setObjectName("muteCheckbox")
        self.mute_checkbox.stateChanged.connect(self._on_mute_changed)
        video_layout.addWidget(self.mute_checkbox)
        
        video_layout.addStretch()
        self.edit_stack.addWidget(self.page_video)
        
        # === Page 2: Édition Image (vide pour l'instant) ===
        self.page_image = QWidget()
        image_layout = QVBoxLayout(self.page_image)
        image_info = QLabel("Les captures d'écran n'ont pas d'options d'édition pour l'instant.")
        image_info.setObjectName("fieldLabel")
        image_info.setWordWrap(True)
        image_info.setAlignment(Qt.AlignCenter)
        image_layout.addWidget(image_info)
        image_layout.addStretch()
        self.edit_stack.addWidget(self.page_image)
        
        # === Page 3: Édition Action ===
        self.page_action = QWidget()
        action_layout = QVBoxLayout(self.page_action)
        action_layout.setSpacing(10)
        
        action_title = QLabel("✏️ Action effectuée:")
        action_title.setObjectName("fieldLabel")
        action_layout.addWidget(action_title)
        
        self.action_input = QLineEdit()
        self.action_input.setPlaceholderText("Ex: Clic sur le bouton Démarrer...")
        self.action_input.setObjectName("inputField")
        self.action_input.textChanged.connect(self._on_action_changed)
        action_layout.addWidget(self.action_input)
        
        action_layout.addStretch()
        self.edit_stack.addWidget(self.page_action)
        
        # === Page 4: Édition Description ===
        self.page_description = QWidget()
        desc_layout = QVBoxLayout(self.page_description)
        desc_layout.setSpacing(10)
        
        desc_title = QLabel("📝 Description de la vidéo:")
        desc_title.setObjectName("fieldLabel")
        desc_layout.addWidget(desc_title)
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Décrivez ce qui se passe dans cette vidéo...")
        self.description_input.setObjectName("inputField")
        self.description_input.setMaximumHeight(150)
        self.description_input.textChanged.connect(self._on_description_changed)
        desc_layout.addWidget(self.description_input)
        
        desc_layout.addStretch()
        self.edit_stack.addWidget(self.page_description)
        
        right_layout.addWidget(self.edit_stack)
        
        # Boutons d'édition
        edit_buttons = QHBoxLayout()
        
        self.btn_delete = QPushButton("🗑️ Supprimer")
        self.btn_delete.setObjectName("btnDanger")
        self.btn_delete.clicked.connect(self._on_delete_clicked)
        edit_buttons.addWidget(self.btn_delete)
        
        right_layout.addLayout(edit_buttons)
        
        right_layout.addStretch()
        
        splitter.addWidget(right_panel)
        
        # Proportions 80/20
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        
        # === Timeline ===
        timeline_header = QHBoxLayout()
        
        timeline_label = QLabel("📊 TIMELINE")
        timeline_label.setObjectName("sectionTitle")
        timeline_header.addWidget(timeline_label)
        
        timeline_header.addStretch()
        
        self.btn_zoom_out = QPushButton("➖")
        self.btn_zoom_out.setObjectName("btnZoom")
        self.btn_zoom_out.setFixedSize(30, 30)
        self.btn_zoom_out.clicked.connect(self._on_zoom_out)
        timeline_header.addWidget(self.btn_zoom_out)
        
        self.btn_zoom_in = QPushButton("➕")
        self.btn_zoom_in.setObjectName("btnZoom")
        self.btn_zoom_in.setFixedSize(30, 30)
        self.btn_zoom_in.clicked.connect(self._on_zoom_in)
        timeline_header.addWidget(self.btn_zoom_in)
        
        main_layout.addLayout(timeline_header)
        
        self.timeline = Timeline()
        self.timeline.setMinimumHeight(180)
        main_layout.addWidget(self.timeline)
    
    def _apply_styles(self):
        """Applique les styles"""
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            
            #leftPanel, #rightPanel {{
                background-color: {COLORS['surface']};
                border-radius: 10px;
            }}
            
            #screenTitle {{
                color: {COLORS['text']};
            }}
            
            #sectionTitle {{
                color: {COLORS['text']};
                font-weight: bold;
                font-size: 12px;
            }}
            
            #fieldLabel {{
                color: {COLORS['text_secondary']};
                font-size: 11px;
            }}
            
            #fieldValue {{
                color: {COLORS['text']};
                font-size: 11px;
            }}
            
            #btnBack {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
                padding: 8px 15px;
            }}
            
            #btnBack:hover {{
                background-color: {COLORS['secondary']};
            }}
            
            #btnAction {{
                background-color: {COLORS['secondary']};
                border: none;
                border-radius: 5px;
                padding: 12px;
                font-size: 12px;
            }}
            
            #btnAction:hover {{
                background-color: {COLORS['primary']};
            }}
            
            #btnExport {{
                background-color: {COLORS['primary']};
                border: none;
                border-radius: 5px;
                padding: 12px;
                font-size: 12px;
                font-weight: bold;
            }}
            
            #btnExport:hover {{
                background-color: {COLORS['accent']};
            }}
            
            #btnDanger {{
                background-color: {COLORS['error']};
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
            }}
            
            #btnDanger:hover {{
                background-color: #f55a4e;
            }}
            
            #btnZoom {{
                background-color: {COLORS['secondary']};
                border: none;
                border-radius: 5px;
            }}
            
            #btnZoom:hover {{
                background-color: {COLORS['primary']};
            }}
            
            #inputField {{
                background-color: {COLORS['background']};
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
                padding: 8px;
                color: {COLORS['text']};
            }}
            
            #inputField:focus {{
                border-color: {COLORS['primary']};
            }}
            
            #speedSlider {{
                background-color: transparent;
            }}
            
            #speedSlider::groove:horizontal {{
                border: 1px solid {COLORS['secondary']};
                height: 6px;
                border-radius: 3px;
                background: {COLORS['background']};
            }}
            
            #speedSlider::handle:horizontal {{
                background: {COLORS['primary']};
                border: none;
                width: 16px;
                margin: -5px 0;
                border-radius: 8px;
            }}
            
            #speedSlider::handle:horizontal:hover {{
                background: {COLORS['accent']};
            }}
            
            #muteCheckbox {{
                color: {COLORS['text']};
                font-size: 11px;
            }}
            
            #muteCheckbox::indicator {{
                width: 16px;
                height: 16px;
            }}
        """)
    
    def _connect_signals(self):
        """Connecte les signaux"""
        self.timeline.element_selected.connect(self._on_element_selected)
        self.timeline.element_deleted.connect(self._on_element_deleted)
        self.timeline.elements_reordered.connect(self._on_elements_reordered)
        self.timeline.seek_requested.connect(self._on_timeline_seek)
        # Scrubbing: afficher la frame pendant le drag du curseur
        self.timeline.cursor_position_changed.connect(self._on_timeline_scrub)
        
        self.exporter.progress.connect(self._on_export_progress)
        self.exporter.finished.connect(self._on_export_finished)
        self.exporter.error.connect(self._on_export_error)
        
        # Connecter le lecteur média pour synchroniser le curseur
        self.media_player.position_changed.connect(self._on_player_position_changed)
        self.media_player.playback_finished.connect(self._on_playback_finished)
        self.media_player.element_changed.connect(self._on_player_element_changed)
    
    def load_project(self):
        """Charge le projet dans l'interface"""
        if not self.project_manager.current_project:
            return
        
        project = self.project_manager.current_project
        
        # Définir le chemin pour les miniatures
        self.timeline.set_project_path(project.path)
        self.timeline.load_elements(project.elements)
        
        # Charger toute la timeline dans le lecteur pour la lecture continue
        self.media_player.set_timeline(project.elements, project.path)
        
        # Réinitialiser le panneau d'édition
        self.edit_stack.setCurrentWidget(self.page_empty)
        self.element_info_label.setText("Aucun élément sélectionné")
        self.selected_element = None
        
        # Sélectionner le premier élément
        if project.elements:
            self._on_element_selected(project.elements[0], "media")
    
    def _on_back_clicked(self):
        """Retour à l'accueil"""
        self.back_clicked.emit()
    
    def _on_save_clicked(self):
        """Sauvegarde le projet"""
        if self.project_manager.save_project():
            QMessageBox.information(self, "Succès", "Projet sauvegardé avec succès!")
            self.project_saved.emit()
        else:
            QMessageBox.warning(self, "Erreur", "Impossible de sauvegarder le projet")
    
    def _on_export_clicked(self):
        """Exporte en MP4"""
        if not self.project_manager.current_project:
            return
        
        project = self.project_manager.current_project
        
        # Demander le chemin de sortie
        default_name = f"{project.name}_export.mp4"
        default_path = os.path.join(project.path, default_name)
        
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Exporter la vidéo",
            default_path,
            "Vidéo MP4 (*.mp4)"
        )
        
        if path:
            self.progress_dialog = QProgressDialog("Export en cours...", "Annuler", 0, 100, self)
            self.progress_dialog.setWindowModality(Qt.WindowModal)
            self.progress_dialog.show()
            
            self.exporter.export(project, path)
    
    def _on_export_progress(self, percent: int, message: str):
        """Met à jour la progression de l'export"""
        if hasattr(self, 'progress_dialog'):
            self.progress_dialog.setValue(percent)
            self.progress_dialog.setLabelText(message)
    
    def _on_export_finished(self, path: str):
        """Callback export terminé"""
        if hasattr(self, 'progress_dialog'):
            self.progress_dialog.close()
        
        QMessageBox.information(
            self, "Export terminé",
            f"Vidéo exportée avec succès:\n{path}"
        )
    
    def _on_export_error(self, error: str):
        """Callback erreur d'export"""
        if hasattr(self, 'progress_dialog'):
            self.progress_dialog.close()
        
        QMessageBox.critical(self, "Erreur d'export", error)
    
    def _on_quit_clicked(self):
        """Quitte l'application"""
        reply = QMessageBox.question(
            self, "Quitter",
            "Voulez-vous sauvegarder avant de quitter?",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
        )
        
        if reply == QMessageBox.Cancel:
            return
        elif reply == QMessageBox.Yes:
            self.project_manager.save_project()
        
        self.back_clicked.emit()
    
    def _on_element_selected(self, element: MediaElement, row_type: str = "media"):
        """Callback sélection d'un élément
        
        Args:
            element: L'élément média sélectionné
            row_type: "media", "action" ou "description"
        """
        self.selected_element = element
        self.selected_row_type = row_type
        
        # Info de base sur l'élément
        type_name = "Vidéo" if element.type == "video" else "Capture"
        info_text = f"📄 {element.filename}\n📺 {type_name} • ⏱️ {element.duration:.1f}s"
        self.element_info_label.setText(info_text)
        
        # Afficher le panneau d'édition approprié selon row_type
        if row_type == "media":
            if element.type == "video":
                # Panneau vidéo: vitesse et muet
                self.edit_stack.setCurrentWidget(self.page_video)
                # Charger les valeurs actuelles
                speed = getattr(element, 'speed', 1.0)
                mute = getattr(element, 'mute', False)
                self.speed_slider.blockSignals(True)
                self.speed_slider.setValue(int(speed * 100))
                self.speed_slider.blockSignals(False)
                self.speed_value_label.setText(f"{speed:.1f}x")
                self.mute_checkbox.blockSignals(True)
                self.mute_checkbox.setChecked(mute)
                self.mute_checkbox.blockSignals(False)
            else:
                # Panneau image: vide pour l'instant
                self.edit_stack.setCurrentWidget(self.page_image)
        
        elif row_type == "action":
            # Panneau action
            self.edit_stack.setCurrentWidget(self.page_action)
            self.action_input.blockSignals(True)
            self.action_input.setText(element.action or "")
            self.action_input.blockSignals(False)
        
        elif row_type == "description":
            # Panneau description
            self.edit_stack.setCurrentWidget(self.page_description)
            self.description_input.blockSignals(True)
            self.description_input.setText(element.description or "")
            self.description_input.blockSignals(False)
        
        # Charger dans le lecteur (uniquement si on clique sur le media)
        if row_type == "media" and self.project_manager.current_project:
            self.media_player.load_element(
                element,
                self.project_manager.current_project.path
            )
    
    def _on_element_deleted(self, element_id: int):
        """Callback suppression d'un élément"""
        reply = QMessageBox.question(
            self, "Confirmer la suppression",
            "Voulez-vous vraiment supprimer cet élément?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.project_manager.current_project.remove_element(element_id)
            self.load_project()
    
    def _on_action_changed(self, text: str):
        """Callback modification de l'action"""
        if self.selected_element:
            self.selected_element.action = text
    
    def _on_description_changed(self):
        """Callback modification de la description"""
        if self.selected_element:
            self.selected_element.description = self.description_input.toPlainText()
    
    def _on_speed_changed(self, value: int):
        """Callback modification de la vitesse de lecture"""
        speed = value / 100.0
        self.speed_value_label.setText(f"{speed:.1f}x")
        
        if self.selected_element and self.selected_element.type == "video":
            self.selected_element.speed = speed
    
    def _on_mute_changed(self, state: int):
        """Callback modification du mute"""
        mute = (state == Qt.Checked)
        
        if self.selected_element and self.selected_element.type == "video":
            self.selected_element.mute = mute
    
    def _on_delete_clicked(self):
        """Supprime l'élément sélectionné"""
        if self.selected_element:
            self._on_element_deleted(self.selected_element.id)
    
    def _on_zoom_in(self):
        """Zoom avant sur la timeline"""
        self.timeline.zoom_in()
    
    def _on_zoom_out(self):
        """Zoom arrière sur la timeline"""
        self.timeline.zoom_out()
    
    def _on_elements_reordered(self, new_order: list):
        """Callback quand les éléments sont réordonnés"""
        if self.project_manager.current_project:
            self.project_manager.current_project.reorder_elements(new_order)
    
    def _on_player_position_changed(self, global_position: float):
        """Callback quand la position de lecture change"""
        # La position est maintenant globale en secondes
        self.timeline.set_cursor_position(global_position)
    
    def _on_timeline_seek(self, time_seconds: float):
        """Callback quand l'utilisateur clique/drag sur la timeline pour seek"""
        self.media_player.seek_to_global_position(time_seconds)
    
    def _on_timeline_scrub(self, time_seconds: float):
        """Callback pour le scrubbing (afficher frame pendant drag du curseur)"""
        # Met en pause si en lecture
        if self.media_player.is_playing:
            self.media_player._pause()
        # Affiche la frame à cette position
        self.media_player.scrub_to_position(time_seconds)
    
    def _on_playback_finished(self):
        """Callback quand la lecture de toute la timeline se termine"""
        # Optionnel: retourner au début
        pass
    
    def _on_player_element_changed(self, element):
        """Callback quand le lecteur change d'élément automatiquement"""
        self.selected_element = element
        
        # Mettre à jour le panneau d'édition (affiche le média par défaut)
        type_name = "Vidéo" if element.type == "video" else "Capture"
        info_text = f"📄 {element.filename}\n📺 {type_name} • ⏱️ {element.duration:.1f}s"
        self.element_info_label.setText(info_text)
        
        if element.type == "video":
            self.edit_stack.setCurrentWidget(self.page_video)
            speed = getattr(element, 'speed', 1.0)
            mute = getattr(element, 'mute', False)
            self.speed_slider.blockSignals(True)
            self.speed_slider.setValue(int(speed * 100))
            self.speed_slider.blockSignals(False)
            self.speed_value_label.setText(f"{speed:.1f}x")
            self.mute_checkbox.blockSignals(True)
            self.mute_checkbox.setChecked(mute)
            self.mute_checkbox.blockSignals(False)
        else:
            self.edit_stack.setCurrentWidget(self.page_image)
        
        # Mettre à jour la sélection sur la timeline
        self.timeline.select_element(element)
