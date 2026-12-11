import cv2
import numpy as np

_mp_seg = None

def _get_mediapipe_segmenter():
    """Lazy load MediaPipe Selfie Segmentation."""
    global _mp_seg
    if _mp_seg is None:
        try:
            import mediapipe as mp
            _mp_seg = mp.solutions.selfie_segmentation.SelfieSegmentation(
                model_selection=1   # 1 = landscape (akurasi lebih baik), 0 = general
            )
        except Exception as e:
            print(f"[WARN] MediaPipe tidak tersedia: {e}")
            _mp_seg = False
    return _mp_seg if _mp_seg is not False else None

def apply_bokeh(image, blur_strength=25):
    """Bokeh Smart Universal — mendeteksi objek terdekat secara otomatis."""
    if image is None:
        return None

    if blur_strength % 2 == 0:
        blur_strength += 1

    h, w = image.shape[:2]
    mask = _ml_subject_mask(image)

    # Kalau tidak ada wajah, coba deteksi OBJEK MENONJOL
    if mask is None:
        print("[INFO] ML gagal, fallback ke Saliency klasik")
        mask = _detect_saliency_mask(image, h, w)

    # Kalau semua gagal, fallback ke ELLIPSE TENGAH
    if mask is None:
        mask = _create_center_ellipse_mask(h, w)

    # Haluskan tepi mask supaya transisi natural
    mask = cv2.GaussianBlur(mask, (41, 41), 0)

    # Blur & gabungkan
    blurred = cv2.GaussianBlur(image, (blur_strength, blur_strength), 0)
    mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR) / 255.0
    result = (image * mask_3ch + blurred * (1 - mask_3ch)).astype(np.uint8)

    return result

def _ml_subject_mask(image):
    """
    Segmentasi subjek (orang) dengan MediaPipe.
    Return mask uint8 0-255 (255 = subjek) atau None kalau gagal.
    """
    segmenter = _get_mediapipe_segmenter()
    if segmenter is None:
        return None

    try:
        # MediaPipe butuh RGB
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        result = segmenter.process(rgb)

        if result.segmentation_mask is None:
            return None

        # mask float 0.0-1.0 → uint8 0-255
        mask = (result.segmentation_mask * 255).astype(np.uint8)

        # Threshold lembut untuk buang noise
        # > 0.5 → subjek, sisanya background
        _, mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)

        # Perbaiki mask dengan morfologi
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

        return mask

    except Exception as e:
        print(f"[WARN] MediaPipe gagal: {e}")
        return None

def _detect_saliency_mask(image, h, w):
    try:
        saliency = cv2.saliency.StaticSaliencySpectralResidual_create()
        success, saliency_map = saliency.computeSaliency(image)
    except Exception as e:
        print(f"[WARN] Saliency gagal: {e}")
        return None

    if not success:
        return None

    saliency_map = (saliency_map * 255).astype(np.uint8)
    _, mask = cv2.threshold(saliency_map, 0, 255,
                            cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    if np.count_nonzero(mask) < (h * w * 0.01):
        return None
    return mask

def _create_center_ellipse_mask(h, w):
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.ellipse(mask, (w // 2, h // 2),
                (int(w * 0.35), int(h * 0.45)),
                0, 0, 360, 255, -1)
    return mask

def apply_gaussian_noise(image, mean=0, sigma=25):
    """Tambahkan Gaussian noise ke citra."""
    gauss = np.random.normal(mean, sigma, image.shape).astype(np.float32)
    noisy = image.astype(np.float32) + gauss
    return np.clip(noisy, 0, 255).astype(np.uint8)

def apply_salt_pepper_noise(image, amount=0.05):
    """Tambahkan salt & pepper noise."""
    if image is None:
        return image
    if not 0 <= amount <= 1:
        raise ValueError("amount harus berada di antara 0 dan 1.")

    noisy = image.copy()
    h, w = image.shape[:2]
    num_pixels = int(amount * h * w)

    # Salt (putih)
    if num_pixels == 0:
        return noisy

    coords = [np.random.randint(0, h, num_pixels),
              np.random.randint(0, w, num_pixels)]
    noisy[coords[0], coords[1]] = 255

    # Pepper (hitam)
    coords = [np.random.randint(0, h, num_pixels),
              np.random.randint(0, w, num_pixels)]
    noisy[coords[0], coords[1]] = 0

    return noisy

def apply_sketch(image):
    """Efek sketsa pensil (bonus fitur)."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    inverted = cv2.bitwise_not(gray)
    blurred = cv2.GaussianBlur(inverted, (21, 21), 0)
    inverted_blur = cv2.bitwise_not(blurred)
    sketch = cv2.divide(gray, inverted_blur, scale=256.0)
    return sketch

def apply_minimum_filter(image, kernel_size=3):
    """
    Filter Minimum (Minimum Filter / Erosion)
    Mengambil nilai piksel terkecil dalam jendela kernel.
    """
    if image is None:
        return image
    kernel = np.ones((kernel_size, kernel_size), np.uint8)
    return cv2.erode(image, kernel)

def apply_periodic_noise(image):
    """
    Derau Periodik (Periodic Noise Simulation)
    Menambahkan gelombang sinusoidal ke seluruh permukaan citra.
    """
    if image is None:
        return image
    h, w = image.shape[:2]
    X, Y = np.meshgrid(np.arange(w), np.arange(h))
    noise = np.sin(X / 5.0 + Y / 5.0) * 32
    noisy = image.astype(np.float32)
    if image.ndim == 2:
        noisy += noise
    elif image.ndim == 3:
        for c in range(image.shape[2]):
            noisy[:, :, c] += noise
    else:
        raise ValueError("Derau periodik memerlukan gambar 2D atau 3D.")
    return np.clip(noisy, 0, 255).astype(np.uint8)
