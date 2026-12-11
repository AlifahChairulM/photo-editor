import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QSizePolicy, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QPushButton, QComboBox, QColorDialog
)
from PyQt5.QtGui import QImage, QPixmap, QIcon, QColor
from PyQt5.QtCore import Qt, QSize

class PhotoboothWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent

        # State Photobooth
        self.selected_template_type = "3_vert"
        self.photobooth_max_slots = 3
        self.photobooth_slots = []
        self.current_slot_index = 0

        # State Warna (Format BGR untuk OpenCV)
        self.custom_bg_bgr = (255, 255, 255)       # Default BG: Putih
        self.custom_pattern_bgr = (150, 150, 150)  # Default Motif: Abu-abu
        self.selected_pattern = "Polos"

        self.init_ui()

    def generate_template_icon(self, template_key):
        """Membuat gambar sketsa garis bingkai murni tanpa teks untuk tombol di bawah"""
        if template_key in ["2_vert", "3_vert", "3_mix"]:
            w, h = 48, 72  # Portrait 6x9
        else:
            w, h = 72, 48  # Landscape 9x6

        img = np.full((h, w, 3), 45, dtype=np.uint8)
        border_col = (200, 200, 200)

        boxes = []
        if template_key == "2_vert":
            m = 4
            hb = (h - (m * 3)) // 2
            wb = w - (m * 2)
            boxes = [(m, m, wb, hb), (m, m*2 + hb, wb, hb)]

        elif template_key == "3_vert":
            m = 3
            hb = (h - (m * 4)) // 3
            wb = w - (m * 2)
            boxes = [(m, m, wb, hb), (m, m*2 + hb, wb, hb), (m, m*3 + hb*2, wb, hb)]

        elif template_key == "3_mix":
            m = 3
            wb = w - (m * 2)
            ht = (h - (m * 3)) * 3 // 5
            hb = (h - (m * 3)) * 2 // 5
            wbot = (wb - m) // 2
            boxes = [(m, m, wb, ht), (m, m*2 + ht, wbot, hb), (m*2 + wbot, m*2 + ht, wbot, hb)]

        elif template_key == "4_grid":
            m = 4
            wb = (w - (m * 3)) // 2
            hb = (h - (m * 3)) // 2
            boxes = [(m, m, wb, hb), (m*2 + wb, m, wb, hb), (m, m*2 + hb, wb, hb), (m*2 + wb, m*2 + hb, wb, hb)]

        elif template_key == "5_combo":
            m = 3
            w_left = (w - (m * 3)) * 4 // 9
            w_right = (w - (m * 3)) - w_left
            hb = (h - (m * 3)) // 2
            wsub = (w_right - m) // 2
            boxes = [
                (m, m, w_left, h - (m * 2)),
                (m*2 + w_left, m, wsub, hb),
                (m*3 + w_left + wsub, m, wsub, hb),
                (m*2 + w_left, m*2 + hb, wsub, hb),
                (m*3 + w_left + wsub, m*2 + hb, wsub, hb)
            ]

        elif template_key == "6_grid":
            m = 3
            wb = (w - (m * 4)) // 3
            hb = (h - (m * 3)) // 2
            boxes = [
                (m, m, wb, hb), (m*2 + wb, m, wb, hb), (m*3 + wb*2, m, wb, hb),
                (m, m*2 + hb, wb, hb), (m*2 + wb, m*2 + hb, wb, hb), (m*3 + wb*2, m*2 + hb, wb, hb)
            ]

        for (bx, by, bw, bh) in boxes:
            cv2.rectangle(img, (bx, by), (bx + bw, by + bh), border_col, 1)

        cv2.rectangle(img, (0, 0), (w - 1, h - 1), (137, 180, 250), 1)

        q_img = QImage(img.tobytes(), w, h, w * 3, QImage.Format_RGB888)
        return QIcon(QPixmap.fromImage(q_img))

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignCenter)

        # BARIS KONTROL DESAIN & WARNA KUSTOM
        design_bar = QHBoxLayout()
        design_bar.setSpacing(10)
        design_bar.setAlignment(Qt.AlignCenter)

        # 1. Tombol Custom Warna Background Frame
        self.btn_bg_picker = QPushButton("🖼️ Warna Frame")
        self.btn_bg_picker.setFixedWidth(130)
        self.btn_bg_picker.setStyleSheet("""
            QPushButton {
                background-color: #ffffff;
                color: #11111b;
                border: 2px solid #89b4fa;
                border-radius: 6px;
                padding: 4px 8px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #b4befe; }
        """)
        self.btn_bg_picker.clicked.connect(self.open_bg_picker)

        # 2. Dropdown Motif Frame Rame
        lbl_pattern = QLabel("✨ Motif:")
        self.combo_pattern = QComboBox()
        self.combo_pattern.addItems([
            "Polos", 
            "Polka-Dot Rame", 
            "Motif Hati (Hearts)", 
            "Motif Bintang (Stars)", 
            "Gelombang (Waves)", 
            "Garis Diagonal Rame", 
            "Bingkai Vintage"
        ])
        self.combo_pattern.currentTextChanged.connect(self.on_pattern_changed)

        # 3. Tombol Custom Warna Motif
        self.btn_pattern_picker = QPushButton("🎨 Warna Motif")
        self.btn_pattern_picker.setFixedWidth(130)
        self.btn_pattern_picker.setStyleSheet("""
            QPushButton {
                background-color: #969696;
                color: #ffffff;
                border: 2px solid #89b4fa;
                border-radius: 6px;
                padding: 4px 8px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #b4befe; }
        """)
        self.btn_pattern_picker.clicked.connect(self.open_pattern_picker)

        design_bar.addWidget(self.btn_bg_picker)
        design_bar.addSpacing(6)
        design_bar.addWidget(lbl_pattern)
        design_bar.addWidget(self.combo_pattern)
        design_bar.addSpacing(6)
        design_bar.addWidget(self.btn_pattern_picker)

        layout.addLayout(design_bar)
        layout.addSpacing(8)

        self.label_pb_frame = QLabel()
        self.label_pb_frame.setObjectName("image_display")
        self.label_pb_frame.setAlignment(Qt.AlignCenter)
        self.label_pb_frame.setMinimumSize(250, 350)
        self.label_pb_frame.setMaximumSize(840, 720)
        self.label_pb_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.label_pb_frame, stretch=1)

    def open_bg_picker(self):
        """Membuka dialog pemilih warna background frame"""
        qcolor = QColorDialog.getColor(
            QColor(self.custom_bg_bgr[2], self.custom_bg_bgr[1], self.custom_bg_bgr[0]),
            self,
            "Pilih Warna Frame"
        )
        if qcolor.isValid():
            self.custom_bg_bgr = (qcolor.blue(), qcolor.green(), qcolor.red())
            hex_color = qcolor.name()
            text_color = "#000000" if qcolor.lightness() > 128 else "#ffffff"
            self.btn_bg_picker.setStyleSheet(f"""
                QPushButton {{
                    background-color: {hex_color};
                    color: {text_color};
                    border: 2px solid #89b4fa;
                    border-radius: 6px;
                    padding: 4px 8px;
                    font-weight: bold;
                }}
            """)
            self.render_photobooth_canvas(is_live_stream=False)

    def open_pattern_picker(self):
        """Membuka dialog pemilih warna motif"""
        qcolor = QColorDialog.getColor(
            QColor(self.custom_pattern_bgr[2], self.custom_pattern_bgr[1], self.custom_pattern_bgr[0]),
            self,
            "Pilih Warna Motif"
        )
        if qcolor.isValid():
            self.custom_pattern_bgr = (qcolor.blue(), qcolor.green(), qcolor.red())
            hex_color = qcolor.name()
            text_color = "#000000" if qcolor.lightness() > 128 else "#ffffff"
            self.btn_pattern_picker.setStyleSheet(f"""
                QPushButton {{
                    background-color: {hex_color};
                    color: {text_color};
                    border: 2px solid #89b4fa;
                    border-radius: 6px;
                    padding: 4px 8px;
                    font-weight: bold;
                }}
            """)
            self.render_photobooth_canvas(is_live_stream=False)

    def on_pattern_changed(self, pattern_name):
        self.selected_pattern = pattern_name
        self.render_photobooth_canvas(is_live_stream=False)

    def select_pb_template(self, template_key, clicked_button, template_btns):
        self.selected_template_type = template_key
        
        for btn in template_btns:
            btn.setChecked(False)
            btn.setStyleSheet("")

        clicked_button.setChecked(True)
        clicked_button.setStyleSheet("QPushButton { background-color: #89b4fa; border: 2px solid #89b4fa; }")

        if template_key in ["2_vert", "3_vert", "3_mix"]:
            self.photobooth_max_slots = 2 if template_key == "2_vert" else 3
            self.label_pb_frame.setFixedSize(480, 720)
        else:
            if template_key == "4_grid":
                self.photobooth_max_slots = 4
            elif template_key == "5_combo":
                self.photobooth_max_slots = 5
            elif template_key == "6_grid":
                self.photobooth_max_slots = 6
            self.label_pb_frame.setFixedSize(840, 560)

        self.reset_photobooth()

        if self.main_window and not self.main_window.camera.is_running():
            self.main_window.handle_smart_camera()

    def reset_photobooth(self):
        self.photobooth_slots = []
        self.current_slot_index = 0
        self.render_photobooth_canvas(is_live_stream=False)
        if self.main_window and self.main_window.camera.is_running():
            self.main_window.btn_smart_camera.setToolTip(f"📸 Jepret ({self.current_slot_index + 1}/{self.photobooth_max_slots})")

    def draw_heart(self, img, center, size, color):
        """Fungsi pembantu menggambar motif bentuk hati"""
        cx, cy = center
        pts = []
        for t in np.linspace(0, 2 * np.pi, 30):
            x = int(cx + size * (16 * np.sin(t)**3) / 16)
            y = int(cy - size * (13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t)) / 16)
            pts.append([x, y])
        cv2.fillPoly(img, [np.array(pts, dtype=np.int32)], color)

    def draw_star(self, img, center, size, color):
        """Fungsi pembantu menggambar motif bintang"""
        cx, cy = center
        pts = []
        for i in range(10):
            r = size if i % 2 == 0 else size / 2.2
            angle = i * np.pi / 5 - np.pi / 2
            x = int(cx + r * np.cos(angle))
            y = int(cy + r * np.sin(angle))
            pts.append([x, y])
        cv2.fillPoly(img, [np.array(pts, dtype=np.int32)], color)

    def apply_frame_pattern(self, canvas, W, H):
        pattern = self.selected_pattern
        dec_color = self.custom_pattern_bgr

        # Warna sekunder untuk variasi motif
        dec_color_alt = (
            max(0, dec_color[0] - 40),
            max(0, dec_color[1] - 40),
            max(0, dec_color[2] - 40)
        )

        if pattern == "Polka-Dot Rame":
            step_x, step_y = 20, 20
            for y in range(12, H - 8, step_y):
                for x in range(12, W - 8, step_x):
                    radius = 3 if ((x // step_x) + (y // step_y)) % 2 == 0 else 2
                    col = dec_color if radius == 3 else dec_color_alt
                    cv2.circle(canvas, (x, y), radius, col, -1)

        elif pattern == "Motif Hati (Hearts)":
            step = 35
            for y in range(20, H - 15, step):
                for x in range(20, W - 15, step):
                    self.draw_heart(canvas, (x, y), 8, dec_color)

        elif pattern == "Motif Bintang (Stars)":
            step = 40
            for y in range(22, H - 15, step):
                for x in range(22, W - 15, step):
                    self.draw_star(canvas, (x, y), 7, dec_color)

        elif pattern == "Gelombang (Waves)":
            for y in range(15, H - 10, 18):
                pts = []
                for x in range(0, W + 10, 8):
                    wave_y = int(y + 3 * np.sin(x / 12.0))
                    pts.append([x, wave_y])
                cv2.polylines(canvas, [np.array(pts, dtype=np.int32)], False, dec_color, 1, cv2.LINE_AA)

        elif pattern == "Garis Diagonal Rame":
            spacing = 16
            for i in range(-H, W + H, spacing):
                col = dec_color if (i // spacing) % 2 == 0 else dec_color_alt
                cv2.line(canvas, (i, 0), (i + H, H), col, 1, cv2.LINE_AA)

        elif pattern == "Bingkai Vintage":
            cv2.rectangle(canvas, (6, 6), (W - 7, H - 7), dec_color, 2)
            cv2.rectangle(canvas, (11, 11), (W - 12, H - 12), dec_color_alt, 1)
            corners = [(15, 15), (W - 16, 15), (15, H - 16), (W - 16, H - 16)]
            for cx, cy in corners:
                cv2.circle(canvas, (cx, cy), 5, dec_color, -1)

    def crop_center_to_aspect(self, img, target_w, target_h):
        """Memotong (crop) bagian tengah gambar secara proporsional agar foto tidak gepeng."""
        if img is None:
            return None

        h_img, w_img = img.shape[:2]
        target_aspect = target_w / float(target_h)
        img_aspect = w_img / float(h_img)

        if img_aspect > target_aspect:
            new_w = int(h_img * target_aspect)
            offset = (w_img - new_w) // 2
            cropped = img[:, offset:offset + new_w]
        else:
            new_h = int(w_img / target_aspect)
            offset = (h_img - new_h) // 2
            cropped = img[offset:offset + new_h, :]

        return cv2.resize(cropped, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

    def render_photobooth_canvas(self, is_live_stream=False, live_frame=None):
        key = self.selected_template_type

        # 1. Penyesuaian Ukuran Kanvas Utama (Portrait vs Landscape) dari Kode Lama
        if self.photobooth_max_slots <= 3:
            W, H = 480, 720  # Portrait
        else:
            W, H = 840, 560  # Landscape
            
        base_bgr = self.custom_bg_bgr
        canvas = np.full((H, W, 3), base_bgr, dtype=np.uint8)

        # Terapkan Motif Rame Kustom
        self.apply_frame_pattern(canvas, W, H)

        lum = 0.299 * base_bgr[2] + 0.587 * base_bgr[1] + 0.114 * base_bgr[0]
        text_color = (40, 40, 40) if lum > 128 else (220, 220, 220)
        border_col = (160, 160, 160) if lum > 128 else (80, 80, 80)
        active_border_col = (137, 180, 250)

        # 2. Perhitungan Ukuran Grid Murni Dari Kode Lama
        boxes = []

        if key == "2_vert":
            m = 15
            h_slot = (H - 50 - (m * 3)) // 2
            w_slot = W - (m * 2)
            boxes = [(m, m, w_slot, h_slot), (m, m*2 + h_slot, w_slot, h_slot)]

        elif key == "3_vert":
            m = 12
            h_slot = (H - 50 - (m * 4)) // 3
            w_slot = W - (m * 2)
            boxes = [
                (m, m, w_slot, h_slot),
                (m, m*2 + h_slot, w_slot, h_slot),
                (m, m*3 + h_slot*2, w_slot, h_slot)
            ]

        elif key == "3_mix":
            m = 12
            w_slot = W - (m * 2)
            h_top = (H - 50 - (m * 3)) * 3 // 5
            h_bot = (H - 50 - (m * 3)) * 2 // 5
            w_bot = (w_slot - m) // 2
            boxes = [
                (m, m, w_slot, h_top),
                (m, m*2 + h_top, w_bot, h_bot),
                (m*2 + w_bot, m*2 + h_top, w_bot, h_bot)
            ]

        elif key == "4_grid":
            m = 15
            w_slot = (W - (m * 3)) // 2
            h_slot = (H - 45 - (m * 3)) // 2
            boxes = [
                (m, m, w_slot, h_slot),
                (m*2 + w_slot, m, w_slot, h_slot),
                (m, m*2 + h_slot, w_slot, h_slot),
                (m*2 + w_slot, m*2 + h_slot, w_slot, h_slot)
            ]

        elif key == "5_combo":
            m = 12
            w_left = (W - (m * 3)) * 4 // 9
            w_right = (W - (m * 3)) - w_left
            h_slot = (H - 45 - (m * 3)) // 2
            w_sub = (w_right - m) // 2
            boxes = [
                (m, m, w_left, H - 45 - (m * 2)),
                (m*2 + w_left, m, w_sub, h_slot),
                (m*3 + w_left + w_sub, m, w_sub, h_slot),
                (m*2 + w_left, m*2 + h_slot, w_sub, h_slot),
                (m*3 + w_left + w_sub, m*2 + h_slot, w_sub, h_slot)
            ]

        elif key == "6_grid":
            m = 10
            w_slot = (W - (m * 4)) // 3
            h_slot = (H - 45 - (m * 3)) // 2
            boxes = [
                (m, m, w_slot, h_slot),
                (m*2 + w_slot, m, w_slot, h_slot),
                (m*3 + w_slot*2, m, w_slot, h_slot),
                (m, m*2 + h_slot, w_slot, h_slot),
                (m*2 + w_slot, m*2 + h_slot, w_slot, h_slot),
                (m*3 + w_slot*2, m*2 + h_slot, w_slot, h_slot)
            ]

        for idx, (x, y, bw, bh) in enumerate(boxes):
            if idx < len(self.photobooth_slots):
                # Crop Tengah Proporsional (Terbaru)
                img_cropped = self.crop_center_to_aspect(self.photobooth_slots[idx], bw, bh)
                canvas[y:y+bh, x:x+bw] = img_cropped
                cv2.rectangle(canvas, (x, y), (x + bw, y + bh), (60, 60, 60), 1)

            elif is_live_stream and idx == self.current_slot_index and live_frame is not None:
                # Live Stream Crop Tengah (Terbaru)
                cam_cropped = self.crop_center_to_aspect(live_frame, bw, bh)
                canvas[y:y+bh, x:x+bw] = cam_cropped
                cv2.rectangle(canvas, (x, y), (x + bw, y + bh), active_border_col, 2)

            else:
                placeholder_bg = (230, 230, 230) if lum > 128 else (45, 45, 45)
                cv2.rectangle(canvas, (x, y), (x + bw, y + bh), placeholder_bg, -1)
                cv2.rectangle(canvas, (x, y), (x + bw, y + bh), border_col, 1)
                cv2.putText(
                    canvas, f"FOTO {idx+1}", 
                    (x + int(bw/2) - 30, y + int(bh/2) + 5), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, text_color, 1, cv2.LINE_AA
                )

        cv2.putText(
            canvas, "TRIO CANTIK PHOTOBOOTH", 
            (int(W/2) - 95, H - 15), 
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1, cv2.LINE_AA
        )

        if self.main_window:
            self.main_window.display_image_to_label(canvas, self.label_pb_frame)
        return canvas