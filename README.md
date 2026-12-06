# TBP-PCD: Steganografi pada Citra Rontgen Dada

Proyek mata kuliah **Pengolahan Citra Digital**. Proyek ini membandingkan tiga metode steganografi untuk menyisipkan teks ke citra rontgen dada (grayscale 512×512), lalu mengukur kualitas visual dan ketahanannya terhadap kompresi JPEG.

| Metode | Domain | Cara kerja singkat |
|---|---|---|
| **LSB Standar** | Spasial | 1 bit pesan per piksel, di bit terendah. |
| **LSB Content-Adaptive (LSB-CA)** | Spasial | Piksel dibaca berpasangan. Selisih pasangan menentukan jumlah bit yang disisipkan (1, 2, atau 3). |
| **DCT Basis-3** | Frekuensi | Pesan diubah ke digit basis-3 dan disisipkan sebagai sisa bagi 3 dari 4 koefisien DCT (zigzag 4–7) yang sudah dikuantisasi dengan tabel JPEG QF 90, per blok 8×8. |

Pesan yang disisipkan adalah nama file citra, diakhiri penanda `#####` sehingga ekstraksi tidak perlu mengetahui panjang pesan.

## Struktur folder

```
TBP-PCD/
├── data/foto/                        # 50 citra rontgen (NORMAL, BACTERIA, VIRUS)
├── test-full.ipynb                   # notebook utama (seluruh proses + analisis)
├── evaluasi_sebelum_kompresi.csv/.xlsx   # PSNR, SSIM, BER per foto sebelum JPEG
├── evaluasi_sesudah_kompresi.csv/.xlsx   # PSNR, SSIM, BER per foto setelah JPEG QF 90/75/50
├── rata_rata_sesudah_kompresi.csv/.xlsx  # rata-rata per tingkat QF
├── requirements.txt
└── hasil/                            # dibuat otomatis saat notebook dijalankan (tidak masuk git)
    ├── lsb/, lsb_ca/, dct/           # citra stego (PNG)
    ├── kompresi_jpeg/QF_90|75|50/    # citra stego setelah kompresi JPEG
    ├── cover_stego_selisih.png
    └── grafik_ber_per_qf.png
```

## Cara menjalankan

**Lokal**

```bash
pip install -r requirements.txt
jupyter notebook test-full.ipynb
```

Jalankan notebook dari folder repo, lalu pilih *Run All*. Seluruh proses memakan waktu sekitar 3–4 menit, kebanyakan untuk uji sensitivitas dan uji panjang pesan.

**Google Colab**

Buka `test-full.ipynb` di Colab dan pilih *Run All*. Sel pertama otomatis meng-clone repo ini ke `/content/TBP-PCD`.

Hasilnya deterministik: menjalankan ulang dengan data dan kode yang sama menghasilkan angka yang sama. File di `hasil/` dan tabel CSV/XLSX akan ditimpa.

## Isi notebook

1. Pengaturan path dan memuat dataset
2. Algoritma stego (LSB, LSB-CA, DCT basis-3)
3. Evaluasi PSNR, SSIM, dan BER sebelum kompresi, plus visualisasi cover/stego/selisih
4. Kompresi JPEG (QF 90, 75, 50)
5. Evaluasi setelah kompresi, baseline BER, grafik, ekstraksi buta, dan rata-rata per label
6. Uji sensitivitas parameter (ambang LSB-CA, posisi zigzag, HEADROOM, QF grid DCT)
7. Uji panjang pesan
8. Analisis dan kesimpulan

## Ringkasan hasil

- Tanpa kompresi, ketiga metode mengekstrak pesan dengan sempurna (BER 0%) dan tidak kasat mata (SSIM ≈ 1).
- LSB dan LSB-CA tidak tahan terhadap JPEG, bahkan pada QF 90.
- DCT basis-3 tahan sempurna terhadap JPEG pada QF yang sama dengan grid penyisipannya (QF 90). Ketahanannya bergantung pada pilihan `QF_DCT`; detailnya ada di bagian 6 dan 8 notebook.
