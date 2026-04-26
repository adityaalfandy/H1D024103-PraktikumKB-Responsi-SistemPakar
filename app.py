from flask import Flask, render_template, request, session, redirect, url_for
import json

app = Flask(__name__)
# Secret key untuk session (ganti dengan string acak yang kuat saat production)
app.secret_key = "sistem_pakar_judi_2024_secret_key"

# =============================================================
# BAGIAN 1: BASIS PENGETAHUAN (Knowledge Base)
# Daftar pertanyaan sebagai indikator perilaku (Terselubung)
# =============================================================
PERTANYAAN = [
    {
        "id": 1,
        "teks": "Pernah nggak akhir-akhir ini ngerasa pengeluaran bulanan tiba-tiba bocor untuk hal yang susah dilacak, sampai kadang harus narik tabungan?",
        "kategori": "keuangan",
        "ikon": "💸"
    },
    {
        "id": 2,
        "teks": "Kalau lagi fokus main HP terus tiba-tiba ada orang yang mendekat atau ngintip layar, kamu suka refleks kaget atau langsung buru-buru tutup aplikasinya nggak?",
        "kategori": "kebiasaan_digital",
        "ikon": "🫣"
    },
    {
        "id": 3,
        "teks": "Belakangan ini sering sampai begadang atau kurang tidur nggak gara-gara terlalu asik ngecek sesuatu di HP terus-terusan?",
        "kategori": "kontrol_waktu",
        "ikon": "🌙"
    },
    {
        "id": 4,
        "teks": "Pernah ngerasa mood kamu gampang banget naik turun secara drastis dalam sehari, padahal lagi nggak ada masalah tugas atau keluarga?",
        "kategori": "psikologis",
        "ikon": "🎭"
    },
    {
        "id": 5,
        "teks": "Kalau misal ada peluang dapet uang tambahan yang instan tapi risikonya lumayan tinggi, kamu tipe yang penasaran pengen nyoba atau milih cari aman aja?",
        "kategori": "keuangan",
        "ikon": "📈"
    },
    {
        "id": 6,
        "teks": "Suka ngerasa susah fokus nggak sih pas lagi ngerjain tugas atau ngobrol bareng orang, gara-gara pikiran sering melayang ke hal yang ada di HP?",
        "kategori": "produktivitas",
        "ikon": "😵‍💫"
    },
    {
        "id": 7,
        "teks": "Pernah merasa kepaksa bohong atau nutup-nutupi pengeluaran asli kamu ke orang terdekat biar mereka nggak bawel nanya-nanya?",
        "kategori": "sosial",
        "ikon": "🤫"
    },
    {
        "id": 8,
        "teks": "Kalau misal lagi susah sinyal atau nggak bisa buka HP sama sekali, rasanya gelisah banget nggak, kayak ada sesuatu yang penting banget terlewatkan?",
        "kategori": "psikologis",
        "ikon": "📶"
    },
    {
        "id": 9,
        "teks": "Kalau lagi butuh uang mendadak, pernah kepikiran buat gali lubang tutup lubang (pinjam uang buat nutup utang sebelumnya) biar masalahnya cepet beres?",
        "kategori": "keuangan",
        "ikon": "💳"
    },
    {
        "id": 10,
        "teks": "Ada nggak hobi lama yang dulu sering banget dilakuin, tapi sekarang udah jarang disentuh karena lebih milih ngabisin waktu luang buka HP?",
        "kategori": "gaya_hidup",
        "ikon": "🎮"
    },
    {
        "id": 11,
        "teks": "Sering ngerasa nyesel nggak setelah ngeluarin uang buat sesuatu di HP (kayak top-up atau transaksi digital), tapi besok-besoknya tanpa sadar diulangin lagi?",
        "kategori": "psikologis",
        "ikon": "🤦"
    }
]

TOTAL_PERTANYAAN = len(PERTANYAAN)


# =============================================================
# BAGIAN 2: MESIN INFERENSI - FORWARD CHAINING
# =============================================================

def input_gejala(jawaban_raw: dict) -> dict:
    fakta = {}

    # --- Fakta per pertanyaan ---
    for i in range(1, TOTAL_PERTANYAAN + 1):
        kunci = f"q{i}"
        fakta[kunci] = jawaban_raw.get(kunci, "tidak").lower() == "ya"

    # --- Fakta turunan per kategori (Intermediate Facts) ---
    
    # 1. Keuangan: Q1 (bocor) OR Q5 (risiko) OR Q9 (gali lubang)
    fakta["masalah_keuangan"] = fakta["q1"] or fakta["q5"] or fakta["q9"]

    # 2. Kebiasaan Digital: Q2 (kaget/tutup layar)
    fakta["kebiasaan_digital_berlebih"] = fakta["q2"]

    # 3. Kontrol Waktu: Q3 (begadang)
    fakta["kehilangan_kontrol_waktu"] = fakta["q3"]

    # 4. Psikologis: Q4 (mood swing) OR Q8 (gelisah tanpa HP) OR Q11 (penyesalan)
    fakta["gangguan_psikologis"] = fakta["q4"] or fakta["q8"] or fakta["q11"]

    # 5. Produktivitas: Q6 (susah fokus)
    fakta["penurunan_produktivitas"] = fakta["q6"]

    # 6. Sosial: Q7 (bohong pengeluaran)
    fakta["masalah_sosial"] = fakta["q7"]

    # 7. Gaya Hidup: Q10 (hilang minat hobi)
    fakta["perubahan_gaya_hidup"] = fakta["q10"]

    # Hitung jumlah jawaban "Ya" total
    fakta["total_ya"] = sum(1 for i in range(1, TOTAL_PERTANYAAN + 1) if fakta[f"q{i}"])

    # Hitung berapa kategori yang terdampak dari 7 kategori
    kategori_positif = [
        fakta["masalah_keuangan"],
        fakta["kebiasaan_digital_berlebih"],
        fakta["kehilangan_kontrol_waktu"],
        fakta["gangguan_psikologis"],
        fakta["penurunan_produktivitas"],
        fakta["masalah_sosial"],
        fakta["perubahan_gaya_hidup"],
    ]
    fakta["jumlah_kategori_terdampak"] = sum(kategori_positif)

    return fakta


def proses_diagnosis(fakta: dict) -> dict:
    rules_aktif = [] 

    # --- RULE 1: Kecanduan Berat ---
    # Minimal 5 dari 7 kategori terdampak, dan wajib ada indikasi keuangan & psikologis
    if (
        fakta["jumlah_kategori_terdampak"] >= 5
        and fakta["masalah_keuangan"]
        and fakta["gangguan_psikologis"]
    ):
        rules_aktif.append("RULE-1: ≥5 kategori terdampak termasuk Keuangan & Psikologis → Kecanduan Berat")
        tingkat = "berat"

    # --- RULE 2: Kecanduan Sedang ---
    # Minimal 3 kategori terdampak dengan adanya masalah keuangan ATAU psikologis
    elif (
        fakta["jumlah_kategori_terdampak"] >= 3
        and (fakta["masalah_keuangan"] or fakta["gangguan_psikologis"])
    ):
        rules_aktif.append(
            f"RULE-2: {fakta['jumlah_kategori_terdampak']} kategori terdampak + "
            "Keuangan/Psikologis positif → Kecanduan Sedang"
        )
        tingkat = "sedang"

    # --- RULE 3: Kecanduan Ringan ---
    # Minimal 1 kategori terdampak dan minimal 2 jawaban "Ya"
    elif fakta["jumlah_kategori_terdampak"] >= 1 and fakta["total_ya"] >= 2:
        rules_aktif.append(
            f"RULE-3: {fakta['jumlah_kategori_terdampak']} kategori terdampak + "
            f"{fakta['total_ya']} jawaban Ya → Kecanduan Ringan"
        )
        tingkat = "ringan"

    # --- RULE 4: Tidak Kecanduan (Default) ---
    else:
        rules_aktif.append(
            f"RULE-4: Hanya {fakta['total_ya']} jawaban Ya, "
            "tidak ada pola signifikan → Tidak Kecanduan"
        )
        tingkat = "tidak"

    return {
        "tingkat": tingkat,
        "rules_aktif": rules_aktif,
        "fakta": fakta,
    }


def tampilkan_hasil(hasil_diagnosis: dict) -> dict:
    """
    Fungsi untuk menyiapkan data tampilan hasil diagnosis
    beserta rekomendasi tindakan
    """
    tingkat = hasil_diagnosis["tingkat"]
    fakta  = hasil_diagnosis["fakta"]

    # Konfigurasi tampilan per tingkat kecanduan
    KONFIGURASI = {
        "tidak": {
            "label": "Tingkat Aman",
            "deskripsi": (
                "Berdasarkan pola jawaban Anda, saat ini tidak terlihat adanya masalah serius "
                "terkait kebiasaan digital atau keuangan. Tetap jaga keseimbangan hidup Anda!"
            ),
            "warna": "hijau",
            "ikon": "✅",
            "skor_persen": max(0, round((fakta["total_ya"] / TOTAL_PERTANYAAN) * 100)),
            "rekomendasi": [
                "Pertahankan pola hidup sehat dan manajemen waktu yang sudah baik.",
                "Tetap pantau pengeluaran digital agar tidak membengkak.",
                "Sesekali lakukan detoks digital (jauhi gadget) di akhir pekan."
            ],
            "level_urgensi": "rendah",
        },
        "ringan": {
            "label": "Indikasi Ringan",
            "deskripsi": (
                "Sistem mendeteksi beberapa kebiasaan digital dan finansial yang mulai mengganggu "
                "rutinitas Anda. Hal ini wajar, namun perlu mulai dibatasi agar tidak merugikan."
            ),
            "warna": "kuning",
            "ikon": "⚠️",
            "skor_persen": round((fakta["total_ya"] / TOTAL_PERTANYAAN) * 100),
            "rekomendasi": [
                "Lacak kembali pengeluaran bulan ini, bedakan mana keinginan dan kebutuhan.",
                "Tentukan jam malam bebas layar (misal: jam 10 malam HP sudah dijauhkan).",
                "Hidupkan kembali hobi fisik atau olahraga untuk mengurangi screen-time."
            ],
            "level_urgensi": "menengah",
        },
        "sedang": {
            "label": "Indikasi Sedang",
            "deskripsi": (
                "Pola jawaban Anda menunjukkan bahwa aktivitas digital / transaksi online sudah mulai "
                "berdampak negatif pada mood, fokus, dan keuangan Anda."
            ),
            "warna": "oranye",
            "ikon": "🚨",
            "skor_persen": round((fakta["total_ya"] / TOTAL_PERTANYAAN) * 100),
            "rekomendasi": [
                "Jujurlah kepada keluarga atau teman dekat terkait beban finansial/pikiran Anda.",
                "Hapus aplikasi yang sering membuat Anda lepas kendali dalam membelanjakan uang.",
                "Jangan pernah menyelesaikan masalah hutang dengan berhutang lagi (gali lubang tutup lubang).",
                "Mulai cari kesibukan offline yang mengharuskan Anda berinteraksi dengan orang lain."
            ],
            "level_urgensi": "tinggi",
        },
        "berat": {
            "label": "Indikasi Signifikan",
            "deskripsi": (
                "Sistem pakar mendeteksi pola yang cukup kritis. Hampir seluruh aspek (keuangan, fokus, "
                "hingga interaksi sosial) telah terdampak oleh kebiasaan di dalam smartphone."
            ),
            "warna": "merah",
            "ikon": "🆘",
            "skor_persen": round((fakta["total_ya"] / TOTAL_PERTANYAAN) * 100),
            "rekomendasi": [
                "Segera ceritakan kondisi finansial Anda secara terbuka kepada orang tua/keluarga.",
                "Blokir total semua situs/aplikasi transaksi berisiko di handphone Anda.",
                "Serahkan kendali keuangan/M-Banking Anda kepada keluarga untuk sementara waktu.",
                "Jangan ragu untuk mencari bantuan psikolog atau konselor terkait kecanduan perilaku."
            ],
            "level_urgensi": "kritis",
        },
    }

    config = KONFIGURASI[tingkat]

    kategori_detail = [
        {
            "nama": "Indikator Keuangan",
            "ikon": "💸",
            "terdampak": fakta["masalah_keuangan"],
            "pertanyaan": "Q1, Q5, Q9",
        },
        {
            "nama": "Kebiasaan Digital",
            "ikon": "🫣",
            "terdampak": fakta["kebiasaan_digital_berlebih"],
            "pertanyaan": "Q2",
        },
        {
            "nama": "Kontrol Waktu",
            "ikon": "🌙",
            "terdampak": fakta["kehilangan_kontrol_waktu"],
            "pertanyaan": "Q3",
        },
        {
            "nama": "Kondisi Psikologis",
            "ikon": "🎭",
            "terdampak": fakta["gangguan_psikologis"],
            "pertanyaan": "Q4, Q8, Q11",
        },
        {
            "nama": "Produktivitas",
            "ikon": "😵‍💫",
            "terdampak": fakta["penurunan_produktivitas"],
            "pertanyaan": "Q6",
        },
        {
            "nama": "Dampak Sosial",
            "ikon": "🤫",
            "terdampak": fakta["masalah_sosial"],
            "pertanyaan": "Q7",
        },
        {
            "nama": "Gaya Hidup",
            "ikon": "🎮",
            "terdampak": fakta["perubahan_gaya_hidup"],
            "pertanyaan": "Q10",
        },
    ]

    return {
        **config,
        "tingkat": tingkat,
        "kategori_detail": kategori_detail,
        "rules_aktif": hasil_diagnosis["rules_aktif"],
        "total_ya": fakta["total_ya"],
        "total_pertanyaan": TOTAL_PERTANYAAN,
        "jumlah_kategori_terdampak": fakta["jumlah_kategori_terdampak"],
    }


# =============================================================
# BAGIAN 3: ROUTING FLASK
# =============================================================

@app.route("/")
def halaman_utama():
    """Halaman beranda / pengenalan sistem pakar."""
    session.clear()  # Bersihkan sesi sebelumnya
    return render_template("index.html")


@app.route("/mulai")
def mulai_kuis():
    """Memulai sesi baru dan redirect ke pertanyaan pertama."""
    session["jawaban"] = {}
    session["pertanyaan_aktif"] = 1
    return redirect(url_for("pertanyaan", nomor=1))


@app.route("/pertanyaan/<int:nomor>", methods=["GET", "POST"])
def pertanyaan(nomor: int):
    """
    Menampilkan satu pertanyaan per halaman dan menyimpan jawaban.
    Proses: input_gejala() dipanggil setelah semua pertanyaan dijawab.
    """
    # Validasi nomor pertanyaan
    if nomor < 1 or nomor > TOTAL_PERTANYAAN:
        return redirect(url_for("halaman_utama"))

    # Pastikan sesi sudah dimulai
    if "jawaban" not in session:
        return redirect(url_for("halaman_utama"))

    if request.method == "POST":
        # Simpan jawaban ke session
        jawaban_user = request.form.get("jawaban", "tidak")
        session["jawaban"][f"q{nomor}"] = jawaban_user
        session.modified = True  # Tandai session telah berubah

        # Navigasi ke pertanyaan berikutnya atau hasil
        if nomor < TOTAL_PERTANYAAN:
            return redirect(url_for("pertanyaan", nomor=nomor + 1))
        else:
            return redirect(url_for("hasil"))

    # GET: Tampilkan pertanyaan
    data_pertanyaan = PERTANYAAN[nomor - 1]
    progress_persen = round(((nomor - 1) / TOTAL_PERTANYAAN) * 100)

    return render_template(
        "quiz.html",
        pertanyaan=data_pertanyaan,
        nomor=nomor,
        total=TOTAL_PERTANYAAN,
        progress_persen=progress_persen,
        jawaban_sebelumnya=session["jawaban"].get(f"q{nomor}", None),
    )


@app.route("/hasil")
def hasil():
    """
    Menjalankan seluruh pipeline sistem pakar dan menampilkan hasil.
    Pipeline: input_gejala() → proses_diagnosis() → tampilkan_hasil()
    """
    if "jawaban" not in session or len(session["jawaban"]) < TOTAL_PERTANYAAN:
        return redirect(url_for("halaman_utama"))

    # --- Jalankan Pipeline Sistem Pakar ---
    # Tahap 1: Ekstraksi fakta dari jawaban
    fakta = input_gejala(session["jawaban"])

    # Tahap 2: Forward Chaining → inferensi diagnosis
    diagnosis = proses_diagnosis(fakta)

    # Tahap 3: Siapkan data tampilan + rekomendasi
    data_tampilan = tampilkan_hasil(diagnosis)

    # Siapkan jawaban lengkap untuk ditampilkan
    jawaban_lengkap = []
    for i, p in enumerate(PERTANYAAN, 1):
        jawaban_lengkap.append({
            "nomor": i,
            "teks": p["teks"],
            "ikon": p["ikon"],
            "jawaban": session["jawaban"].get(f"q{i}", "tidak"),
        })

    return render_template(
        "hasil.html",
        hasil=data_tampilan,
        jawaban_lengkap=jawaban_lengkap,
        enumerate=enumerate
    )


@app.route("/ulang")
def ulang():
    """Reset sesi dan kembali ke awal."""
    session.clear()
    return redirect(url_for("halaman_utama"))


# =============================================================
# BAGIAN 4: ENTRY POINT
# =============================================================
if __name__ == "__main__":
    app.run(debug=True)