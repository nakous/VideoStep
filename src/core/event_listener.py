"""
Écoute des événements souris et clavier
"""

from pynput import mouse, keyboard
from PySide6.QtCore import QObject, Signal, QTimer
from typing import Set, Optional
import time


class EventListener(QObject):
    """Écoute les événements souris et clavier"""
    
    # Signaux émis lors des événements
    mouse_clicked = Signal(int, int, str)  # x, y, button
    keyboard_shortcut = Signal(str)  # combinaison de touches
    keyboard_typing_started = Signal(str)  # première touche de saisie
    keyboard_typing_ended = Signal()  # fin de saisie (focus out détecté)
    
    # Délai pour détecter la fin de saisie (en ms)
    TYPING_TIMEOUT_MS = 1500
    
    def __init__(self):
        super().__init__()
        self.mouse_listener: Optional[mouse.Listener] = None
        self.keyboard_listener: Optional[keyboard.Listener] = None
        
        self.is_listening = False
        self.pressed_keys: Set[str] = set()
        self.is_typing = False
        self.last_key_time = 0
        self.modifier_keys = {'ctrl', 'alt', 'shift', 'cmd', 'win'}
        
        # Timer pour détecter la fin de saisie
        self.typing_timer = QTimer()
        self.typing_timer.setSingleShot(True)
        self.typing_timer.timeout.connect(self._on_typing_timeout)
        
    def start(self):
        """Démarre l'écoute des événements"""
        if self.is_listening:
            return
            
        self.is_listening = True
        self.pressed_keys.clear()
        self.is_typing = False
        
        try:
            # Listener souris
            self.mouse_listener = mouse.Listener(
                on_click=self._on_mouse_click
            )
            self.mouse_listener.start()
            
            # Listener clavier
            self.keyboard_listener = keyboard.Listener(
                on_press=self._on_key_press,
                on_release=self._on_key_release
            )
            self.keyboard_listener.start()
        except Exception as e:
            print(f"Erreur démarrage event listener: {e}")
            self.is_listening = False
    
    def stop(self):
        """Arrête l'écoute des événements"""
        self.is_listening = False
        
        # Arrêter le timer de saisie
        self.typing_timer.stop()
        
        try:
            if self.mouse_listener:
                self.mouse_listener.stop()
                self.mouse_listener = None
                
            if self.keyboard_listener:
                self.keyboard_listener.stop()
                self.keyboard_listener = None
        except Exception as e:
            print(f"Erreur arrêt event listener: {e}")
        
        self.pressed_keys.clear()
        self.is_typing = False
    
    def _on_typing_timeout(self):
        """Callback quand le délai de saisie est dépassé (focus out détecté)"""
        if self.is_typing and self.is_listening:
            self.is_typing = False
            self.keyboard_typing_ended.emit()
    
    def _on_mouse_click(self, x: int, y: int, button, pressed: bool):
        """Callback lors d'un clic souris"""
        if not self.is_listening or not pressed:
            return
        
        # Un clic souris termine la saisie clavier en cours
        if self.is_typing:
            self.is_typing = False
            self.typing_timer.stop()
            self.keyboard_typing_ended.emit()
        
        button_name = "left" if button == mouse.Button.left else "right"
        self.mouse_clicked.emit(x, y, button_name)
    
    def _on_key_press(self, key):
        """Callback lors d'une pression de touche"""
        if not self.is_listening:
            return
        
        # Convertir la touche en string
        key_str = self._key_to_string(key)
        if not key_str:
            return
        
        # Ignorer F10 (raccourci d'arrêt)
        if key_str.lower() == 'f10':
            return
        
        self.pressed_keys.add(key_str.lower())
        
        # Vérifier si c'est un raccourci (avec modificateur)
        if self._has_modifier():
            shortcut = self._get_shortcut_string()
            if shortcut:
                # Un raccourci termine la saisie en cours
                if self.is_typing:
                    self.is_typing = False
                    self.typing_timer.stop()
                    self.keyboard_typing_ended.emit()
                self.keyboard_shortcut.emit(shortcut)
        else:
            # C'est une saisie normale
            if not self.is_typing:
                # Première touche de la saisie
                self.is_typing = True
                self.keyboard_typing_started.emit(key_str)
            
            # Redémarrer le timer de fin de saisie
            self.typing_timer.start(self.TYPING_TIMEOUT_MS)
        
        self.last_key_time = time.time()
    
    def _on_key_release(self, key):
        """Callback lors du relâchement d'une touche"""
        key_str = self._key_to_string(key)
        if key_str:
            self.pressed_keys.discard(key_str.lower())
        
        # Si plus de modificateurs, réinitialiser l'état de saisie après un délai
        if not self._has_modifier() and len(self.pressed_keys) == 0:
            # La saisie continue tant que des touches sont pressées
            pass
    
    def _key_to_string(self, key) -> str:
        """Convertit une touche pynput en string lisible"""
        try:
            # Touche avec caractère
            if hasattr(key, 'char') and key.char:
                return key.char
            # Touche spéciale
            elif hasattr(key, 'name'):
                return key.name
            else:
                return str(key).replace("Key.", "")
        except:
            return ""
    
    def _has_modifier(self) -> bool:
        """Vérifie si un modificateur est pressé"""
        return bool(self.pressed_keys & {'ctrl', 'ctrl_l', 'ctrl_r', 
                                          'alt', 'alt_l', 'alt_r', 'alt_gr',
                                          'shift', 'shift_l', 'shift_r',
                                          'cmd', 'cmd_l', 'cmd_r'})
    
    def _get_shortcut_string(self) -> str:
        """Construit la chaîne du raccourci clavier"""
        parts = []
        
        # Ordre standard des modificateurs
        if any(k in self.pressed_keys for k in ['ctrl', 'ctrl_l', 'ctrl_r']):
            parts.append('Ctrl')
        if any(k in self.pressed_keys for k in ['alt', 'alt_l', 'alt_r']):
            parts.append('Alt')
        if any(k in self.pressed_keys for k in ['shift', 'shift_l', 'shift_r']):
            parts.append('Shift')
        if any(k in self.pressed_keys for k in ['cmd', 'cmd_l', 'cmd_r']):
            parts.append('Win')
        
        # Ajouter les autres touches
        other_keys = self.pressed_keys - {'ctrl', 'ctrl_l', 'ctrl_r', 
                                           'alt', 'alt_l', 'alt_r', 'alt_gr',
                                           'shift', 'shift_l', 'shift_r',
                                           'cmd', 'cmd_l', 'cmd_r'}
        
        for key in other_keys:
            parts.append(key.upper() if len(key) == 1 else key.capitalize())
        
        return '+'.join(parts) if len(parts) > 1 else ''
    
    def reset_typing_state(self):
        """Réinitialise l'état de saisie (appelé après focus out)"""
        self.is_typing = False
