"""
Capture d'écran avec annotations
"""

import mss
import numpy as np
from PIL import Image, ImageDraw
from typing import Optional, Tuple
import os

from ..utils.constants import CLICK_CIRCLE_COLOR, CLICK_CIRCLE_RADIUS, CLICK_CIRCLE_THICKNESS


class ScreenCapture:
    """Gère les captures d'écran avec annotations"""
    
    def __init__(self):
        self.sct = mss.mss()
        self.monitor = self.sct.monitors[1] if len(self.sct.monitors) > 1 else self.sct.monitors[0]
    
    def set_monitor(self, monitor_info: dict):
        """Définit le moniteur à capturer"""
        self.monitor = monitor_info
        print(f"[DEBUG] Screenshot: moniteur configuré {monitor_info.get('width')}x{monitor_info.get('height')}")
    
    def capture(self, output_path: str, click_position: Optional[Tuple[int, int]] = None) -> bool:
        """
        Capture l'écran et sauvegarde en PNG
        
        Args:
            output_path: Chemin de sauvegarde
            click_position: Position (x, y) du clic pour ajouter un cercle rouge
            
        Returns:
            True si succès
        """
        try:
            # Recréer mss pour éviter les problèmes de thread
            with mss.mss() as sct:
                # Capturer l'écran
                screenshot = sct.grab(self.monitor)
                
                # Convertir en image PIL
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                
                # Ajuster la position du clic par rapport au moniteur
                if click_position:
                    # Convertir la position absolue en position relative au moniteur
                    monitor_x = self.monitor.get('left', 0)
                    monitor_y = self.monitor.get('top', 0)
                    relative_x = click_position[0] - monitor_x
                    relative_y = click_position[1] - monitor_y
                    
                    # Vérifier que le clic est dans le moniteur
                    if 0 <= relative_x <= self.monitor.get('width', 0) and \
                       0 <= relative_y <= self.monitor.get('height', 0):
                        img = self._add_click_annotation(img, (relative_x, relative_y))
                
                # Créer le dossier si nécessaire
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # Sauvegarder
                img.save(output_path, "PNG")
                return True
            
        except Exception as e:
            print(f"Erreur de capture: {e}")
            return False
    
    def _add_click_annotation(self, img: Image.Image, position: Tuple[int, int]) -> Image.Image:
        """
        Ajoute un cercle rouge à la position du clic
        
        Args:
            img: Image PIL
            position: Position (x, y) du clic
            
        Returns:
            Image avec annotation
        """
        draw = ImageDraw.Draw(img)
        x, y = position
        
        # Dessiner le cercle
        bbox = [
            x - CLICK_CIRCLE_RADIUS,
            y - CLICK_CIRCLE_RADIUS,
            x + CLICK_CIRCLE_RADIUS,
            y + CLICK_CIRCLE_RADIUS
        ]
        
        # Cercle extérieur (contour)
        draw.ellipse(bbox, outline=CLICK_CIRCLE_COLOR, width=CLICK_CIRCLE_THICKNESS)
        
        # Point central
        center_radius = 3
        center_bbox = [
            x - center_radius,
            y - center_radius,
            x + center_radius,
            y + center_radius
        ]
        draw.ellipse(center_bbox, fill=CLICK_CIRCLE_COLOR)
        
        return img
    
    def capture_region(self, output_path: str, region: Tuple[int, int, int, int]) -> bool:
        """
        Capture une région spécifique de l'écran
        
        Args:
            output_path: Chemin de sauvegarde
            region: (x, y, width, height)
            
        Returns:
            True si succès
        """
        try:
            x, y, width, height = region
            monitor = {
                "left": x,
                "top": y,
                "width": width,
                "height": height
            }
            
            screenshot = self.sct.grab(monitor)
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            img.save(output_path, "PNG")
            return True
            
        except Exception as e:
            print(f"Erreur de capture région: {e}")
            return False
