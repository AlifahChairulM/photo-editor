import cv2
import numpy as np

def apply_pixelate(image, pixel_size=1):
    """Pikselasi (1 - 64 px)"""
    if pixel_size <= 1:
        return image
        
    h, w = image.shape[:2]
    small = cv2.resize(image, (max(1, w // pixel_size), max(1, h // pixel_size)), interpolation=cv2.INTER_LINEAR)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

def apply_zooming(image, scale=1.0):
    """
    Image Zooming: perbesar/perkecil citra dengan faktor skala.
    scale > 1.0 → zoom in (perbesar)
    scale < 1.0 → zoom out (perkecil)
    scale = 1.0 → tidak berubah
    """
    if image is None or scale <= 0:
        return image

    h, w = image.shape[:2]

    if scale == 1.0:
        return image.copy()

    # Kalau zoom in (scale > 1), crop dulu lalu resize
    if scale > 1.0:
        # Hitung area crop
        new_w = int(w / scale)
        new_h = int(h / scale)
        x1 = (w - new_w) // 2
        y1 = (h - new_h) // 2
        cropped = image[y1:y1 + new_h, x1:x1 + new_w]
        return cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LANCZOS4)

    # Kalau zoom out (scale < 1), resize lalu padding hitam
    else:
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)

        # Buat canvas hitam seukuran asli
        canvas = np.zeros_like(image)
        x1 = (w - new_w) // 2
        y1 = (h - new_h) // 2
        canvas[y1:y1 + new_h, x1:x1 + new_w] = resized
        return canvas

def apply_flipping(image, mode="horizontal"):
    """ Flipping: pencerminan citra. """
    if image is None:
        return image

    if mode == "horizontal":
        return cv2.flip(image, 1)
    elif mode == "vertical":
        return cv2.flip(image, 0)
    elif mode == "both":
        return cv2.flip(image, -1)
    return image

def apply_geometric_distortion(image, dist_type="horis"):
    """
    Distorsi Geometris Gelombang (Horisontal / Vertikal)
    """
    if image is None:
        return image
    rows, cols = image.shape[:2]
    img_output = np.zeros(image.shape, dtype=image.dtype)
    for i in range(rows):
        for j in range(cols):
            if dist_type == "horis":
                offset_x = int(10.0 * np.sin(2 * np.pi * i / 180))
                offset_y = 0
            else:
                offset_x = 0
                offset_y = int(10.0 * np.sin(2 * np.pi * j / 180))
            img_output[i, j] = image[(i + offset_y) % rows, (j + offset_x) % cols]
    return img_output

def apply_rotation(image, angle=0):
    """
    Rotasi Citra berdasarkan sudut derajat (misal: -180 s/d 180)
    """
    if image is None or angle == 0:
        return image
    h, w = image.shape[:2]
    M = cv2.getRotationMatrix2D((w // 2, h // 2), angle, 1.0)
    return cv2.warpAffine(image, M, (w, h))

def apply_translation(image, x=30, y=30):
    """
    Translasi Citra (Pergeseran Koordinat X dan Y)
    """
    if image is None:
        return image
    h, w = image.shape[:2]
    M = np.float32([[1, 0, x], [0, 1, y]])
    return cv2.warpAffine(image, M, (w, h))
