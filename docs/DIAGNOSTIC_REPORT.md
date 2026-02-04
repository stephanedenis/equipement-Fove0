# FOVE 0 Kickstarter - Rapport de Diagnostic Linux

**Date**: 3 février 2025  
**Système**: openSUSE Tumbleweed  
**Objectif initial**: Utiliser le FOVE 0 comme écran stéréoscopique sous Linux

---

## Résumé Exécutif

Le FOVE 0 Kickstarter testé présente un **problème hardware interne**. Le microcontrôleur USB fonctionne correctement, mais la communication avec les sous-systèmes (IMU, caméras, display) est défaillante.

**Verdict**: Le casque nécessite une réparation hardware avant tout usage.

---

## 1. Configuration Matérielle

### Casque FOVE 0 Kickstarter
- Modèle: Version Kickstarter (connexion directe, sans breakout box)
- Connexions:
  - USB 3.0 : Données
  - USB 2.0 : Alimentation 5V
  - HDMI : Affichage (2560x1440 @70Hz)

### Machine de Test
- GPU primaire: AMD Radeon (amdgpu driver)
- GPU secondaire: NVIDIA
- HDMI connecté sur Radeon

---

## 2. Détection USB

### Périphériques Détectés

| Composant | VID:PID | État | Notes |
|-----------|---------|------|-------|
| Hub USB interne | 2d3c:6502 | ✅ Détecté | 3 ports, USB 2.0 High Speed |
| HMD (IMU/Control) | 2d3c:0000 | ✅ Détecté | Port 2, Serial: AP000000101691100743 |
| Caméra œil gauche | 2d3c:0002 | ❌ Non détecté | Port 1 vide |
| Caméra œil droite | 2d3c:0002 | ❌ Non détecté | Port 3 vide |

### Arborescence USB
```
Bus 008.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/2p, 480M
    |__ Port 001: Dev 011, If 0, Class=Hub, Driver=hub/3p, 480M  [2d3c:6502]
        |__ Port 002: Dev 012, If 0, Class=HID, Driver=usbhid, 12M  [2d3c:0000]
```

### Note Importante
Le hub interne peut apparaître comme `2d3c:6500` (1 port) si l'alimentation est insuffisante.
Avec une bonne alimentation, il devient `2d3c:6502` (3 ports).

---

## 3. Communication HID

### Interface HID
- Device: `/dev/hidraw3`
- Permissions: Accessibles via groupe `plugdev` ou règles udev

### Protocole Wake

Le FOVE 0 utilise des SET_FEATURE reports pour le contrôle:

```python
# Séquence de réveil
SET_FEATURE(Report 0): 00 01 00 00 00 00 00 00  # Préparer wake
SET_FEATURE(Report 0): 00 AA 00 00 00 00 00 00  # Activer

# Lecture status
GET_FEATURE(Report 0) → XX 00 00 00 00 00 00 00
  - 0xCC = Standby
  - 0xAA = Active
```

### État Actuel
- ✅ Wake command acceptée (status passe de 0xCC à 0xAA)
- ✅ Device répond aux GET_FEATURE
- ✅ Reports ID 0 et 1 fonctionnels

---

## 4. Données IMU

### Format des Reports

| Champ | Offset | Taille | Description |
|-------|--------|--------|-------------|
| Report | 0-55 | 56 bytes | Données IMU à ~940 Hz |

### Données Observées

**Problème**: Toutes les données sont à zéro sauf les octets 45-48:

```
Offset 00-44: 00 00 00 00 00 00 00 00 ... (tous zéros)
Offset 45:    0x80  (bit 7 set - flag erreur?)
Offset 46-47: 0xFF 0x03 → uint16 LE = 0x03FF = 1023 (valeur max 10 bits)
Offset 48:    0x01  (compteur ou ID)
Offset 49-55: 00 00 00 00 00 00 00
```

### Interprétation

Le pattern `0x80` + `0x03FF` suggère un **code d'erreur**:
- Bit 7 de byte 45 = flag "données invalides"
- 0x03FF = valeur de saturation/erreur (10 bits tous à 1)

Le firmware USB répond, mais les capteurs IMU ne produisent pas de données valides.

---

## 5. Test Windows via Wine

### Configuration
- Wine version: 11.0
- Runtime: FoveServiceHost.exe (récupéré via Wayback Machine)

### Résultat
Le runtime Windows sous Wine reçoit **les mêmes données vides** que Linux natif:

```
00d8:trace:hid:deliver_next_report device input report length 56:
00000000  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00000010  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00000020  00 00 00 00 00 00 00 00 00 00 00 00 00 80 ff 03
00000030  01 00 00 00 00 00 00 00
```

**Conclusion**: Le problème n'est pas logiciel mais hardware.

---

## 6. Sortie HDMI

| Test | Résultat |
|------|----------|
| Câble connecté | ✅ |
| EDID détecté | ❌ "disconnected" |
| Mode forcé créé | ✅ 2560x1440@70Hz |
| Signal visible sur écran | ❌ Aucun affichage |
| LED casque | ❌ Non visible |

### Mode xrandr Forcé

```bash
# Créer mode custom
xrandr --newmode "2560x1440_70.00" 311.83 2560 2744 3024 3488 1440 1441 1444 1490 -HSync +VSync
xrandr --addmode HDMI-1 "2560x1440_70.00"
xrandr --output HDMI-1 --mode "2560x1440_70.00" --right-of DVI-D-1-0
```

Même avec le mode forcé, l'écran du casque ne s'allume pas.

---

## 7. Diagnostic Final

### Symptômes
1. ✅ MCU USB fonctionne (hub détecté, HID répond)
2. ✅ Commande wake acceptée (0xCC → 0xAA)
3. ❌ IMU envoie des données vides
4. ❌ Caméras œil jamais détectées
5. ❌ HDMI n'émet pas d'EDID
6. ❌ Aucune LED visible sur le casque

### Hypothèse

La **carte principale** du FOVE 0 a une connexion interne défaillante:
- Le MCU USB sur la carte d'interface fonctionne
- La communication avec la carte capteurs/display est coupée

### Causes Possibles

1. **Câble flex déconnecté** entre carte USB et carte capteurs
2. **Soudure froide** sur un connecteur ZIF
3. **Dommage ESD** sur le bus I2C/SPI des capteurs
4. **Corrosion** sur les contacts (stockage prolongé)

---

## 8. Recommandations

### Option 1: Inspection Physique
1. Ouvrir délicatement le casque (vis sous les mousses)
2. Inspecter les nappes flex internes
3. Vérifier les connecteurs ZIF (bien enfoncés, clips fermés)
4. Chercher traces de corrosion/oxydation

### Option 2: Contact FOVE
- Site support: https://www.getfove.com/support/
- Le Kickstarter était un prototype, FOVE peut avoir des infos sur les pannes connues

### Option 3: Réparation Électronique
Si les nappes sont OK, le problème est un composant défaillant.
Nécessite un technicien avec microscope et station de soudure.

---

## Annexes

### A. Règles udev pour FOVE

```bash
# /etc/udev/rules.d/99-fove.rules
SUBSYSTEM=="usb", ATTR{idVendor}=="2d3c", MODE="0666", GROUP="plugdev"
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="2d3c", MODE="0666", GROUP="plugdev"
```

### B. Commandes de Diagnostic

```bash
# Lister périphériques FOVE
lsusb -d 2d3c:

# Arborescence USB
lsusb -t | grep -A5 "Hub.*480M"

# Vérifier hidraw
ls -la /dev/hidraw*

# Voir ports du hub
ls /sys/bus/usb/devices/8-1:1.0/
```

### C. Numéro de Série

```
Serial: AP000000101691100743
```

Ce numéro pourrait être utile pour contacter FOVE.
