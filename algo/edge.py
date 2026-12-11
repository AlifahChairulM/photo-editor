import cv2
import numpy as np

def apply_sobel(image, threshold=0):
    """Sobel Edge Detection dengan Slider Threshold (0 - 255)"""
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image

    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    magnitude = cv2.magnitude(sobelx, sobely)
    res = np.uint8(np.clip(magnitude, 0, 255))

    if threshold > 0:
        _, res = cv2.threshold(res, threshold, 255, cv2.THRESH_TOZERO)
        
    return res

def apply_prewitt(image, threshold=0):
    """Prewitt Edge Detection dengan Slider Threshold (0 - 255)"""
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image

    kernelx = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]], dtype=np.float32)
    kernely = np.array([[-1, -1, -1], [0, 0, 0], [1, 1, 1]], dtype=np.float32)

    prewittx = cv2.filter2D(gray, cv2.CV_64F, kernelx)
    prewitty = cv2.filter2D(gray, cv2.CV_64F, kernely)
    magnitude = cv2.sqrt(cv2.pow(prewittx, 2.0) + cv2.pow(prewitty, 2.0))
    res = np.uint8(np.clip(magnitude, 0, 255))

    if threshold > 0:
        _, res = cv2.threshold(res, threshold, 255, cv2.THRESH_TOZERO)

    return res

def apply_roberts(image, threshold=50):
    """Roberts Cross Operator - deteksi tepi diagonal, Kernel 2x2, sangat sensitif terhadap tepi diagonal"""
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image

    gray = gray.astype(np.float32)

    # Kernel Roberts Cross
    kernel_x = np.array([[1, 0], [0, -1]], dtype=np.float32)
    kernel_y = np.array([[0, 1], [-1, 0]], dtype=np.float32)

    # Konvolusi
    gx = cv2.filter2D(gray, cv2.CV_32F, kernel_x)
    gy = cv2.filter2D(gray, cv2.CV_32F, kernel_y)

    # Magnitudo gradien
    magnitude = cv2.sqrt(gx ** 2 + gy ** 2)

    # Normalisasi ke 0-255
    res = np.clip(magnitude, 0, 255).astype(np.uint8)

    # Threshold
    if threshold > 0:
        _, res = cv2.threshold(res, threshold, 255, cv2.THRESH_TOZERO)

    return res

def apply_canny(image, threshold1=100, threshold2=200):
    """Canny Edge Detection - hasil tepi 1 piksel, paling bersih."""
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    return cv2.Canny(gray, threshold1, threshold2)