"""
Écran 1 - Enregistrement
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QLineEdit, QFileDialog, QTableWidget, QTableWidgetItem,
    QHeaderView, QSpacerItem, QSizePolicy, QMessageBox
)
from PySide6.QtCore import Signal, Qt, QTimer, QStandardPaths
from PySide6.QtGui import QFont

import os
from datetime import datetime
import keyboard

from ..utils.constants import COLORS, STOP_HOTKEY, CAPTURE_DURATION
from ..core.recorder import ScreenRecorder
from ..core.screenshot import ScreenCapture
from ..core.event_listener import EventListener
from ..core.project_manager import ProjectManager, MediaElement
from ..components.screen_selector import ScreenSelector

# Nom du dossier de l'application
APP_FOLDER_NAME = "VideoStep"


class RecordingScreen(QWidget):
    """Écran d'enregistrement avec historique des actions"""
    
    # Signaux
    back_clicked = Signal()
    recording_finished = Signal()  # Quand l'enregistrement est terminé
    
    def __init__(self, project_manager: ProjectManager):
        super().__init__()
        self.project_manager = project_manager
        self.recorder = ScreenRecorder()
        self.screen_capture = ScreenCapture()
        self.event_listener = EventListener()
        
        self.is_recording = False
        self.current_video_start_time = 0
        self.sequence_counter = 0
        self.selected_monitor = None  # Moniteur sélectionné pour l'enregistrement
        
        self._setup_ui()
        self._apply_styles()
        self._connect_signals()
        self._setup_timer()
        self._setup_hotkey()
    
    def _setup_ui(self):
        """Configure l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)
        
        # Header avec bouton retour
        header = QHBoxLayout()
        
        self.btn_back = QPushButton("🏠 Accueil")
        self.btn_back.setObjectName("btnBack")
        self.btn_back.clicked.connect(self._on_back_clicked)
        header.addWidget(self.btn_back)
        
        header.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        title = QLabel("🎬 Nouvel Enregistrement")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setObjectName("screenTitle")
        header.addWidget(title)
        
        header.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        layout.addLayout(header)
        
        # Formulaire
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)
        
        # Nom du projet
        name_layout = QHBoxLayout()
        name_label = QLabel("Nom du projet :")
        name_label.setMinimumWidth(150)
        name_label.setObjectName("formLabel")
        name_layout.addWidget(name_label)
        
        self.input_name = QLineEdit()
        self.input_name.setText(self._generate_default_project_name())
        self.input_name.setObjectName("inputField")
        name_layout.addWidget(self.input_name)
        
        form_layout.addLayout(name_layout)
        
        # Chemin de sauvegarde
        path_layout = QHBoxLayout()
        path_label = QLabel("Dossier de sauvegarde :")
        path_label.setMinimumWidth(150)
        path_label.setObjectName("formLabel")
        path_layout.addWidget(path_label)
        
        self.input_path = QLineEdit()
        self.input_path.setText(self._get_default_save_path())
        self.input_path.setObjectName("inputField")
        path_layout.addWidget(self.input_path)
        
        self.btn_browse = QPushButton("📁")
        self.btn_browse.setObjectName("btnBrowse")
        self.btn_browse.setMaximumWidth(50)
        self.btn_browse.clicked.connect(self._on_browse_clicked)
        path_layout.addWidget(self.btn_browse)
        
        form_layout.addLayout(path_layout)
        
        layout.addLayout(form_layout)
        
        # Sélection d'écran (avec miniatures)
        self.screen_selector = ScreenSelector()
        self.screen_selector.screen_selected.connect(self._on_screen_selected)
        layout.addWidget(self.screen_selector)
        
        # Timer et bouton
        control_layout = QVBoxLayout()
        control_layout.setSpacing(15)
        control_layout.setAlignment(Qt.AlignCenter)
        
        self.timer_label = QLabel("⏱️ 00:00:00")
        self.timer_label.setAlignment(Qt.AlignCenter)
        self.timer_label.setFont(QFont("Segoe UI", 36, QFont.Bold))
        self.timer_label.setObjectName("timerLabel")
        control_layout.addWidget(self.timer_label)
        
        self.btn_record = QPushButton("▶️ DÉMARRER")
        self.btn_record.setObjectName("btnRecord")
        self.btn_record.setMinimumSize(200, 60)
        self.btn_record.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.btn_record.clicked.connect(self._on_record_clicked)
        control_layout.addWidget(self.btn_record, alignment=Qt.AlignCenter)
        
        self.shortcut_label = QLabel(f"(Raccourci : {STOP_HOTKEY} pour arrêter)")
        self.shortcut_label.setAlignment(Qt.AlignCenter)
        self.shortcut_label.setObjectName("shortcutLabel")
        control_layout.addWidget(self.shortcut_label)
        
        layout.addLayout(control_layout)
        
        # Historique des actions
        history_label = QLabel("📋 Historique des actions")
        history_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        history_label.setObjectName("sectionTitle")
        layout.addWidget(history_label)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["#", "Type", "Fichier", "Durée/Action"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.setObjectName("historyTable")
        self.history_table.setMinimumHeight(200)
        layout.addWidget(self.history_table)
    
    def _apply_styles(self):
        """Applique les styles CSS"""
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            
            #screenTitle {{
                color: {COLORS['text']};
            }}
            
            #formLabel {{
                color: {COLORS['text_secondary']};
                font-size: 12px;
            }}
            
            #inputField {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
                padding: 10px;
                font-size: 12px;
                color: {COLORS['text']};
            }}
            
            #inputField:focus {{
                border-color: {COLORS['primary']};
            }}
            
            #btnBack, #btnBrowse {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
                padding: 8px 15px;
                color: {COLORS['text']};
            }}
            
            #btnBack:hover, #btnBrowse:hover {{
                background-color: {COLORS['secondary']};
            }}
            
            #timerLabel {{
                color: {COLORS['text']};
            }}
            
            #shortcutLabel {{
                color: {COLORS['text_secondary']};
                font-size: 11px;
            }}
            
            #btnRecord {{
                background-color: {COLORS['success']};
                color: white;
                border: none;
                border-radius: 10px;
            }}
            
            #btnRecord:hover {{
                background-color: #5cbf60;
            }}
            
            #btnRecord[recording="true"] {{
                background-color: {COLORS['error']};
            }}
            
            #btnRecord[recording="true"]:hover {{
                background-color: #f55a4e;
            }}
            
            #sectionTitle {{
                color: {COLORS['text']};
                margin-top: 10px;
            }}
            
            #historyTable {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['secondary']};
                border-radius: 5px;
                gridline-color: {COLORS['secondary']};
            }}
            
            #historyTable::item {{
                padding: 8px;
            }}
            
            QHeaderView::section {{
                background-color: {COLORS['secondary']};
                color: {COLORS['text']};
                padding: 8px;
                border: none;
            }}
        """)
    
    def _get_default_save_path(self) -> str:
        """Retourne le chemin de sauvegarde par défaut (Vidéos/VideoStep)"""
        # Utiliser QStandardPaths pour obtenir le dossier Vidéos du système
        videos_path = QStandardPaths.writableLocation(QStandardPaths.MoviesLocation)
        print(f"[DEBUG] Videos path: {videos_path}")
        
        # Si pas trouvé, utiliser le dossier utilisateur
        if not videos_path:
            videos_path = os.path.expanduser("~")
        
        # Ajouter le sous-dossier de l'application
        app_path = os.path.join(videos_path, APP_FOLDER_NAME)
        print(f"[DEBUG] App path: {app_path}")
        
        # Créer le dossier s'il n'existe pas
        if not os.path.exists(app_path):
            try:
                os.makedirs(app_path)
            except Exception as e:
                print(f"[DEBUG] Error creating folder: {e}")
                return videos_path
        
        return app_path
    
    def _generate_default_project_name(self) -> str:
        """Génère un nom de projet par défaut avec date/heure"""
        now = datetime.now()
        name = now.strftime("Tutoriel_%Y-%m-%d_%Hh%M")
        print(f"[DEBUG] Generated name: {name}")
        return name
    
    def _connect_signals(self):
        """Connecte les signaux"""
        # Recorder signals (utiliser Qt.QueuedConnection car émis depuis un thread)
        self.recorder.recording_started.connect(self._on_recording_started, Qt.QueuedConnection)
        self.recorder.recording_stopped.connect(self._on_recording_stopped, Qt.QueuedConnection)
        self.recorder.recording_paused.connect(self._on_recording_paused, Qt.QueuedConnection)
        self.recorder.recording_resumed.connect(self._on_recording_resumed, Qt.QueuedConnection)
        self.recorder.error_occurred.connect(self._on_error, Qt.QueuedConnection)
        
        # Event listener signals
        self.event_listener.mouse_clicked.connect(self._on_mouse_click, Qt.QueuedConnection)
        self.event_listener.keyboard_shortcut.connect(self._on_keyboard_shortcut, Qt.QueuedConnection)
        self.event_listener.keyboard_typing_started.connect(self._on_typing_started, Qt.QueuedConnection)
    
    def _setup_timer(self):
        """Configure le timer d'affichage"""
        self.display_timer = QTimer()
        self.display_timer.timeout.connect(self._update_timer_display)
        self.display_timer.setInterval(100)  # 10 fois par seconde
    
    def _setup_hotkey(self):
        """Configure le raccourci clavier global"""
        try:
            keyboard.on_press_key(STOP_HOTKEY.lower(), lambda _: self._on_hotkey_stop())
        except Exception as e:
            print(f"Avertissement: Impossible de configurer le raccourci F10: {e}")
    
    def _on_back_clicked(self):
        """Retour à l'accueil"""
        if self.is_recording:
            reply = QMessageBox.question(
                self, "Enregistrement en cours",
                "Un enregistrement est en cours. Voulez-vous l'arrêter et revenir à l'accueil ?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
            self._stop_recording()
        
        self.back_clicked.emit()
    
    def _on_browse_clicked(self):
        """Ouvre le dialogue de sélection de dossier"""
        folder = QFileDialog.getExistingDirectory(
            self, "Sélectionner un dossier de sauvegarde"
        )
        if folder:
            self.input_path.setText(folder)
    
    def _on_screen_selected(self, monitor_index: int, monitor_info: dict):
        """Callback quand un écran est sélectionné"""
        self.selected_monitor = monitor_info
        print(f"[DEBUG] Écran sélectionné: {monitor_index} - {monitor_info['width']}x{monitor_info['height']}")
    
    def _on_record_clicked(self):
        """Démarre ou arrête l'enregistrement"""
        if self.is_recording:
            self._stop_recording()
        else:
            self._start_recording()
    
    def _start_recording(self):
        """Démarre l'enregistrement"""
        print("[DEBUG] Début _start_recording")
        
        # Validation
        name = self.input_name.text().strip()
        path = self.input_path.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer un nom de projet")
            return
        
        if not path or not os.path.isdir(path):
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un dossier valide")
            return
        
        print(f"[DEBUG] Création projet: {name} dans {path}")
        
        # Configurer le moniteur sélectionné
        monitor_index, monitor_info = self.screen_selector.get_selected_monitor()
        self.recorder.set_monitor(monitor_info)
        self.screen_capture.set_monitor(monitor_info)
        print(f"[DEBUG] Moniteur configuré: {monitor_index} - {monitor_info}")
        
        # Créer le projet
        try:
            self.project_manager.create_project(name, path)
            print("[DEBUG] Projet créé")
        except Exception as e:
            print(f"[DEBUG] Erreur création projet: {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur création projet: {e}")
            return
            
        self.sequence_counter = 0
        self.history_table.setRowCount(0)
        
        # Démarrer la première vidéo
        print("[DEBUG] Démarrage segment vidéo")
        try:
            self._start_new_video_segment()
            print("[DEBUG] Segment vidéo démarré")
        except Exception as e:
            print(f"[DEBUG] Erreur segment vidéo: {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur enregistrement: {e}")
            return
        
        # Démarrer l'écoute des événements
        print("[DEBUG] Démarrage event listener")
        try:
            self.event_listener.start()
            print("[DEBUG] Event listener démarré")
        except Exception as e:
            print(f"[DEBUG] Erreur event listener: {e}")
        
        self.is_recording = True
        self.btn_record.setText("⏹️ ARRÊTER")
        self.btn_record.setProperty("recording", True)
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        
        self.btn_back.setEnabled(False)
        self.input_name.setEnabled(False)
        self.input_path.setEnabled(False)
        self.btn_browse.setEnabled(False)
        self.screen_selector.setEnabled(False)  # Désactiver la sélection d'écran
        
        self.display_timer.start()
    
    def _stop_recording(self):
        """Arrête l'enregistrement"""
        self.is_recording = False
        
        # Arrêter l'écoute
        self.event_listener.stop()
        
        # Finaliser la dernière vidéo
        self._finalize_current_video()
        
        self.display_timer.stop()
        
        self.btn_record.setText("▶️ DÉMARRER")
        self.btn_record.setProperty("recording", False)
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        
        self.btn_back.setEnabled(True)
        self.input_name.setEnabled(True)
        self.input_path.setEnabled(True)
        self.btn_browse.setEnabled(True)
        self.screen_selector.setEnabled(True)  # Réactiver la sélection d'écran
        
        # Sauvegarder le projet
        self.project_manager.save_project()
        
        # Passer à l'écran d'édition
        self.recording_finished.emit()
    
    def _on_hotkey_stop(self):
        """Callback du raccourci F10"""
        if self.is_recording:
            # Utiliser QTimer pour appeler depuis le thread principal
            QTimer.singleShot(0, self._stop_recording)
    
    def _start_new_video_segment(self):
        """Démarre un nouveau segment vidéo"""
        self.sequence_counter += 1
        video_path = self.project_manager.get_video_path(self.sequence_counter)
        self.current_video_start_time = self.recorder.get_elapsed_time() if self.recorder.is_recording else 0
        
        # Arrêter l'enregistrement précédent si nécessaire
        if self.recorder.is_recording:
            self.recorder.stop_recording()
        
        # Démarrer le nouvel enregistrement
        self.recorder.start_recording(video_path)
    
    def _finalize_current_video(self):
        """Finalise le segment vidéo en cours"""
        if self.recorder.is_recording:
            video_path = self.recorder.stop_recording()
            
            if video_path:
                duration = self.recorder.get_video_duration(video_path)
                
                element = MediaElement(
                    id=self.sequence_counter,
                    type="video",
                    filename=os.path.basename(video_path),
                    duration=duration,
                    description=""
                )
                
                self.project_manager.current_project.add_element(element)
                self._add_history_row(self.sequence_counter, "🎬 Vid", os.path.basename(video_path), f"{duration:.1f}s")
    
    def _capture_event(self, action: str, click_position=None):
        """Capture un événement (pause vidéo → capture → reprise)"""
        if not self.is_recording:
            return
        
        # Finaliser le segment vidéo en cours
        self._finalize_current_video()
        
        # Capturer l'écran
        self.sequence_counter += 1
        capture_path = self.project_manager.get_capture_path(self.sequence_counter)
        
        self.screen_capture.capture(capture_path, click_position)
        
        element = MediaElement(
            id=self.sequence_counter,
            type="capture",
            filename=os.path.basename(capture_path),
            duration=CAPTURE_DURATION,
            action=action,
            action_position=click_position
        )
        
        self.project_manager.current_project.add_element(element)
        self._add_history_row(self.sequence_counter, "📷 Img", os.path.basename(capture_path), action)
        
        # Démarrer un nouveau segment vidéo
        self._start_new_video_segment()
    
    def _on_mouse_click(self, x: int, y: int, button: str):
        """Callback clic souris"""
        action = f"Clic {button} @ ({x}, {y})"
        self._capture_event(action, (x, y))
    
    def _on_keyboard_shortcut(self, shortcut: str):
        """Callback raccourci clavier"""
        self._capture_event(shortcut)
    
    def _on_typing_started(self, first_key: str):
        """Callback début de saisie"""
        action = f"Saisie: {first_key}..."
        self._capture_event(action)
    
    def _on_recording_started(self):
        """Callback démarrage enregistrement"""
        pass
    
    def _on_recording_stopped(self, path: str):
        """Callback arrêt enregistrement"""
        pass
    
    def _on_recording_paused(self):
        """Callback pause enregistrement"""
        pass
    
    def _on_recording_resumed(self):
        """Callback reprise enregistrement"""
        pass
    
    def _on_error(self, message: str):
        """Callback erreur"""
        QMessageBox.critical(self, "Erreur", message)
    
    def _update_timer_display(self):
        """Met à jour l'affichage du timer"""
        elapsed = self.recorder.get_elapsed_time()
        hours = int(elapsed // 3600)
        minutes = int((elapsed % 3600) // 60)
        seconds = int(elapsed % 60)
        self.timer_label.setText(f"⏱️ {hours:02d}:{minutes:02d}:{seconds:02d}")
    
    def _add_history_row(self, seq: int, type_str: str, filename: str, info: str):
        """Ajoute une ligne à l'historique"""
        row = self.history_table.rowCount()
        self.history_table.insertRow(row)
        
        self.history_table.setItem(row, 0, QTableWidgetItem(f"{seq:03d}"))
        self.history_table.setItem(row, 1, QTableWidgetItem(type_str))
        self.history_table.setItem(row, 2, QTableWidgetItem(filename))
        self.history_table.setItem(row, 3, QTableWidgetItem(info))
        
        # Scroll vers le bas
        self.history_table.scrollToBottom()
    
    def reset(self):
        """Réinitialise l'écran avec les valeurs par défaut"""
        self.input_name.setText(self._generate_default_project_name())
        self.input_path.setText(self._get_default_save_path())
        self.history_table.setRowCount(0)
        self.timer_label.setText("⏱️ 00:00:00")
        self.sequence_counter = 0
        
        # Rafraîchir les miniatures d'écran
        self.screen_selector.refresh_screens()
