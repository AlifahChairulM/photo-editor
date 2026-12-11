import sys
import os
import cv2
import numpy as np
from PIL import Image

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QLabel, QPushButton, QComboBox,
    QVBoxLayout, QHBoxLayout, QFileDialog, QMessageBox, QFrame, 
    QScrollArea, QGridLayout, QSizePolicy, QStackedWidget, QSplitter,
    QApplication 
)
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt, QSize, QTimer

from utils.camera import CameraHandler
from utils.history import HistoryManager
from ui.themes import get_theme
from ui.adjust_panel import AdjustPanel
from ui.filter_card import FilterCard
from ui.photobooth import PhotoboothWidget

from algo import (
    apply_grayscale, apply_negative, apply_pixelate,
    apply_sobel, apply_prewitt, apply_roberts, apply_canny,
    apply_bokeh, apply_gaussian_noise, apply_salt_pepper_noise,
    apply_sharpening, apply_shadow_adjustment,
    apply_contrast, apply_histogram_equalization,
    apply_zooming, apply_flipping, apply_segmentation,
    apply_retouch_local, apply_retouch_local_interactive, apply_digital_image_art,
    apply_saturation,
    apply_brightening, apply_smoothing, apply_minimum_filter,
    apply_geometric_distortion, apply_rotation, apply_translation,
    apply_color_channel, apply_citra_indeks, apply_binary,
    apply_aras_objek, apply_periodic_noise
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Aplikasi Edit Citra")

        self.current_image = None
        self.original_image = None
        self.latest_camera_frame = None

        self.is_photobooth_mode = False
        self.is_realtime_mode = False
        self.selected_filters = []
        self.current_rgb_channel = "normal"
        self._last_processing_error = None

        self.camera = CameraHandler()
        self.history = HistoryManager()

        self.realtime_timer = QTimer()
        self.realtime_timer.setSingleShot(True)
        self.realtime_timer.timeout.connect(self._process_realtime_frame)

        self.camera.frame_received.connect(self.on_camera_frame)
        self.current_theme = "dark"
        self.apply_custom_stylesheet(self.current_theme)
        self.init_ui()

        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        width = int(screen_geometry.width() * 0.9)
        height = int(screen_geometry.height() * 0.9)
        
        x = (screen_geometry.width() - width) // 2
        y = (screen_geometry.height() - height) // 2
        self.setGeometry(x, y, width, height)

    def apply_custom_stylesheet(self, theme_name="dark"):
        self.setStyleSheet(get_theme(theme_name))

    def on_theme_changed(self, index):
        theme_map = {0: "light", 1: "dark", 2: "system"}
        self.current_theme = theme_map.get(index, "dark")
        self.apply_custom_stylesheet(self.current_theme)

    def init_ui(self):
        central_widget = QWidget()
        central_widget.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(8)

        # HEADER
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        self.btn_upload = QPushButton("📂 Unggah Gambar")
        self.btn_upload.clicked.connect(self.upload_image)

        self.btn_save = QPushButton("💾 Simpan")
        self.btn_save.setEnabled(False)
        self.btn_save.clicked.connect(self.save_image)

        self.combo_theme = QComboBox()
        self.combo_theme.addItems(["☀️ Terang", "🌙 Gelap", "💻 Sistem"])
        self.combo_theme.setCurrentIndex(1)
        self.combo_theme.currentIndexChanged.connect(self.on_theme_changed)
        
        self.btn_undo = QPushButton("↩️")
        self.btn_undo.setToolTip("Undo / Hapus Foto Terakhir (Photobooth)")
        self.btn_undo.clicked.connect(self.on_undo)

        self.btn_redo = QPushButton("↪️")
        self.btn_redo.setToolTip("Redo")
        self.btn_redo.clicked.connect(self.on_redo)

        header_layout.addWidget(self.btn_upload)
        header_layout.addWidget(self.btn_save)
        header_layout.addWidget(self.combo_theme)
        header_layout.addWidget(self.btn_undo)
        header_layout.addWidget(self.btn_redo)
        header_layout.addStretch()

        root_layout.addLayout(header_layout)

        # BODY UTAMA
        splitter = QSplitter(Qt.Horizontal)

        # SIDEBAR KIRI
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(8, 8, 8, 8)
        sidebar_layout.setSpacing(6)

        sidebar_layout.addWidget(QLabel("🎨 Filter Preset", objectName="section_label"))
        self.filter_selection_label = QLabel(
            "Filter aktif: Tidak ada (Normal) — pilih maksimal 2"
        )
        self.filter_selection_label.setObjectName("info_label")
        self.filter_selection_label.setWordWrap(True)
        sidebar_layout.addWidget(self.filter_selection_label)

        filter_scroll = QScrollArea()
        filter_scroll.setWidgetResizable(True)
        filter_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        filter_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        filter_scroll.setFrameShape(QFrame.NoFrame)

        filter_container = QWidget()
        self.filter_cards_layout = QGridLayout(filter_container)
        self.filter_cards_layout.setSpacing(6)
        self.filter_cards_layout.setContentsMargins(0, 0, 0, 0)
        self.filter_cards_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        self.filter_list = [
            ("Normal", "normal"),
            ("Pikselasi", "pixelate"),
            ("Grayscale", "grayscale"),
            ("Negatif", "negative"),
            ("Sobel", "sobel"),
            ("Prewitt", "prewitt"),
            ("Roberts", "roberts"),
            ("Canny", "canny"),
            ("Segmentasi", "segmentasi"),
            ("Bokeh", "bokeh"),
            ("Noise", "noise_gauss"),
            ("Salt & Pepper", "noise_sp"),
            ("Citra Digital", "digital_art"), 
            ("Aras Lokal", "retouch_local"),
            ("Filter Minimum", "minimum_filter"),
            ("Distorsi Horis", "distort_horis"),
            ("Distorsi Vert", "distort_verti"),
            ("Citra Biner", "binary"),
            ("Translasi", "translation"),
            ("Aras Objek", "aras_objek"),
            ("Citra Indeks", "citra_indeks"),
            ("Derau Periodik", "periodic_noise"),
        ]

        COLS = 3
        self.card_widgets = []
        for i, (name, key) in enumerate(self.filter_list):
            card = FilterCard(name, key)
            card.clicked.connect(self.on_select_filter_card)
            row = i // COLS
            col = i % COLS
            self.filter_cards_layout.addWidget(card, row, col)
            self.card_widgets.append(card)
        self._update_filter_selection_display()

        filter_scroll.setWidget(filter_container)
        sidebar_layout.addWidget(filter_scroll, stretch=3)

        sidebar_layout.addSpacing(6)

        # PANEL SESUAIKAN MODULAR
        self.adjust_panel = AdjustPanel(parent=self)
        self.adjust_panel.slider_changed.connect(self.on_adjust_slider_changed)
        self.adjust_panel.crop_requested.connect(self.handle_crop_image)
        self.adjust_panel.channel_changed.connect(self.on_rgb_channel_changed)
        self.adjust_panel.reset_requested.connect(self.handle_reset_adjustments)
        self.adjust_panel.rotate_requested.connect(self.handle_rotate_flip)
        sidebar_layout.addWidget(self.adjust_panel, stretch=2)

        splitter.addWidget(sidebar)

        # AREA KANAN
        right_layout = QVBoxLayout()
        right_layout.setSpacing(6)
        right_layout.setContentsMargins(0, 0, 0, 8)

        self.view_stack = QStackedWidget()

        # MODE BIASA (BEFORE & AFTER)
        self.normal_mode_widget = QWidget()
        body_layout = QHBoxLayout(self.normal_mode_widget)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(10)

        # KOTAK BEFORE 
        box_before = QVBoxLayout()
        box_before.setSpacing(4)
        box_before.setAlignment(Qt.AlignTop)

        lbl_title_b = QLabel("BEFORE", objectName="section_label")
        lbl_title_b.setFixedHeight(20)
        lbl_title_b.setAlignment(Qt.AlignCenter)
        box_before.addWidget(lbl_title_b)

        self.label_before = QLabel("Belum Ada Foto")
        self.label_before.setObjectName("image_display")
        self.label_before.setAlignment(Qt.AlignCenter)
        self.label_before.setMinimumSize(250, 150) 
        self.label_before.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        box_before.addWidget(self.label_before, stretch=3)

        self.lbl_hist_before = QLabel("Histogram Before")
        self.lbl_hist_before.setObjectName("image_display")
        self.lbl_hist_before.setAlignment(Qt.AlignCenter)
        self.lbl_hist_before.setMinimumHeight(80)
        self.lbl_hist_before.setMaximumHeight(150)
        self.lbl_hist_before.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        box_before.addWidget(self.lbl_hist_before, stretch=1)

        # KOTAK AFTER
        box_after = QVBoxLayout()
        box_after.setSpacing(4)
        box_after.setAlignment(Qt.AlignTop)

        lbl_title_a = QLabel("AFTER", objectName="section_label")
        lbl_title_a.setFixedHeight(20)
        lbl_title_a.setAlignment(Qt.AlignCenter)
        box_after.addWidget(lbl_title_a)

        self.label_after = QLabel("Belum Ada Hasil Edit")
        self.label_after.setObjectName("image_display")
        self.label_after.setAlignment(Qt.AlignCenter)
        self.label_after.setMinimumSize(250, 150)
        self.label_after.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        box_after.addWidget(self.label_after, stretch=3)

        self.lbl_hist_after = QLabel("Histogram After")
        self.lbl_hist_after.setObjectName("image_display")
        self.lbl_hist_after.setAlignment(Qt.AlignCenter)
        self.lbl_hist_after.setMinimumHeight(80)
        self.lbl_hist_after.setMaximumHeight(150)
        self.lbl_hist_after.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        box_after.addWidget(self.lbl_hist_after, stretch=1)

        body_layout.addLayout(box_before, stretch=1)
        body_layout.addLayout(box_after, stretch=1)

        self.view_stack.addWidget(self.normal_mode_widget)

        # MODE PHOTOBOOTH
        self.photobooth_widget = PhotoboothWidget(parent=self)
        self.view_stack.addWidget(self.photobooth_widget)

        right_layout.addWidget(self.view_stack, stretch=1)

        # PILIHAN BINGKAI PHOTOBOOTH 
        self.bottom_pb_frame = QFrame()
        self.bottom_pb_frame.setObjectName("sidebar")
        self.bottom_pb_frame.setFixedHeight(95)

        bottom_pb_layout = QHBoxLayout(self.bottom_pb_frame)
        bottom_pb_layout.setContentsMargins(10, 4, 10, 4)
        bottom_pb_layout.setSpacing(12)

        self.templates_data = [
            ("2_vert"),
            ("3_vert"),
            ("3_mix"),
            ("4_grid"),
            ("5_combo"),
            ("6_grid"),
        ]

        self.pb_template_btns = []
        for key in self.templates_data:
            btn_tpl = QPushButton()
            btn_tpl.setIcon(self.photobooth_widget.generate_template_icon(key))
            btn_tpl.setIconSize(QSize(68, 68))
            btn_tpl.setFixedSize(76, 76)
            btn_tpl.setCheckable(True)
            btn_tpl.clicked.connect(lambda checked, k=key, b=btn_tpl: self.photobooth_widget.select_pb_template(k, b, self.pb_template_btns))
            bottom_pb_layout.addWidget(btn_tpl)
            self.pb_template_btns.append(btn_tpl)

        bottom_pb_layout.addStretch(1)
        self.bottom_pb_frame.hide()

        right_layout.addWidget(self.bottom_pb_frame)

        # BARIS TOMBOL KAMERA
        cam_btn_layout = QHBoxLayout()
        cam_btn_layout.setSpacing(16)

        self.btn_pb_icon = QPushButton("🖼️")
        self.btn_pb_icon.setToolTip("Mode Photobooth")
        self.btn_pb_icon.setMinimumSize(60, 60)
        self.btn_pb_icon.setMaximumSize(70, 70)
        self.btn_pb_icon.setStyleSheet("""
            QPushButton {
                background-color: #313244; 
                border: 2px solid #89b4fa; 
                border-radius: 30px; 
                color: #cdd6f4;
                font-size: 26px;
                text-align: center;
            }
            QPushButton:hover { background-color: #45475a; }
        """)
        self.btn_pb_icon.clicked.connect(self.toggle_photobooth_panel)

        self.btn_smart_camera = QPushButton("📷")
        self.btn_smart_camera.setToolTip("Buka / Jepret Kamera")
        self.btn_smart_camera.setFixedSize(70, 70)
        self.btn_smart_camera.setStyleSheet("""
            QPushButton {
                background-color: #313244;
                border: 2px solid #a6e3a1;
                border-radius: 30px;
                color: #cdd6f4;
                font-size: 26px;
                text-align: center;
            }
            QPushButton:hover { background-color: #45475a; }
        """)
        self.btn_smart_camera.clicked.connect(self.handle_smart_camera)

        self.btn_close_camera = QPushButton("📷⃠")
        self.btn_close_camera.setToolTip("Tutup Kamera")
        self.btn_close_camera.setFixedSize(70, 70)
        self.btn_close_camera.setStyleSheet("""
            QPushButton {
                background-color: #313244;
                border: 2px solid #f38ba8;
                border-radius: 30px;
                color: #f38ba8;
                font-family: 'Segoe UI Emoji', 'Apple Color Emoji', sans-serif;
                font-size: 20px;
                text-align: center;
            }
            QPushButton:hover { background-color: #45475a; }
        """)
        self.btn_close_camera.clicked.connect(self.close_camera_mode)
        self.btn_close_camera.hide()

        cam_btn_layout.addStretch(1)
        cam_btn_layout.addWidget(self.btn_pb_icon)
        cam_btn_layout.addWidget(self.btn_smart_camera)
        cam_btn_layout.addWidget(self.btn_close_camera)
        cam_btn_layout.addStretch(1)

        right_layout.addSpacing(6)
        right_layout.addLayout(cam_btn_layout)

        right_widget = QWidget()
        right_widget.setLayout(right_layout)

        splitter.addWidget(right_widget)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setCollapsible(0, False)

        root_layout.addWidget(splitter, stretch=1)

        self.photobooth_widget.render_photobooth_canvas(is_live_stream=False)

    def toggle_photobooth_panel(self):
        if self.bottom_pb_frame.isVisible():
            self.bottom_pb_frame.hide()
            self.is_photobooth_mode = False
            self.view_stack.setCurrentWidget(self.normal_mode_widget)
            
            self.btn_pb_icon.setStyleSheet("""
                QPushButton {
                    background-color: #313244; 
                    border: 2px solid #89b4fa; 
                    border-radius: 30px; 
                    color: #cdd6f4;
                    font-size: 26px;
                    text-align: center;
                }
                QPushButton:hover { background-color: #45475a; }
            """)
            if self.camera.is_running():
                self.btn_smart_camera.setToolTip("📸 Ambil Gambar")
        else:
            self.bottom_pb_frame.show()
            self.is_photobooth_mode = True
            self.view_stack.setCurrentWidget(self.photobooth_widget)
            
            self.btn_pb_icon.setStyleSheet("""
                QPushButton {
                    background-color: #a6e3a1; 
                    border: 2px solid #a6e3a1; 
                    border-radius: 30px; 
                    color: #11111b;
                    font-size: 26px;
                    text-align: center;
                }
            """)
            if self.pb_template_btns:
                self.photobooth_widget.select_pb_template("3_vert", self.pb_template_btns[1], self.pb_template_btns)

    def capture_photo(self):
        captured_frame = None
        if self.camera.is_running() and self.latest_camera_frame is not None:
            captured_frame = self.latest_camera_frame.copy()

        if captured_frame is None:
            QMessageBox.warning(self, "Gagal", "Tidak ada gambar yang tertangkap kamera.")
            return

        if self.is_photobooth_mode:
            self.photobooth_widget.photobooth_slots.append(captured_frame)
            self.photobooth_widget.current_slot_index += 1

            if self.photobooth_widget.current_slot_index < self.photobooth_widget.photobooth_max_slots:
                self.btn_smart_camera.setToolTip(f"📸 Jepret ({self.photobooth_widget.current_slot_index + 1}/{self.photobooth_widget.photobooth_max_slots})")
                self.photobooth_widget.render_photobooth_canvas(is_live_stream=False)
            else:
                final_canvas = self.photobooth_widget.render_photobooth_canvas(is_live_stream=False)
                processed = self._process_image_safely(
                    final_canvas, is_interactive=False
                )
                if processed is None:
                    self.photobooth_widget.photobooth_slots = []
                    self.photobooth_widget.current_slot_index = 0
                    return

                self.original_image = final_canvas.copy()
                self.current_image = processed

                self.camera.stop()
                self.is_realtime_mode = False
                self.latest_camera_frame = None
                self.display_image(
                    self.current_image,
                    target_label=self.photobooth_widget.label_pb_frame,
                )
                self.btn_smart_camera.setToolTip("Buka / Jepret Kamera")
                self.btn_smart_camera.setStyleSheet("""
                    QPushButton {
                        background-color: #313244;
                        border: 2px solid #a6e3a1;
                        border-radius: 30px;
                        color: #cdd6f4;
                        font-size: 26px;
                        text-align: center;
                    }
                    QPushButton:hover { background-color: #45475a; }
                """)
                self.btn_close_camera.hide()

                self.enable_controls(True)
                self.update_filter_thumbnails()
        else:
            self.camera.stop()
            self.is_realtime_mode = False

            self.btn_smart_camera.setToolTip("Buka / Jepret Kamera")
            self.btn_smart_camera.setStyleSheet("""
                QPushButton {
                    background-color: #313244;
                    border: 2px solid #a6e3a1;
                    border-radius: 30px;
                    color: #cdd6f4;
                    font-size: 26px;
                    text-align: center;
                }
                QPushButton:hover { background-color: #45475a; }
            """)
            self.btn_close_camera.hide()

            self._temp_captured_frame = captured_frame.copy()
            QTimer.singleShot(50, self._process_captured_photo)

    def handle_smart_camera(self):
        if not self.camera.is_running():
            if self.camera.start():
                self.is_realtime_mode = True

                if self.is_photobooth_mode:
                    self.btn_smart_camera.setToolTip(f"📸 Jepret ({self.photobooth_widget.current_slot_index + 1}/{self.photobooth_widget.photobooth_max_slots})")
                else:
                    self.btn_smart_camera.setToolTip("📸 Ambil Gambar")

                self.btn_smart_camera.setStyleSheet("""
                    QPushButton {
                        background-color: #a6e3a1;
                        border: 2px solid #a6e3a1;
                        border-radius: 30px;
                        color: #11111b;
                        font-size: 26px;
                        text-align: center;
                    }
                """)
                self.btn_close_camera.show()

                if not self.is_photobooth_mode:
                    self.label_after.setText("Mengambil Stream Kamera...")

                self.enable_controls(True)
            else:
                QMessageBox.critical(self, "Error", "Gagal membuka kamera laptop.")
        else:
            self.capture_photo()

    def close_camera_mode(self):
        if self.camera.is_running():
            self.camera.stop()

        self.is_realtime_mode = False
        self._set_selected_filters([])
            
        self.btn_smart_camera.setToolTip("Buka / Jepret Kamera")
        self.btn_smart_camera.setStyleSheet("""
            QPushButton {
                background-color: #313244;
                border: 2px solid #a6e3a1;
                border-radius: 30px;
                color: #cdd6f4;
                font-size: 26px;
                text-align: center;
            }
            QPushButton:hover { background-color: #45475a; }
        """)
        self.btn_close_camera.hide()
        
        self.original_image = None
        self.current_image = None
        self.latest_camera_frame = None
        self._temp_captured_frame = None
        self.photobooth_widget.photobooth_slots = []
        self.photobooth_widget.current_slot_index = 0
        
        self.label_before.clear()
        self.label_before.setText("Belum Ada Foto")
        self.label_after.clear()
        self.label_after.setText("Belum Ada Hasil Edit")
        
        self.lbl_hist_before.setText("Histogram Before")
        self.lbl_hist_before.setPixmap(QPixmap())
        self.lbl_hist_after.setText("Histogram After")
        self.lbl_hist_after.setPixmap(QPixmap())
        
        if self.is_photobooth_mode:
            self.photobooth_widget.render_photobooth_canvas(is_live_stream=False)

        self.enable_controls(False)

    def _process_realtime_frame(self):
        if self.latest_camera_frame is None or self.is_photobooth_mode:
            return False

        img_processed = self._process_image_safely(
            self.latest_camera_frame, is_interactive=False
        )
        if img_processed is None:
            return False

        self.current_image = img_processed
        self.display_image(img_processed, target_label=self.label_after)
        self.update_histogram(img_processed, self.lbl_hist_after, "Histogram After")
        return True

    def on_camera_frame(self, frame):
        self.latest_camera_frame = frame.copy()

        if not self.is_photobooth_mode:
            self.display_image(frame, target_label=self.label_before)
            self.update_histogram(frame, self.lbl_hist_before, "Histogram Before")

            if self.is_realtime_mode:
                self._process_realtime_frame()
        else:
            self.photobooth_widget.render_photobooth_canvas(is_live_stream=True, live_frame=frame)

    def _process_captured_photo(self):
        if not hasattr(self, '_temp_captured_frame') or self._temp_captured_frame is None:
            return
    
        self.original_image = self._temp_captured_frame
        processed = self._process_image_safely(
            self.original_image, is_interactive=False
        )
        if processed is None:
            return
        self.current_image = processed
        
        self._temp_captured_frame = None
        self.latest_camera_frame = None
    
        self.history.push(self.current_image)
        self.display_image_to_label(self.original_image, self.label_before)
        self.display_image_to_label(self.current_image, self.label_after)
        self.update_histogram(self.original_image, self.lbl_hist_before, "Histogram Before")
        self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")
        
        self.enable_controls(True)
        self.update_filter_thumbnails()  

    def apply_filter_by_key(self, key, image, is_interactive=False):
        if image is None:
            return None

        if key == "normal":
            return image.copy()
        elif key == "pixelate":
            return apply_pixelate(image, pixel_size=6 if not is_interactive else 8)
        elif key == "grayscale":
            return apply_grayscale(image, level=100)
        elif key == "negative":
            return apply_negative(image, level=100)
        elif key == "sobel":
            return apply_sobel(image, threshold=50 if not is_interactive else 30)
        elif key == "prewitt":
            return apply_prewitt(image, threshold=50 if not is_interactive else 30)
        elif key == "roberts":
            return apply_roberts(image, threshold=30)
        elif key == "canny":
            return apply_canny(image, 50 if not is_interactive else 100, 150 if not is_interactive else 200)
        elif key == "segmentasi":
            return apply_segmentation(image, k=3)
        elif key == "bokeh":
            return apply_bokeh(image, blur_strength=15 if not is_interactive else 25)
        elif key == "noise_gauss":
            return apply_gaussian_noise(image, 0, 25)
        elif key == "noise_sp":
            return apply_salt_pepper_noise(image, 0.05)
        elif key == "flipping":
            return apply_flipping(image, mode="horizontal")
        elif key == "digital_art":
            return apply_digital_image_art(image, num_colors=8 if is_interactive else 6)
        elif key == "retouch_local":
            if not is_interactive:
                return apply_retouch_local(image)
            try:
                res = apply_retouch_local_interactive(image)
                cv2.destroyAllWindows()
                cv2.waitKey(1)
                return res if res is not None else image
            except Exception as e:
                print(f"[ERROR] Retouch Interaktif gagal: {e}")
                cv2.destroyAllWindows()
                return image
        elif key == "minimum_filter":
            return apply_minimum_filter(image)
        elif key == "distort_horis":
            return apply_geometric_distortion(image, "horis")
        elif key == "distort_verti":
            return apply_geometric_distortion(image, "verti")
        elif key == "binary":
            return apply_binary(image)
        elif key == "translation":
            return apply_translation(image)
        elif key == "aras_objek":
            return apply_aras_objek(image)
        elif key == "citra_indeks":
            return apply_citra_indeks(image)
        elif key == "periodic_noise":
            return apply_periodic_noise(image)
        return image

    def update_filter_thumbnails(self):
        if self.original_image is None:
            return

        small_bg = cv2.resize(self.original_image, (80, 80))

        for card in self.card_widgets:
            key = card.filter_key
            try:
                res = self.apply_filter_by_key(key, small_bg, is_interactive=False)
                pixmap = self.cv_image_to_pixmap(res, 92, 85)
                card.set_preview_pixmap(pixmap)
            except Exception as e:
                print(f"[ERROR] Filter '{key}' gagal: {e}")
                continue

    def cv_image_to_pixmap(self, img, target_w, target_h):
        if img is None:
            return None
        img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB) if len(img.shape) == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        pil_img.thumbnail((target_w, target_h), Image.Resampling.LANCZOS)
        q_img = QImage(pil_img.tobytes(), pil_img.size[0], pil_img.size[1], pil_img.size[0] * 3, QImage.Format_RGB888)
        return QPixmap.fromImage(q_img)

    def _set_selected_filters(self, filters):
        self.selected_filters = list(filters[:2])
        self._update_filter_selection_display()

    def _update_filter_selection_display(self):
        selected_names = []
        names_by_key = {key: name for name, key in self.filter_list}
        for index, key in enumerate(self.selected_filters, start=1):
            selected_names.append(f"{index}. {names_by_key[key]}")

        if selected_names:
            self.filter_selection_label.setText(
                "Filter aktif: " + " + ".join(selected_names)
                + " (klik kartu aktif untuk melepas)"
            )
        else:
            self.filter_selection_label.setText(
                "Filter aktif: Tidak ada (Normal) — pilih maksimal 2"
            )

        for card in self.card_widgets:
            if card.filter_key in self.selected_filters:
                card.set_selection_number(self.selected_filters.index(card.filter_key) + 1)
            else:
                card.set_selection_number(None)

    def process_image(self, image, is_interactive=False, values=None, interactive_key=None):
        if image is None:
            raise ValueError("Tidak ada gambar untuk diproses.")
        if not isinstance(image, np.ndarray) or image.size == 0:
            raise ValueError("Format gambar tidak valid atau gambar kosong.")

        processed = image.copy()
        for index, key in enumerate(self.selected_filters):
            try:
                if key == "retouch_local":
                    use_interactive = (interactive_key == "retouch_local")
                else:
                    use_interactive = is_interactive

                processed = self.apply_filter_by_key(
                    key, processed, is_interactive=use_interactive
                )
                if processed is None or not isinstance(processed, np.ndarray) or processed.size == 0:
                    raise ValueError("filter tidak menghasilkan gambar yang valid")
                if index + 1 < len(self.selected_filters) and processed.ndim == 2:
                    processed = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR)
            except Exception as exc:
                raise RuntimeError(f"Filter '{key}' gagal: {exc}") from exc

        try:
            if processed.ndim == 2:
                processed = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR)

            if self.current_rgb_channel != "normal":
                processed = apply_color_channel(processed, self.current_rgb_channel)

            if values is None:
                values = {
                    key: slider.value()
                    for key, slider in self.adjust_panel.sliders.items()
                }

            if values.get("contrast", 0) != 0:
                processed = apply_contrast(processed, level=values["contrast"])
            if values.get("shadow", 0) != 0:
                processed = apply_shadow_adjustment(processed, shadow_level=values["shadow"])
            if values.get("sharp", 0) != 0:
                processed = apply_sharpening(processed, strength=values["sharp"])
            if values.get("bright", 0) != 0:
                processed = apply_brightening(processed, value=values["bright"])
            if values.get("smoothing", 0) != 0:
                processed = apply_smoothing(processed, strength=values["smoothing"])
            if values.get("saturation", 0) != 0:
                processed = apply_saturation(processed, level=values["saturation"])
            if values.get("zoom", 0) != 0:
                scale = 1.0 + (values["zoom"] / 100.0)
                processed = apply_zooming(processed, scale=scale)
            if values.get("hist_eq", 0) > 0:
                eq = apply_histogram_equalization(processed)
                alpha = values["hist_eq"] / 100.0
                processed = cv2.addWeighted(eq, alpha, processed, 1 - alpha, 0)
        except Exception as exc:
            raise RuntimeError(f"Penyesuaian gambar gagal: {exc}") from exc

        if processed is None or not isinstance(processed, np.ndarray) or processed.size == 0:
            raise RuntimeError("Pemrosesan tidak menghasilkan gambar yang valid.")

        return processed

    def _process_image_safely(self, image, is_interactive=False, values=None, interactive_key=None):
        try:
            processed = self.process_image(
                image, 
                is_interactive=is_interactive, 
                values=values,
                interactive_key=interactive_key
            )
        except Exception as exc:
            error_message = str(exc)
            if error_message != self._last_processing_error:
                print(f"[ERROR] Pemrosesan gambar gagal: {error_message}")
                QMessageBox.warning(
                    self,
                    "Pemrosesan Gambar Gagal",
                    f"{error_message}\n\nPeriksa filter atau nilai penyesuaian yang dipilih.",
                )
                self._last_processing_error = error_message
            return None

        self._last_processing_error = None
        return processed

    def on_select_filter_card(self, key):
        previous_filters = self.selected_filters.copy()
        is_adding = False

        if key == "normal":
            self._set_selected_filters([])
        elif key in self.selected_filters:
            self._set_selected_filters(
                [selected for selected in self.selected_filters if selected != key]
            )
        elif len(self.selected_filters) < 2:
            self._set_selected_filters(self.selected_filters + [key])
            is_adding = True
        else:
            QMessageBox.information(
                self,
                "Maksimal dua filter",
                "Lepas salah satu filter yang aktif sebelum memilih filter lain.",
            )
            return

        if self.is_realtime_mode:
            if self.latest_camera_frame is not None:
                if not self._process_realtime_frame():
                    self._set_selected_filters(previous_filters)
            return

        if self.original_image is None or self.camera.is_running():
            return

        processed = self._process_image_safely(
            self.original_image, 
            is_interactive=True,
            interactive_key=key if is_adding else None
        )
        if processed is None:
            self._set_selected_filters(previous_filters)
            return
        
        self.current_image = processed
        self.history.push(self.current_image)
        
        if self.is_photobooth_mode:
            self.display_image(self.current_image, target_label=self.photobooth_widget.label_pb_frame)
        else:
            self.display_image(self.current_image, target_label=self.label_after)
            self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")

    def on_rgb_channel_changed(self, channel_key):
        self.current_rgb_channel = channel_key
        values = {key: slider.value() for key, slider in self.adjust_panel.sliders.items()}
        self.on_adjust_slider_changed(values)

    def handle_reset_adjustments(self):
        if self.original_image is None or self.camera.is_running():
            return

        self.current_rgb_channel = "normal"
        self.adjust_panel.reset_all_controls()

        processed = self._process_image_safely(
            self.original_image, is_interactive=False
        )
        if processed is None:
            return
        self.current_image = processed
        self.history.push(self.current_image.copy())

        if self.is_photobooth_mode:
            self.display_image(self.current_image, target_label=self.photobooth_widget.label_pb_frame)
        else:
            self.display_image(self.current_image, target_label=self.label_after)
            self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")

    def handle_rotate_flip(self, action_type):
        if self.original_image is None or self.camera.is_running():
            return

        img = self.current_image.copy()
        if action_type == "left":
            img = apply_rotation(img, angle=90)   # Diubah ke 90 (atau 270 jika sebelumnya masih terbalik)
        elif action_type == "right":
            img = apply_rotation(img, angle=270)  # Diubah ke 270 (atau 90)
        elif action_type == "flip_h":
            img = apply_flipping(img, mode="horizontal")

        self.current_image = img
        self.history.push(self.current_image.copy())

        if self.is_photobooth_mode:
            self.display_image(self.current_image, target_label=self.photobooth_widget.label_pb_frame)
        else:
            self.display_image(self.current_image, target_label=self.label_after)
            self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")

    def on_adjust_slider_changed(self, values):
        if self.is_realtime_mode:
            self.realtime_timer.start(50)
            return
        
        if self.original_image is None or self.camera.is_running():
            return

        img_processed = self._process_image_safely(
            self.original_image, is_interactive=False, values=values
        )
        if img_processed is None:
            return
        
        self.current_image = img_processed
        self.history.push(self.current_image.copy())
        
        if self.is_photobooth_mode:
            self.display_image(self.current_image, target_label=self.photobooth_widget.label_pb_frame)
        else:
            self.display_image(self.current_image, target_label=self.label_after)
            self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")

    def handle_crop_image(self):
        if self.original_image is None or self.camera.is_running():
            return

        img = self.original_image.copy()
        window_name = "Pilih Area Crop (Seret Mouse -> ENTER untuk SIMPAN, ESC untuk BATAL)"

        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        h, w = img.shape[:2]
        cv2.resizeWindow(window_name, min(w, 800), min(h, 600))

        roi = cv2.selectROI(window_name, img, showCrosshair=True, fromCenter=False)
        cv2.destroyWindow(window_name)

        x, y, crop_w, crop_h = roi
        if crop_w > 10 and crop_h > 10:
            cropped_img = img[int(y):int(y + crop_h), int(x):int(x + crop_w)].copy()

            processed = self._process_image_safely(
                cropped_img, is_interactive=False
            )
            if processed is None:
                return

            self.original_image = cropped_img
            self.current_image = processed
            self.history.push(self.current_image)

            if self.is_photobooth_mode:
                self.display_image(self.current_image, target_label=self.photobooth_widget.label_pb_frame)
            else:
                self.display_image(cropped_img, target_label=self.label_before)
                self.display_image(self.current_image, target_label=self.label_after)
            self.update_filter_thumbnails()

    def upload_image(self):
        self.camera.stop()
        self.is_realtime_mode = False
        self.latest_camera_frame = None
        self.btn_smart_camera.setText("📷")
        self.btn_smart_camera.setToolTip("Buka / Jepret Kamera")
        self.btn_smart_camera.setStyleSheet("""
            QPushButton {
                background-color: #313244;
                border: 2px solid #a6e3a1;
                border-radius: 30px;
                color: #cdd6f4;
                font-size: 26px;
                text-align: center;
            }
            QPushButton:hover { background-color: #45475a; }
        """)
        self.btn_close_camera.hide()

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Pilih Gambar", "", "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            loaded_image = cv2.imread(file_path)
            if loaded_image is None:
                QMessageBox.warning(
                    self,
                    "Gagal Membuka Gambar",
                    "File tidak dapat dibaca sebagai gambar. Pilih file gambar yang valid.",
                )
                return

            previous_filters = self.selected_filters.copy()
            self._set_selected_filters([])
            processed = self._process_image_safely(
                loaded_image, is_interactive=False
            )
            if processed is None:
                self._set_selected_filters(previous_filters)
                return

            self.original_image = loaded_image
            self.current_image = processed

            self.history.push(self.current_image)
            if self.is_photobooth_mode:
                self.display_image(self.original_image, target_label=self.photobooth_widget.label_pb_frame)
            else:
                self.display_image(self.original_image, target_label=self.label_before)
                self.display_image(self.current_image, target_label=self.label_after)
                self.update_histogram(self.original_image, self.lbl_hist_before, "Histogram Before")
                self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")
            
            self.enable_controls(True)
            self.update_filter_thumbnails()

    def save_image(self):
        if self.current_image is None:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Simpan Gambar", "Hasil Citra Photobooth.png", "PNG (*.png);;JPEG (*.jpg *.jpeg)"
        )
        if file_path:
            try:
                if not cv2.imwrite(file_path, self.current_image):
                    raise OSError("Format file tidak didukung atau gambar tidak dapat ditulis.")
            except (OSError, cv2.error) as exc:
                QMessageBox.warning(
                    self,
                    "Gagal Menyimpan Gambar",
                    f"Gambar tidak dapat disimpan:\n{exc}",
                )
                return
            QMessageBox.information(self, "Sukses", f"Gambar disimpan di:\n{file_path}")

    def on_undo(self):
        if self.is_photobooth_mode:
            if self.photobooth_widget.photobooth_slots:
                self.photobooth_widget.photobooth_slots.pop()
                self.photobooth_widget.current_slot_index -= 1
                
                if not self.camera.is_running():
                    self.camera.start()
                    self.btn_close_camera.show()

                self.btn_smart_camera.setToolTip(
                    f"📸 Jepret ({self.photobooth_widget.current_slot_index + 1}/{self.photobooth_widget.photobooth_max_slots})"
                )
                self.btn_smart_camera.setStyleSheet("""
                    QPushButton {
                        background-color: #a6e3a1;
                        border: 2px solid #a6e3a1;
                        border-radius: 30px;
                        color: #11111b;
                        font-size: 26px;
                        text-align: center;
                    }
                """)
                self.photobooth_widget.render_photobooth_canvas(is_live_stream=True, live_frame=self.latest_camera_frame)
        else:
            try:
                if self.history.can_undo():
                    img = self.history.undo(self.current_image)
                    if img is not None:
                        self.current_image = img
                        self.display_image(self.current_image, target_label=self.label_after)
                        self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")
            except Exception as e:
                print(f"[ERROR] Undo gagal: {e}")

    def on_redo(self):
        if not self.is_photobooth_mode:
            try:
                if self.history.can_redo():
                    img = self.history.redo(self.current_image)
                    if img is not None:
                        self.current_image = img
                        self.display_image(self.current_image, target_label=self.label_after)
                        self.update_histogram(self.current_image, self.lbl_hist_after, "Histogram After")
            except Exception as e:
                print(f"[ERROR] Redo gagal: {e}")

    def enable_controls(self, enable=True):
        self.btn_save.setEnabled(enable)
        try:
            self.adjust_panel.set_enabled_controls(enable)
        except RuntimeError:
            pass

    def display_image(self, img, target_label):
        self.display_image_to_label(img, target_label)

    def display_image_to_label(self, img, target_label):
        if img is None:
            return

        if len(img.shape) == 2:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
        else:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        rect = target_label.contentsRect()
        avail_w = max(100, rect.width())
        avail_h = max(100, rect.height())

        img_h, img_w = img_rgb.shape[:2]
        scale = min(avail_w / img_w, avail_h / img_h)
        new_w = max(1, int(img_w * scale))
        new_h = max(1, int(img_h * scale))

        resized_img = cv2.resize(img_rgb, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)

        q_img = QImage(
            resized_img.tobytes(),
            new_w,
            new_h,
            new_w * 3,
            QImage.Format_RGB888
        )
        
        pixmap = QPixmap.fromImage(q_img)
        target_label.setPixmap(pixmap)

    def update_histogram(self, image, target_label, title="Histogram"):
        if image is None:
            target_label.setText("Tidak ada citra")
            return

        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            from io import BytesIO

            fig, ax = plt.subplots(figsize=(6.0, 2.0), dpi=120)
            fig.patch.set_facecolor('#11111b')
            ax.set_facecolor('#11111b')

            if len(image.shape) == 3:
                b, g, r = cv2.split(image)

                hist_b = cv2.calcHist([b], [0], None, [256], [0, 256]).flatten()
                hist_g = cv2.calcHist([g], [0], None, [256], [0, 256]).flatten()
                hist_r = cv2.calcHist([r], [0], None, [256], [0, 256]).flatten()

                hist_b_core = hist_b[1:255]
                hist_g_core = hist_g[1:255]
                hist_r_core = hist_r[1:255]

                max_b = np.max(hist_b_core) if len(hist_b_core) > 0 and np.max(hist_b_core) > 0 else np.max(hist_b)
                max_g = np.max(hist_g_core) if len(hist_g_core) > 0 and np.max(hist_g_core) > 0 else np.max(hist_g)
                max_r = np.max(hist_r_core) if len(hist_r_core) > 0 and np.max(hist_r_core) > 0 else np.max(hist_r)

                max_val = max(max_b, max_g, max_r)
                if max_val > 0:
                    ax.set_ylim([0, max_val * 1.15])

                ax.fill_between(range(256), hist_b, color='#89b4fa', alpha=0.30)
                ax.fill_between(range(256), hist_g, color='#a6e3a1', alpha=0.30)
                ax.fill_between(range(256), hist_r, color='#f38ba8', alpha=0.30)

                ax.plot(hist_b, color='#89b4fa', linewidth=1.8)
                ax.plot(hist_g, color='#a6e3a1', linewidth=1.8)
                ax.plot(hist_r, color='#f38ba8', linewidth=1.8)
            else:
                hist = cv2.calcHist([image], [0], None, [256], [0, 256]).flatten()
                hist_core = hist[1:255]
                max_val = np.max(hist_core) if len(hist_core) > 0 and np.max(hist_core) > 0 else np.max(hist)
                if max_val > 0:
                    ax.set_ylim([0, max_val * 1.15])

                ax.plot(hist, color='#cdd6f4', linewidth=1.8)
                ax.fill_between(range(256), hist, color='#cdd6f4', alpha=0.35)

            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_xlim([0, 255])
            for spine in ax.spines.values():
                spine.set_visible(False)
            ax.margins(0)
            fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

            buf = BytesIO()
            plt.savefig(buf, format='png', facecolor='#11111b',
                        bbox_inches='tight', pad_inches=0)
            plt.close(fig)
            buf.seek(0)

            rect = target_label.contentsRect()
            hist_w = max(50, rect.width())
            hist_h = max(40, rect.height())
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            target_label.setPixmap(pixmap.scaled(hist_w, hist_h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))

        except Exception as e:
            print(f"[WARN] Gagal membuat histogram: {e}")
            target_label.setText("Histogram error")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.original_image is not None:
            if self.is_photobooth_mode:
                self.display_image(self.original_image, target_label=self.photobooth_widget.label_pb_frame)
            else:
                self.display_image(self.original_image, target_label=self.label_before)
                if self.current_image is not None:
                    self.display_image(self.current_image, target_label=self.label_after)

    def closeEvent(self, event):
        self.camera.stop()
        event.accept()
