# QGIS Autoatlas: Seriendruck & Batch-Export

Automatisiertes QGIS-Plugin für den fehlerfreien PDF- und Raster-Seriendruck für Bauämter und Planungsabteilungen.

## Problem & Lösung
Verhindert manuelle Klickarbeit und fehlerhafte Exporte bei großen Kartenserien. Das Plugin validiert Attributtabellen vor dem Drucklauf (Schutz vor stummen Abbrüchen bei NULL-Werten) und benennt exportierte Pläne automatisiert nach amtlichen Aktenzeichen.

## Features
- **Local-First & DSGVO-konform:** Läuft direkt auf dem lokalen Behörden-Client ohne Cloud-Abhängigkeiten.
- **Fehler-Logging:** Schutz vor Abbrüchen durch try-except Validierung.
- **QgsLayoutExporter-Integration:** Direkte Anbindung an die native QGIS-Druckengine.

## Lizenz
GNU General Public License v3.0 (GPL-3.0)
