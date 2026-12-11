import cv2
import numpy as np

def apply_retouch_local_interactive(image):
    """
    Aras Lokal Interaktif (Retouch / Inpainting)
    Tandai noda/objek pakai mouse -> ENTER untuk Simpan, ESC untuk Batal.
    """
    if image is None:
        return image

    h, w = image.shape[:2]
    drawing = False
    mask = np.zeros((h, w), dtype=np.uint8)
    img_show = image.copy()

    def draw_mask(event, x, y, flags, param):
        nonlocal drawing, mask, img_show
        if event == cv2.EVENT_LBUTTONDOWN:
            drawing = True
            cv2.circle(mask, (x, y), 8, 255, -1)
            cv2.circle(img_show, (x, y), 8, (0, 0, 255), -1)
        elif event == cv2.EVENT_MOUSEMOVE and drawing:
            cv2.circle(mask, (x, y), 8, 255, -1)
            cv2.circle(img_show, (x, y), 8, (0, 0, 255), -1)
        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False

    window_name = "Retouch Aras Lokal (Tandai Noda -> Tekan ENTER untuk SIMPAN, ESC untuk BATAL)"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, min(w, 800), min(h, 600))
    cv2.setMouseCallback(window_name, draw_mask)

    apply_changes = False
    while True:
        cv2.imshow(window_name, img_show)
        key = cv2.waitKey(1) & 0xFF
        if key == 13:  # ENTER
            apply_changes = True
            break
        elif key == 27 or cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:  # ESC
            apply_changes = False
            break

    cv2.destroyWindow(window_name)

    if apply_changes and np.count_nonzero(mask) > 0:
        return cv2.inpaint(image, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    return image

def apply_retouch_local(image):
    """Fallback otomatis Aras Lokal untuk preview mini di kartu filter."""
    if image is None:
        return None
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
    _, mask = cv2.threshold(blackhat, 15, 255, cv2.THRESH_BINARY)
    return cv2.inpaint(image, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)

def apply_segmentation(image, k=3):
    """
    Segmentasi Citra dengan K-Means Clustering.
    Mengelompokkan piksel menjadi k klaster berdasarkan warna.
    
    Parameter:
    - k: jumlah klaster (2 - 8 direkomendasikan)
    """
    if image is None:
        return image

    # Reshape citra jadi array 2D (N x 3)
    data = image.reshape((-1, 3)).astype(np.float32)

    # Batasi k agar tidak melebihi jumlah piksel
    k = min(max(2, k), data.shape[0])

    # Kriteria K-Means
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)

    # Jalankan K-Means
    _, labels, centers = cv2.kmeans(
        data, k, None, criteria, 5, cv2.KMEANS_RANDOM_CENTERS
    )

    # Rekonstruksi citra
    centers = np.uint8(centers)
    result = centers[labels.flatten()].reshape(image.shape)

    return result

def apply_binary(image, threshold=128):
    """
    Citra Biner (Binary Thresholding)
    """
    if image is None:
        return image
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    _, thresh = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
    return cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)

def apply_aras_objek(image):
    """
    Segmentasi Aras Objek (Otsu Thresholding)
    """
    if image is None:
        return image
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTOS if hasattr(cv2, 'THRESH_OTOS') else cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
