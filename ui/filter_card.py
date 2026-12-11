from PyQt5.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, pyqtSignal

class FilterCard(QFrame):
    """
    Modul UI mandiri untuk satu kartu filter preset.
    """
    # Sinyal saat kartu diklik oleh pengguna (mengirimkan filter_key)
    clicked = pyqtSignal(str)

    def __init__(self, name, key, parent=None):
        super().__init__(parent)
        self.setObjectName("filter_card")
        self.setFixedSize(96, 120)
        self.filter_key = key
        self.filter_name = name
        self.selection_number = None

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)

        self.lbl_preview = QLabel("No Preview")
        self.lbl_preview.setAlignment(Qt.AlignCenter)
        self.lbl_preview.setObjectName("filter_preview")
        self.lbl_preview.setFixedSize(88, 76)

        self.lbl_name = QLabel(self.filter_name)
        self.lbl_name.setAlignment(Qt.AlignCenter)
        self.lbl_name.setObjectName("filter_name")
        self.lbl_name.setWordWrap(True)

        layout.addWidget(self.lbl_preview)
        layout.addWidget(self.lbl_name)

    def set_selection_number(self, number):
        self.selection_number = number
        if number is None:
            self.lbl_name.setText(self.filter_name)
        else:
            self.lbl_name.setText(f"{number}. {self.filter_name}")

    def mousePressEvent(self, event):
        """Pancarkan sinyal clicked saat kartu ditekan"""
        self.clicked.emit(self.filter_key)

    def set_preview_pixmap(self, pixmap):
        """Memperbarui gambar preview mini di dalam kartu"""
        if pixmap:
            self.lbl_preview.setPixmap(
                pixmap.scaled(self.lbl_preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))