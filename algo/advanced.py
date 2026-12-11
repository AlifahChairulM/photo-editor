import cv2
import numpy as np

def apply_digital_image_art(image, num_colors=8):
    """
    Citra Digital: Mengurai noise & memperjelas detail citra.
    Menggunakan Bilateral Filter + Unsharp Masking + K-Means Color Quantization.
    """
    if image is None:
        return None

    try:
        # 1. Mengurai noise & meratakan tekstur permukaan (menjaga tepi tetap tajam)
        denoised = cv2.bilateralFilter(image, d=5, sigmaColor=50, sigmaSpace=50)

        # 2. Penajaman Detail (Unsharp Masking) untuk memperjelas citra
        gaussian = cv2.GaussianBlur(denoised, (0, 0), 2)
        sharpened = cv2.addWeighted(denoised, 1.4, gaussian, -0.4, 0)
        sharpened = np.clip(sharpened, 0, 255).astype(np.uint8)

        # 3. K-Means Color Quantization (Aman dari crash)
        h, w, c = sharpened.shape
        data = np.float32(sharpened.reshape((-1, 3)))
        
        # Batasi jumlah klaster agar tidak melebihi piksel gambar
        k = min(max(2, num_colors), data.shape[0])
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        
        _, labels, centers = cv2.kmeans(data, k, None, criteria, 5, cv2.KMEANS_RANDOM_CENTERS)

        centers = np.uint8(centers)
        res = centers[labels.flatten()].reshape((h, w, c))
        return res

    except Exception as e:
        print(f"[WARN] Error pada apply_digital_image_art: {e}")
        # Fallback aman jika K-Means gagal pada gambar thumbnail
        if image is not None:
            denoised = cv2.bilateralFilter(image, d=5, sigmaColor=50, sigmaSpace=50)
            gaussian = cv2.GaussianBlur(denoised, (0, 0), 2)
            return cv2.addWeighted(denoised, 1.4, gaussian, -0.4, 0)
        return image