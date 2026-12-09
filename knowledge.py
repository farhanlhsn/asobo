"""Basis pengetahuan Asobō, disimpan sebagai data supaya bisa ditampilkan apa adanya di laporan."""

# Aturan pemetaan: suasana acara -> kategori produk (cukup salah satu label).
SUASANA = {
    "bebas": {"label": "Bebas", "kategori": frozenset()},
    "party": {"label": "Ramai & santai", "kategori": frozenset({"Party Game"})},
    "tebak": {"label": "Tebak & gertak", "kategori": frozenset({"Deduction", "Bluffing"})},
    "keluarga": {"label": "Keluarga & anak", "kategori": frozenset({"Children's Game"})},
}

# Cara bermain. "wajib" adalah syarat, "lebih" adalah preferensi (skor utilitas).
CARA = {
    "bebas": "Bebas",
    "lebih": "Lebih suka kooperatif",
    "wajib": "Wajib kooperatif",
}

# Label mekanik yang dihitung kooperatif. "Semi-Cooperative Game" sengaja tidak termasuk.
LABEL_KOOPERATIF = "Cooperative Game"

# Bobot preferensi: skor = bayes_average + BONUS_KOOPERATIF jika cara = lebih dan game kooperatif.
BONUS_KOOPERATIF = 0.3

# Rentang masukan formulir (inklusif).
RENTANG = {"pemain": (1, 20), "usia": (1, 99), "menit": (5, 600)}

# Pelonggaran: batas atas saran waktu sama dengan batas atas formulir.
BATAS_MENIT = 600
# Urutan syarat yang bisa ditawar (juga urutan saran dengan ukuran sama).
SYARAT_FLEKSIBEL = ("menit", "cara", "suasana")

MAKS_DIPAKAI = 50
JUMLAH_KARTU = 10
JUMLAH_ALTERNATIF = 3
JUMLAH_LABEL_ALASAN = 3

# Arah kritik "Mirip ini, tetapi…": atribut numerik yang dibandingkan dengan game acuan.
# Nilai 0 berarti tidak diketahui; kritik hanya berlaku jika nilai kandidat dan acuan diketahui.
KRITIK = {
    "singkat": {"label": "Lebih singkat", "atribut": "dur_max", "arah": "lebih kecil"},
    "pemain": {"label": "Untuk lebih banyak pemain", "atribut": "maxplayers", "arah": "lebih besar"},
    "usia": {"label": "Untuk anak lebih kecil", "atribut": "minage", "arah": "lebih kecil"},
    "koop": {"label": "Kooperatif", "atribut": None, "arah": None},
}
