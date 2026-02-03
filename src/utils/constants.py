"""
Constantes de l'application
"""

# Enregistrement vidéo
FPS = 30
RESOLUTION = "fullscreen"

# Captures d'écran
CAPTURE_DURATION = 2  # secondes dans l'export
CLICK_CIRCLE_COLOR = (255, 0, 0)  # Rouge
CLICK_CIRCLE_RADIUS = 20
CLICK_CIRCLE_THICKNESS = 3

# Raccourci d'arrêt
STOP_HOTKEY = "F10"

# Nommage des fichiers
VIDEO_PREFIX = "video_"
CAPTURE_PREFIX = "capture_"
TEXT_PREFIX = "text_"
FILE_EXTENSION_VIDEO = ".mp4"
FILE_EXTENSION_IMAGE = ".png"
PROJECT_FILE = "project.json"

# Interface
WINDOW_TITLE = "Enregistreur d'écran intelligent"
WINDOW_MIN_WIDTH = 1200
WINDOW_MIN_HEIGHT = 800

# Timeline
TIMELINE_HEIGHT = 150
ZOOM_MIN = 0.1
ZOOM_MAX = 5.0
ZOOM_DEFAULT = 1.0

# Couleurs interface (thème sombre moderne)
COLORS = {
    "background": "#1e1e1e",
    "surface": "#252526",
    "primary": "#007acc",
    "primary_dark": "#005a9e",
    "secondary": "#3c3c3c",
    "text": "#ffffff",
    "text_secondary": "#cccccc",
    "accent": "#0e639c",
    "error": "#f44336",
    "success": "#4caf50",
    "warning": "#ff9800",
    "video": "#4caf50",
    "capture": "#2196f3",
    "timeline_bg": "#2d2d2d",
}
