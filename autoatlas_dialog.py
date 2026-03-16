import os
from PyQt5 import QtWidgets, uic

# Hier wird der Pfad zu deiner .ui Datei definiert.
# Da deine Datei 'autoatlas_dialog.ui' heißt, haben wir das hier angepasst:
UI_FILE_NAME = 'autoatlas_dialog.ui'

# Laden der UI-Datei aus dem aktuellen Verzeichnis
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), UI_FILE_NAME))

class AutoAtlasDialog(QtWidgets.QDialog, FORM_CLASS):
    def __init__(self, parent=None):
        """Konstruktor für das Dialog-Fenster (Autoatlas)."""
        super(AutoAtlasDialog, self).__init__(parent)
        # Setup der Benutzeroberfläche aus der .ui Datei
        self.setupUi(self)