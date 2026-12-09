# Asobō

**Ratusan kotak di rak. Satu yang pas untuk mejamu.**

Asobō (<span lang="ja">遊ぼう</span>, "ayo main") adalah sistem rekomendasi berbasis pengetahuan (*knowledge-based*, *constraint-based*) untuk pengunjung kafe board game. Pengunjung mengisi lima hal tentang kelompoknya: jumlah pemain, usia pemain termuda, waktu yang tersedia, cara bermain, dan suasana. Sistem lalu menampilkan permainan di koleksi kafe [Board in the City](https://www.boardinthecity.co.uk/) yang benar-benar muat untuk mereka, beserta alasannya.

Spesifikasi lengkap, keputusan desain, dan dasar literatur ada di [`docs/brief.md`](docs/brief.md).

![Hasil rekomendasi](docs/screenshots/01-hasil-lebih-suka.png)

## Anggota kelompok

Tugas Besar 2 Sistem Rekomendasi, kelas BS1IF-47-GAB02.

| Nama | NIM |
|---|---|
| Reyhan Agra Syihab | 103012330066 |
| Muhammad Farhan Al Hasan | 103012330007 |
| M Hafid Ramadhan | 103012330194 |
| Raja Hanif Shirvani | 103012300315 |
| Athallah Zacky Maulana | 103012330271 |

Laporan ada di [`docs/laporan/laporan.pdf`](docs/laporan/laporan.pdf) dan slide presentasi di [`docs/Asobo-presentasi.pptx`](docs/Asobo-presentasi.pptx).

## Fitur

- **Rekomendasi berbasis aturan**: syarat wajib (jumlah pemain, usia, durasi, kooperatif wajib, suasana), lalu urutan menurut skor utilitas `bayes_average + 0,3` untuk game kooperatif jika pengguna memilih *Lebih suka kooperatif*. Setiap kartu memuat alasan yang dihasilkan dari data dan jawaban pengguna.
- **Tiga keadaan per syarat**: *Terpenuhi*, *Tidak terpenuhi*, dan *Belum diketahui*. Data kosong tidak diisi tebakan. Game yang datanya belum lengkap dihitung di catatan "mungkin cocok".
- **Sedang dipakai**: game yang sedang dimainkan meja lain bisa disembunyikan, lalu daftar terisi dari peringkat berikutnya.
- **Pelonggaran minimal** saat hasil kosong (McSherry, 2004; Jannach, 2009): sistem mencari kombinasi terkecil dari waktu, cara bermain, dan suasana yang perlu dilonggarkan, lalu menyebut jumlah hasilnya. Jumlah pemain dan usia tidak pernah disarankan diubah.
- **Penjelasan per game** ("Kenapa game tertentu tidak muncul?"): halaman detail menampilkan status setiap syarat dan satu kalimat kesimpulan.
- **Alternatif serupa** (Jaccard atas mekanik dan kategori) dan **kritik "Mirip ini, tetapi…"** (Lebih singkat, Untuk lebih banyak pemain, Untuk anak lebih kecil, Kooperatif) yang bisa diulang dari game hasil kritik.
- Semua keadaan disimpan di URL, sehingga tombol kembali, tautan langsung, dan muat ulang selalu memulihkan hasil yang sama.

## Tampilan

Arah visual "Meja malam": felt hijau tua di bawah lampu kafe yang hangat, dengan kartu krem sebagai satuan informasi. Judul memakai Big Shoulders Display, teks memakai Atkinson Hyperlegible (dirancang untuk keterbacaan rendah-penglihatan).

- **Kartu dibagikan**: hasil muncul seperti kartu yang dibagikan ke meja (GSAP), sedikit miring seperti diletakkan tangan.
- **Sedang dipakai tanpa muat ulang**: kartu digeser keluar meja, kartu lain merapat ke posisi barunya (teknik FLIP), dan kartu peringkat berikutnya masuk. URL tetap diperbarui (`history.pushState`), fokus pindah ke kartu pengganti, dan perubahan diumumkan ke pembaca layar.
- **Kartu aturan di halaman detail**: setiap syarat diberi cap *Terpenuhi* / *Tidak terpenuhi* / *Belum diketahui* yang muncul saat barisnya terlihat. Status selalu tertulis sebagai teks; warna dan ikon hanya penguat.
- **Transisi antarhalaman**: judul dan sampul berpindah dari kartu ke halaman detail (View Transitions API lintas dokumen, di browser yang mendukung).
- Gulir tetap bawaan browser. Tombol −/+ di samping isian angka.
- **Peningkatan progresif**: tanpa JavaScript semua fitur tetap jalan lewat tautan dan formulir biasa. Dengan `prefers-reduced-motion`, semua animasi dimatikan.
- GSAP dan font disimpan lokal di `static/`, jadi demo tidak membutuhkan internet selain untuk thumbnail BGG.

## Menjalankan aplikasi

Butuh Python 3.9 atau lebih baru (diuji dengan 3.12.16 dan 3.9.6).

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

Di Windows, aktifkan dengan `.venv\Scripts\activate`.

```bash
python -m pip install -r requirements.txt
```

Unduh katalog (sekitar 39 MB, diverifikasi SHA-256; file lama tidak ditimpa jika checksum berbeda):

```bash
python scripts/download_data.py
```

```bash
python -m flask --app app run
```

Buka <http://127.0.0.1:5000>. Jika data belum diunduh, halaman menampilkan perintah unduh, bukan *traceback*.

Contoh tautan langsung untuk demo:

| Skenario | Tautan |
|---|---|
| 4 pemain, usia 10, 45 menit, lebih suka kooperatif | <http://127.0.0.1:5000/?pemain=4&usia=10&menit=45&cara=lebih&suasana=bebas> |
| Kenapa Catan tidak muncul | <http://127.0.0.1:5000/game/13?pemain=4&usia=10&menit=45&cara=lebih&suasana=bebas> |
| Hasil kosong dengan saran pelonggaran | <http://127.0.0.1:5000/?pemain=6&usia=10&menit=30&cara=wajib&suasana=keluarga> |

## Struktur kode

| Bagian | Isi |
|---|---|
| `app.py` | `create_app(catalog=None, koleksi=BAWAAN)`, rute `/`, `/game/<id>`, `/judul`, `/tentang`, validasi parameter, halaman 404 |
| `knowledge.py` | Basis pengetahuan sebagai data: pemetaan suasana ke kategori, label kooperatif, bobot preferensi 0,3, rentang isian, batas 600 menit, arah kritik |
| `recommender.py` | Tiga keadaan per syarat, skor dan urutan, alasan, pelonggaran minimal, kalimat penyebab hasil kosong, alternatif, kritik, penjelasan per game |
| `catalog.py` | Membaca dan menggabungkan CSV katalog, cek ID ganda, normalisasi (durasi terbalik, batas sebagian, deskripsi *escape* ganda) |
| `koleksi.py` | Membaca ekspor koleksi BGG kafe (`own = 1`, `standalone`), menggabungkan ID ganda, mencatat judul yang tidak ada di katalog, label rak |
| `templates/` | Halaman Jinja, makro kartu, dan sprite ikon SVG |
| `static/style.css` | CSS buatan sendiri (mobile-first, tanpa framework): token warna, kartu, cap status, tata letak ponsel dan layar lebar |
| `static/asobo.js` | Gerak dan interaksi progresif: pembagian kartu, pertukaran Sedang dipakai (FLIP), cap status, tombol −/+ |
| `static/vendor/`, `static/fonts/` | GSAP 3.15.1 dan font (lisensi di `static/vendor/README.txt` dan `static/fonts/OFL-*.txt`) |
| `scripts/download_data.py` | Unduh katalog dengan verifikasi checksum |
| `scripts/screenshots.sh` | Mengambil ulang screenshot di `docs/screenshots/` dengan Chrome headless (macOS), gerak dimatikan supaya kartu tertangkap di posisi akhir |
| `koleksi/` | Ekspor koleksi Board in the City, 6 Desember 2026 |
| `tests/` | 93 tes `pytest` dengan fixture kecil berisi baris asli, tanpa membutuhkan `data/` |

## Hasil uji

### `pytest`

```text
$ python -m pytest
============================= test session starts ==============================
platform darwin -- Python 3.12.16, pytest-8.3.5, pluggy-1.7.0
rootdir: <folder proyek>
configfile: pytest.ini
testpaths: tests
collected 93 items

tests/test_app.py .................................                      [ 35%]
tests/test_catalog.py .............                                      [ 49%]
tests/test_download_data.py ..                                           [ 51%]
tests/test_koleksi.py ......                                             [ 58%]
tests/test_recommender.py .......................................        [100%]

============================== 93 passed in 0.90s ==============================
```

Dengan Python 3.9.6 dan `requirements.txt` yang sama: `93 passed in 1.21s`.

Tes mencakup skenario utama dan seluruh uji tambahan di brief: batas pemain inklusif, data kosong dan batas sebagian, durasi terbalik, semi-kooperatif yang tidak dihitung kooperatif, utilitas, pelonggaran satu, dua, dan tiga syarat beserta minimalitasnya, saran waktu persis, game dipakai, alternatif, kritik, penjelasan per game, pencarian judul, validasi (status 400), 404, identitas halaman, dan pesan saat data belum diunduh.

### Verifikasi manual dengan data penuh

Aplikasi dijalankan dengan katalog penuh (21.631 game) dan koleksi kafe (763 judul ada di katalog). Hasilnya dibandingkan dengan simulasi awal di brief. **Semua baris cocok.**

**Koleksi kafe (konfigurasi bawaan)**

| Masukan | Hasil aktual | Sesuai simulasi |
|---|---|:---:|
| 4 pemain, 10 th, 45 menit, lebih suka, suasana bebas | 303 cocok, 9 mungkin cocok. 10 teratas: The Crew: The Quest for Planet Nine, Pandemic, Just One, Azul, The Quacks of Quedlinburg, 7 Wonders, The Crew: Mission Deep Sea, Mysterium, Welcome To..., Azul: Summer Pavilion (5 kooperatif) | ✓ |
| Sama, cara Bebas | 4 kooperatif di 10 teratas | ✓ |
| Sama, cara Wajib | 32 cocok | ✓ |
| 5 teratas ditandai dipakai | 7 Wonders, The Crew: Mission Deep Sea, Mysterium, Welcome To..., Azul: Summer Pavilion, Flash Point: Fire Rescue, Splendor, Cascadia, Carcassonne, Santorini. Tersisa 298 | ✓ |
| Detail Pandemic | Peringkat ke-2 dari 303. Alternatif: Forbidden Island, Ghosts Love Candy, Kim-Joy's Magic Bakery | ✓ |
| Detail Pandemic, Forbidden Island dipakai | Ghosts Love Candy, Kim-Joy's Magic Bakery, Forbidden Desert | ✓ |
| Kritik Lebih singkat dari Pandemic | Forbidden Island, Kim-Joy's Magic Bakery, Norsaga, misalnya "30 menit (Pandemic 45 menit), sama-sama Action Points, Cooperative Game, Hand Management" | ✓ |
| Kritik Untuk lebih banyak pemain dari Pandemic | Ghosts Love Candy, Kim-Joy's Magic Bakery, Forbidden Desert | ✓ |
| Kritik Untuk lebih banyak pemain dari Just One | Word Slam Family, Concept, Gorilla Marketing | ✓ |
| Cari judul "catan" | Catan, Catan Card Game, Star Trek: Catan, A Game of Thrones: Catan – Brotherhood of the Watch | ✓ |
| Detail Catan | "Tidak muncul karena durasi 60–120 menit melebihi waktu kalian 45 menit." | ✓ |
| Detail Codenames | "Tidak muncul karena usia minimum 14 tahun, sedangkan pemain termuda 10 tahun." | ✓ |
| Detail Dixit | "Cocok, peringkat ke-29 dari 303." | ✓ |
| 6 pemain, 10 th, 30 menit, wajib, keluarga & anak | 0 cocok. Saran: Ubah ke Lebih suka kooperatif → 13, Ubah suasana ke Bebas → 7. Tidak ada saran waktu | ✓ |
| 2 pemain, 6 th, 15 menit, wajib, tebak & gertak | 0 cocok. Saran: Ubah suasana ke Bebas → 3, Ubah ke Lebih suka kooperatif dan naikkan waktu ke 20 menit → 1 | ✓ |
| 4 pemain, 10 th, 30 menit, wajib, tebak & gertak | 2 cocok: Hanabi, Shadows over Camelot: The Card Game | ✓ |
| Sama, keduanya ditandai dipakai | "2 permainan cocok tetapi sedang dipakai." Saran: waktu 42 menit → 1, lebih suka → 30, suasana bebas → 21 | ✓ |

**Katalog penuh (tanpa koleksi)**

| Masukan | Hasil aktual | Sesuai simulasi |
|---|---|:---:|
| 4 pemain, 10 th, 45 menit, lebih suka, suasana bebas | 7.025 cocok, 679 mungkin cocok. 10 teratas: The Crew: The Quest for Planet Nine, Pandemic, Pandemic: Iberia, Just One, Azul, The Quacks of Quedlinburg, Crokinole, 7 Wonders, The Crew: Mission Deep Sea, Cartographers (5 kooperatif) | ✓ |
| Sama, cara Bebas | 3 kooperatif di 10 teratas | ✓ |
| Sama, cara Wajib | 402 cocok, 10 kooperatif di 10 teratas | ✓ |
| 5 pemain, 6 th, 15 menit, wajib, tebak & gertak | 0 cocok, 2 mungkin cocok. Saran: waktu 20 menit → 1, lebih suka → 15, suasana bebas → 23 | ✓ |

Pemeriksaan di browser: tombol Sedang dipakai, Batalkan, dan Tampilkan semua; tombol Kembali ke hasil memulihkan isian dan urutan; kritik membawa pengguna langsung ke bagiannya; tidak ada gulir horizontal pada lebar 375 px; urutan Tab di ponsel mengikuti urutan tampilan (hasil dulu, lalu formulir). Setelah desain ulang: pertukaran Sedang dipakai dan Batalkan berjalan tanpa muat ulang dengan URL, fokus, dan pengumuman yang benar; panel formulir di layar lebar bisa digulir sendiri sehingga tombol Cari permainan selalu terjangkau; tombol, pilihan, dan isian setinggi minimal 44 px pada lebar 375 px (tautan di dalam kalimat dikecualikan).

## Screenshot

| | |
|---|---|
| 1. Formulir dan hasil (lebih suka kooperatif) | [`01-hasil-lebih-suka.png`](docs/screenshots/01-hasil-lebih-suka.png) |
| 2. Hasil setelah cara bermain diganti ke Bebas | [`02-hasil-bebas.png`](docs/screenshots/02-hasil-bebas.png) |
| 3. Lima game teratas ditandai sedang dipakai | [`03-sedang-dipakai.png`](docs/screenshots/03-sedang-dipakai.png) |
| 4. Detail Pandemic dengan alternatif dan kritik Lebih singkat | [`04-detail-kritik.png`](docs/screenshots/04-detail-kritik.png) |
| 5. Hasil kosong dengan saran pelonggaran | [`05-hasil-kosong.png`](docs/screenshots/05-hasil-kosong.png) |
| 6. Tampilan ponsel (390 px) | [`06-ponsel.png`](docs/screenshots/06-ponsel.png) |
| 7. Kenapa Catan tidak muncul | [`07-kenapa-catan.png`](docs/screenshots/07-kenapa-catan.png) |

<p>
  <img src="docs/screenshots/07-kenapa-catan.png" alt="Penjelasan kenapa Catan tidak muncul" width="560">
  <img src="docs/screenshots/06-ponsel.png" alt="Tampilan ponsel" width="220">
</p>

## Data dan atribusi

- **Katalog**: data BoardGameGeek yang dibagikan [TidyTuesday](https://github.com/rfordatascience/tidytuesday/blob/main/data/2022/2022-01-25/readme.md) pada 25 Januari 2022 (snapshot Kaggle 8 Januari 2022): `details.csv` dan `ratings.csv`. Rating dan durasi adalah data katalog saat itu.
- **Koleksi kafe**: ekspor koleksi publik [Board in the City di BoardGameGeek](https://boardgamegeek.com/collection/user/Boardinthecity), 6 Desember 2026. Dari 944 judul board game, 763 ada di katalog 2022. 181 lainnya (kebanyakan terbit 2022 atau sesudahnya) belum bisa direkomendasikan, dan jumlahnya disebut di halaman *Tentang data* (`/tentang`, ditautkan dari kaki halaman).
- Data permainan, rating, dan thumbnail milik [BoardGameGeek](https://boardgamegeek.com) dan para kontributornya.
- **Pustaka dan font**: [GSAP](https://gsap.com) 3.15.1 (GSAP Standard License), Big Shoulders Display dan Atkinson Hyperlegible (SIL Open Font License 1.1, via Fontsource).

## Batasan

- Katalog berasal dari Januari 2022. Kapasitas 25 game dan durasi 43 game di koleksi kafe sudah berubah di BGG sejak itu. Aturan tetap memakai katalog 2022 supaya konsisten.
- Label kooperatif mengikuti mekanik BGG `Cooperative Game`, yang lebih ketat daripada rak Co-op kafe (game pengkhianat seperti Dead of Winter tidak dihitung).
- Tingkat kecocokan aturan dengan label rak kafe (79% Co-op, 76% Party, 72% Family) adalah kesesuaian dua cara mengategorikan, bukan akurasi rekomendasi.
- Kritik *Lebih ringan* tidak dikerjakan karena bobot kompleksitas komunitas tidak dipakai.

---

Proyek tugas kuliah Sistem Rekomendasi. Tidak berafiliasi dengan Board in the City atau BoardGameGeek.
