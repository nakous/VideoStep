# 📋 SPÉCIFICATIONS - Enregistreur d'écran intelligent

> Document de suivi des besoins - Ne pas sortir du périmètre défini

---

## 🎯 OBJECTIF DU PROJET

Créer un enregistreur vidéo d'écran en Python qui :
- [x] Enregistre l'écran en continu ✅ (src/core/recorder.py)
- [x] Réagit aux événements utilisateur (souris/clavier) ✅ (src/core/event_listener.py)
- [x] Pause vidéo → Capture écran → Reprise vidéo à chaque événement ✅ (src/screens/recording_screen.py)
- [x] Permet l'édition et l'export via une timeline ✅ (src/screens/editor_screen.py)

---

## 🖥️ ÉCRANS DE L'APPLICATION

### ÉCRAN 0 - Accueil
- [x] Bouton "Charger projet" → ouvre ÉCRAN 2 ✅
- [x] Bouton "Nouveau projet" → ouvre ÉCRAN 1 ✅

### ÉCRAN 1 - Enregistrement
- [x] Bouton retour Accueil ✅
- [x] Champ : Nom du projet ✅
- [x] Champ : Chemin de sauvegarde + bouton parcourir ✅
- [x] Timer affiché (00:00:00) ✅
- [x] Bouton Démarrer → devient Arrêter pendant enregistrement ✅
- [x] Raccourci F10 pour arrêter ✅
- [x] Historique des actions en temps réel (tableau) ✅
  - [x] Numéro séquence ✅
  - [x] Type (vidéo/image) ✅
  - [x] Nom fichier ✅
  - [x] Durée ou action ✅
- [x] Après arrêt → passage automatique à ÉCRAN 2 ✅

### ÉCRAN 2 - Édition & Export
- [x] Layout 80% / 20% ✅
- [x] **Colonne gauche (80%)** :
  - [x] Lecteur vidéo/image (adapté au curseur timeline) ✅
- [x] **Colonne droite (20%)** :
  - [x] Bouton "Sauver projet" ✅
  - [x] Bouton "Export MP4" ✅
  - [x] Bouton "Quitter" ✅
  - [x] Panneau "Édition élément sélectionné" ✅
    - [x] Type de l'élément ✅
    - [x] Durée (si vidéo) ✅
    - [x] Champ description (éditable) ✅
    - [x] Bouton Supprimer ✅
    - [ ] Bouton Éditer (intégré dans les champs)
- [x] **Barre de contrôle** :
  - [x] Play / Pause / Stop ✅
  - [x] Timer courant / Timer total ✅
  - [x] Contrôle volume ✅
- [x] **Timeline** (3 lignes synchronisées) :
  - [x] Ligne 1 : Vid/Img (proportionnel au temps) ✅
  - [x] Ligne 2 : Action (clic, raccourci) ✅
  - [x] Ligne 3 : Description (text_xxx éditable) ✅
- [x] Scroll horizontal ✅
- [x] Zoom + / Zoom - ✅

---

## 🎬 ENREGISTREMENT VIDÉO

### Paramètres
- [x] Résolution : Plein écran uniquement ✅ (src/core/recorder.py)
- [x] FPS : 30 images/seconde ✅ (src/utils/constants.py)
- [x] Timer affiché dans l'interface ✅
- [x] Timer incrusté dans la vidéo ✅ (_add_timer_overlay)

### Arrêt
- [x] Via bouton "Arrêter" dans l'interface ✅
- [x] Via raccourci clavier F10 ✅

---

## 🖱️ CAPTURE DES ÉVÉNEMENTS

### Souris
- [x] Capturer uniquement les clics (pas les mouvements) ✅
- [x] Ignorer le survol sans clic ✅

### Clavier - Raccourcis
- [x] Capturer les combinaisons (Ctrl+C, Alt+Tab, etc.) ✅
- [x] 1 seule capture par raccourci ✅

### Clavier - Saisie longue
- [x] Capturer uniquement le 1er caractère ✅
- [x] Le reste de la saisie reste en vidéo ✅
- [x] Détecter fin de saisie via focus out (timeout 1.5s) ✅

### Règles
- [x] Pas de captures consécutives sans vidéo entre elles ✅
- [x] Toujours : Vidéo → Capture → Vidéo ✅

---

## 🖼️ CAPTURES D'ÉCRAN

### Annotations visuelles
- [x] Clic souris : cercle rouge à la position du clic ✅ (src/core/screenshot.py)
- [x] Clavier : PAS d'annotation sur l'image (affiché sur timeline) ✅

### Durée dans l'export
- [x] 2 secondes fixe par capture ✅ (CAPTURE_DURATION = 2)

---

## 📁 STRUCTURE DES FICHIERS

### Nommage (séquence unique continue)
- [x] Vidéos : `video_001.mp4`, `video_003.mp4`, `video_005.mp4`... ✅
- [x] Captures : `capture_002.png`, `capture_004.png`, `capture_006.png`... ✅
- [x] Descriptions : `text_001`, `text_003`, `text_005`... (liées aux vidéos) ✅

### Dossier projet
```
MonProjet/
├── video_001.mp4
├── capture_002.png
├── video_003.mp4
├── capture_004.png
├── video_005.mp4
└── project.json
```

### Fichier JSON
- [x] Mapping complet de toutes les données ✅ (src/core/project_manager.py)
- [x] Ordre des éléments ✅
- [x] Métadonnées (durée, action, description, position clic, etc.) ✅

---

## 📊 TIMELINE (ÉCRAN 2)

### Affichage
- [x] 3 lignes horizontales synchronisées ✅
- [x] Largeur proportionnelle au temps ✅
  - [x] Vidéos : largeur = durée réelle ✅
  - [x] Captures : largeur fixe = 2 secondes ✅

### Ligne 1 : Vid/Img
- [x] Affiche vidéos et captures ✅
- [x] Nom du fichier visible ✅
- [x] Durée visible (pour vidéos) ✅

### Ligne 2 : Action
- [x] Affiche l'action déclencheur ✅
- [x] Clic : position (x, y) ✅
- [x] Clavier : touche ou combinaison ✅
- [x] Texte éditable au clic ✅

### Ligne 3 : Description
- [x] text_xxx pour chaque vidéo ✅
- [x] Champ vide par défaut (à saisir par l'utilisateur) ✅
- [x] Éditable au clic ✅

### Interactions
- [x] 1 clic : sélectionne l'élément → panneau édition droite ✅
- [x] Drag & drop : réordonner les éléments ✅
- [x] Clic droit : menu contextuel (supprimer, éditer) ✅

### Navigation
- [x] Curseur de lecture synchronisé avec le lecteur ✅
- [x] Scroll horizontal pour naviguer ✅
- [x] Zoom + / Zoom - pour ajuster la vue ✅

---

## ▶️ LECTURE (ÉCRAN 2)

- [x] Lecture synchronisée vidéo + timeline ✅
- [x] Curseur se déplace sur la timeline ✅
- [x] Affichage adapté (vidéo ou image) selon position curseur ✅
- [x] Contrôles : Play, Pause, Stop ✅
- [x] Affichage temps courant / temps total ✅
- [x] Contrôle du volume ✅

---

## 💾 SAUVEGARDE

### Bouton "Sauver projet"
- [x] Sauvegarde l'état actuel ✅
- [x] Permet reprise ultérieure via "Charger projet" ✅
- [x] Met à jour le fichier project.json ✅

### Données sauvegardées
- [x] Liste ordonnée des éléments ✅
- [x] Descriptions saisies (text_xxx) ✅
- [x] Textes d'actions modifiés ✅
- [x] Ordre après réorganisation ✅

---

## 🎬 EXPORT MP4

### Comportement
- [x] Exporte exactement l'ordre de la timeline ✅
- [x] Respecte les modifications (suppression, réordonnancement) ✅

### Contenu
- [x] Vidéos : durée originale ✅
- [x] Captures : 2 secondes chacune ✅
- [x] Timer incrusté ✅

### Sortie
- [x] 1 fichier MP4 final ✅
- [x] Nom configurable ou nom du projet ✅

---

## 🎨 INTERFACE UTILISATEUR

### Framework
- [x] PyQt6 ou PySide6 (moderne) ✅ (PySide6)

### Style
- [x] Interface moderne et épurée ✅ (thème sombre)
- [x] Responsive aux redimensionnements ✅

---

## ⚠️ HORS PÉRIMÈTRE (NE PAS FAIRE)

- ❌ Sélection de zone d'écran (plein écran uniquement)
- ❌ Annotation texte sur les captures d'écran
- ❌ Durée configurable des captures (fixe 2s)
- ❌ Multi-écran
- ❌ Enregistrement audio (non spécifié)
- ❌ Effets de transition
- ❌ Sous-titres automatiques

---

## 📝 NOTES DE SUIVI

| Date | Modification | Validé |
|------|--------------|--------|
| 31/01/2026 | Création structure projet et modules core | ✅ |
| 31/01/2026 | Implémentation 3 écrans (Accueil, Enregistrement, Édition) | ✅ |
| 31/01/2026 | Timeline avec 3 lignes synchronisées | ✅ |
| 31/01/2026 | Lecteur vidéo/image | ✅ |
| 31/01/2026 | Export MP4 avec moviepy | ✅ |

---

## 📂 STRUCTURE DU PROJET

```
vide-step/
├── main.py                 # Point d'entrée
├── requirements.txt        # Dépendances Python
├── SPECIFICATIONS.md       # Ce fichier
├── readme.md              # Documentation initiale
└── src/
    ├── __init__.py
    ├── utils/
    │   ├── __init__.py
    │   └── constants.py    # Constantes (FPS, couleurs, etc.)
    ├── core/
    │   ├── __init__.py
    │   ├── recorder.py     # Enregistreur vidéo
    │   ├── screenshot.py   # Capture d'écran + annotations
    │   ├── event_listener.py # Écoute souris/clavier
    │   ├── project_manager.py # Gestion projet/JSON
    │   └── exporter.py     # Export MP4
    ├── components/
    │   ├── __init__.py
    │   ├── timeline.py     # Widget Timeline
    │   └── video_player.py # Lecteur vidéo/image
    └── screens/
        ├── __init__.py
        ├── home_screen.py      # Écran 0 - Accueil
        ├── recording_screen.py # Écran 1 - Enregistrement
        └── editor_screen.py    # Écran 2 - Édition
```

---

## ⏳ RESTE À FAIRE

- [x] Drag & drop sur timeline pour réordonner ✅
- [x] Curseur de lecture visuel sur timeline ✅
- [x] Détection focus out pour fin de saisie clavier ✅
- [ ] Tests complets

---

## ✅ VALIDATION FINALE

- [ ] Toutes les fonctionnalités cochées
- [ ] Tests effectués
- [ ] Documentation utilisateur
- [ ] Livraison
