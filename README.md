#### NAMA : Aditya Alfandy
#### NIM : H1D024103
#### Shift KRS : C
#### Shift Akhir : A

# 🧠 Sistem Pakar Deteksi Kecanduan Judi Online

> **Rule-Based Expert System + Forward Chaining** — Berbasis Web dengan Python Flask  
> Proyek Sistem Pakar · Teknik Informatika

---

## Link Website : https://fandy123.pythonanywhere.com/

---

## 📋 Daftar Isi

1. [Deskripsi Proyek](#-deskripsi-proyek)
2. [Metode yang Digunakan](#-metode-yang-digunakan)
3. [Struktur Proyek](#-struktur-proyek)
4. [Penjelasan Kode](#-penjelasan-kode)
   - [Basis Pengetahuan](#1-basis-pengetahuan-knowledge-base)
   - [Fungsi input_gejala()](#2-fungsi-input_gejala)
   - [Fungsi proses_diagnosis()](#3-fungsi-proses_diagnosis--forward-chaining)
   - [Fungsi tampilkan_hasil()](#4-fungsi-tampilkan_hasil)
   - [Routing Flask](#5-routing-flask)
5. [Alur Sistem Pakar](#-alur-sistem-pakar)
6. [Rule IF-THEN](#-rule-if-then)
7. [Instalasi Lokal](#-instalasi-lokal)
8. [Contoh Output Diagnosis](#-contoh-output-diagnosis)
9. [Teknologi yang Digunakan](#-teknologi-yang-digunakan)

---

## 📌 Deskripsi Proyek

Sistem pakar ini dirancang untuk mendeteksi **tingkat kecanduan judi online** pada remaja dan mahasiswa berdasarkan indikator perilaku sehari-hari yang disamarkan dalam bentuk pertanyaan kasual dan natural.

Pengguna menjawab **11 pertanyaan** berbasis gejala nyata, kemudian mesin inferensi menganalisis pola jawaban menggunakan **Forward Chaining** untuk menghasilkan salah satu dari empat diagnosis:

| Tingkat | Keterangan |
|---|---|
| ✅ Tidak Kecanduan | Tidak ada pola perilaku signifikan |
| ⚠️ Kecanduan Ringan | Beberapa indikator awal terdeteksi |
| 🚨 Kecanduan Sedang | Pola signifikan, beberapa aspek kehidupan terdampak |
| 🆘 Kecanduan Berat | Seluruh aspek terdampak, perlu tindakan segera |

---

## 🔬 Metode yang Digunakan

### Rule-Based Expert System
Sistem menggunakan sekumpulan **aturan IF-THEN** yang dikodekan secara eksplisit oleh pakar domain. Setiap aturan merepresentasikan hubungan logis antara fakta (gejala) dan kesimpulan (tingkat kecanduan).

### Forward Chaining (Data-Driven Reasoning)
Mesin inferensi bekerja dengan cara:
1. **Mengumpulkan fakta** dari jawaban pengguna (working memory)
2. **Mencocokkan fakta** dengan kondisi di sisi kiri (LHS) setiap rule
3. **Menjalankan rule** yang kondisinya terpenuhi
4. **Menghasilkan fakta baru** (intermediate facts) sebagai hasil penalaran
5. **Menyimpulkan diagnosis** akhir dari akumulasi fakta

```
Jawaban Pengguna (Fakta Dasar)
        ↓
  [ Mesin Inferensi ]
  → Matching rules
  → Firing rules
  → Generating intermediate facts
        ↓
  Fakta Kategori (masalah_keuangan, gangguan_psikologis, dll.)
        ↓
  Penerapan Rule 1-4
        ↓
  Diagnosis Akhir + Rekomendasi
```

---

## 📁 Struktur Proyek

```
sistem_pakar_judi/
│
├── app.py                  # Aplikasi utama Flask + logika sistem pakar
│
├── templates/
│   ├── index.html          # Halaman beranda / landing page
│   ├── quiz.html           # Halaman pertanyaan (satu per halaman)
│   └── hasil.html          # Halaman hasil diagnosis + rekomendasi
│
├── requirements.txt        # Dependensi Python
└── README.md               # Dokumentasi ini
```

> **Catatan:** Tidak ada folder `static/` karena seluruh CSS ditulis inline di dalam template HTML untuk kemudahan deployment.

---

## 🧩 Penjelasan Kode

### 1. Basis Pengetahuan (Knowledge Base)

```python
PERTANYAAN = [
    {
        "id": 1,
        "teks": "Pernah nggak akhir-akhir ini ngerasa pengeluaran bulanan tiba-tiba bocor...",
        "kategori": "keuangan",
        "ikon": "💸"
    },
    # ... 10 pertanyaan lainnya
]
```

Setiap pertanyaan memiliki:
- `id` — nomor urut (1–11)
- `teks` — pertanyaan berbasis indikator perilaku kasual
- `kategori` — domain perilaku yang diukur
- `ikon` — representasi visual

**Pemetaan 11 Pertanyaan ke 5 Kategori Analisis:**

| Kategori | Pertanyaan | Deskripsi |
|---|---|---|
| Keuangan | Q1, Q5, Q9 | Masalah pengeluaran, risiko finansial, utang |
| Kebiasaan Digital | Q2 | Menyembunyikan aktivitas di HP |
| Kontrol Waktu | Q3 | Begadang, kurang tidur |
| Psikologis | Q4, Q8, Q11 | Mood swing, gelisah, menyesal berulang |
| Produktivitas | Q6 | Susah fokus, pikiran melayang |
| Sosial | Q7 | Bohong soal pengeluaran |
| Gaya Hidup | Q10 | Meninggalkan hobi lama |

> *Dalam mesin inferensi, kategori dikelompokkan ulang menjadi 5 fakta turunan utama untuk efisiensi penalaran.*

---

### 2. Fungsi `input_gejala()`

```python
def input_gejala(jawaban_raw: dict) -> dict:
```

**Tugas:** Mengubah jawaban mentah Ya/Tidak menjadi **fakta-fakta terstruktur** yang siap diproses mesin inferensi.

**Proses:**
```
jawaban_raw = {"q1": "ya", "q2": "tidak", ...}
          ↓
fakta["q1"] = True   # Fakta dasar per pertanyaan
fakta["q2"] = False
...
          ↓
fakta["masalah_keuangan"]       = q1 OR q2 OR (sebagian q5/q9)
fakta["kehilangan_kontrol_waktu"] = q3 (+ terkait)
fakta["gangguan_akademik"]      = q6 OR q10
fakta["gangguan_psikologis"]    = q4 OR q8 OR q11
fakta["isolasi_sosial"]         = q2 OR q7
          ↓
fakta["total_ya"]                = jumlah jawaban "Ya"
fakta["jumlah_kategori_terdampak"] = berapa kategori positif
```

---

### 3. Fungsi `proses_diagnosis()` — Forward Chaining

```python
def proses_diagnosis(fakta: dict) -> dict:
```

**Tugas:** Menjalankan mesin inferensi Forward Chaining dengan 4 rule utama.

Fungsi ini mengevaluasi rule secara **berurutan dari yang paling ketat** (Rule 1) menuju yang paling longgar (Rule 4), lalu berhenti pada rule pertama yang terpenuhi (conflict resolution: **first applicable rule**).

---

### 4. Fungsi `tampilkan_hasil()`

```python
def tampilkan_hasil(hasil_diagnosis: dict) -> dict:
```

**Tugas:** Menyiapkan seluruh data untuk ditampilkan ke template HTML, termasuk:
- Label dan deskripsi diagnosis
- Rekomendasi tindak lanjut yang spesifik per tingkat
- Detail kategori yang terdampak
- Data visualisasi (skor persen, warna, ikon)
- Jejak rule yang aktif (untuk transparansi sistem pakar)

---

### 5. Routing Flask

| Route | Method | Fungsi |
|---|---|---|
| `/` | GET | Halaman beranda |
| `/mulai` | GET | Memulai sesi baru, redirect ke Q1 |
| `/pertanyaan/<nomor>` | GET, POST | Tampil & simpan jawaban per pertanyaan |
| `/hasil` | GET | Jalankan pipeline sistem pakar & tampilkan hasil |
| `/ulang` | GET | Reset sesi, kembali ke beranda |

---

## 🔄 Alur Sistem Pakar

```
[ Pengguna Buka Web ]
        │
        ▼
[ Halaman Beranda ] ──── klik "Mulai Asesmen" ────►
        │
        ▼
[ Pertanyaan 1 dari 11 ]
  Jawab Ya / Tidak
  Simpan ke Flask Session
        │
        ▼  (× 11 pertanyaan)
        │
        ▼
[ Semua Jawaban Terkumpul ]
        │
        ├──► input_gejala()
        │       → Buat fakta dasar (q1..q11)
        │       → Buat fakta turunan (masalah_keuangan, dll.)
        │
        ├──► proses_diagnosis()
        │       → Evaluasi Rule 1 → 4 (Forward Chaining)
        │       → Tentukan tingkat kecanduan
        │
        └──► tampilkan_hasil()
                → Siapkan label, deskripsi, rekomendasi
                │
                ▼
        [ Halaman Hasil Diagnosis ]
          · Tingkat kecanduan
          · Skor & visualisasi
          · Kategori terdampak
          · Rekomendasi tindak lanjut
          · Jejak inferensi (transparansi)
          · Detail jawaban
```

---

## 📐 Rule IF-THEN

Keempat rule dievaluasi secara berurutan. Rule pertama yang terpenuhi menentukan diagnosis.

```
══════════════════════════════════════════════════════════════
 RULE 1 — Kecanduan Berat
══════════════════════════════════════════════════════════════
 IF   masalah_keuangan         = TRUE
 AND  kehilangan_kontrol_waktu = TRUE
 AND  gangguan_akademik        = TRUE
 AND  gangguan_psikologis      = TRUE
 AND  isolasi_sosial           = TRUE
 THEN diagnosis = "Kecanduan Berat"

══════════════════════════════════════════════════════════════
 RULE 2 — Kecanduan Sedang
══════════════════════════════════════════════════════════════
 IF   jumlah_kategori_terdampak >= 3
 AND  (masalah_keuangan = TRUE OR gangguan_psikologis = TRUE)
 THEN diagnosis = "Kecanduan Sedang"

══════════════════════════════════════════════════════════════
 RULE 3 — Kecanduan Ringan
══════════════════════════════════════════════════════════════
 IF   jumlah_kategori_terdampak >= 1
 AND  total_ya >= 2
 THEN diagnosis = "Kecanduan Ringan"

══════════════════════════════════════════════════════════════
 RULE 4 — Tidak Kecanduan  (default)
══════════════════════════════════════════════════════════════
 IF   tidak ada rule di atas yang terpenuhi
 THEN diagnosis = "Tidak Kecanduan"
```

**Tabel Keputusan Ringkas:**

| Kondisi | Diagnosis |
|---|---|
| Semua 5 kategori terdampak | 🆘 Kecanduan Berat |
| ≥ 3 kategori + ada keuangan/psikologis | 🚨 Kecanduan Sedang |
| ≥ 1 kategori + ≥ 2 jawaban Ya | ⚠️ Kecanduan Ringan |
| Di bawah semua threshold | ✅ Tidak Kecanduan |

---

## 💻 Instalasi Lokal

### Prasyarat
- Python 3.8 atau lebih baru
- pip (sudah termasuk dalam instalasi Python)

### Langkah-langkah

**1. Clone atau unduh proyek**
```bash
# Jika menggunakan Git
git clone https://github.com/username/sistem-pakar-judi.git
cd sistem-pakar-judi

# Atau ekstrak ZIP yang sudah diunduh, lalu masuk ke foldernya
cd sistem_pakar_judi
```

**2. Buat virtual environment** *(sangat disarankan)*
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependensi**
```bash
pip install -r requirements.txt
```

**4. Jalankan aplikasi**
```bash
python app.py
```

**5. Buka di browser**
```
http://127.0.0.1:5000
```

> Untuk menghentikan server: tekan `Ctrl + C` di terminal.

---

## 📊 Contoh Output Diagnosis

### Skenario A — Tidak Kecanduan
```
Jawaban Ya: 0–1 pertanyaan
Kategori terdampak: 0

→ RULE-4 aktif
→ Diagnosis: Tidak Kecanduan ✅
```

### Skenario B — Kecanduan Ringan
```
Jawaban Ya: Q3, Q4 (2 pertanyaan)
Kategori terdampak: kontrol_waktu, psikologis (2 kategori)

→ RULE-3 aktif (≥1 kategori AND ≥2 jawaban Ya)
→ Diagnosis: Kecanduan Ringan ⚠️
→ Rekomendasi: Batasi waktu bermain, atur keuangan
```

### Skenario C — Kecanduan Sedang
```
Jawaban Ya: Q1, Q3, Q4, Q7, Q8 (5 pertanyaan)
Kategori terdampak: keuangan, kontrol_waktu, psikologis, sosial (4 kategori)

→ RULE-2 aktif (≥3 kategori AND masalah_keuangan=TRUE)
→ Diagnosis: Kecanduan Sedang 🚨
→ Rekomendasi: Diskusi keluarga, konsultasi konselor
```

### Skenario D — Kecanduan Berat
```
Jawaban Ya: Q1, Q2, Q3, Q4, Q6, Q7, Q8, Q9, Q10, Q11 (10+ pertanyaan)
Kategori terdampak: semua 5 kategori

→ RULE-1 aktif (semua 5 kategori TRUE)
→ Diagnosis: Kecanduan Berat 🆘
→ Rekomendasi: Konseling profesional, rehabilitasi
```

---

## 🛠 Teknologi yang Digunakan

| Teknologi | Versi | Kegunaan |
|---|---|---|
| Python | 3.8+ | Bahasa pemrograman utama |
| Flask | 3.x | Web framework micro |
| Jinja2 | (bawaan Flask) | Template engine HTML |
| HTML5 / CSS3 | — | Antarmuka pengguna |
| Google Fonts | — | Tipografi (Syne + DM Sans) |

---
