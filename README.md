# Aplikasi Edit Citra & Photobooth

Aplikasi desktop pengolahan citra digital dan *photobooth* interaktif berbasis **Python**, **PyQt5**, dan **OpenCV**. Aplikasi ini memungkinkan pengguna melakukan manipulasi citra secara *real-time* melalui kamera maupun pada foto statis, memantau distribusi intensitas piksel lewat histogram RGB, menggabungkan beberapa filter sekaligus, serta membuat kolase foto bergaya *photobooth* dengan bingkai kustom.

---

## 👥 Identitas Pembuat

| Nama | NIM |
| :--- | :---: |
| **Bylbiss El Haqqie** | `123240003` |
| **Aisyah Yasmine Kirana** | `123240064` |
| **Alifah Chairul Munawar** | `123240234` |

---

## ✨ Fitur Utama

### 1. Filter Preset & Multi-Filter (Maksimal 2 Kombinasi)
Pengguna dapat memilih hingga **2 filter preset sekaligus** (dengan indikator urutan `1.` dan `2.`) untuk menghasilkan efek kombinasi:
* **Konversi & Kuantisasi Warna:** *Grayscale*, *Negatif*, *Citra Biner (Thresholding)*, dan *Citra Indeks (K-Means Color Quantization)*.
* **Deteksi Tepi (*Edge Detection*):** *Sobel*, *Prewitt*, *Roberts Cross*, dan *Canny*.
* **Segmentasi & Efek Artistik:** *Segmentasi K-Means*, *Aras Objek (Otsu Thresholding)*, *Bokeh Smart (MediaPipe Selfie Segmentation + Saliency Fallback)*, dan *Citra Digital (Bilateral Filter + Unsharp Masking + Quantization)*.
* **Restorasi & Aras Lokal:** *Aras Lokal Interaktif (Inpainting)* untuk menghapus noda/objek secara manual menggunakan kuas, serta *Filter Minimum (Erosi)*.
* **Simulasi Derau (*Noise*) & Transformasi Geometris:** *Gaussian Noise*, *Salt & Pepper Noise*, *Derau Periodik (Sinusoidal)*, *Pikselasi*, *Distorsi Gelombang (Horisontal & Vertikal)*, serta *Translasi*.

### 2. Panel Penyesuaian (*Adjustments*) & Histogram *Real-Time*
* **Slider Parameter:** Kontras, Bayangan (*Shadow Adjustment*), Pertajam (*Sharpening*), Kecerahan (*Brightening*), Saturasi, *Zoom In/Out*, dan Perataan Histogram (*Histogram Equalization*).
* **Ekstraksi Kanal RGB:** Pemisahan kanal warna Merah (*Red*), Hijau (*Green*), dan Biru (*Blue*).
* **Transformasi Dasar:** Pangkas area (*Crop ROI*), Putar $90^\circ$ Kiri/Kanan, dan Pencerminan Horizontal (*Flip*).
* **Visualisasi Histogram:** Grafik histogram kanal R, G, B untuk perbandingan kondisi **Before** dan **After** secara langsung.
* **Riwayat & Tema:** Dukungan *Undo/Redo* dan 3 mode tampilan antarmuka (**Terang**, **Gelap**, dan **Sistem**).

### 3. Mode Photobooth & Kamera *Real-Time*
* **6 Tata Letak (*Layout*) Bingkai:** `2_vert`, `3_vert`, `3_mix`, `4_grid`, `5_combo`, dan `6_grid` dengan pemotongan tengah proporsional otomatis (*auto-center crop*) agar foto tidak terdistorsi.
* **Kustomisasi Bingkai:** Pemilihan warna latar belakang bingkai bebas (*Color Picker*), warna motif bebas, serta 7 pilihan pola (*Polos*, *Polka-Dot Rame*, *Motif Hati*, *Motif Bintang*, *Gelombang*, *Garis Diagonal*, dan *Bingkai Vintage*).

---

## 📁 Struktur Proyek

```text
Proyek-Citra/
├── algo/                   # Modul algoritma pengolahan citra
│   ├── __init__.py
│   ├── advanced.py         # Citra Digital Art (Bilateral + Unsharp + K-Means)
│   ├── color.py            # Grayscale, Negatif, Saturasi, Kanal RGB, Citra Indeks
│   ├── edge.py             # Deteksi tepi Sobel, Prewitt, Roberts, Canny
│   ├── effects.py          # Bokeh (MediaPipe), Noise, Filter Minimum, Derau Periodik
│   ├── enhance.py          # Sharpening, Shadow, Kontras, Histogram Eq, Brightness
│   ├── geometric.py        # Pikselasi, Zoom, Flip, Distorsi, Rotasi, Translasi
│   └── segment.py          # Inpainting Aras Lokal, Segmentasi K-Means, Biner, Otsu
├── ui/                     # Modul antarmuka pengguna (PyQt5)
│   ├── adjust_panel.py     # Panel slider & tombol transformasi
│   ├── filter_card.py      # Komponen kartu preview filter preset
│   ├── main_window.py      # Jendela utama & pengelola alur pemrosesan
│   ├── photobooth.py       # Kanvas kolase, layout slot, & generator motif bingkai
│   └── themes.py           # Tema Dark, Light, & deteksi tema OS
├── utils/                  # Utilitas pendukung
│   ├── camera.py           # Penanganan streaming webcam (OpenCV)
│   └── history.py          # Manajemen tumpukan Undo & Redo
├── main.py                 # Titik masuk utama aplikasi
└── README.md               # Dokumentasi proyek
```

---

## 🚀 Cara Instalasi & Menjalankan (*Running*)

### Prasyarat
* **Python 3.8 – 3.11** (disarankan 3.10 agar kompatibel penuh dengan `mediapipe`).
* Webcam internal/eksternal (opsional, untuk fitur kamera *real-time* dan *photobooth*).

### Langkah-Langkah Menjalankan

1. **Clone repositori ini:**
   ```bash
   git clone https://github.com/AlifahChairulM/photo-editor.git
   cd photo-editor
   ```

2. **(Opsional) Buat dan aktifkan *virtual environment*:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```

3. **Install pustaka (*dependencies*) yang dibutuhkan:**
   ```bash
   pip install PyQt5 opencv-python opencv-contrib-python numpy Pillow matplotlib mediapipe
   ```

4. **Jalankan aplikasi:**
   ```bash
   python main.py
   ```

---

## 🖼️ Foto untuk Uji Coba (*Sample Images*)

Untuk menguji seluruh fitur algoritma pengolahan citra dengan optimal, disarankan menyiapkan folder `samples/` (atau mengunggah gambar langsung lewat tombol **📂 Unggah Gambar**) dengan karakteristik foto berikut:

| Kategori Uji Coba | Karakteristik Gambar yang Disarankan | Filter / Fitur yang Cocok Diuji |
| :--- | :--- | :--- |
| **1. Foto Potret (*Portrait*)** | Foto wajah atau setengah badan dengan latar belakang cukup ramai. | *Bokeh*, *Aras Lokal (Retouch)*, *Citra Digital*, *Mode Photobooth*. |
| **2. Foto Arsitektur / Objek Tegas** | Foto bangunan, papan catur, atau benda dengan garis kontras tinggi. | *Sobel*, *Prewitt*, *Roberts*, *Canny*, *Distorsi Horis/Vert*, *Rotasi*. |
| **3. Foto Pencahayaan Redup (*Low-Light*)** | Foto dalam ruangan atau area bayangan gelap (*underexposed*). | *Perataan Histogram*, *Bayangan (Shadow)*, *Kecerahan*, *Kontras*, pengamatan grafik *Histogram*. |
| **4. Foto Pemandangan Warna-Warni** | Foto alam, bunga, atau objek dengan gradasi warna beragam. | *Segmentasi*, *Citra Indeks*, *Kanal RGB (Merah/Hijau/Biru)*, *Saturasi*. |

> **Tips Uji Coba Cepat:** Anda juga dapat menggunakan gambar standar pengolahan citra seperti `lena.png`, `cameraman.tif`, `peppers.png`, atau langsung membuka kamera menggunakan tombol **📷** di bagian bawah aplikasi.