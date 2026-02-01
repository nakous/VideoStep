"""
Composant lecteur vidéo/image avec lecture continue de la timeline
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSlider, QSizePolicy, QStackedWidget, QFrame
)
from PySide6.QtCore import Signal, Qt, QTimer, QUrl
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget

import os

from ..utils.constants import COLORS
from ..core.project_manager import MediaElement


class MediaPlayer(QWidget):
    """Lecteur vidéo/image avec lecture continue de toute la timeline"""
    
    position_changed = Signal(float)  # position globale en secondes
    element_changed = Signal(object)  # élément courant (MediaElement)
    playback_finished = Signal()
    
    def __init__(self):
        super().__init__()
        # Éléments de la timeline
        self.elements = []
        self.project_path = ""
        self.current_index = 0
        self.current_element = None
        
        # État de lecture
        self.is_playing = False
        self.total_duration = 0  # Durée totale en secondes
        self.global_position = 0  # Position globale en secondes
        
        self._setup_ui()
        self._apply_styles()
        self._setup_player()
    
    def _setup_ui(self):
        """Configure l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # Conteneur empilé pour vidéo/image (taille fixe)
        self.media_stack = QStackedWidget()
        self.media_stack.setMinimumHeight(300)
        self.media_stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.media_stack.setStyleSheet("background-color: black;")
        
        # Page 0: Vidéo
        self.video_widget = QVideoWidget()
        self.video_widget.setStyleSheet("background-color: black;")
        self.media_stack.addWidget(self.video_widget)
        
        # Page 1: Image
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background-color: black;")
        self.image_label.setScaledContents(False)
        self.media_stack.addWidget(self.image_label)
        
        layout.addWidget(self.media_stack)
        
        # Contrôles
        controls = QHBoxLayout()
        controls.setSpacing(10)
        
        self.btn_play = QPushButton("▶️")
        self.btn_play.setObjectName("btnControl")
        self.btn_play.setFixedSize(40, 40)
        self.btn_play.clicked.connect(self._toggle_play)
        controls.addWidget(self.btn_play)
        
        self.btn_pause = QPushButton("⏸️")
        self.btn_pause.setObjectName("btnControl")
        self.btn_pause.setFixedSize(40, 40)
        self.btn_pause.clicked.connect(self._pause)
        controls.addWidget(self.btn_pause)
        
        self.btn_stop = QPushButton("⏹️")
        self.btn_stop.setObjectName("btnControl")
        self.btn_stop.setFixedSize(40, 40)
        self.btn_stop.clicked.connect(self._stop)
        controls.addWidget(self.btn_stop)
        
        controls.addSpacing(20)
        
        # Timer (temps courant / temps total de la timeline)
        self.time_label = QLabel("00:00:00 / 00:00:00")
        self.time_label.setObjectName("timeLabel")
        controls.addWidget(self.time_label)
        
        controls.addStretch()
        
        # Volume
        volume_label = QLabel("🔊")
        controls.addWidget(volume_label)
        
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(80)
        self.volume_slider.setFixedWidth(100)
        self.volume_slider.valueChanged.connect(self._set_volume)
        controls.addWidget(self.volume_slider)
        
        layout.addLayout(controls)
        
        # Slider de position GLOBAL (toute la timeline)
        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.setRange(0, 1000)
        self.position_slider.sliderPressed.connect(self._on_slider_pressed)
        self.position_slider.sliderReleased.connect(self._on_slider_released)
        self.position_slider.sliderMoved.connect(self._on_slider_moved)
        self.slider_dragging = False
        layout.addWidget(self.position_slider)
    
    def _apply_styles(self):
        """Applique les styles"""
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['surface']};
            }}
            
            #btnControl {{
                background-color: {COLORS['secondary']};
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }}
            
            #btnControl:hover {{
                background-color: {COLORS['primary']};
            }}
            
            #timeLabel {{
                color: {COLORS['text']};
                font-family: 'Consolas', monospace;
            }}
            
            QSlider::groove:horizontal {{
                height: 6px;
                background: {COLORS['secondary']};
                border-radius: 3px;
            }}
            
            QSlider::handle:horizontal {{
                background: {COLORS['primary']};
                width: 14px;
                height: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }}
            
            QSlider::sub-page:horizontal {{
                background: {COLORS['primary']};
                border-radius: 3px;
            }}
        """)
    
    def _setup_player(self):
        """Configure le lecteur multimédia"""
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.player.setVideoOutput(self.video_widget)
        
        self.player.positionChanged.connect(self._on_video_position_changed)
        self.player.mediaStatusChanged.connect(self._on_media_status_changed)
        
        self.audio_output.setVolume(0.8)
        
        # Timer pour les images
        self.image_timer = QTimer()
        self.image_timer.timeout.connect(self._on_image_timer)
        self.image_display_time = 0
        
        # Flag pour savoir si on attend que le média soit prêt
        self.waiting_for_media_ready = False
    
    def set_timeline(self, elements: list, project_path: str):
        """Définit la timeline complète à lire"""
        self.elements = elements
        self.project_path = project_path
        self.current_index = 0
        self.global_position = 0
        
        # Calculer la durée totale
        self.total_duration = sum(e.duration for e in elements)
        
        # Mettre à jour l'affichage
        self._update_time_label()
        
        # Charger le premier élément
        if elements:
            self._load_element_at_index(0)
    
    def _load_element_at_index(self, index: int):
        """Charge l'élément à l'index donné"""
        if index < 0 or index >= len(self.elements):
            return False
        
        self.current_index = index
        self.current_element = self.elements[index]
        
        file_path = os.path.join(self.project_path, self.current_element.filename)
        
        if not os.path.exists(file_path):
            return False
        
        if self.current_element.type == "video":
            self._load_video(file_path)
        else:
            self._load_image(file_path)
        
        # Émettre le signal de changement d'élément
        self.element_changed.emit(self.current_element)
        return True
    
    def load_element(self, element: MediaElement, project_path: str):
        """Charge un élément spécifique (compatibilité)"""
        self.project_path = project_path
        
        # Trouver l'index de l'élément dans la liste
        for i, e in enumerate(self.elements):
            if e.id == element.id:
                self._load_element_at_index(i)
                # Calculer la position globale
                self.global_position = sum(self.elements[j].duration for j in range(i))
                self._update_time_label()
                self._update_slider_position()
                return
        
        # Si l'élément n'est pas dans la liste, le charger directement
        self.current_element = element
        file_path = os.path.join(project_path, element.filename)
        
        if os.path.exists(file_path):
            if element.type == "video":
                self._load_video(file_path)
            else:
                self._load_image(file_path)
    
    def _load_video(self, path: str):
        """Charge une vidéo"""
        self.image_timer.stop()
        # Ne pas changer de page tout de suite - attendre que la vidéo soit prête
        self.waiting_for_media_ready = self.is_playing
        self.player.setSource(QUrl.fromLocalFile(path))
    
    def _load_image(self, path: str):
        """Charge une image"""
        self.media_stack.setCurrentIndex(1)  # Afficher la page image
        self.player.stop()
        
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            scaled = pixmap.scaled(
                self.image_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.image_label.setPixmap(scaled)
        
        self.image_display_time = 0
    
    def _toggle_play(self):
        """Toggle lecture/pause"""
        if self.is_playing:
            self._pause()
        else:
            self.play()
    
    def play(self):
        """Démarre la lecture"""
        if not self.elements:
            return
        
        self.is_playing = True
        
        if self.current_element and self.current_element.type == "video":
            self.player.play()
        else:
            # Pour les images, démarrer le timer
            self.image_timer.start(100)
    
    def _pause(self):
        """Met en pause"""
        self.is_playing = False
        
        if self.current_element and self.current_element.type == "video":
            self.player.pause()
        else:
            self.image_timer.stop()
    
    def _stop(self):
        """Arrête la lecture et revient au début"""
        self.is_playing = False
        self.image_timer.stop()
        self.player.stop()
        
        self.global_position = 0
        self.current_index = 0
        
        if self.elements:
            self._load_element_at_index(0)
        
        self._update_time_label()
        self._update_slider_position()
    
    def _on_video_position_changed(self, position_ms: int):
        """Callback changement de position vidéo"""
        if not self.slider_dragging and self.current_element:
            # Calculer la position dans l'élément courant
            element_position = position_ms / 1000.0
            
            # Calculer la position globale
            start_time = sum(self.elements[i].duration for i in range(self.current_index))
            self.global_position = start_time + element_position
            
            self._update_time_label()
            self._update_slider_position()
            self.position_changed.emit(self.global_position)
    
    def _on_media_status_changed(self, status):
        """Callback changement de statut média"""
        if status == QMediaPlayer.EndOfMedia:
            self._play_next_element()
        elif status == QMediaPlayer.LoadedMedia or status == QMediaPlayer.BufferedMedia:
            # Le média est prêt - afficher la page vidéo
            self.media_stack.setCurrentIndex(0)
            if self.waiting_for_media_ready:
                self.waiting_for_media_ready = False
                self.player.play()
    
    def _on_image_timer(self):
        """Timer pour l'affichage des images"""
        if not self.is_playing:
            return
        
        self.image_display_time += 0.1
        duration = self.current_element.duration if self.current_element else 2.0
        
        # Mettre à jour la position globale
        start_time = sum(self.elements[i].duration for i in range(self.current_index))
        self.global_position = start_time + self.image_display_time
        
        self._update_time_label()
        self._update_slider_position()
        self.position_changed.emit(self.global_position)
        
        # Vérifier si l'image est terminée
        if self.image_display_time >= duration:
            self.image_timer.stop()
            self._play_next_element()
    
    def _play_next_element(self):
        """Passe à l'élément suivant"""
        next_index = self.current_index + 1
        
        if next_index < len(self.elements):
            # Garder l'état de lecture actuel
            was_playing = self.is_playing
            
            self._load_element_at_index(next_index)
            
            if was_playing:
                self.is_playing = True
                if self.current_element.type == "video":
                    # La lecture sera démarrée automatiquement quand le média sera prêt
                    # grâce à waiting_for_media_ready
                    pass
                else:
                    self.image_display_time = 0
                    self.image_timer.start(100)
        else:
            # Fin de la timeline
            self.is_playing = False
            self.playback_finished.emit()
    
    def _update_time_label(self):
        """Met à jour le label de temps"""
        # Ne jamais afficher un temps courant supérieur au total
        current = min(self.global_position, self.total_duration)
        total = self.total_duration
        cur_str = self._format_time(current)
        tot_str = self._format_time(total)
        
        self.time_label.setText(f"{cur_str} / {tot_str}")
    
    def _format_time(self, seconds: float) -> str:
        """Formate le temps en HH:MM:SS"""
        s = int(seconds)
        hours = s // 3600
        minutes = (s % 3600) // 60
        secs = s % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def _update_slider_position(self):
        """Met à jour la position du slider"""
        if not self.slider_dragging and self.total_duration > 0:
            progress = int((self.global_position / self.total_duration) * 1000)
            self.position_slider.setValue(progress)
    
    def _on_slider_pressed(self):
        """Callback quand le slider est pressé"""
        self.slider_dragging = True
    
    def _on_slider_released(self):
        """Callback quand le slider est relâché"""
        self.slider_dragging = False
        self._seek_to_position(self.position_slider.value() / 1000.0 * self.total_duration)
    
    def _on_slider_moved(self, value: int):
        """Callback quand le slider est déplacé"""
        if self.slider_dragging:
            # Mettre à jour l'affichage du temps pendant le déplacement
            position = (value / 1000.0) * self.total_duration
            self.time_label.setText(f"{self._format_time(position)} / {self._format_time(self.total_duration)}")
    
    def _seek_to_position(self, target_seconds: float):
        """Se déplace à une position spécifique dans la timeline"""
        if not self.elements:
            return
        
        # Trouver l'élément correspondant
        cumulative = 0
        target_index = 0
        position_in_element = 0
        
        for i, element in enumerate(self.elements):
            if cumulative + element.duration > target_seconds:
                target_index = i
                position_in_element = target_seconds - cumulative
                break
            cumulative += element.duration
        else:
            # On est à la fin
            target_index = len(self.elements) - 1
            position_in_element = self.elements[-1].duration
        
        # Charger l'élément si différent
        if target_index != self.current_index:
            was_playing = self.is_playing
            self._load_element_at_index(target_index)
            if was_playing:
                self.is_playing = True
        
        # Seek dans l'élément
        self.global_position = target_seconds
        
        if self.current_element.type == "video":
            self.player.setPosition(int(position_in_element * 1000))
            if self.is_playing:
                self.player.play()
        else:
            self.image_display_time = position_in_element
            if self.is_playing:
                self.image_timer.start(100)
        
        self._update_time_label()
        self.position_changed.emit(self.global_position)
    
    def _set_volume(self, value: int):
        """Règle le volume"""
        self.audio_output.setVolume(value / 100)
    
    def get_global_position(self) -> float:
        """Retourne la position globale actuelle en secondes"""
        return self.global_position
    
    def seek_to_global_position(self, time_seconds: float):
        """Se déplace à une position globale spécifique (méthode publique)"""
        self._seek_to_position(time_seconds)
