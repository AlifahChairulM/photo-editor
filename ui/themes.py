DARK_THEME = """
    QMainWindow { background-color: #1e1e2e; }
    QWidget { color: #cdd6f4; font-family: 'Segoe UI', sans-serif; font-size: 12px; }
    QFrame#sidebar, QFrame#bottom_panel { background-color: #181825; border-radius: 10px; }

    QPushButton {
        background-color: #313244; color: #cdd6f4; border: 1px solid #45475a;
        border-radius: 6px; padding: 6px 10px; font-weight: bold;
    }
    QPushButton:hover { background-color: #45475a; border-color: #89b4fa; }
    QPushButton:disabled { background-color: #181825; color: #585b70; border: 1px solid #313244; }

    QFrame#filter_card {
        background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #252637, stop:1 #1e1e2e);
        border: 1px solid #45475a; border-radius: 10px;
    }
    QFrame#filter_card:hover {
        border: 2px solid #89b4fa;
        background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #313244, stop:1 #252637);
    }
    QFrame#adjust_panel {
        background-color: transparent;
        border: none;
    }
    QFrame#adjust_panel QScrollArea {
        background-color: transparent;
        border: none;
    }
    QFrame#adjust_panel QScrollArea > QWidget > QWidget {
        background-color: transparent;
    }
    QFrame#adjust_panel QWidget {
        background-color: transparent;
    }

    QLabel#section_label { font-size: 13px; font-weight: bold; color: #89b4fa; margin-bottom: 2px; }
    QLabel#image_display {
        border: 2px dashed #45475a; border-radius: 8px;
        background-color: #11111b; color: #6c7086; font-size: 12px;
    }
    QLabel#info_label { color: #a6adc8; padding: 4px; }
    QLabel#filter_preview { background-color: #11111b; border-radius: 4px; }
    QLabel#filter_name { font-weight: bold; font-size: 11px; color: #cdd6f4; }

    QSlider::groove:horizontal { height: 4px; background: #313244; border-radius: 2px; }
    QSlider::handle:horizontal { background: #89b4fa; width: 12px; height: 12px; margin: -4px 0; border-radius: 6px; }

    QScrollArea { border: none; background: transparent; }
    QScrollArea > QWidget > QWidget {
        background: transparent;
    }
    QScrollBar:horizontal {
        height: 0px;
    }
    QComboBox {
        background-color: #313244; color: #cdd6f4; border: 1px solid #45475a;
        border-radius: 6px; padding: 4px 8px;
    }
    QComboBox:hover { border-color: #89b4fa; }
    QComboBox::drop-down { border: none; }
    QComboBox QAbstractItemView {
        background-color: #313244; color: #cdd6f4;
        selection-background-color: #89b4fa; selection-color: #11111b;
    }
    QScrollBar:horizontal {
        background: #181825; height: 8px; border-radius: 4px;
    }
    QScrollBar::handle:horizontal {
        background: #45475a; border-radius: 4px; min-width: 30px;
    }
    QScrollBar::handle:horizontal:hover { background: #89b4fa; }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
    QScrollBar:vertical { background: #181825; width: 8px; border-radius: 4px; }
    QScrollBar::handle:vertical { background: #45475a; border-radius: 4px; min-height: 30px; }
    QScrollBar::handle:vertical:hover { background: #89b4fa; }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""

# TEMA TERANG (Catppuccin Latte)
LIGHT_THEME = """
    QMainWindow { background-color: #eff1f5; }
    QWidget { color: #4c4f69; font-family: 'Segoe UI', sans-serif; font-size: 12px; }
    QFrame#sidebar, QFrame#bottom_panel { background-color: #e6e9ef; border-radius: 10px; }

    QPushButton {
        background-color: #ffffff; color: #4c4f69; border: 1px solid #ccd0da;
        border-radius: 6px; padding: 6px 10px; font-weight: bold;
    }
    QPushButton:hover { background-color: #dce0e8; border-color: #1e66f5; }
    QPushButton:disabled { background-color: #e6e9ef; color: #9ca0b0; border: 1px solid #ccd0da; }

    QFrame#filter_card {
        background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #eff1f5);
        border: 1px solid #ccd0da; border-radius: 10px;
    }
    QFrame#filter_card:hover {
        border: 2px solid #1e66f5;
        background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #dce0e8);
    }
    QFrame#adjust_panel {
        background-color: transparent;
        border: none;
    }
    QFrame#adjust_panel QScrollArea {
        background-color: transparent;
        border: none;
    }
    QFrame#adjust_panel QScrollArea > QWidget > QWidget {
        background-color: transparent;
    }
    QFrame#adjust_panel QWidget {
        background-color: transparent;
    }

    QLabel#section_label { font-size: 13px; font-weight: bold; color: #1e66f5; margin-bottom: 2px; }
    QLabel#image_display {
        border: 2px dashed #ccd0da; border-radius: 8px;
        background-color: #ffffff; color: #9ca0b0; font-size: 12px;
    }
    QLabel#info_label { color: #6c6f85; padding: 4px; }
    QLabel#filter_preview { background-color: #e6e9ef; border-radius: 4px; }
    QLabel#filter_name { font-weight: bold; font-size: 11px; color: #4c4f69; }

    QSlider::groove:horizontal { height: 4px; background: #ccd0da; border-radius: 2px; }
    QSlider::handle:horizontal { background: #1e66f5; width: 12px; height: 12px; margin: -4px 0; border-radius: 6px; }

    QScrollArea { border: none; background: transparent; }
    QScrollArea > QWidget > QWidget {
        background: transparent;
    }
    QScrollBar:horizontal {
        height: 0px;
    }
    QComboBox {
        background-color: #ffffff; color: #4c4f69; border: 1px solid #ccd0da;
        border-radius: 6px; padding: 4px 8px;
    }
    QComboBox:hover { border-color: #1e66f5; }
    QComboBox::drop-down { border: none; }
    QComboBox QAbstractItemView {
        background-color: #ffffff; color: #4c4f69;
        selection-background-color: #1e66f5; selection-color: #ffffff;
    }
    QScrollBar:horizontal {
        background: #e6e9ef; height: 8px; border-radius: 4px;
    }
    QScrollBar::handle:horizontal {
        background: #ccd0da; border-radius: 4px; min-width: 30px;
    }
    QScrollBar::handle:horizontal:hover { background: #1e66f5; }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
    QScrollBar:vertical { background: #e6e9ef; width: 8px; border-radius: 4px; }
    QScrollBar::handle:vertical { background: #ccd0da; border-radius: 4px; min-height: 30px; }
    QScrollBar::handle:vertical:hover { background: #1e66f5; }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""

def detect_system_theme():
    """
    Deteksi tema OS secara otomatis.
    Return 'dark' atau 'light'.
    """
    try:
        import sys
        if sys.platform == "win32":
            # Windows: baca registry
            import winreg
            registry = winreg.ConnectRegistry(None, winreg.HKEY_CURRENT_USER)
            key = winreg.OpenKey(
                registry,
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            )
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            # 0 = dark, 1 = light
            return "light" if value == 1 else "dark"

        elif sys.platform == "darwin":
            # macOS: pakai defaults
            import subprocess
            result = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True, text=True
            )
            return "dark" if "Dark" in result.stdout else "light"

        else:
            # Linux: cek gsettings (GNOME)
            import subprocess
            result = subprocess.run(
                ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
                capture_output=True, text=True
            )
            return "dark" if "dark" in result.stdout.lower() else "light"

    except Exception as e:
        print(f"[WARN] Gagal deteksi tema OS: {e}, default ke 'light'")
        return "light"


def get_theme(name="dark"):
    """
    Ambil QSS berdasarkan nama tema.
    name: 'dark', 'light', atau 'system'
    """
    if name == "system":
        name = detect_system_theme()
    return DARK_THEME if name == "dark" else LIGHT_THEME