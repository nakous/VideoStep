# VideoStep

**VideoStep** est un éditeur vidéo interactif pour tutoriels et screencasts, conçu pour faciliter la capture, le montage et l'annotation de séquences multi-écrans.

## Fonctionnalités principales

- **Capture multi-écrans** : Sélectionnez et enregistrez n'importe quel écran connecté.
- **Timeline intelligente** : 3 lignes synchronisées (Vidéo/Image, Action, Description) avec miniatures et édition indépendante.
- **Curseur de lecture style Clipchamp** : Drag & drop, seek instantané, affichage moderne.
- **Montage rapide** : Glissez, réorganisez, supprimez ou annotez chaque élément.
- **Export MP4** : Génération rapide de tutoriels vidéo.

## Utilisation

1. **Accueil** : Créez un nouveau projet ou ouvrez un existant.
2. **Enregistrement** : Sélectionnez l'écran, démarrez la capture, ajoutez des actions ou captures d'écran.
3. **Édition** : Utilisez la timeline pour annoter, réorganiser et éditer chaque clip.
4. **Export** : Sauvegardez ou exportez votre projet en MP4.

## Structure de la timeline

- **Vid/Img** : Miniatures vidéo (première frame) ou images capturées
- **Action** : Actions associées aux images (clic, saisie, etc.)
- **Description** : Texte descriptif associé aux vidéos

## Technologies

- **Python** (PySide6, OpenCV, mss)
- **Qt** pour l'interface graphique
- **Export vidéo** : ffmpeg

## Dossier par défaut

Les vidéos sont enregistrées dans le dossier `Videos/VideoStep` de votre système.

## Aide & support

Pour toute question ou bug, contactez l'auteur ou ouvrez une issue sur le dépôt.

---

© 2026 VideoStep. Tous droits réservés.
