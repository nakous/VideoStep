"""
Export du projet en MP4 final - Version OpenCV (sans moviepy)
"""

import os
import cv2
import numpy as np
from PySide6.QtCore import QObject, Signal, QThread
from typing import List, Optional

from .project_manager import Project, MediaElement
from ..utils.constants import FPS, CAPTURE_DURATION


class ExportWorker(QThread):
    """Worker thread pour l'export"""
    
    progress = Signal(int, str)  # pourcentage, message
    finished = Signal(str)  # chemin du fichier
    error = Signal(str)
    
    def __init__(self, project: Project, output_path: str):
        super().__init__()
        self.project = project
        self.output_path = output_path
        self.fps = FPS
    
    def run(self):
        """Exécute l'export"""
        try:
            # Récupérer les dimensions depuis la première vidéo ou image
            width, height = self._get_dimensions()
            if width == 0 or height == 0:
                self.error.emit("Impossible de déterminer les dimensions de la vidéo")
                return
            
            # Créer le writer de sortie
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(self.output_path, fourcc, self.fps, (width, height))
            
            if not out.isOpened():
                self.error.emit("Impossible de créer le fichier de sortie")
                return
            
            total = len(self.project.elements)
            
            for i, element in enumerate(self.project.elements):
                progress = int((i / total) * 95)
                self.progress.emit(progress, f"Traitement de {element.filename}...")
                
                file_path = os.path.join(self.project.path, element.filename)
                
                if not os.path.exists(file_path):
                    self.error.emit(f"Fichier non trouvé: {file_path}")
                    out.release()
                    return
                
                if element.type == "video":
                    self._add_video(out, file_path, width, height)
                elif element.type == "capture":
                    self._add_image(out, file_path, width, height)
            
            self.progress.emit(98, "Finalisation...")
            out.release()
            
            self.progress.emit(100, "Export terminé!")
            self.finished.emit(self.output_path)
            
        except Exception as e:
            self.error.emit(f"Erreur d'export: {str(e)}")
    
    def _get_dimensions(self) -> tuple:
        """Récupère les dimensions depuis le premier élément"""
        for element in self.project.elements:
            file_path = os.path.join(self.project.path, element.filename)
            
            if element.type == "video":
                cap = cv2.VideoCapture(file_path)
                if cap.isOpened():
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    cap.release()
                    return width, height
            else:
                img = cv2.imread(file_path)
                if img is not None:
                    return img.shape[1], img.shape[0]
        
        return 0, 0
    
    def _add_video(self, out: cv2.VideoWriter, video_path: str, target_width: int, target_height: int):
        """Ajoute une vidéo au fichier de sortie"""
        cap = cv2.VideoCapture(video_path)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Redimensionner si nécessaire
            if frame.shape[1] != target_width or frame.shape[0] != target_height:
                frame = cv2.resize(frame, (target_width, target_height))
            
            out.write(frame)
        
        cap.release()
    
    def _add_image(self, out: cv2.VideoWriter, image_path: str, target_width: int, target_height: int):
        """Ajoute une image (2 secondes) au fichier de sortie"""
        img = cv2.imread(image_path)
        
        if img is None:
            return
        
        # Redimensionner si nécessaire
        if img.shape[1] != target_width or img.shape[0] != target_height:
            img = cv2.resize(img, (target_width, target_height))
        
        # Écrire l'image pendant CAPTURE_DURATION secondes
        frames_count = int(self.fps * CAPTURE_DURATION)
        for _ in range(frames_count):
            out.write(img)


class VideoExporter(QObject):
    """Gestionnaire d'export vidéo"""
    
    progress = Signal(int, str)
    finished = Signal(str)
    error = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.worker: Optional[ExportWorker] = None
    
    def export(self, project: Project, output_path: str):
        """Lance l'export du projet"""
        if self.worker and self.worker.isRunning():
            self.error.emit("Un export est déjà en cours")
            return
        
        self.worker = ExportWorker(project, output_path)
        self.worker.progress.connect(self.progress.emit)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self.error.emit)
        self.worker.start()
    
    def _on_finished(self, path: str):
        """Callback quand l'export est terminé"""
        self.finished.emit(path)
    
    def cancel(self):
        """Annule l'export en cours"""
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
            self.worker.wait()
