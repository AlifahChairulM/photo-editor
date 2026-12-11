import cv2
from PyQt5.QtCore import QTimer, QObject, pyqtSignal
    
class CameraHandler(QObject):
    frame_received = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)

    def start(self):
        if not self.timer.isActive():
            # Mencoba indeks kamera 0, 1, sampai 2 (menggunakan DirectShow untuk Windows)
            for index in range(3):
                self.cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
                if self.cap.isOpened():
                    # Cek apakah benar-benar bisa membaca frame
                    ret, frame = self.cap.read()
                    if ret:
                        self.timer.start(30) # ~33 FPS
                        return True
                    else:
                        self.cap.release()
            
            self.cap = None
            return False
        return True

    def stop(self):
        if self.timer.isActive():
            self.timer.stop()
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def _update_frame(self):
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                self.frame_received.emit(frame)

    def is_running(self):
        return self.timer.isActive()