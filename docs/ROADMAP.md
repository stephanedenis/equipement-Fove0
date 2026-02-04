# FOVE 0 Linux Support - Roadmap

Ce document décrit le plan de travail pour le support Linux du casque FOVE 0,
une fois les problèmes hardware résolus.

---

## Phase 1: Réparation Hardware (Prérequis)

### 1.1 Inspection Physique
- [ ] Ouvrir le casque délicatement
- [ ] Photographier les connexions internes
- [ ] Vérifier les nappes flex (ZIF connectors)
- [ ] Inspecter pour corrosion/oxydation
- [ ] Rebrancher tous les connecteurs

### 1.2 Validation Post-Réparation
- [ ] Vérifier que les 3 composants USB sont détectés:
  - Hub 2d3c:6502
  - HMD 2d3c:0000
  - Caméras 2d3c:0002 (x2)
- [ ] Vérifier que l'EDID HDMI est émis
- [ ] Vérifier que les données IMU ne sont plus zéro

---

## Phase 2: Driver HID Linux (3-4 semaines)

### 2.1 Reverse Engineering Protocole
- [ ] Documenter format complet des reports IMU (56 bytes)
- [ ] Identifier les champs:
  - Gyroscope (3 axes)
  - Accéléromètre (3 axes)  
  - Timestamp
  - Flags/Status
- [ ] Documenter le protocole des caméras œil
- [ ] Analyser les formats de calibration

### 2.2 Driver Python de Base
- [ ] Créer classe FoveHMD avec:
  - Wake/Sleep
  - Lecture IMU
  - Lecture caméras
- [ ] Parser les données IMU en vraies valeurs (rad/s, m/s²)
- [ ] Implémenter calibration basique
- [ ] Créer tests unitaires

### 2.3 Intégration Événements
- [ ] Publier données via evdev ou autre
- [ ] Créer device virtuel pour compatibilité apps

---

## Phase 3: Support Affichage (2-3 semaines)

### 3.1 Configuration xrandr
- [ ] Créer profil xrandr automatique
- [ ] Gérer EDID custom si nécessaire
- [ ] Script de setup display

### 3.2 Distortion Correction
- [ ] Implémenter shader de distortion lentilles
- [ ] Calibrer pour les lentilles FOVE
- [ ] Optimiser performance

### 3.3 Rendu Stéréo
- [ ] Créer pipeline OpenGL stéréo
- [ ] Implémenter reprojection asynchrone basique
- [ ] Gérer timewarp simple

---

## Phase 4: Eye Tracking (4-6 semaines)

### 4.1 Capture Caméras
- [ ] Interfacer avec caméras IR via V4L2
- [ ] Configurer exposition pour IR
- [ ] Synchroniser les deux caméras

### 4.2 Détection Pupille
- [ ] Implémenter détection pupille basique
- [ ] Optimiser avec OpenCV
- [ ] Ajouter tracking de reflets cornéens

### 4.3 Calibration Eye Tracking
- [ ] Créer procédure de calibration utilisateur
- [ ] Implémenter modèle de regard
- [ ] Valider précision

---

## Phase 5: Intégration OpenXR (4-6 semaines)

### 5.1 Runtime OpenXR
- [ ] Créer runtime OpenXR basique
- [ ] Implémenter XR_KHR_opengl_enable
- [ ] Gérer sessions et swapchains

### 5.2 Extensions
- [ ] Implémenter XR_EXT_eye_gaze_interaction
- [ ] Ajouter XR_FB_foveation (basé sur eye tracking)
- [ ] Documenter extensions supportées

### 5.3 Compatibilité Applications
- [ ] Tester avec applications OpenXR standard
- [ ] Créer layer de compatibilité si nécessaire
- [ ] Documenter applications validées

---

## Phase 6: Mode Stéréoscopique Simple (Alternative rapide)

Si le but est simplement d'utiliser le FOVE comme écran stéréo sans tracking:

### 6.1 Display Only Mode
- [ ] Configurer comme écran externe 2560x1440@70Hz
- [ ] Créer shader side-by-side simple
- [ ] Documenter setup minimal

### 6.2 Compatibilité Applications
- [ ] Bumblebee 3D (films side-by-side)
- [ ] SteamVR (en mode Desktop Theater)
- [ ] Applications VR avec fallback non-tracked

---

## Outils Disponibles

| Outil | Description | Status |
|-------|-------------|--------|
| `tools/fove_hid_init.py` | Init/wake HID | ✅ Prêt |
| `tools/fove_deep_probe.py` | Diagnostic avancé | ✅ Prêt |
| `docs/DIAGNOSTIC_REPORT.md` | Rapport état actuel | ✅ Complet |
| `docs/HID_PROTOCOL.md` | Documentation protocole | 🔄 En cours |

---

## Ressources Externes

- [OpenXR Specification](https://www.khronos.org/openxr/)
- [Monado OpenXR Runtime](https://monado.dev/) - Runtime open source de référence
- [OpenHMD](http://www.openhmd.net/) - Support VR headsets open source
- [libsurvive](https://github.com/cntools/libsurvive) - Tracking lighthouse

---

## Contributeurs

- Diagnostic initial et reverse engineering: Session février 2025
- Repository: github.com/stephanedenis/equipement-fove0

---

## Notes

Le FOVE 0 Kickstarter est un prototype avec documentation limitée.
Ce projet vise à documenter le matériel et créer un support Linux fonctionnel.

Priorité suggérée après réparation:
1. **Mode stéréo simple** (Phase 6) - rapide, utile immédiatement
2. **Driver IMU** (Phase 2) - pour head tracking basique
3. **Eye tracking** (Phase 4) - fonctionnalité unique du FOVE
