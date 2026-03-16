# -*- coding: utf-8 -*-
import os
import time
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtWidgets import QAction, QFileDialog, QDialog, QMessageBox
from qgis.PyQt.QtGui import QIcon, QDesktopServices
from qgis.PyQt import uic
from qgis.core import (QgsProject, QgsLayoutExporter, QgsApplication, 
                       Qgis, QgsLayoutItemMap)

class Autoatlas:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dlg = None

    def initGui(self):
        icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
        self.action = QAction("Autoatlas Batch Export", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        if os.path.exists(icon_path):
            self.action.setIcon(QIcon(icon_path))
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Autoatlas", self.action)

    def unload(self):
        self.iface.removePluginMenu("&Autoatlas", self.action)
        self.iface.removeToolBarIcon(self.action)

    def log_message(self, message):
        log_path = os.path.join(os.path.dirname(__file__), 'export_log.txt')
        with open(log_path, 'a', encoding='utf-8') as f:
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"[{timestamp}] {message}\n")

    def open_log_file(self):
        log_path = os.path.join(os.path.dirname(__file__), 'export_log.txt')
        if os.path.exists(log_path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(log_path))
        else:
            self.iface.messageBar().pushMessage("Autoatlas", "Kein Log vorhanden.", level=Qgis.Info)

    def show_layer_help(self):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Hilfe: Abdeckungs-Layer")
        msg.setText("<b>Was ist ein Abdeckungs-Layer?</b>")
        msg.setInformativeText("Bitte im Atlas-Reitern des Layouts einen Layer wählen.")
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()

    def get_active_atlas_layout(self):
        layouts = QgsProject.instance().layoutManager().printLayouts()
        for layout in layouts:
            if layout.atlas().enabled():
                return layout
        return None

    def populate_fields(self):
        layout = self.get_active_atlas_layout()
        if layout:
            layer = layout.atlas().coverageLayer()
            if layer:
                fields = [field.name() for field in layer.fields()]
                self.dlg.comboBox_field.clear()
                self.dlg.comboBox_field.addItems(fields)

    def select_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self.dlg, "Zielordner wählen")
        if folder:
            self.dlg.lineEdit_export_path.setText(folder)

    def run_autoatlas_export(self):
        layout = self.get_active_atlas_layout()
        if not layout: return

        atlas = layout.atlas()
        count = atlas.count()
        if count == 0: return

        self.log_message(f"--- START EXPORT: {count} Pläne ---")

        dest_folder = self.dlg.lineEdit_export_path.text()
        field_name = self.dlg.comboBox_field.currentText()
        prefix = self.dlg.lineEdit_prefix.text()
        suffix = self.dlg.lineEdit_suffix.text()

        self.dlg.progressBar_export.setMaximum(count)
        start_time = time.time()
        success_count = 0

        for i in range(count):
            # --- DER NOT-AUS CHECK ---
            # Prüft bei jedem Durchlauf, ob das Fenster noch sichtbar ist
            if not self.dlg.isVisible():
                self.log_message("Export durch Benutzer abgebrochen (Fenster geschlossen).")
                return # Beendet die gesamte Funktion sofort

            try:
                atlas.seekTo(i)
                QgsApplication.processEvents()
                
                feature = atlas.coverageLayer().getFeature(atlas.currentFeatureNumber())
                idx = feature.fields().indexOf(field_name)
                raw_val = str(feature.attribute(idx)) if idx != -1 else f"ID_{i+1}"
                
                forbidden = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
                clean_val = "".join([c if c not in forbidden else "_" for c in raw_val])
                
                filename = f"{prefix}{clean_val}{suffix}.pdf"
                filepath = os.path.join(dest_folder, filename)

                self.dlg.label_status.setText(f"Export ({i+1}/{count}): {filename}")
                
                exporter = QgsLayoutExporter(layout)
                settings = QgsLayoutExporter.PdfExportSettings()
                if hasattr(QgsLayoutExporter, 'TextRenderFormat'):
                    settings.textRenderFormat = QgsLayoutExporter.TextRenderFormat.AlwaysText
                
                result = exporter.exportToPdf(filepath, settings)
                if result == QgsLayoutExporter.Success:
                    success_count += 1

            except Exception as e:
                self.log_message(f"Fehler bei Index {i}: {str(e)}")
            
            self.dlg.progressBar_export.setValue(i + 1)
            QgsApplication.processEvents() # Wichtig für die Reaktionsfähigkeit

        duration = round(time.time() - start_time, 1)
        final_msg = f"Fertig! {success_count} Pläne in {duration}s erstellt."
        self.dlg.label_status.setText(final_msg)
        QMessageBox.information(self.dlg, "Export beendet", final_msg)

    def run(self):
        if not self.dlg:
            self.dlg = QDialog()
            uic.loadUi(os.path.join(os.path.dirname(__file__), 'autoatlas_dialog.ui'), self.dlg)
            self.dlg.pushButton_select_folder.clicked.connect(self.select_output_folder)
            self.dlg.pushButton_start_export.clicked.connect(self.run_autoatlas_export)
            self.dlg.pushButton_open_log.clicked.connect(self.open_log_file)
            self.dlg.toolButton_help_layer.clicked.connect(self.show_layer_help)
            self.dlg.pushButton_close.clicked.connect(self.dlg.reject)

        self.populate_fields()
        self.dlg.show()