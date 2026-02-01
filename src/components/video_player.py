"""
Composant lecteur vidéo/image avec lecture continue de la timeline
Version avec DOUBLE LECTEUR pour transitions fluides sans écran noir
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSlider, QSizePolicy, QStackedWidget
)
from PySide6.QtCore import Signal, Qt, QTimer, QUrl
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget

import os
import cv2

from ..utils.constants import COLORS
from ..core.project_manager import MediaElement


class MediaPlayer(QWidget):
    """Lecteur vidéo/image avec double lecteur pour transitions fluides"""
    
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
        self.total_duration = 0
        self.global_position = 0
        
        # Double lecteur : index actif (0 ou 1)
        self.active_player_index = 0
        
        self._setup_ui()
        self._apply_styles()
        self._setup_players()
    
    def _setup_ui(self):
        """Configure l'interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # Stack avec 3 pages : video_a, video_b, image
        self.media_stack = QStackedWidget()
        self.media_stack.setMinimumHeight(300)
        self.media_stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.media_stack.setStyleSheet("background-color: black;")
        
        # Page 0: Vidéo A
        self.video_widget_a = QVideoWidget()
        self.video_widget_a.setStyleSheet("background-color: black;")
        self.media_stack.addWidget(self.video_widget_a)
        
        # Page 1: Vidéo B
        self.video_widget_b = QVideoWidget()
        self.video_widget_b.setStyleSheet("background-color: black;")
        self.media_stack.addWidget(self.video_widget_b)
        
        # Page 2: Image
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
        
        self.time_label = QLabel("00:00:00 / 00:00:00")
        self.time_label.setObjectName("timeLabel")
        controls.addWidget(self.time_label)
        
        controls.addStretch()
        
        volume_label = QLabel("🔊")
        controls.addWidget(volume_label)
        
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(80)
        self.volume_slider.setFixedWidth(100)
        self.volume_slider.valueChanged.connect(self._set_volume)
        controls.addWidget(self.volume_slider)
        
        layout.addLayout(controls)
        
        # Slider de position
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
    
    def _setup_players(self):
        """Configure les deux lecteurs vidéo"""
        # Lecteur A
        self.player_a = QMediaPlayer()
        self.audio_a = QAudioOutput()
        self.player_a.setAudioOutput(self.audio_a)
        self.player_a.setVideoOutput(self.video_widget_a)
        self.player_a.positionChanged.connect(lambda pos: self._on_position_changed(0, pos))
        self.player_a.mediaStatusChanged.connect(lambda status: self._on_status_changed(0, status))
        self.audio_a.setVolume(0.8)
        
        # Lecteur B
        self.player_b = QMediaPlayer()
        self.audio_b = QAudioOutput()
        self.player_b.setAudioOutput(self.audio_b)
        self.player_b.setVideoOutput(self.video_widget_b)
        self.player_b.positionChanged.connect(lambda pos: self._on_position_changed(1, pos))
        self.player_b.mediaStatusChanged.connect(lambda status: self._on_status_changed(1, status))
        self.audio_b.setVolume(0.8)
        
        # Références pour basculer facilement
        self.players = [self.player_a, self.player_b]
        self.audio_outputs = [self.audio_a, self.audio_b]
        
        # Timer pour les images
        self.image_timer = QTimer()
        self.image_timer.timeout.connect(self._on_image_timer)
        self.image_display_time = 0
        
        # État de préchargement
        self.preloaded_index = -1  # Index de l'élément préchargé
        self.preload_player_index = -1  # Lecteur utilisé pour le préchargement
        self.next_ready = False  # Le prochain élément est prêt
    
    def _get_active_player(self):
        """Retourne le lecteur actif"""
        return self.players[self.active_player_index]
    
    def _get_inactive_player(self):
        """Retourne le lecteur inactif (pour préchargement)"""
        return self.players[1 - self.active_player_index]
    
    def _get_inactive_player_index(self):
        """Retourne l'index du lecteur inactif"""
        return 1 - self.active_player_index
    
    def set_timeline(self, elements: list, project_path: str):
        """Définit la timeline complète à lire"""
        self.elements = elements
        self.project_path = project_path
        self.current_index = 0
        self.global_position = 0
        self.preloaded_index = -1
        self.next_ready = False
        
        self.total_duration = sum(e.duration for e in elements)
        self._update_time_label()
        
        if elements:
            self._load_element_at_index(0)
            self._preload_next()
    
    def _load_element_at_index(self, index: int):
        """Charge l'élément à l'index donné dans le lecteur actif"""
        if index < 0 or index >= len(self.elements):
            return False
        
        self.current_index = index
        self.current_element = self.elements[index]
        
        file_path = os.path.join(self.project_path, self.current_element.filename)
        if not os.path.exists(file_path):
            return False
        
        if self.current_element.type == "video":
            self._load_video_to_player(self.active_player_index, file_path)
            self.media_stack.setCurrentIndex(self.active_player_index)
        else:
            self._load_image(file_path)
        
        self.element_changed.emit(self.current_element)
        return True
    
    def _load_video_to_player(self, player_index: int, path: str):
        """Charge une vidéo dans un lecteur spécifique"""
        player = self.players[player_index]
        self.image_timer.stop()
        player.setSource(QUrl.fromLocalFile(path))
    
    def _load_image(self, path: str):
        """Charge une image"""
        self.players[0].stop()
        self.players[1].stop()
        self.media_stack.setCurrentIndex(2)  # Page image
        
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            target_size = self.media_stack.size()
            if target_size.width() > 0 and target_size.height() > 0:
                scaled = pixmap.scaled(
                    target_size,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.image_label.setPixmap(scaled)
            else:
                self.image_label.setPixmap(pixmap)
        
        self.image_display_time = 0
    
    def _preload_next(self):
        """Précharge l'élément suivant dans le lecteur inactif"""
        next_index = self.current_index + 1
        if next_index >= len(self.elements):
            self.preloaded_index = -1
            self.next_ready = False
            return
        
        next_element = self.elements[next_index]
        
        if next_element.type == "video":
            # Précharger la vidéo dans le lecteur inactif
            inactive_index = self._get_inactive_player_index()
            file_path = os.path.join(self.project_path, next_element.filename)
            if os.path.exists(file_path):
                self.preload_player_index = inactive_index
                self.preloaded_index = next_index
                self.next_ready = False
                self.players[inactive_index].setSource(QUrl.fromLocalFile(file_path))
        else:
            # Les images se chargent instantanément, pas besoin de précharger
            self.preloaded_index = next_index
            self.next_ready = True
    
    def _on_position_changed(self, player_index: int, position_ms: int):
        """Callback position vidéo"""
        # Ignorer si ce n'est pas le lecteur actif
        if player_index != self.active_player_index:
            return
        
        if not self.slider_dragging and self.current_element:
            element_position = position_ms / 1000.0
            start_time = sum(self.elements[i].duration for i in range(self.current_index))
            self.global_position = start_time + element_position
            
            self._update_time_label()
            self._update_slider_position()
            self.position_changed.emit(self.global_position)
    
    def _on_status_changed(self, player_index: int, status):
        """Callback statut média"""
        if status == QMediaPlayer.EndOfMedia:
            # Seulement si c'est le lecteur actif qui a fini
            if player_index == self.active_player_index:
                self._play_next_element()
        
        elif status == QMediaPlayer.LoadedMedia or status == QMediaPlayer.BufferedMedia:
            # Un média est prêt
            if player_index == self.preload_player_index and self.preloaded_index == self.current_index + 1:
                # Le prochain élément est prêt pour une transition fluide
                self.next_ready = True
            
            # Si c'est le lecteur actif et qu'on est en lecture, démarrer
            if player_index == self.active_player_index and self.is_playing:
                if self.current_element and self.current_element.type == "video":
                    self.media_stack.setCurrentIndex(self.active_player_index)
                    self.players[player_index].play()
    
    def _play_next_element(self):
        """Passe à l'élément suivant avec transition fluide"""
        next_index = self.current_index + 1
        
        if next_index >= len(self.elements):
            # Fin de la timeline - RESTER À LA FIN (ne pas revenir au début)
            self.is_playing = False
            self.image_timer.stop()
            # Garder la position à la fin
            self.global_position = self.total_duration
            self._update_time_label()
            self._update_slider_position()
            self.playback_finished.emit()
            return
        
        next_element = self.elements[next_index]
        was_playing = self.is_playing
        
        if next_element.type == "video":
            # Transition vers une vidéo
            if self.next_ready and self.preloaded_index == next_index:
                # Switch instantané vers le lecteur préchargé
                self.active_player_index = self.preload_player_index
                self.current_index = next_index
                self.current_element = next_element
                
                # Afficher et démarrer
                self.media_stack.setCurrentIndex(self.active_player_index)
                if was_playing:
                    self.is_playing = True
                    self.players[self.active_player_index].play()
                
                self.element_changed.emit(self.current_element)
                
                # Précharger le suivant
                self._preload_next()
            else:
                # Pas préchargé, charger normalement (peut causer un délai)
                self._load_element_at_index(next_index)
                if was_playing:
                    self.is_playing = True
                self._preload_next()
        else:
            # Transition vers une image (instantané)
            self.current_index = next_index
            self.current_element = next_element
            
            file_path = os.path.join(self.project_path, self.current_element.filename)
            self._load_image(file_path)
            
            self.element_changed.emit(self.current_element)
            
            if was_playing:
                self.is_playing = True
                self.image_display_time = 0
                self.image_timer.start(100)
            
            # Précharger le suivant pendant l'affichage de l'image
            self._preload_next()
    
    def _on_image_timer(self):
        """Timer pour les images"""
        if not self.is_playing:
            return
        
        self.image_display_time += 0.1
        duration = self.current_element.duration if self.current_element else 2.0
        
        start_time = sum(self.elements[i].duration for i in range(self.current_index))
        self.global_position = start_time + self.image_display_time
        
        self._update_time_label()
        self._update_slider_position()
        self.position_changed.emit(self.global_position)
        
        if self.image_display_time >= duration:
            self.image_timer.stop()
            self._play_next_element()
    
    def load_element(self, element: MediaElement, project_path: str):
        """Charge un élément spécifique"""
        self.project_path = project_path
        
        for i, e in enumerate(self.elements):
            if e.id == element.id:
                self._load_element_at_index(i)
                self.global_position = sum(self.elements[j].duration for j in range(i))
                self._update_time_label()
                self._update_slider_position()
                self._preload_next()
                return
        
        # Élément pas dans la liste
        self.current_element = element
        file_path = os.path.join(project_path, element.filename)
        
        if os.path.exists(file_path):
            if element.type == "video":
                self._load_video_to_player(self.active_player_index, file_path)
                self.media_stack.setCurrentIndex(self.active_player_index)
            else:
                self._load_image(file_path)
    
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
            self.players[self.active_player_index].play()
        else:
            self.image_timer.start(100)
    
    def _pause(self):
        """Met en pause"""
        self.is_playing = False
        
        if self.current_element and self.current_element.type == "video":
            self.players[self.active_player_index].pause()
        else:
            self.image_timer.stop()
    
    def _stop(self):
        """Arrête et revient au début"""
        self.is_playing = False
        self.image_timer.stop()
        self.players[0].stop()
        self.players[1].stop()
        
        self.global_position = 0
        self.current_index = 0
        self.active_player_index = 0
        
        if self.elements:
            self._load_element_at_index(0)
            self._preload_next()
        
        self._update_time_label()
        self._update_slider_position()
    
    def _update_time_label(self):
        """Met à jour le label de temps"""
        current = min(self.global_position, self.total_duration)
        self.time_label.setText(f"{self._format_time(current)} / {self._format_time(self.total_duration)}")
    
    def _format_time(self, seconds: float) -> str:
        """Formate le temps"""
        s = int(seconds)
        return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"
    
    def _update_slider_position(self):
        """Met à jour le slider"""
        if not self.slider_dragging and self.total_duration > 0:
            progress = int((self.global_position / self.total_duration) * 1000)
            self.position_slider.setValue(progress)
    
    def _on_slider_pressed(self):
        self.slider_dragging = True
    
    def _on_slider_released(self):
        self.slider_dragging = False
        self._seek_to_position(self.position_slider.value() / 1000.0 * self.total_duration)
    
    def _on_slider_moved(self, value: int):
        if self.slider_dragging:
            position = (value / 1000.0) * self.total_duration
            self.time_label.setText(f"{self._format_time(position)} / {self._format_time(self.total_duration)}")
    
    def _seek_to_position(self, target_seconds: float):
        """Seek à une position"""
        if not self.elements:
            return
        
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
            target_index = len(self.elements) - 1
            position_in_element = self.elements[-1].duration
        
        if target_index != self.current_index:
            was_playing = self.is_playing
            self._load_element_at_index(target_index)
            if was_playing:
                self.is_playing = True
            self._preload_next()
        
        self.global_position = target_seconds
        
        if self.current_element.type == "video":
            self.players[self.active_player_index].setPosition(int(position_in_element * 1000))
            if self.is_playing:
                self.players[self.active_player_index].play()
        else:
            self.image_display_time = position_in_element
            if self.is_playing:
                self.image_timer.start(100)
        
        self._update_time_label()
        self.position_changed.emit(self.global_position)
    
    def _set_volume(self, value: int):
        """Règle le volume"""
        vol = value / 100
        self.audio_a.setVolume(vol)
        self.audio_b.setVolume(vol)
    
    def get_global_position(self) -> float:
        return self.global_position
    
    def seek_to_global_position(self, time_seconds: float):
        """Méthode publique pour seek"""
        self._seek_to_position(time_seconds)
    
    def scrub_to_position(self, time_seconds: float):
        """
        Scrubbing: affiche la frame à la position donnée sans démarrer la lecture.
        Utilisé quand l'utilisateur drag le curseur de la timeline.
        """
        if not self.elements:
            return
        
        # Limiter au temps total
        time_seconds = max(0, min(time_seconds, self.total_duration))
        
        # Trouver l'élément et la position dans cet élément
        cumulative = 0
        target_index = 0
        position_in_element = 0
        
        for i, element in enumerate(self.elements):
            if cumulative + element.duration > time_seconds:
                target_index = i
                position_in_element = time_seconds - cumulative
                break
            cumulative += element.duration
        else:
            target_index = len(self.elements) - 1
            position_in_element = self.elements[-1].duration
        
        target_element = self.elements[target_index]
        file_path = os.path.join(self.project_path, target_element.filename)
        
        if not os.path.exists(file_path):
            return
        
        # Mettre à jour la position globale
        self.global_position = time_seconds
        self._update_time_label()
        self._update_slider_position()
        
        if target_element.type == "video":
            # Extraire la frame avec OpenCV
            self._show_video_frame(file_path, position_in_element)
        else:
            # Image - la charger directement
            self._load_image(file_path)
        
        # Mettre à jour l'élément courant sans charger dans le lecteur vidéo
        self.current_index = target_index
        self.current_element = target_element
    
    def _show_video_frame(self, video_path: str, position_seconds: float):
        """
        Extrait et affiche une frame spécifique d'une vidéo.
        Utilisé pour le scrubbing.
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return
            
            # Convertir la position en millisecondes
            position_ms = position_seconds * 1000
            cap.set(cv2.CAP_PROP_POS_MSEC, position_ms)
            
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                # Convertir BGR -> RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = frame_rgb.shape
                bytes_per_line = ch * w
                
                # Créer QImage et QPixmap
                qimg = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(qimg)
                
                # Afficher dans le label d'image (page 2 du stack)
                target_size = self.media_stack.size()
                if target_size.width() > 0 and target_size.height() > 0:
                    scaled = pixmap.scaled(
                        target_size,
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                    self.image_label.setPixmap(scaled)
                else:
                    self.image_label.setPixmap(pixmap)
                
                # Afficher la page image (pas vidéo)
                self.media_stack.setCurrentIndex(2)
        except Exception as e:
            print(f"Erreur scrubbing: {e}")
    
    def finish_scrubbing(self, time_seconds: float):
        """
        Appelé quand l'utilisateur termine le scrubbing (relâche le curseur).
        Charge correctement l'élément dans le lecteur vidéo.
        """
        self._seek_to_position(time_seconds)
