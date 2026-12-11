import cv2
import numpy as np

def apply_grayscale(image, level=100):
    """
    Grayscale dengan Blend Slider (0 - 100%)
    level = 0 (Original), level = 100 (Full Grayscale)
    """
    if level == 0 or len(image.shape) == 2:
        return image
    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray_bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    
    alpha = level / 100.0
    return cv2.addWeighted(gray_bgr, alpha, image, 1 - alpha, 0)

def apply_negative(image, level=100):
    """
    Negatif dengan Blend Slider (0 - 100%)
    level = 0 (Original), level = 100 (Full Negative)
    """
    if level == 0:
        return image
    
    neg = 255 - image
    alpha = level / 100.0
    return cv2.addWeighted(neg, alpha, image, 1 - alpha, 0)

def apply_saturation(image, level=0):
    """
    Saturasi Warna (Saturation Adjustment).
    level = 0    → tidak berubah
    level > 0    → warna lebih hidup (saturated)
    level < 0    → warna pudar (desaturated, mendekati grayscale)
    
    Cara kerja:
    - Konversi ke ruang warna HSV
    - Modifikasi channel S (Saturation)
    - Konversi kembali ke BGR
    """
    if image is None or level == 0:
        return image

    if len(image.shape) == 2:
        # Grayscale tidak punya saturasi
        return image

    # Konversi BGR → HSV
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = cv2.split(hsv)

    # Faktor saturasi: level -100 s/d +100
    # level = +100 → 2.0x (lebih hidup)
    # level = -100 → 0.0x (grayscale)
    factor = 1.0 + (level / 100.0)

    # Terapkan faktor
    s = s * factor
    s = np.clip(s, 0, 255)

    # Gabungkan kembali
    hsv_merged = cv2.merge([h, s, v])
    hsv_uint8 = np.clip(hsv_merged, 0, 255).astype(np.uint8)

    # Konversi HSV → BGR
    return cv2.cvtColor(hsv_uint8, cv2.COLOR_HSV2BGR)

def apply_citra_indeks(image, K=8):
    """
    Citra Terindeks / Kuantisasi Warna (K-Means Clustering)
    """
    if image is None:
        return image

    if image.ndim == 2:
        channels = 1
    elif image.ndim == 3 and image.shape[2] in (3, 4):
        channels = image.shape[2]
    else:
        raise ValueError("Citra indeks memerlukan gambar grayscale, BGR, atau BGRA.")

    data = np.float32(image).reshape((-1, channels))
    clusters = min(max(1, int(K)), data.shape[0])
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, label, center = cv2.kmeans(
        data, clusters, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS
    )
    res = np.uint8(center)[label.flatten()]
    return res.reshape((image.shape))

def apply_color_channel(image, channel="red"):
    """
    Ekstraksi Kanal Warna RGB (Red, Green, Blue) sebagai filter preset mandiri.
    """
    if image is None:
        return image
    
    # Konversi ke BGR jika input grayscale
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)

    b, g, r = cv2.split(image)
    zeros = np.zeros_like(b)

    if channel == "red":
        return cv2.merge([zeros, zeros, r])
    elif channel == "green":
        return cv2.merge([zeros, g, zeros])
    elif channel == "blue":
        return cv2.merge([b, zeros, zeros])
    return image
