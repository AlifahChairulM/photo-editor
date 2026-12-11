import cv2
import numpy as np

def apply_sharpening(image, strength=50):
    """Penajaman Citra (Sharpening via Unsharp Masking)"""
    if image is None or strength == 0:
        return image
        
    alpha = strength / 50.0
    gaussian = cv2.GaussianBlur(image, (0, 0), 3)
    sharpened = cv2.addWeighted(image, 1 + alpha, gaussian, -alpha, 0)
    return np.clip(sharpened, 0, 255).astype(np.uint8)

def apply_shadow_adjustment(image, shadow_level=0):
    """Penyesuaian Bayangan (Shadow Adjustment)"""
    if image is None or shadow_level == 0:
        return image

    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)

    shadow_mask = cv2.threshold(l, 100, 255, cv2.THRESH_BINARY_INV)[1]
    shadow_mask = cv2.GaussianBlur(shadow_mask, (21, 21), 0) / 255.0

    factor = 1.0 + (shadow_level / 100.0)
    l_float = l.astype(np.float32)
    
    l_boosted = l_float * (1 - shadow_mask) + (l_float * factor) * shadow_mask
    l_boosted = np.clip(l_boosted, 0, 255).astype(np.uint8)

    lab_result = cv2.merge((l_boosted, a, b))
    return cv2.cvtColor(lab_result, cv2.COLOR_LAB2BGR)

def apply_contrast(image, level=0):
    """
    Kontras (Contrast Stretching/Adjustment).
    level = -100 -> kontras turun drastis
    level = 0    -> tidak berubah
    level = +100 -> kontras naik drastis
    """
    if image is None or level == 0:
        return image

    # Faktor kontras (rumus standar GIMP/Photoshop)
    factor = (259.0 * (level + 255.0)) / (255.0 * (259.0 - level))

    # Terapkan ke setiap channel
    img_float = image.astype(np.float32)
    result = factor * (img_float - 128.0) + 128.0
    return np.clip(result, 0, 255).astype(np.uint8)

def apply_histogram_equalization(image):
    """
    Perataan Histogram (Histogram Equalization).
    Meningkatkan kontras dengan meratakan distribusi intensitas piksel.
    Untuk citra berwarna, proses hanya pada channel Y (luminance) di ruang YUV.
    """
    if image is None:
        return image

    if len(image.shape) == 2:
        # Citra grayscale
        return cv2.equalizeHist(image)

    # Citra berwarna: konversi ke YUV, equalize channel Y
    yuv = cv2.cvtColor(image, cv2.COLOR_BGR2YUV)
    yuv[:, :, 0] = cv2.equalizeHist(yuv[:, :, 0])
    return cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)

def apply_brightness(image, value=0):
    """
    Kecerahan (Brightness Adjustment).
    value > 0 → citra lebih terang
    value < 0 → citra lebih gelap
    value = 0 → tidak berubah
    
    Rumus: s = r + value (dengan clipping 0-255)
    """
    if image is None or value == 0:
        return image

    img_float = image.astype(np.float32) + value
    return np.clip(img_float, 0, 255).astype(np.uint8)

def apply_brightening(image, value=0):
    """
    Pencerahan Citra (Brightening)
    value: -100 s/d 100
    """
    if image is None or value == 0:
        return image
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    
    v_float = v.astype(np.float32) + value
    v = np.clip(v_float, 0, 255).astype(np.uint8)
    
    return cv2.cvtColor(cv2.merge((h, s, v)), cv2.COLOR_HSV2BGR)

def apply_smoothing(image, strength=0):
    """
    Pelembutan Citra (Smoothing / Gaussian Blur)
    strength: 0 s/d 100
    """
    if image is None or strength <= 0:
        return image
    
    # Konversi skala strength (0-100) menjadi ukuran kernel ganjil (1 hingga 31)
    ksize = int(strength * 0.3) | 1
    ksize = max(3, ksize)
    
    return cv2.GaussianBlur(image, (ksize, ksize), 0)
