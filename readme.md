# 🎬 VideoStep

> **Enregistreur d'écran intelligent avec édition timeline pour créer des tutoriels vidéo professionnels**

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-Qt6-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 📖 Description

**VideoStep** est une application desktop Python qui permet de :
- 🎥 **Enregistrer votre écran** en continu
- 📸 **Capturer automatiquement** les actions utilisateur (clics souris, raccourcis clavier)
- ✏️ **Éditer et annoter** chaque séquence via une timeline intuitive
- 🎬 **Exporter en MP4** un tutoriel vidéo professionnel

L'application détecte automatiquement vos interactions (clic, saisie clavier) et insère des captures d'écran annotées entre les séquences vidéo, créant ainsi un tutoriel structuré et facile à suivre.

---

## 🖼️ Aperçus de l'application

### 🏠 Écran d'accueil
![Dashboard](assets/dashboard.png)

*Page d'accueil permettant de créer un nouveau projet ou de charger un projet existant.*

---

### 🆕 Création d'un nouveau projet
![Nouveau projet](assets/create%20nouveau%20projet.png)

*Interface d'enregistrement avec :*
- Sélection de l'écran à capturer (multi-écrans supporté)
- Nom du projet et chemin de sauvegarde
- Timer en temps réel
- Historique des actions capturées

---

### 🎬 Éditeur vidéo avec Timeline
![Éditeur avec Timeline](assets/video%20editeur%20avec%20timeline.png)

*Interface d'édition complète avec :*
- **Lecteur vidéo/image** à gauche (80%)
- **Panneau d'édition** à droite (20%) : vitesse, mute, description
- **Timeline 3 lignes** synchronisées :
  - **Vid/Img** : Miniatures avec durée
  - **Action** : Actions déclenchées (clic, raccourci)
  - **Description** : Textes éditables
- **Curseur de lecture** style Clipchamp (drag & drop)

---

## ✨ Fonctionnalités

| Fonctionnalité | Description |
|----------------|-------------|
| 🖥️ **Multi-écrans** | Sélectionnez l'écran à enregistrer parmi tous vos moniteurs |
| 🎥 **Enregistrement continu** | Capture vidéo à 30 FPS avec timer incrusté |
| 🖱️ **Détection souris** | Capture automatique sur clic (cercle rouge annoté) |
| ⌨️ **Détection clavier** | Capture sur raccourcis et début de saisie |
| 📊 **Timeline 3 lignes** | Vid/Img, Action, Description synchronisées |
| 🔴 **Curseur Clipchamp** | Seek par clic ou drag sur la timeline |
| ✏️ **Édition en direct** | Modifier action, description, vitesse, mute |
| 🔀 **Réorganisation** | Drag & drop pour réordonner les éléments |
| 💾 **Sauvegarde projet** | Format JSON pour reprise ultérieure |
| 🎬 **Export MP4** | Génération du tutoriel final |

---

## 🚀 Installation

### Prérequis
- Python 3.10 ou supérieur
- FFmpeg installé et dans le PATH

### Installation des dépendances

```bash
# Cloner le dépôt
git clone https://github.com/nakous/VideoStep.git
cd VideoStep

# Installer les dépendances
pip install -r requirements.txt
```

### Dépendances principales
```
PySide6>=6.5.0
opencv-python>=4.8.0
mss>=9.0.0
pynput>=1.7.6
moviepy>=1.0.3
numpy>=1.24.0
Pillow>=10.0.0
```

---

## 🎮 Utilisation

### Lancer l'application
```bash
python main.py
```

### Workflow typique

1. **🏠 Accueil** : Cliquez sur "Nouveau projet"
2. **📝 Configuration** : 
   - Entrez le nom du projet
   - Choisissez le dossier de sauvegarde
   - Sélectionnez l'écran à capturer
3. **🎥 Enregistrement** :
   - Cliquez sur "Démarrer"
   - Effectuez vos actions à l'écran
   - Les clics et raccourcis sont capturés automatiquement
   - Appuyez sur **F10** ou "Arrêter" pour terminer
4. **✏️ Édition** :
   - Réorganisez les éléments par drag & drop
   - Éditez les descriptions et actions
   - Prévisualisez avec le lecteur
5. **🎬 Export** : Cliquez sur "Export MP4"

---

## 📁 Structure du projet

```
VideoStep/
├── main.py                     # Point d'entrée
├── requirements.txt            # Dépendances
├── readme.md                   # Ce fichier
├── SPECIFICATIONS.md           # Spécifications détaillées
├── assets/                     # Images documentation
│   ├── dashboard.png
│   ├── create nouveau projet.png
│   └── video editeur avec timeline.png
└── src/
    ├── utils/
    │   └── constants.py        # Constantes (FPS, couleurs, durées)
    ├── core/
    │   ├── recorder.py         # Enregistreur vidéo
    │   ├── screenshot.py       # Capture d'écran + annotations
    │   ├── event_listener.py   # Écoute souris/clavier
    │   ├── project_manager.py  # Gestion projet JSON
    │   └── exporter.py         # Export MP4
    ├── components/
    │   ├── timeline_new.py     # Widget Timeline 3 lignes
    │   ├── video_player.py     # Lecteur vidéo/image
    │   └── screen_selector.py  # Sélecteur d'écran
    └── screens/
        ├── home_screen.py      # Écran 0 - Accueil
        ├── recording_screen.py # Écran 1 - Enregistrement
        └── editor_screen.py    # Écran 2 - Édition
```

---

## 📂 Structure d'un projet sauvegardé

```
MonTutoriel/
├── video_001.mp4       # Séquence vidéo 1
├── capture_002.png     # Capture annotée (clic)
├── video_003.mp4       # Séquence vidéo 2
├── capture_004.png     # Capture annotée
├── video_005.mp4       # Séquence vidéo 3
└── project.json        # Métadonnées du projet
```

---

## ⌨️ Raccourcis clavier

| Raccourci | Action |
|-----------|--------|
| **F10** | Arrêter l'enregistrement |
| **Espace** | Play / Pause (éditeur) |
| **Suppr** | Supprimer l'élément sélectionné |

---

## 🛠️ Configuration

### Dossier par défaut
Les projets sont enregistrés dans : `Vidéos/VideoStep/`

### Paramètres modifiables (constants.py)
- `FPS = 30` : Images par seconde
- `CAPTURE_DURATION = 2` : Durée des captures (secondes)
- `TYPING_TIMEOUT = 1.5` : Délai détection fin de saisie

---

## 📝 Notes techniques

- **Format vidéo** : MP4 (H.264)
- **Format capture** : PNG avec annotations
- **Annotations** : Cercle rouge sur position du clic
- **Timer** : Incrusté en haut à droite des vidéos

---

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :
1. Fork le projet
2. Créer une branche (`git checkout -b feature/amelioration`)
3. Commit vos changements (`git commit -m 'Ajout fonctionnalité'`)
4. Push (`git push origin feature/amelioration`)
5. Ouvrir une Pull Request

---

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## 👤 Auteur

**nakous** - [GitHub](https://github.com/nakous)

---

## 💬 Aide & support

Pour toute question ou bug, ouvrez une issue sur le dépôt GitHub.

---

© 2026 VideoStep. Tous droits réservés.
