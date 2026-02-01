"""
Enregistreur vidéo d'écran
"""

import cv2
import numpy as np
import mss
import time
import threading
from PySide6.QtCore import QObject, Signal
from typing import Optional
from datetime import datetime

from ..utils.constants import FPS


class ScreenRecorder(QObject):
    """Enregistreur vidéo d'écran avec pause/reprise"""
    
    # Signaux
    recording_started = Signal()
    recording_stopped = Signal(str)  # chemin du fichier
    recording_paused = Signal()
    recording_resumed = Signal()
    frame_captured = Signal(float)  # temps écoulé
    error_occurred = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.is_recording = False
        self.is_paused = False
        self.output_path: Optional[str] = None
        self.video_writer: Optional[cv2.VideoWriter] = None
        self.record_thread: Optional[threading.Thread] = None
        
        self.start_time = 0
        self.elapsed_time = 0
        self.pause_start_time = 0
        self.total_pause_time = 0
        
        self.fps = FPS
        self.frame_interval = 1.0 / self.fps
        
        # Capture d'écran - moniteur sélectionné
        self.selected_monitor = None  # Moniteur défini par l'utilisateur
        self.screen_width = 1920  # Valeurs par défaut
        self.screen_height = 1080
    
    def set_monitor(self, monitor_info: dict):
        """Définit le moniteur à enregistrer"""
        self.selected_monitor = monitor_info
        self.screen_width = monitor_info.get('width', 1920)
        self.screen_height = monitor_info.get('height', 1080)
        print(f"[DEBUG] Recorder: moniteur configuré {self.screen_width}x{self.screen_height}")
    
    def start_recording(self, output_path: str) -> bool:
        """Démarre l'enregistrement"""
        if self.is_recording:
            return False
        
        self.output_path = output_path
        
        # Configurer le writer vidéo
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(
            output_path,
            fourcc,
            self.fps,
            (self.screen_width, self.screen_height)
        )
        
        if not self.video_writer.isOpened():
            self.error_occurred.emit("Impossible de créer le fichier vidéo")
            return False
        
        self.is_recording = True
        self.is_paused = False
        self.start_time = time.time()
        self.elapsed_time = 0
        self.total_pause_time = 0
        
        # Démarrer le thread d'enregistrement
        self.record_thread = threading.Thread(target=self._record_loop, daemon=True)
        self.record_thread.start()
        
        self.recording_started.emit()
        return True
    
    def stop_recording(self) -> Optional[str]:
        """Arrête l'enregistrement et retourne le chemin du fichier"""
        if not self.is_recording:
            return None
        
        self.is_recording = False
        self.is_paused = False
        
        # Attendre la fin du thread
        if self.record_thread:
            self.record_thread.join(timeout=2.0)
        
        # Fermer le writer
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        
        # Calculer la durée finale
        self.elapsed_time = time.time() - self.start_time - self.total_pause_time
        
        self.recording_stopped.emit(self.output_path)
        return self.output_path
    
    def pause_recording(self):
        """Met en pause l'enregistrement"""
        if self.is_recording and not self.is_paused:
            self.is_paused = True
            self.pause_start_time = time.time()
            self.recording_paused.emit()
    
    def resume_recording(self):
        """Reprend l'enregistrement"""
        if self.is_recording and self.is_paused:
            self.total_pause_time += time.time() - self.pause_start_time
            self.is_paused = False
            self.recording_resumed.emit()
    
    def _record_loop(self):
        """Boucle principale d'enregistrement (dans un thread séparé)"""
        last_frame_time = time.time()
        
        # Créer mss dans ce thread (requis par la bibliothèque)
        try:
            sct = mss.mss()
            
            # Utiliser le moniteur sélectionné ou l'écran principal par défaut
            if self.selected_monitor:
                monitor = self.selected_monitor
            elif len(sct.monitors) > 1:
                monitor = sct.monitors[1]
            else:
                monitor = sct.monitors[0]
                
            print(f"[DEBUG] Enregistrement sur moniteur: {monitor}")
        except Exception as e:
            self.error_occurred.emit(f"Erreur initialisation capture: {str(e)}")
            return
        
        while self.is_recording:
            current_time = time.time()
            
            # Respecter le framerate
            if current_time - last_frame_time < self.frame_interval:
                time.sleep(0.001)
                continue
            
            # Ne pas enregistrer si en pause
            if self.is_paused:
                time.sleep(0.01)
                continue
            
            try:
                # Capturer l'écran
                screenshot = sct.grab(monitor)
                frame = np.array(screenshot)
                
                # Convertir BGRA -> BGR
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                
                # Ajouter le timer incrusté
                elapsed = current_time - self.start_time - self.total_pause_time
                frame = self._add_timer_overlay(frame, elapsed)
                
                # Écrire la frame
                self.video_writer.write(frame)
                
                # Émettre le signal de progression
                self.frame_captured.emit(elapsed)
                
                last_frame_time = current_time
                
            except Exception as e:
                self.error_occurred.emit(f"Erreur d'enregistrement: {str(e)}")
                break
        
        # Fermer mss proprement
        try:
            sct.close()
        except:
            pass
    
    def _add_timer_overlay(self, frame: np.ndarray, elapsed: float) -> np.ndarray:
        """Ajoute le timer incrusté sur la frame"""
        # Formater le temps
        hours = int(elapsed // 3600)
        minutes = int((elapsed % 3600) // 60)
        seconds = int(elapsed % 60)
        time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        
        # Configuration du texte
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.8
        thickness = 2
        color = (255, 255, 255)  # Blanc
        bg_color = (0, 0, 0)  # Noir
        
        # Position en haut à droite
        (text_width, text_height), baseline = cv2.getTextSize(time_str, font, font_scale, thickness)
        x = frame.shape[1] - text_width - 20
        y = text_height + 20
        
        # Dessiner le fond
        padding = 5
        cv2.rectangle(frame, 
                     (x - padding, y - text_height - padding),
                     (x + text_width + padding, y + padding),
                     bg_color, -1)
        
        # Dessiner le texte
        cv2.putText(frame, time_str, (x, y), font, font_scale, color, thickness)
        
        return frame
    
    def get_elapsed_time(self) -> float:
        """Retourne le temps écoulé depuis le début de l'enregistrement"""
        if not self.is_recording:
            return self.elapsed_time
        
        current_pause = 0
        if self.is_paused:
            current_pause = time.time() - self.pause_start_time
        
        return time.time() - self.start_time - self.total_pause_time - current_pause
    
    def get_video_duration(self, video_path: str) -> float:
        """Retourne la durée d'une vidéo en secondes"""
        try:
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            cap.release()
            
            if fps > 0:
                return frame_count / fps
            return 0.0
        except:
            return 0.0
