import cv2
from PyQt5.QtWidgets import (
    QFrame, QVBoxLayout, QGridLayout, QLabel, QPushButton,
    QSlider, QScrollArea, QWidget, QComboBox, QHBoxLayout
)
from PyQt5.QtCore import Qt, pyqtSignal

class AdjustPanel(QFrame):
    slider_changed = pyqtSignal(dict)
    crop_requested = pyqtSignal()
    channel_changed = pyqtSignal(str)
    reset_requested = pyqtSignal()
    rotate_requested = pyqtSignal(str)  # Sinyal untuk rotasi/flip ("left", "right", "flip_h")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("adjust_panel")
        self.setMinimumWidth(250)
        self.sliders = {}
        self.value_labels = {}
        self.slider_defaults = {}
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(4)

        main_layout.addWidget(QLabel("🎚️ Sesuaikan", objectName="section_label"))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        self.grid = QGridLayout(container)
        self.grid.setSpacing(6)
        self.grid.setContentsMargins(0, 0, 6, 0)
        self.grid.setAlignment(Qt.AlignTop)

        # Baris Tombol Aksi Atas 1 (Crop & Atur Ulang)
        btn_layout1 = QHBoxLayout()
        btn_layout1.setSpacing(4)

        self.btn_crop = QPushButton("✂️ Pangkas")
        self.btn_crop.setEnabled(False)
        self.btn_crop.clicked.connect(self.crop_requested.emit)

        self.btn_reset = QPushButton("🔄 Atur Ulang")
        self.btn_reset.setEnabled(False)
        self.btn_reset.clicked.connect(self.reset_requested.emit)

        btn_layout1.addWidget(self.btn_crop)
        btn_layout1.addWidget(self.btn_reset)
        self.grid.addLayout(btn_layout1, 0, 0, 1, 3)

        # Baris Tombol Aksi Atas 2 (Rotasi & Flip)
        btn_layout2 = QHBoxLayout()
        btn_layout2.setSpacing(4)

        self.btn_rot_left = QPushButton("🔄 Kiri")
        self.btn_rot_left.setToolTip("Putar 90° Kiri")
        self.btn_rot_left.setEnabled(False)
        self.btn_rot_left.clicked.connect(lambda: self.rotate_requested.emit("left"))

        self.btn_rot_right = QPushButton("🔄 Kanan")
        self.btn_rot_right.setToolTip("Putar 90° Kanan")
        self.btn_rot_right.setEnabled(False)
        self.btn_rot_right.clicked.connect(lambda: self.rotate_requested.emit("right"))

        self.btn_flip_h = QPushButton("↔️ Flip H")
        self.btn_flip_h.setToolTip("Pencerminan Horizontal")
        self.btn_flip_h.setEnabled(False)
        self.btn_flip_h.clicked.connect(lambda: self.rotate_requested.emit("flip_h"))

        btn_layout2.addWidget(self.btn_rot_left)
        btn_layout2.addWidget(self.btn_rot_right)
        btn_layout2.addWidget(self.btn_flip_h)
        self.grid.addLayout(btn_layout2, 1, 0, 1, 3)

        # Sliders Definitions
        slider_definitions = [
            ("contrast",   "Kontras",             -100, 100, 0),
            ("shadow",     "Bayangan",          -100, 100, 0),
            ("sharp",      "Pertajam",          -100, 100, 0),
            ("bright",     "Kecerahan",         -100, 100, 0),
            ("saturation", "Saturasi",          -100, 100, 0),
            ("zoom",       "Zoom",               -50,  50,  0),
            ("hist_eq",    "Perataan Histogram",   0, 100, 55),
        ]

        row = 2
        for key, label, min_v, max_v, default_v in slider_definitions:
            self.slider_defaults[key] = default_v
            self.add_slider(row, key, label, min_v, max_v, default_v)
            row += 1

        # Kontrol Kanal Warna RGB di Bagian Bawah Panel Sesuaikan
        rgb_container = QWidget()
        rgb_layout = QHBoxLayout(rgb_container)
        rgb_layout.setContentsMargins(0, 4, 0, 0)
        rgb_layout.setSpacing(6)

        rgb_lbl = QLabel("Kanal RGB:")
        rgb_lbl.setMinimumWidth(75)
        
        self.combo_rgb = QComboBox()
        self.combo_rgb.addItems(["Normal (RGB)", "Kanal Merah", "Kanal Hijau", "Kanal Biru"])
        self.combo_rgb.setEnabled(False)
        self.combo_rgb.currentIndexChanged.connect(self.on_rgb_combo_changed)

        rgb_layout.addWidget(rgb_lbl)
        rgb_layout.addWidget(self.combo_rgb)

        self.grid.addWidget(rgb_container, row, 0, 1, 3)

        scroll.setWidget(container)
        main_layout.addWidget(scroll, stretch=1)

    def add_slider(self, row, key, label_text, min_val, max_val, default_val):
        lbl = QLabel(f"{label_text}:")
        lbl.setMinimumWidth(90)

        slider = QSlider(Qt.Horizontal)
        slider.setRange(min_val, max_val)
        slider.setValue(default_val)
        slider.setEnabled(False)

        lbl_val = QLabel(str(default_val))
        lbl_val.setFixedWidth(35)
        lbl_val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_val.setStyleSheet("color: #89b4fa; font-weight: bold;")

        self.sliders[key] = slider
        self.value_labels[key] = lbl_val

        slider.valueChanged.connect(lambda val, k=key: self.on_slider_val_changed(k, val))
        slider.sliderReleased.connect(self.emit_slider_values)

        self.grid.addWidget(lbl, row, 0)
        self.grid.addWidget(slider, row, 1)
        self.grid.addWidget(lbl_val, row, 2)

    def on_slider_val_changed(self, key, val):
        if key in self.value_labels:
            self.value_labels[key].setText(str(val))

    def emit_slider_values(self):
        values = {key: slider.value() for key, slider in self.sliders.items()}
        self.slider_changed.emit(values)

    def on_rgb_combo_changed(self, index):
        mapping = {0: "normal", 1: "red", 2: "green", 3: "blue"}
        selected_channel = mapping.get(index, "normal")
        self.channel_changed.emit(selected_channel)

    def set_enabled_controls(self, enable=True):
        try:
            self.btn_crop.setEnabled(enable)
            self.btn_reset.setEnabled(enable)
            self.btn_rot_left.setEnabled(enable)
            self.btn_rot_right.setEnabled(enable)
            self.btn_flip_h.setEnabled(enable)
            for slider in self.sliders.values():
                slider.setEnabled(enable)
            self.combo_rgb.setEnabled(enable)
        except RuntimeError:
            pass
         
    def reset_all_controls(self):
        for key, slider in self.sliders.items():
            default_v = self.slider_defaults.get(key, 0)
            slider.blockSignals(True)
            slider.setValue(default_v)
            slider.blockSignals(False)
            if key in self.value_labels:
                self.value_labels[key].setText(str(default_v))

        self.combo_rgb.blockSignals(True)
        self.combo_rgb.setCurrentIndex(0)
        self.combo_rgb.blockSignals(False)

        self.emit_slider_values()
