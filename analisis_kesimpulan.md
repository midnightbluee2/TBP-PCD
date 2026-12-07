# Analisis dan Kesimpulan

Data: 50 citra rontgen dada (512×512, grayscale). Pesan yang disisipkan adalah nama file (17–21 karakter, rata-rata 153 bit) ditambah penanda akhir `#####`.

### Sebelum kompresi
| Metode | PSNR (dB) | SSIM | BER (%) | Pesan terbaca utuh (ekstraksi buta) |
|---|---|---|---|---|
| LSB | 82,47 | 1,0000 | 0 | 50/50 |
| LSB-CA | 82,00 | 1,0000 | 0 | 50/50 |
| DCT basis-3 | 64,98 | 0,9999 | 0 | 50/50 |

- Ketiga metode mengekstrak pesan dengan sempurna, bahkan **tanpa mengetahui panjang pesan** (dibaca sampai penanda `#####`).
- Ketiganya tidak kasat mata (PSNR ≫ 40 dB, SSIM ≈ 1). LSB hanya mengubah piksel ±1, dan LSB-CA hanya mengubah 1–3 bit terendah pada piksel-piksel awal citra (113 piksel berubah pada foto contoh). DCT mengubah seluruh blok 8×8 sampai beberapa level abu-abu, sehingga PSNR-nya 17,5 dB lebih rendah (64,98 vs 82,47 dB).

### Setelah kompresi JPEG
| QF | BER LSB | BER LSB-CA | BER DCT | Pesan utuh LSB / LSB-CA / DCT |
|---|---|---|---|---|
| 90 | 49,64% | 49,44% | **0%** | 0 / 0 / **50** |
| 75 | 48,74% | 49,01% | 43,94% | 0 / 0 / 0 |
| 50 | 47,26% | 49,53% | 45,88% | 0 / 0 / 0 |

- **Cara membaca BER:** pesan berupa teks ASCII, dan hanya 40,7% bitnya bernilai 1. Karena itu, BER saat informasi sudah hilang total **tidak tepat 50%**. Pembandingnya adalah *baseline*, yaitu BER bila ekstraktor dijalankan pada cover yang tidak disisipi (garis putus-putus di grafik). Baseline LSB adalah 49,2/48,8/46,9% dan baseline DCT 52,1/44,6/44,4% untuk QF 90/75/50.
- **LSB dan LSB-CA tidak tahan JPEG**, bahkan pada QF 90. BER-nya sama dengan baseline, artinya tidak ada informasi pesan yang tersisa. Kuantisasi JPEG menghapus informasi di bit-bit terendah piksel.
- **DCT basis-3 tahan sempurna terhadap JPEG QF 90.** Digit disisipkan langsung pada koefisien yang sudah dikuantisasi dengan tabel QF 90, dan setiap blok dipastikan stabil terhadap kuantisasi ulang pada grid yang sama.
- **Pada QF 75 dan 50, DCT dengan `QF_DCT = 90` juga gagal.** BER-nya (43,9% dan 45,9%) setara baseline DCT (44,6% dan 44,4%), jadi angka di bawah 50% itu **bukan** tanda sebagian pesan selamat. Langkah kuantisasinya lebih kasar dan tidak sejajar dengan grid QF 90, sehingga sisa bagi 3 dari koefisien berubah.
- Ketahanan ini juga hanya berlaku untuk encoder dengan tabel kuantisasi standar IJG/libjpeg (seperti OpenCV). Kompresi dengan tabel kuantisasi lain atau pengubahan ukuran gambar **tidak diuji** dalam proyek ini, sehingga ketahanan terhadap kondisi tersebut tidak bisa dijamin.
- PSNR/SSIM setelah JPEG hampir identik untuk ketiga metode (45 → 42 → 40 dB). Distorsi didominasi kompresi, bukan penyisipan.
- Tidak ada perbedaan berarti antara citra NORMAL dan PNEUMONIA.

### Uji sensitivitas dan panjang pesan
- **QF grid penyisipan DCT (`QF_DCT`) adalah parameter yang paling menentukan:**

  | `QF_DCT` | PSNR (dB) | BER QF 90 | BER QF 75 | BER QF 50 |
  |---|---|---|---|---|
  | 90 (dipakai) | 64,98 | **0%** | 43,94% | 45,88% |
  | 75 | 61,17 | 1,98% | **0%** | 44,75% |
  | 50 | 57,57 | 2,42% | 1,12% | 1,08% |

  DCT tahan terhadap JPEG **pada QF yang sama dengan grid penyisipannya**. Grid yang lebih kasar (QF lebih rendah) membuat pesan bertahan sampai kompresi yang lebih berat, tetapi PSNR turun 3,8 dB (90 → 75) dan 3,6 dB (75 → 50). Pada QF yang **berbeda** dari grid, masih muncul sedikit kesalahan (1–2,4%) karena grid-nya tidak sejajar. Kesalahan sekecil ini berpotensi ditutup dengan kode koreksi galat (misalnya pengulangan atau Hamming), tetapi hal itu belum diuji di sini.
- Mengubah ambang LSB-CA, posisi zigzag DCT, atau HEADROOM **tidak mengubah kesimpulan**. PSNR hanya bergeser < 1 dB, dan tidak ada varian posisi zigzag atau HEADROOM yang membuat DCT tahan QF 75/50; yang menentukan adalah `QF_DCT`. HEADROOM = 0 sedikit mengurangi ketahanan pada QF 90 (BER 0,05%), sehingga HEADROOM = 8 cukup beralasan.
- Pesan yang lebih panjang menurunkan PSNR (DCT: 65 → 57,6 → 48,6 dB untuk 153 bit → 128 byte → 1024 byte), tetapi semua metode tetap berhasil menyisipkan 1024 byte. BER DCT pada QF 90 tetap 0% untuk pesan nama file dan 128 byte, serta 0,002% untuk 1024 byte.

### Kesimpulan
1. Untuk citra yang disimpan **tanpa kompresi lossy** (PNG/BMP), LSB adalah yang terbaik: PSNR tertinggi dan kapasitas terbesar. LSB-CA setara kualitasnya.
2. Jika citra akan melewati **kompresi JPEG**, hanya DCT basis-3 yang bisa dipakai, dan `QF_DCT` harus dipilih sesuai kompresi yang diperkirakan. Dengan `QF_DCT = 90`, pesan utuh pada QF 90 tetapi hilang pada QF 75 dan 50. Dengan `QF_DCT = 50`, BER tetap di bawah 2,5% untuk QF 90, 75, dan 50.
3. Ada trade-off yang jelas antara **ketahanan** dan **kualitas visual**: DCT lebih tahan JPEG, tetapi PSNR-nya 17,5 dB lebih rendah daripada LSB, dan makin rendah lagi bila grid penyisipannya dibuat lebih kasar (57,6 dB pada `QF_DCT = 50`). Meski begitu, PSNR ini masih jauh di atas ambang kasat mata.
4. Angka PSNR di atas 60 dB muncul karena payload sangat kecil (0,0006 bpp), sehingga tidak bisa dibandingkan langsung dengan literatur yang biasanya memakai payload jauh lebih besar. Untuk perbandingan dengan payload yang sama, lihat uji panjang pesan (1024 byte: LSB 66,2 dB, LSB-CA 65,7 dB, DCT 48,6 dB).