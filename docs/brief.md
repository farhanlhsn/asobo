# Asobō: rekomendasi board game untuk pengunjung kafe

**Brief implementasi untuk agent pengembang (revisi 6 Desember 2026).** Nama aplikasinya **Asobō** (遊ぼう, bahasa Jepang untuk "ayo main"). Bangun aplikasi web Python berbahasa Indonesia untuk tugas kelompok *Knowledge-Based Recommender System*. Studi kasusnya adalah kafe board game: pengunjung mengisi kondisi kelompok, melihat permainan dari koleksi kafe yang cocok beserta alasannya, menandai permainan yang sedang dipakai meja lain, lalu membuka detail dan alternatif serupa.

Koleksi yang dipakai adalah koleksi nyata **Board in the City**, kafe board game di Inggris, yang diekspor dari koleksi publiknya di BoardGameGeek pada 6 Desember 2026. Mesin rekomendasinya tetap umum: tanpa file koleksi, aplikasi memakai seluruh katalog.

Dokumen ini adalah spesifikasi, bukan README proyek. README untuk dosen ditulis terpisah setelah aplikasi benar-benar dijalankan, berisi langkah dan hasil uji yang terverifikasi. Angka "simulasi awal" di bawah berasal dari skrip analisis terhadap data asli, bukan dari aplikasi. Aplikasi harus menghasilkan angka yang sama, lalu hasil aktualnya dicatat di README.

## Perubahan dari brief awal

| Bagian | Brief awal | Revisi | Alasan dari data |
|---|---|---|---|
| Konteks | Rekomendasi dari seluruh katalog | Studi kasus kafe: rekomendasi hanya dari koleksi kafe. Katalog penuh tetap bisa dipakai lewat konfigurasi | Kafe tidak punya 21 ribu game. Koleksi nyata Board in the City berisi 944 judul, 763 di antaranya ada di katalog 2022 |
| Ketersediaan | Tidak dibahas | Tombol **Sedang dipakai** menyembunyikan game dan daftar terisi ulang | Game teratas bisa sedang dipakai meja lain |
| Alternatif | Tidak ada | Alternatif serupa di halaman detail berdasarkan kemiripan mekanik dan kategori | Memberi pilihan saat game incaran dipakai. Menambah pendekatan *case-based* |
| Kritik | Tidak ada | Tombol "Mirip ini, tetapi…" di halaman detail: lebih singkat, untuk lebih banyak pemain, untuk anak lebih kecil, kooperatif | Pola interaksi khas rekomendasi berbasis kasus (*critiquing*). Di koleksi kafe, tiap kritik punya hasil untuk 9–10 dari 10 game teratas, kecuali kooperatif (5) |
| Penjelasan per game | Tidak ada | Bagian *Kecocokan dengan pencarianmu* di halaman detail dan pencarian judul, untuk menjawab "kenapa game ini tidak muncul?" | Pengunjung bisa melihat Catan di rak tetapi tidak di hasil. Penyebabnya terlihat dari data: durasi 60–120 menit melebihi 45 menit |
| Lebih suka kooperatif | Kandidat kooperatif selalu ditaruh lebih dulu | Skor utilitas: `bayes_average` + 0,3 jika kooperatif | Di 11 dari 11 skenario katalog penuh, 10 teratas mode ini identik dengan mode Wajib |
| Basis pengetahuan | Masukan dicocokkan satu per satu ke kolom | Tambah masukan **Suasana acara** yang dipetakan aturan ke kategori produk | Supaya ada aturan yang menerjemahkan kebutuhan pengguna menjadi atribut produk. Dataset tidak punya kolom kompleksitas |
| Hasil kosong | Jelaskan syarat aktif | Hitung semua pelonggaran minimal, yaitu kombinasi terkecil dari waktu, cara bermain, dan suasana yang memberi hasil, beserta jumlah hasilnya. Saran waktu memakai durasi terkecil yang cukup, sampai 600 menit. Pesan hanya menyebut penyebab yang sudah diuji | Relaksasi query minimal adalah praktik di literatur *constraint-based recommender*. Hasil kosong bisa disebabkan dua syarat sekaligus atau semua kandidat sedang dipakai, bukan selalu jumlah pemain atau usia |
| Gambar | "Gambar sampul" | Thumbnail ditampilkan di ukuran asli 64×64 piksel | Semua URL `thumbnail` berukuran 64×64 dan bertanda tangan, ukuran lain ditolak server (HTTP 400) |
| Deskripsi | `html.unescape` sekali | Unescape sampai tidak berubah, maksimal dua kali | 3 deskripsi di-escape ganda |
| Penyiapan | `python -m pip ...` langsung | venv, versi Python jelas, git sejak awal, *app factory*, checksum data | `python3` di Mac pengembang adalah 3.9.6 bawaan sistem tanpa pandas. Tes tidak boleh bergantung pada file 34 MB |
| Data kosong | Hanya "nol berarti belum diketahui" | Tidak ada imputasi. Batas yang diketahui hanya memutuskan sisinya sendiri, sisi yang tidak diketahui menjadi "mungkin cocok". Jumlah kandidat dengan data tidak lengkap ditampilkan | 9,1% game katalog punya data bolong, tetapi mengisinya hanya mengubah 10 teratas di 2 dari 12 skenario. Cek ke BGG: 3 dari 4 nilai kosong memang tidak diberikan penerbit |
| Sumber luar | Tidak dibahas | Tidak ada pengambilan otomatis. Kurasi manual opsional dengan sumber tercatat | BGG memasang verifikasi anti-bot dan API-nya butuh token. Kurasi semua data butuh sekitar 131 jam |

## Studi kasus dan pengguna

- **Kafe:** Board in the City, Inggris. Koleksinya dipublikasikan kafe di BoardGameGeek dan ditautkan dari situs resminya. Dipilih karena nyata, diperbarui sepanjang 2026, ukurannya realistis, dan setiap game sudah punya ID BGG sehingga cocok persis dengan katalog.
- **Pengguna utama:** pengunjung kafe yang membuka aplikasi lewat ponsel dengan memindai QR di meja. Staf bisa memakai aplikasi yang sama tanpa fitur tambahan.
- **Mengganti kafe:** jika kelompok mendapat daftar koleksi kafe lokal Indonesia, cukup ganti file koleksi dengan format yang sama (ekspor koleksi BGG, minimal kolom `objectid`, `own`, `itemtype`).
- **Batasan yang ditulis di laporan:**
  - Status sedang dipakai hanya berlaku di layar masing-masing, tidak dibagi antarmeja.
  - Koleksi adalah snapshot 6 Desember 2026.
  - Fakta game berasal dari katalog Januari 2022, jadi game yang terbit sesudahnya belum bisa direkomendasikan.

## Pengalaman pengguna

Empat teman duduk di Board in the City. Pemain termuda berumur 10 tahun, waktu yang tersedia 45 menit, dan mereka lebih suka bermain kooperatif. Salah satu memindai QR di meja, mengisi lima isian, lalu menekan **Cari permainan**.

Sistem menampilkan jumlah kecocokan dari koleksi kafe (simulasi awal: 303 permainan). Di bawahnya ada catatan bahwa 9 permainan lain mungkin cocok tetapi datanya belum lengkap. Setiap kartu menampilkan judul, thumbnail jika tersedia, kapasitas, durasi, alasan, dan tombol **Sedang dipakai**. Contoh alasan untuk *Pandemic*:

> Muat untuk 4 pemain (2–4), usia minimum 8 tahun, estimasi 45 menit, dan memiliki mekanik kooperatif. Diutamakan karena kooperatif (+0,3).

Hasilnya berupa campuran: permainan kooperatif naik peringkat, tetapi permainan non-kooperatif dengan rating jauh lebih tinggi tetap muncul.

Pandemic ternyata sedang dipakai meja sebelah. Pengunjung menekan **Sedang dipakai**, Pandemic disembunyikan, dan daftar terisi dari peringkat berikutnya. Bilah kecil di atas hasil menyebut "Disembunyikan karena sedang dipakai: Pandemic" dengan tautan **Batalkan**.

Saat pengunjung mengeklik sebuah judul, halaman detail menampilkan thumbnail, deskripsi, rating komunitas, status kecocokan tiap syarat, label rak dari kafe jika ada, dan **alternatif serupa**. Contoh di halaman Pandemic: "Kalau sedang dipakai, coba Forbidden Island: sama-sama Action Points, Cooperative Game, Hand Management." Rating Pandemic tampil 7,59/10 dari 108.975 penilai. Tombol **Kembali ke hasil** mengembalikan isian, daftar game yang ditandai dipakai, dan urutan hasil. Halaman detail juga dapat dibuka langsung melalui tautan.

Di bawah alternatif ada tombol **Mirip Pandemic, tetapi…**. Kelompok merasa 45 menit terlalu mepet, jadi mereka menekan **Lebih singkat**. Sistem menampilkan Forbidden Island, Kim-Joy's Magic Bakery, dan Norsaga, semuanya 30 menit, dengan alasan seperti "30 menit (Pandemic 45 menit), sama-sama Action Points, Cooperative Game, Hand Management". Dari salah satu hasil itu mereka bisa mengkritik lagi.

Salah satu teman melihat Catan di rak dan bertanya kenapa Catan tidak direkomendasikan. Di halaman hasil ia mengetik "catan" di kotak **Kenapa game tertentu tidak muncul?**, lalu membuka Catan. Halaman detail menyimpulkan: "Tidak muncul karena durasi 60–120 menit melebihi waktu kalian 45 menit."

Jika tidak ada permainan yang lolos, sistem menjelaskan syarat yang aktif dan menawarkan pelonggaran. Contoh (simulasi awal): 6 pemain, usia termuda 10 tahun, 30 menit, wajib kooperatif, suasana *Keluarga & anak* menghasilkan 0 permainan dari koleksi kafe. Sistem menyarankan:
- Ubah ke *Lebih suka kooperatif* → 13 permainan
- Ubah suasana ke *Bebas* → 7 permainan

Tidak ada saran yang hanya menambah waktu, karena menambah waktu sampai 600 menit pun tidak memberi hasil. Kombinasi yang memuat salah satu saran di atas tidak ditampilkan karena bukan pelonggaran minimal.

## Teknologi dan pembagian kode

Gunakan **Flask + Jinja + pandas**. Flask menangani formulir dan halaman detail, Jinja merender HTML dengan *autoescaping*, dan pandas membaca serta menggabungkan CSV. CSS responsif ditulis sendiri tanpa framework, dengan prioritas tampilan ponsel. Seluruh rekomendasi berjalan dalam satu aplikasi Python tanpa tahap training.

Pakai pola *app factory*: `create_app(catalog=None, koleksi=BAWAAN)`.
- Jika `catalog` bernilai `None`, muat dari `data/` satu kali saat aplikasi dibuat. Tulis `if catalog is None:`, bukan `if not catalog:`. `DataFrame` melempar `ValueError` jika diuji sebagai boolean, dan katalog kosong yang sengaja diberikan tes harus tetap diperlakukan sebagai katalog kosong.
- `koleksi` bawaannya `koleksi/boardinthecity_collection_2026-12-06.csv`. Nilai `None` berarti seluruh katalog.
- Tes menyuntikkan katalog dan koleksi kecil sehingga `pytest` tidak membutuhkan `data/`.

| Bagian | Tanggung jawab |
|---|---|
| `app.py` | `create_app`, rute formulir/hasil, detail berdasarkan ID, pencarian judul, 404, validasi parameter termasuk `dipakai` dan `kritik` |
| `catalog.py` | Pembacaan CSV, cek keunikan ID, normalisasi nilai, penggabungan data, penerapan `kurasi.csv` jika kurasi dikerjakan |
| `koleksi.py` | Membaca ekspor koleksi BGG: ambil baris `own = 1` dan `itemtype = standalone`, gabungkan ID ganda (hitung salinan), catat ID yang tidak ada di katalog, simpan label rak dari kolom `comment`. Baca `avgweight` hanya jika kelompok memutuskan memakai bobot komunitas |
| `knowledge.py` | Basis pengetahuan sebagai data: pemetaan suasana ke label, label kooperatif, bobot preferensi, batas atas waktu (600 menit) untuk saran pelonggaran, jumlah alternatif, definisi arah kritik |
| `recommender.py` | `recommend(catalog, needs)` menghasilkan permainan terurut beserta alasan. `relax(catalog, needs)` menghasilkan pelonggaran minimal beserta jumlah hasilnya. `alternatives(catalog, game_id, needs, kritik=None)` menghasilkan alternatif serupa atau hasil kritik. `explain(catalog, game_id, needs)` menghasilkan status tiap syarat dan kesimpulan untuk satu game |
| `templates/`, `static/` | Formulir, kartu hasil, bilah game dipakai, halaman detail, pencarian judul, halaman 404, bagian *Tentang data*, CSS, gambar pengganti lokal (SVG) |
| `scripts/download_data.py` | Mengunduh dua CSV katalog ke `data/` dan memverifikasi SHA-256 |
| `koleksi/` | Ekspor koleksi kafe. Di-commit ke git karena tidak bisa diunduh ulang dengan isi yang sama |
| `tests/`, `tests/fixtures/` | Uji pemuat data, koleksi, aturan, utilitas, pelonggaran, game dipakai, alternatif, kritik, penjelasan per game, pencarian judul, validasi, dan navigasi |

## Penyiapan proyek

Gunakan Python 3.11 atau lebih baru jika tersedia. Versi minimum 3.9. Simpan versi persis paket yang benar-benar terpasang dan lolos tes di `requirements.txt`.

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

```bash
python scripts/download_data.py
```

```bash
python -m flask --app app run
```

```bash
python -m pytest
```

- Inisialisasi git di awal. `.gitignore` memuat `.venv/`, `__pycache__/`, `.pytest_cache/`, dan `data/`. Folder `koleksi/` tidak diabaikan.
- Jika file data belum ada saat aplikasi dijalankan, tampilkan pesan singkat yang menyuruh menjalankan `python scripts/download_data.py`, bukan *traceback*.
- Jika checksum hasil unduhan berbeda, skrip berhenti dengan pesan yang jelas dan tidak menimpa file lama.

## Data

### Katalog: TidyTuesday BoardGameGeek 2022

Gunakan salinan katalog BoardGameGeek yang dibagikan TidyTuesday pada 25 Januari 2022. Data ini berasal dari snapshot Kaggle tanggal 8 Januari 2022. [Dokumentasi dan kamus data](https://github.com/rfordatascience/tidytuesday/blob/main/data/2022/2022-01-25/readme.md).

| File | Ukuran | SHA-256 | Kolom yang dipakai |
|---|---|---|---|
| [details.csv](https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2022/2022-01-25/details.csv) | 34.332.666 B | `f49ca5c4f36c9cb881e7f42fba1407512b8e1fbbf1a53040211d36c53c46fedc` | `id`, `primary`, `description`, `yearpublished`, `minplayers`, `maxplayers`, `minplaytime`, `maxplaytime`, `minage`, `boardgamecategory`, `boardgamemechanic`, `boardgamedesigner`, `boardgamepublisher` |
| [ratings.csv](https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2022/2022-01-25/ratings.csv) | 5.032.959 B | `cf88b6903a1beab047bf8fdfb698cd3bdf1bc2410cb57975a1c24483e3f6c090` | `id`, `average`, `bayes_average`, `users_rated`, `thumbnail`, `url` |

#### Profil katalog terverifikasi (diunduh 6 Desember 2026)

| Aspek | Temuan | Konsekuensi |
|---|---|---|
| Baris dan ID | details 21.631 baris, ratings 21.831 baris. ID unik di keduanya. Semua ID details ada di ratings | *Left join* details → ratings. 200 baris yang hanya ada di ratings terbuang |
| Nilai nol | `minage` 0: 1.301 game. `maxplaytime` 0: 774. `maxplayers` 0: 164. `minplayers` 0: 44 | Nol berarti belum diketahui dan tidak diimputasi. Lihat bagian *Data kosong dan kurasi* |
| Satu batas pemain | 138 game hanya punya satu batas pemain (129 dengan `maxplayers` 0, 9 dengan `minplayers` 0) | Batas yang diketahui hanya memutuskan sisinya sendiri. Sisi lainnya tidak diketahui |
| Durasi minimum saja | 151 game punya `minplaytime` tetapi `maxplaytime` 0 | Durasi minimum di atas waktu tersedia berarti pasti tidak cocok. Selain itu durasi tidak diketahui |
| Daftar label | Semua isi kolom kategori/mekanik bisa di-parse `ast.literal_eval`. Mekanik kosong 1.590, kategori kosong 283 | Nilai kosong atau `NA` menjadi daftar kosong |
| Label kooperatif | `Cooperative Game` 1.568 game. `Semi-Cooperative Game` 56 game, 47 di antaranya tanpa `Cooperative Game` | Cocokkan label secara utuh, jangan pakai pencocokan sebagian kata |
| Label suasana | `Party Game` 1.968, `Deduction` 1.150, `Bluffing` 1.206, `Children's Game` 1.635 | Cukup banyak untuk dijadikan aturan suasana |
| Rating | Semua game punya minimal 30 penilai. `average` 1,04–9,57. `bayes_average` bernilai 0 di 1 game | `bayes_average` 0 diperlakukan sebagai kosong. Rating kosong tidak pernah muncul di data asli, jadi diuji dengan entri buatan |
| Thumbnail | 6 kosong. Sisanya dari `cf.geekdo-images.com` berukuran 64×64 | Tampilkan di ukuran asli. Sediakan gambar pengganti lokal |
| Deskripsi | 21.630 memuat `&#10;`. 3 di-escape ganda (`&amp;#...`, `&amp;amp;`). 9 memuat teks mirip tag HTML | Unescape sampai stabil (maksimal 2×). Tampilkan sebagai teks dengan autoescape |
| Tahun terbit | 184 bernilai 0, 11 negatif (permainan kuno) | 0 tampil "Belum tersedia", negatif tampil sebagai "2200 SM" |
| Durasi terbalik | 4 game punya `maxplaytime` < `minplaytime` | Dinormalisasi: durasi maksimum efektif = `minplaytime` (nilai terbesar) |
| Judul | 348 judul dipakai lebih dari satu ID, misalnya "Robin Hood" (6 game) | Halaman detail berdasarkan ID, bukan judul |
| Tautan | Semua `url` relatif, misalnya `/boardgame/30549/pandemic` | Awali dengan `https://boardgamegeek.com` |
| Nilai mirip NA | Tidak ada judul seperti "NA", "None", atau "Null" | `pandas.read_csv` dengan pengaturan bawaan aman dipakai |

### Koleksi kafe: Board in the City

| File | Asal | Diekspor | Ukuran | SHA-256 |
|---|---|---|---|---|
| `koleksi/boardinthecity_collection_2026-12-06.csv` | [Koleksi BGG Board in the City](https://boardgamegeek.com/collection/user/Boardinthecity), ditautkan dari [situs kafe](https://www.boardinthecity.co.uk/?p=317) | 6 Desember 2026, lewat fitur ekspor CSV BGG | 291.475 B | `03cdb174308d6eb5a24b4dd6977555cbb066523a80f122d35c38246fa852771b` |

Kolom yang dipakai: `objectid`, `own`, `itemtype`, dan `comment` (label rak). Kolom lain di file itu tidak dipakai, termasuk data BGG terkini dan data komunitas.

| Aspek | Temuan | Konsekuensi |
|---|---|---|
| Isi | 960 baris, semua `own = 1`: 945 board game (`standalone`) dan 15 ekspansi | Ekspansi diabaikan |
| ID | 944 ID unik. Satu game tercatat dua kali (dua salinan) | ID digabung, jumlah salinan dicatat |
| Kecocokan dengan katalog | 763 ID ada di katalog 2022. 181 tidak ada: 118 terbit 2022 atau sesudahnya, 60 lebih lama (kemungkinan belum punya 30 penilai pada 2022), 3 tanpa tahun | Yang tidak ada di katalog tidak bisa direkomendasikan. Jumlahnya ditampilkan di bagian *Tentang data* |
| Kelengkapan | 746 dari 763 punya data syarat lengkap. 17 punya atribut yang tidak diketahui | Bisa masuk ke catatan "mungkin cocok" |
| Label rak | 358 game punya isi di `comment`, dengan 16 nilai unik. Sebagian kode rak abjad (`#-B`, `C`, `D-F`, `G-K`, `L-M`). Sebagian label bermakna: Party (49), Co-op (39), Family (31), 1-2 Player (sekitar 30) | Ditampilkan apa adanya di halaman detail sebagai "Label rak kafe". Dipakai untuk validasi aturan |
| Data BGG terkini | Dibanding katalog 2022, kapasitas 25 game dan durasi 43 game sudah berubah | Aturan tetap memakai katalog 2022 supaya konsisten. Selisih dicatat sebagai batasan |
| Data komunitas | File memuat bobot kompleksitas (916 game), jumlah pemain terbaik (879), dan usia saran komunitas (846) | Tidak dipakai. Lihat *Keputusan yang masih terbuka* |

#### Validasi aturan dengan label rak kafe

Label rak dibuat staf kafe, jadi bisa dipakai sebagai pembanding dari pakar. Angka di tabel ini adalah **tingkat kecocokan antara label rak kafe dan aturan kita**, yaitu kesesuaian dua cara mengategorikan game. Ini bukan akurasi rekomendasi, dan tidak mengukur kepuasan pengunjung. Sebut dengan istilah itu di laporan dan presentasi. Hasil simulasi awal untuk game yang ada di katalog:

| Label rak kafe | Game | Lolos aturan kita | Kecocokan |
|---|---:|---|---:|
| Co-op | 33 | 26 berlabel `Cooperative Game` | 79% |
| Party | 37 | 28 berkategori `Party Game` | 76% |
| Family | 18 | 13 berkategori `Children's Game` | 72% |

Game di rak Co-op yang tidak lolos aturan kita adalah game pengkhianat atau satu-lawan-semua, seperti Battlestar Galactica, Betrayal at House on the Hill, Dead of Winter, dan Fury of Dracula. Staf kafe menganggapnya kooperatif, sedangkan aturan kita memakai label BGG yang lebih ketat. Bahas perbedaan ini di laporan. Label rak tidak menggantikan aturan karena hanya sebagian koleksi yang diberi label (81 game di koleksi berlabel `Cooperative Game`, tetapi hanya 33 yang ditaruh di rak Co-op).

### Aturan pengolahan

- Periksa keunikan ID di kedua file katalog sebelum join. Jika ada duplikat, `catalog.py` melempar `ValueError` saat aplikasi mulai. Jangan membuang baris diam-diam.
- Simpan `id` sebagai bilangan bulat.
- Deskripsi: `html.unescape` diulang sampai tidak berubah (maksimal dua kali). Pertahankan baris baru dan tampilkan dengan CSS `white-space: pre-line`, bukan dengan `|safe`.
- Tampilan durasi memakai nilai hasil normalisasi: `min–max menit` jika 0 < min < max, selain itu `max menit`. Jika hanya durasi minimum yang diketahui, tulis `minimal 20 menit (maksimum belum tersedia)`. Jika keduanya tidak diketahui, tampilkan "Belum tersedia".
- Tampilan kapasitas: `2–4 pemain`. Jika hanya satu batas diketahui, tulis `minimal 2 pemain (maksimum belum tersedia)` atau `maksimal 6 pemain (minimum belum tersedia)`.
- Thumbnail: tag `<img>` dengan `width="64" height="64"` dan `object-fit: contain`. Jangan diperbesar karena akan buram. Jika URL kosong atau gagal dimuat (`onerror`), pakai SVG lokal.
- Koleksi: ID di koleksi yang tidak ada di katalog tidak membuat aplikasi gagal. Catat jumlahnya untuk bagian *Tentang data*.

## Data kosong dan kurasi

CSV asli tidak pernah diubah. Semua perlakuan di bawah dilakukan di `catalog.py` dan diuji. Angka di bagian ini dihitung dari seluruh katalog. Di koleksi kafe, hanya 17 game yang punya atribut tidak diketahui.

### Batas sebagian dan normalisasi berbasis fakta

| Kondisi | Jumlah | Tindakan | Alasan |
|---|---:|---|---|
| Hanya minimum pemain `m` diketahui | 129 | Pemain < `m`: tidak terpenuhi. Pemain = `m`: terpenuhi. Pemain > `m`: tidak diketahui | Batas yang tercatat pasti bisa dimainkan, tetapi sisi lainnya belum diketahui. Contoh: BattleTech tercatat 2–0. Cocok untuk 2 pemain, tidak cocok untuk 1, dan mungkin cocok untuk 3 atau lebih. BGG kini mencantumkan 2–4, jadi menolak 3 atau 4 pemain akan salah. Contoh lain: Barrel of Monkeys tercatat minimum 1 dan masuk "mungkin cocok" untuk 4 pemain |
| Hanya maksimum pemain `M` diketahui | 9 | Pemain > `M`: tidak terpenuhi. Pemain = `M`: terpenuhi. Pemain < `M`: tidak diketahui | Sama seperti di atas, dari sisi sebaliknya |
| Durasi terbalik (`0 < maxplaytime < minplaytime`) | 4 | Durasi maksimum efektif = `minplaytime`, durasi minimum dianggap tidak diketahui | Game tidak pernah tampak lebih singkat dari angka mana pun di data. Menukar nilai tidak aman: "A Game For Good Christians" tercatat min 20, max 1 |
| `maxplaytime` 0, `minplaytime` terisi | 151 | `minplaytime` > `menit`: tidak terpenuhi. Selain itu tidak diketahui | Jika durasi minimumnya saja sudah melampaui waktu tersedia, permainan pasti tidak selesai. Contoh: 1836Jr minimum 180 menit, pasti tidak cocok untuk 45 menit. Di bawah itu tetap tidak diketahui karena durasi minimum tidak memberi batas atas |
| Nilai 0 lainnya | – | Tetap tidak diketahui | Lihat keputusan di bawah |

Pengaruhnya pada skenario 4 pemain, usia 10, 45 menit di katalog penuh: kecocokan tetap 7.025, sedangkan "mungkin cocok" menjadi 679. Aturan "tepat sebanyak batas yang diketahui" di versi brief sebelumnya menghasilkan 646. Selisihnya: 40 game pindah dari "tidak cocok" ke "mungkin cocok" karena kapasitasnya belum pasti, dan 7 game keluar dari "mungkin cocok" karena durasi minimumnya melebihi 45 menit. Daftar kecocokan tidak berubah di 1.536 kombinasi uji, karena aturan ini hanya memindahkan game antara "tidak cocok" dan "mungkin cocok". Di koleksi kafe, angka skenario ini tetap: 303 cocok dan 9 mungkin cocok.

### Keputusan: tidak ada imputasi

Jangan mengisi jumlah pemain, usia, atau durasi dengan median, rata-rata, atau tebakan model. Dasarnya:
- 1.968 game (9,1%) punya minimal satu atribut syarat yang tidak diketahui seluruhnya, termasuk game yang hanya punya satu batas pemain. Game-game ini kurang populer: median penilainya 56 orang (game lengkap 139), dan hanya 3 yang masuk 1.000 peringkat teratas.
- Manfaatnya kecil. Kalau semua atribut yang tidak diketahui dianggap lolos, 10 teratas hanya berubah di 2 dari 12 skenario uji, masing-masing satu game: Chess (2 pemain, 6 tahun, 15 menit, durasi kosong) dan Eat Poop You Cat (4 pemain, 6 tahun, 30 menit, usia kosong).
- Kedua game itu memang tidak punya angka resmi. Durasi catur bergantung pada aturan waktu, dan Eat Poop You Cat adalah permainan rakyat tanpa penerbit.
- Alasan pada kartu harus berasal dari fakta. Imputasi akan menghasilkan kalimat seperti "estimasi 15 menit" untuk catur, yang tidak bisa dipertanggungjawabkan.

### Tiga keadaan per syarat

Untuk syarat jumlah pemain, usia, dan durasi, setiap game punya salah satu keadaan: *terpenuhi*, *tidak terpenuhi*, atau *tidak diketahui*.

| Syarat | Terpenuhi | Tidak terpenuhi | Tidak diketahui |
|---|---|---|---|
| Jumlah pemain | Kedua batas > 0 dan `minplayers ≤ pemain ≤ maxplayers`, atau pemain sama dengan satu-satunya batas yang diketahui | Pemain berada di luar sisi batas yang diketahui | Kedua batas 0, atau pemain berada di sisi batas yang tidak diketahui |
| Usia | `0 < minage ≤ usia` | `minage > usia` | `minage` 0 |
| Durasi | `0 < durasi maksimum efektif ≤ menit` | Durasi maksimum efektif > `menit`, atau hanya `minplaytime` diketahui dan > `menit` | Keduanya 0, atau hanya `minplaytime` diketahui dan ≤ `menit` |

- Satu syarat *tidak terpenuhi* sudah cukup untuk menggugurkan game, walaupun syarat lain tidak diketahui.
- Hanya game yang semua syaratnya terpenuhi yang tampil sebagai kartu.
- Game yang tidak melanggar syarat apa pun tetapi punya minimal satu keadaan *tidak diketahui* dihitung dan ditampilkan sebagai catatan di bawah jumlah kecocokan, misalnya "9 permainan lain mungkin cocok, tetapi data jumlah pemain, usia, atau durasinya belum tersedia." Tidak ada kartu untuk game ini.
- Label kooperatif dan suasana tidak punya keadaan *tidak diketahui*. Game tanpa label yang diminta dianggap tidak cocok.

### Uji sampel ke sumber asli

Tiga game bolong yang paling populer di katalog dicek manual di BoardGameGeek pada 6 Desember 2026:

| Game | Atribut kosong di dataset | BGG saat dicek | Data komunitas di BGG |
|---|---|---|---|
| Fire in the Lake (144189) | Usia | Masih kosong, "Not provided by publisher" | Usia saran komunitas 14+ |
| Washington's War (38996) | Usia | Masih kosong, "Not provided by publisher" | Usia saran komunitas 12+ |
| BattleTech (1540) | Maks. pemain | Terisi: 2–4 pemain | Terbaik untuk 2 pemain |
| BattleTech (1540) | Durasi | Masih kosong, "Not provided by publisher" | – |

Atribut lain ketiga game itu sama dengan dataset. Kesimpulan: nilai 0 di dataset umumnya berarti penerbit tidak memberikan angkanya, jadi mengambil ulang dari BGG tidak akan mengisi sebagian besar data yang kosong.

### Kurasi dari sumber luar

- **Tidak ada pengambilan data otomatis** dari BGG, situs penerbit, atau marketplace. Saat uji sampel, browser bawaan aplikasi tertahan verifikasi anti-bot Cloudflare di BGG. API resmi BGG membutuhkan token aplikasi dan hanya untuk penggunaan non-komersial dengan atribusi. Data marketplace ditulis penjual sehingga tidak bisa diandalkan. Ekspor koleksi kafe adalah satu permintaan lewat fitur ekspor resmi BGG, bukan pengambilan massal.
- Mengkurasi semua game bolong di katalog secara manual butuh kira-kira 1.968 × 4 menit ≈ 131 jam. Ini contoh nyata *knowledge acquisition bottleneck* untuk laporan.
- **Kurasi manual bersifat opsional** dan bawaannya tidak dikerjakan. Jika dikerjakan:
  - Batasi 10–30 game yang tampil di demo atau termasuk game bolong paling populer.
  - Urutan sumber: halaman resmi penerbit atau PDF buku aturan, lalu halaman game di BGG, lalu situs distributor resmi. Marketplace tidak dipakai.
  - Simpan di `kurasi.csv` di akar proyek (bukan di `data/`, yang diabaikan git) dengan kolom `id`, `kolom`, `nilai_dataset`, `nilai_baru`, `sumber_url`, `tanggal_akses`, `pemeriksa`, `catatan`.
  - `catalog.py` menerapkannya setelah normalisasi. ID yang tidak ada di katalog atau kolom yang tidak dikenal membuat aplikasi gagal saat mulai.
  - Halaman detail memberi keterangan, misalnya "Kapasitas 2–4 pemain (dikurasi dari BoardGameGeek, diakses 6 Desember 2026)".
  - Kandidat pertama: BattleTech, `maxplayers` 4.

## Representasi pengetahuan dan aturan

Sistem ini *constraint-based recommender* yang dilengkapi kemiripan antarproduk (*case-based*). Lapis pengetahuannya:

1. **Fakta produk** dari katalog, setelah normalisasi berbasis fakta (dan kurasi bersumber jika dikerjakan).
2. **Konteks kafe**: koleksi kafe dan game yang sedang dipakai, sebagai syarat ketersediaan.
3. **Aturan pemetaan** yang menerjemahkan kebutuhan pengguna menjadi atribut produk. Contohnya: suasana "Tebak & gertak" berarti kategori `Deduction` atau `Bluffing`. Aturan ini disimpan sebagai data di `knowledge.py` dan ditampilkan apa adanya di laporan.
4. **Aturan kelayakan** (syarat wajib) dan **aturan preferensi** (skor utilitas).
5. **Aturan perbaikan** yang memberi saran pelonggaran minimal ketika tidak ada kandidat yang lolos.
6. **Kemiripan antarproduk** untuk alternatif serupa dan kritik "Mirip ini, tetapi…".

Istilah untuk laporan: alternatif serupa adalah **alternatif berdasarkan kemiripan mekanik dan kategori menggunakan indeks Jaccard**. Jika disebut *case-based*, jelaskan bahwa game yang sedang dibuka menjadi kasus acuan, lalu sistem mengambil produk dengan atribut paling mirip.

### Dasar literatur

Metode di brief ini mengikuti pola yang mapan di literatur *knowledge-based recommender*. Yang berasal dari literatur adalah metodenya. Nilai spesifiknya adalah keputusan desain kelompok yang divalidasi dengan simulasi dan label rak kafe, bukan dengan pengguna. Tulis pembedaan ini di laporan.

| Bagian | Dasar di literatur | Keputusan desain kelompok |
|---|---|---|
| Syarat wajib dan aturan pemetaan kebutuhan ke atribut produk | Felfernig & Burke (2008); Felfernig, Friedrich, Jannach & Zanker, *Developing Constraint-based Recommenders* | Isi pemetaan suasana ke kategori |
| Pengurutan dengan skor utilitas | Pengurutan berbasis utilitas pada *constraint-based recommender* (Felfernig dkk.) | Bobot 0,3, dipilih dari simulasi agar hasilnya campuran |
| "Cocok" dan "mungkin cocok" tanpa imputasi | *Certain answers* dan *possible answers* pada data tidak lengkap (Imieliński & Lipski, 1984). "Cocok" berarti tetap cocok berapa pun nilai yang hilang | – |
| Pelonggaran minimal saat hasil kosong | Relaksasi query (McSherry, 2004; Jannach, 2009) | Hanya waktu, cara bermain, dan suasana yang boleh ditawar |
| Alasan pada kartu | Penjelasan untuk transparansi rekomendasi (Tintarev & Masthoff, 2007) | Templat kalimat alasan |
| Kritik "Mirip ini, tetapi…" | *Critiquing* pada rekomendasi berbasis kasus (Chen & Pu, 2012; Smyth, 2007) | Empat arah kritik, ditambah Lebih ringan jika bobot komunitas dipakai |
| Penjelasan kecocokan per game | Penjelasan yang bisa diperiksa pengguna (*scrutability*, Tintarev & Masthoff, 2007) | Status tiap syarat, kesimpulan satu kalimat, dan peringkat |
| Alternatif serupa | Rekomendasi berbasis kasus dengan pencarian kemiripan (Smyth, 2007). Kelemahan yang dikenal: hasil yang terlalu mirip satu sama lain (Smyth & McClave, 2001), terlihat pada varian Azul | Indeks Jaccard pada label mekanik dan kategori, maksimal 3 |
| Evaluasi | Sistem seperti ini lazim dievaluasi dengan uji pengguna, misalnya kerangka ResQue (Pu, Chen & Hu, 2011) | Belum ada uji pengguna. Lihat *Keputusan yang masih terbuka* |

Rujukan (periksa nomor halaman di penerbit sebelum dikutip karena sumber sekunder bisa berbeda):
- Chen, L., & Pu, P. (2012). Critiquing-based recommenders: survey and emerging trends. *User Modeling and User-Adapted Interaction*, 22(1–2), 125–150.
- Felfernig, A., & Burke, R. (2008). Constraint-based recommender systems: technologies and research issues. *ICEC 2008*, ACM.
- Felfernig, A., Friedrich, G., Jannach, D., & Zanker, M. [Developing Constraint-based Recommenders](https://www.ise.bgu.ac.il/faculty/liorr/recsyshb/chConstraint.pdf). Dalam *Recommender Systems Handbook*, Springer.
- Imieliński, T., & Lipski, W. (1984). [Incomplete information in relational databases](https://cs.uwaterloo.ca/~david/tud/il84.pdf). *Journal of the ACM*, 31(4), 761–791.
- Jannach, D. (2009). [Fast computation of query relaxations for knowledge-based recommenders](https://web-ainf.aau.at/pub/jannach/files/Journal_AICOM09.pdf). *AI Communications*.
- McSherry, D. (2004). Incremental relaxation of unsuccessful queries. *ECCBR 2004*, LNCS 3155, 331–345.
- Pu, P., Chen, L., & Hu, R. (2011). [A user-centric evaluation framework for recommender systems](https://www.comp.hkbu.edu.hk/~lichen/download/p157-pu.pdf). *RecSys 2011*, 157–164.
- Smyth, B. (2007). [Case-Based Recommendation](https://www.cs.auckland.ac.nz/~ian/CBR/recommenders.pdf). Dalam *The Adaptive Web*, LNCS 4321, Springer.
- Smyth, B., & McClave, P. (2001). Similarity vs. diversity. *ICCBR 2001*, LNCS 2080, 347–361.
- Tintarev, N., & Masthoff, J. (2007). A survey of explanations in recommender systems. *ICDE Workshops 2007*, 801–810.

### Aturan per masukan

| Masukan | Parameter dan rentang | Jenis | Aturan |
|---|---|---|---|
| Koleksi kafe | Konfigurasi aplikasi | Wajib | ID game ada di koleksi. Tanpa koleksi, semua game di katalog boleh |
| Sedang dipakai | `dipakai`, daftar ID dipisah koma, maksimal 50 | Wajib | ID game tidak ada di daftar `dipakai` |
| Jumlah pemain | `pemain`, 1–20 | Wajib | `minplayers ≤ pemain ≤ maxplayers`, kedua batas termasuk dan harus > 0. Satu batas saja: lihat *Tiga keadaan per syarat* |
| Usia pemain termuda | `usia`, 1–99 | Wajib | `0 < minage ≤ usia` |
| Waktu tersedia | `menit`, 5–600 | Wajib | `0 < durasi maksimum efektif ≤ menit`. Ini perkiraan durasi katalog. Durasi minimum saja yang melebihi `menit` menggugurkan game |
| Cara bermain: **Wajib kooperatif** | `cara=wajib` | Wajib | Label mekanik persis `Cooperative Game`. `Semi-Cooperative Game` tidak dihitung |
| Cara bermain: **Lebih suka kooperatif** | `cara=lebih` | Preferensi | Skor +0,3 untuk kandidat berlabel `Cooperative Game` |
| Cara bermain: **Bebas** | `cara=bebas` (bawaan) | – | Tidak ada syarat tambahan |
| Suasana: **Bebas** | `suasana=bebas` (bawaan) | – | Tidak ada syarat tambahan |
| Suasana: **Ramai & santai** | `suasana=party` | Wajib | Kategori `Party Game` |
| Suasana: **Tebak & gertak** | `suasana=tebak` | Wajib | Kategori `Deduction` atau `Bluffing` |
| Suasana: **Keluarga & anak** | `suasana=keluarga` | Wajib | Kategori `Children's Game` |

### Pengurutan

`skor = bayes_average + 0,3 × [cara = lebih DAN kooperatif]`. Jika `bayes_average` kosong atau 0, skor dianggap kosong dan kandidat diletakkan di belakang. Urutan: skor menurun, lalu `bayes_average` menurun, lalu judul, lalu ID. Urutan ini deterministik sehingga tombol kembali selalu memulihkan urutan yang sama.

Bobot 0,3 dipilih dari simulasi. Untuk 4 pemain, usia 10, 45 menit, jumlah permainan kooperatif di 10 teratas:

| Konteks | Bebas | Bonus 0,2 | Bonus 0,3 | Bonus 0,5 | Bonus 1,0 | Wajib |
|---|---:|---:|---:|---:|---:|---:|
| Koleksi kafe | 4 | 5 | 5 | 7 | 10 | 10 |
| Katalog penuh | 3 | 5 | 5 | 6 | 10 | 10 |

Bonus 1,0 sudah sama dengan Wajib. Bonus 0,3 menghasilkan campuran yang jelas di kedua konteks.

Tampilkan jumlah kecocokan, catatan jumlah kandidat dengan data tidak lengkap, dan maksimal 10 kartu pertama. Alasan pada kartu dihasilkan dari data game dan jawaban aktual: kapasitas, usia, durasi, label kooperatif jika relevan, label suasana yang cocok, dan bonus preferensi jika diberikan. Jika kapasitas hanya punya satu batas, kartu hanya muncul saat jumlah pemain sama dengan batas itu, dan alasan menyebutnya, misalnya "Muat untuk 2 pemain (jumlah minimum; maksimum belum tersedia)".

### Sedang dipakai

- Setiap kartu punya tombol **Sedang dipakai** berupa tautan `GET /` dengan ID game ditambahkan ke parameter `dipakai`. Parameter lain tetap.
- Game di `dipakai` tidak muncul sebagai kartu, tidak dihitung sebagai kecocokan, tidak dihitung di catatan "mungkin cocok", dan tidak menjadi alternatif. Daftar terisi dari peringkat berikutnya.
- Di atas hasil tampil bilah "Disembunyikan karena sedang dipakai: …" dengan tautan **Batalkan** per game dan **Tampilkan semua**.
- Parameter `dipakai` ikut dibawa ke tautan detail dan tombol kembali.
- Validasi: bukan daftar angka atau lebih dari 50 ID menghasilkan status 400. ID yang tidak dikenal diabaikan dan dibuang dari tautan berikutnya.
- Jika ada kandidat yang lolos tetapi semuanya sedang dipakai, tampilkan "N permainan cocok tetapi sedang dipakai" dan tetap hitung saran pelonggaran tanpa game yang dipakai.

### Alternatif serupa

- Ditampilkan di halaman detail hanya jika parameter pencarian di URL valid, dengan judul "Kalau sedang dipakai, coba juga".
- Kemiripan: indeks Jaccard antara himpunan label (mekanik ∪ kategori) game yang dibuka dan kandidat.
- Kandidat: game di koleksi yang lolos semua syarat wajib pencarian, tidak sedang dipakai, bukan game yang dibuka, dan kemiripannya > 0.
- Urutan: kemiripan menurun, lalu `bayes_average` menurun, lalu judul, lalu ID. Tampilkan maksimal 3.
- Alasan: sampai 3 label yang sama, urut abjad, misalnya "sama-sama Action Points, Cooperative Game, Hand Management".
- Catatan dari simulasi: di koleksi kafe, alternatif Azul adalah varian Azul (Stained Glass of Sintra, Summer Pavilion). Ini wajar karena kafe memilikinya. Di katalog penuh, alternatif cenderung berupa varian atau game yang sangat jarang dimainkan, misalnya Kai-Zen dengan 31 penilai. Itu salah satu alasan koleksi kafe dijadikan konteks bawaan.

### Kritik: "Mirip ini, tetapi…"

- Ditampilkan di halaman detail di bawah alternatif serupa, hanya jika parameter pencarian di URL valid. Judul bagian: "Mirip {judul}, tetapi…".
- Arah kritik disimpan sebagai data di `knowledge.py`:

| Tombol | Parameter | Syarat kandidat terhadap game acuan | Tombol tersedia jika |
|---|---|---|---|
| Lebih singkat | `kritik=singkat` | Durasi maksimum efektif lebih kecil | Durasi game acuan diketahui |
| Untuk lebih banyak pemain | `kritik=pemain` | `maxplayers` lebih besar | `maxplayers` game acuan diketahui |
| Untuk anak lebih kecil | `kritik=usia` | `minage` lebih kecil dan > 0 | `minage` game acuan diketahui |
| Kooperatif | `kritik=koop` | Berlabel `Cooperative Game` | Game acuan tidak berlabel `Cooperative Game` |
| Lebih ringan (opsional) | `kritik=ringan` | Bobot komunitas lebih kecil dan > 0 | Kelompok memutuskan memakai bobot komunitas dan bobot game acuan > 0 |

- Kandidat sama dengan alternatif serupa (di koleksi, lolos semua syarat wajib pencarian, tidak sedang dipakai, bukan game acuan, kemiripan Jaccard > 0), ditambah syarat kritik. Jadi hasil kritik tetap memenuhi kebutuhan kelompok.
- Urutan sama dengan alternatif serupa. Tampilkan maksimal 3.
- Tombol berupa tautan `GET /game/<id>` dengan parameter pencarian yang sama ditambah `kritik`. Tombol hanya muncul jika kritik itu punya minimal 1 hasil. Hanya satu kritik aktif dalam satu waktu, dan tombol yang aktif ditandai.
- Alasan menyebut perbandingan dengan game acuan dan sampai 3 label yang sama, misalnya "Forbidden Island: 30 menit (Pandemic 45 menit), sama-sama Action Points, Cooperative Game, Hand Management".
- Tautan ke hasil kritik membuka detail game itu dengan parameter pencarian yang sama tanpa `kritik`, sehingga pengunjung bisa mengkritik lagi dari game baru. Ini siklus kritik (*critiquing cycle*) yang dibahas di literatur.
- Nilai `kritik` yang tidak dikenal diabaikan tanpa galat, sesuai aturan parameter di halaman detail. `kritik=ringan` juga diabaikan jika bobot komunitas tidak dipakai.
- Catatan dari simulasi (koleksi kafe, 4 pemain, usia 10, 45 menit, lebih suka): dari 10 game teratas, Lebih singkat dan Untuk anak lebih kecil punya hasil untuk 10 game, Untuk lebih banyak pemain 9, Kooperatif 5 (karena 5 game teratas sudah kooperatif), dan Lebih ringan 10.

### Penjelasan kecocokan per game

Bagian ini menjawab pertanyaan "kenapa game ini tidak muncul?".

- Halaman detail dengan parameter pencarian valid menampilkan bagian **Kecocokan dengan pencarianmu** untuk game apa pun, termasuk yang tidak muncul di hasil. Bagian ini menggantikan "aturan kecocokan yang terpenuhi" di versi brief sebelumnya.
- Setiap baris memuat syarat, nilai game, nilai pencarian, dan status tertulis (*Terpenuhi*, *Tidak terpenuhi*, atau *Belum diketahui*). Status tidak boleh hanya ditandai dengan ikon atau warna.
  - Koleksi kafe: ada atau tidak ada.
  - Jumlah pemain, usia, dan durasi: tiga keadaan, misalnya "Durasi 60–120 menit, waktu kalian 45 menit: Tidak terpenuhi".
  - Cara bermain: untuk Wajib, kooperatif atau tidak. Untuk Lebih suka, bonus +0,3 diberikan atau tidak (ini bukan syarat).
  - Suasana: label yang cocok, atau tidak ada label yang cocok.
  - Sedang dipakai: ditampilkan jika ID ada di `dipakai`.
- Kesimpulan satu kalimat di atas daftar. Pilih yang pertama berlaku:
  1. Tidak ada di koleksi: "Tidak ada di koleksi kafe."
  2. Ada syarat tidak terpenuhi: "Tidak muncul karena …", diikuti semua syarat yang tidak terpenuhi.
  3. Ada syarat belum diketahui: "Mungkin cocok, tetapi data … belum tersedia."
  4. ID ada di `dipakai`: "Cocok, tetapi ditandai sedang dipakai."
  5. Selain itu: "Cocok, peringkat ke-N dari M." N dan M dihitung dari urutan yang sama dengan halaman hasil.
- **Pencarian judul** (`GET /judul`): halaman hasil memuat kotak kecil "Kenapa game tertentu tidak muncul?" yang mengirim `q` beserta parameter pencarian saat ini.
  - Tampilkan maksimal 10 judul di koleksi yang memuat teks `q` tanpa membedakan huruf besar, urut `bayes_average` menurun, beserta tahun terbit untuk membedakan judul kembar.
  - Setiap judul menaut ke halaman detail dengan parameter pencarian jika parameternya valid. Jika tidak valid, tautan dibuat tanpa parameter.
  - `q` kurang dari 2 huruf menampilkan pesan agar mengetik minimal 2 huruf. Jika tidak ada yang cocok: "Tidak ada judul yang memuat '…' di koleksi kafe."
  - Tanpa koleksi, pencarian judul memakai seluruh katalog dan kata "koleksi kafe" diganti "katalog".

### Pelonggaran ketika hasil kosong

Jumlah pemain dan usia pemain termuda adalah fakta tentang kelompok. Sistem tidak menyarankan mengubahnya, tetapi tetap menyebutkannya dalam penjelasan syarat aktif. Hanya tiga syarat yang bisa ditawar:

| Syarat yang bisa ditawar | Aktif jika | Cara melonggarkan |
|---|---|---|
| Waktu | `menit` < 600 | Naikkan ke durasi maksimum efektif terkecil di antara game yang memenuhi semua syarat lain (koleksi, tidak dipakai, pemain, usia, cara, suasana) setelah pelonggaran lain dalam kombinasi yang sama diterapkan. Nilainya harus lebih besar dari `menit` dan paling banyak 600 (batas atas formulir). Game dengan durasi tidak diketahui tidak dihitung. Ini perubahan waktu terkecil yang cukup, misalnya 10 menit jika pengguna mengisi 5 |
| Cara bermain | `cara=wajib` | Ganti ke `cara=lebih` |
| Suasana | `suasana` selain `bebas` | Ganti ke `suasana=bebas` |

Sistem mencari **pelonggaran minimal**, yaitu kombinasi syarat terkecil yang perlu dilonggarkan agar ada hasil. Ini mengikuti pendekatan relaksasi query di literatur (McSherry, 2004; Jannach, 2009). Karena syarat yang bisa ditawar paling banyak tiga, semua kombinasinya (paling banyak 7) cukup dicoba satu per satu tanpa algoritma khusus:

1. Tentukan syarat yang bisa ditawar dan sedang aktif.
2. Coba kombinasinya, mulai dari satu syarat, lalu dua, lalu tiga. Lewati kombinasi yang memuat kombinasi lain yang sudah berhasil.
3. Kombinasi berhasil jika memberi minimal 1 hasil. Kombinasi yang berhasil dan tidak memuat kombinasi berhasil lain adalah pelonggaran minimal.
4. Tampilkan semua pelonggaran minimal, urut jumlah syarat yang dilonggarkan menaik, lalu waktu, cara bermain, suasana. Jumlahnya paling banyak 3.

- Setiap saran menampilkan jumlah hasilnya dan berupa tautan ke `GET /` dengan parameter yang dilonggarkan diganti. Parameter lain, termasuk `dipakai`, tetap. Contoh saran satu syarat: "Naikkan waktu ke 45 menit → 1 permainan". Contoh saran kombinasi: "Ubah ke Lebih suka kooperatif dan naikkan waktu ke 45 menit → 1 permainan".
- Saran tidak diterapkan otomatis. Syarat pengguna dipertahankan sampai mereka sendiri menggantinya.
- Halaman hasil kosong menampilkan satu kalimat penyebab, lalu saran jika ada. Kalimat penyebab hanya menyebut hal yang sudah diuji. Pilih yang pertama berlaku:
  1. Ada kandidat yang lolos tetapi semuanya ada di `dipakai`: "N permainan cocok tetapi sedang dipakai."
  2. Tidak ada pelonggaran yang berhasil, termasuk ketiganya sekaligus: "Belum ditemukan permainan di koleksi yang tersedia dan terkonfirmasi cocok untuk P pemain dengan usia termuda U tahun dalam batas 600 menit, termasuk setelah cara bermain dan suasana dilonggarkan." Tanpa koleksi, ganti "di koleksi" dengan "di katalog". Kalimat ini sengaja tidak mengklaim "berapa pun waktunya", karena pemeriksaan berhenti di 600 menit dan game berdurasi lebih panjang bisa saja cocok. Kata "tersedia" juga mencakup game yang hanya lolos setelah dilonggarkan tetapi sedang dipakai.
  3. Selain itu: "Belum ada permainan yang cocok dengan semua syarat."
- Jangan menyimpulkan jumlah pemain atau usia sebagai pembatas kecuali pada kondisi nomor 2.
- Halaman hasil kosong tetap menampilkan catatan jumlah kandidat dengan data tidak lengkap jika jumlahnya lebih dari 0.
- Catatan dari simulasi: di koleksi kafe, tanpa syarat suasana hasil tidak pernah kosong (0 dari 336 kombinasi pemain 2–8, usia 6–12, waktu 15–90 menit, cara Bebas/Wajib). Dengan suasana Ramai, Tebak, atau Keluarga, hasil kosong terjadi di 236 dari 1.008 kombinasi. Semuanya punya minimal satu pelonggaran satu syarat, dan 13 di antaranya juga punya pelonggaran kombinasi dua syarat. Contohnya 2 pemain, usia 6, 15 menit, wajib, tebak & gertak: "Ubah suasana ke Bebas → 3 permainan" dan "Ubah ke Lebih suka kooperatif dan naikkan waktu ke 20 menit → 1 permainan". Di 6 kombinasi, saran waktu persis lebih kecil daripada daftar langkah tetap di versi brief sebelumnya (42 menit untuk Mysterium, bukan 45). Di katalog penuh, mode Bebas tidak pernah kosong di 672 kombinasi uji, dan dengan suasana hasil kosong hanya terjadi di 4 dari 1.008 kombinasi. Saran yang hanya berupa kombinasi dan kalimat penyebab nomor 2 tidak muncul di grid ini, jadi keduanya diuji dengan katalog kecil.

## Halaman web

| Halaman | Isi dan perilaku |
|---|---|
| **Pencarian dan hasil** (`GET /`) | Kunjungan tanpa parameter menampilkan formulir tanpa hasil. Parameter query: `pemain`, `usia`, `menit`, `cara`, `suasana`, `dipakai`. `cara` dan `suasana` bernilai bawaan `bebas` jika tidak dikirim. Validasi di server: angka tidak valid, di luar rentang, pilihan tak dikenal, atau `dipakai` yang salah format menghasilkan status 400. Formulir dirender ulang dengan pesan bahasa Indonesia di dekat isian yang salah, nilai yang diketik tetap terisi, dan tidak ada hasil. Hasil menampilkan jumlah kecocokan, catatan "mungkin cocok", bilah game dipakai, dan kartu dengan tombol Sedang dipakai. Setiap kartu memiliki tautan detail berdasarkan ID yang membawa parameter pencarian yang valid |
| **Detail** (`GET /game/<int:id>`) | Thumbnail, judul, tahun, deskripsi, **rating `average` dari 10** beserta `users_rated` dengan label "data katalog BoardGameGeek, Januari 2022", kapasitas pemain, durasi, usia minimum, kategori, mekanik, desainer, penerbit, label rak kafe jika ada, dan tautan BoardGameGeek. Nilai hasil normalisasi diberi keterangan. Nilai hasil kurasi (jika ada) menyebut sumber dan tanggal aksesnya |
| **Kembali dan kondisi khusus** | Jika parameter pencarian di URL detail valid, tampilkan bagian *Kecocokan dengan pencarianmu*, alternatif serupa, tombol kritik, dan tombol **Kembali ke hasil** dengan parameter yang sama. Jika parameter tidak ada atau tidak valid, tampilkan informasi umum dan tombol **Cari permainan**, tanpa pesan galat. Game yang tidak ada di koleksi tetap bisa dibuka lewat tautan langsung, dengan keterangan "Tidak ada di koleksi kafe". Informasi opsional yang kosong tampil sebagai "Belum tersedia". ID yang tidak dikenal atau bukan angka menghasilkan halaman 404 dengan tautan kembali |
| **Cari judul** (`GET /judul`) | Daftar judul di koleksi yang memuat teks `q`, dengan tautan ke detail yang membawa parameter pencarian. Lihat *Penjelasan kecocokan per game* |
| **Tentang data** (bagian di kaki halaman atau halaman kecil) | Sumber katalog dan tanggalnya, sumber koleksi kafe dan tanggal ekspornya, jumlah judul koleksi yang belum ada di katalog 2022, dan atribusi BoardGameGeek |

- Tampilan ponsel: kartu satu kolom, area sentuh minimal 44 px, tidak ada gulir horizontal.
- Aksesibilitas: setiap isian punya `<label>`. Pesan galat dihubungkan dengan `aria-describedby`. Fokus terlihat jelas.

### Nama dan identitas

| Tempat | Isi |
|---|---|
| Nama | **Asobō**, dengan ō. Di nama repo, folder, dan URL ditulis `asobo` tanpa tanda diakritik |
| Header setiap halaman | Nama sebagai judul utama, aksara 遊ぼう kecil di sampingnya, lalu tagline dan baris konteks |
| Tagline | "Ratusan kotak di rak. Satu yang pas untuk mejamu." |
| Baris konteks | "Rekomendasi board game dari koleksi Board in the City" (tanpa koleksi: "Rekomendasi board game dari katalog BoardGameGeek") |
| `<title>` | Formulir dan hasil: "Asobō — Cari permainan". Detail: "{judul} — Asobō". Cari judul: "Cari judul — Asobō". 404: "Tidak ditemukan — Asobō" |
| *Tentang data* | Tambahkan "Asobō (遊ぼう) berarti 'ayo main' dalam bahasa Jepang." |
| Kaki halaman | "Proyek tugas kuliah. Tidak berafiliasi dengan Board in the City atau BoardGameGeek." |

- Bungkus aksara Jepang dengan `<span lang="ja">` supaya pembaca layar mengucapkannya dengan benar dan huruf tampil dengan fon yang sesuai. Halaman tetap `<html lang="id">`.
- Jangan membuat tema visual bernuansa Jepang (sakura, huruf kuas, ornamen). Nama cukup sebagai identitas. Tampilan tetap mengikuti brief: jelas, cepat dibaca di ponsel, dan fokus pada rekomendasi.
- Jangan memakai logo Board in the City atau BoardGameGeek. Nama keduanya hanya muncul sebagai sumber data dan atribusi.

## Pengujian dan contoh demonstrasi

`tests/fixtures/` berisi dua baris asli yang disalin dari kedua CSV katalog dengan kolom yang sama, sehingga `catalog.py` ikut teruji. Fixture koleksi berformat ekspor BGG berisi: 30549 dan 822 (`own = 1`, `standalone`), satu ID yang tidak ada di katalog, satu baris ekspansi, satu baris ganda, dan satu baris `own = 0`. Skenario utama memakai koleksi berisi kedua game atau tanpa koleksi, dan hasilnya harus sama. Aplikasi utama tetap memakai katalog penuh dan koleksi kafe.

| ID | Permainan | Pemain | Usia minimum | Durasi | `bayes_average` | `average` (penilai) | Label yang diuji |
|---:|---|---|---:|---|---:|---:|---|
| 30549 | Pandemic | 2–4 | 8 | 45 menit | 7,487 | 7,59 (108.975) | `Cooperative Game` |
| 822 | Carcassonne | 2–5 | 7 | 30–45 menit | 7,309 | 7,42 (108.738) | `Tile Placement` |

### Skenario utama

Semua skenario memakai usia termuda 10 tahun dan suasana Bebas.

| Skenario | Masukan atau tindakan | Hasil yang diharapkan |
|---|---|---|
| Kooperatif wajib | 4 pemain, 45 menit, wajib | Hanya Pandemic |
| Kooperatif diutamakan | 4 pemain, 45 menit, lebih suka | Pandemic (skor 7,787) pertama, lalu Carcassonne (7,309) |
| Kapasitas berubah | 5 pemain, 45 menit, lebih suka | Hanya Carcassonne |
| Waktu terlalu singkat | 5 pemain, 30 menit, bebas | Hasil kosong. Satu saran: "Naikkan waktu ke 45 menit → 1 permainan". Tidak ada saran mengubah jumlah pemain atau usia |
| Sedang dipakai | Skenario kedua, lalu tandai Pandemic | Hanya Carcassonne. Bilah menyebut Pandemic dengan tautan Batalkan. URL memuat `dipakai=30549` |
| Detail dan kembali | Klik Pandemic dari hasil skenario kedua | ID 30549, deskripsi terisi, rating 7,59/10 dari 108.975 penilai, tautan kembali memulihkan isian dan urutan |
| Aset atau metadata kosong | Salinan entri dengan thumbnail dan rating kosong | Detail tetap terbuka, muncul gambar pengganti dan "Belum tersedia" untuk rating |

### Uji tambahan

| Uji | Harapan |
|---|---|
| Usia di bawah minimum | Usia 7: Pandemic (8+) tidak lolos, Carcassonne (7+) lolos |
| Batas pemain inklusif | Carcassonne lolos untuk 2 dan 5 pemain, tidak lolos untuk 6 |
| `maxplaytime` 0 | Tidak lolos walaupun waktu 600 menit |
| `minage` 0 | Tidak lolos untuk usia berapa pun |
| Satu batas pemain | `minplayers` 2, `maxplayers` 0: lolos untuk 2 pemain, tidak lolos untuk 1, untuk 3 tidak ada kartu tetapi dihitung "mungkin cocok". Tampil "minimal 2 pemain (maksimum belum tersedia)". `minplayers` 0, `maxplayers` 4: lolos untuk 4, tidak lolos untuk 5, "mungkin cocok" untuk 2 |
| Durasi terbalik | `minplaytime` 45, `maxplaytime` 30: tidak lolos untuk 30 menit, lolos untuk 45, tampil "45 menit" |
| Durasi minimum saja | `minplaytime` 20, `maxplaytime` 0: untuk 600 menit tidak ada kartu tetapi dihitung "mungkin cocok". Untuk 15 menit tidak lolos dan tidak dihitung. Tampil "minimal 20 menit (maksimum belum tersedia)" |
| Catatan data tidak lengkap | Katalog kecil ditambah satu entri buatan dengan `minage` 0 yang memenuhi syarat lain, masukan skenario kedua: kartu tetap 2, catatan menyebut 1 permainan |
| Tanpa saran, pembatas pemain atau usia | Katalog kecil, 7 pemain, 45 menit, bebas: hasil kosong. Satu-satunya syarat yang bisa ditawar adalah waktu, dan sampai 600 menit tetap kosong. Tidak ada saran, dan tampil kalimat penyebab nomor 2 yang menyebut 7 pemain dan usia 10 tahun |
| Pelonggaran kombinasi dua syarat | Katalog kecil, 5 pemain, 30 menit, wajib: tidak ada pelonggaran satu syarat yang berhasil (waktu dengan wajib tidak punya kandidat, lebih suka dengan 30 menit → 0). Satu saran: "Ubah ke Lebih suka kooperatif dan naikkan waktu ke 45 menit → 1 permainan". Kalimat penyebab nomor 3, tidak menyebut jumlah pemain atau usia |
| Pelonggaran kombinasi tiga syarat | Katalog kecil, 5 pemain, 30 menit, wajib, tebak & gertak: tidak ada kombinasi satu atau dua syarat yang berhasil. Satu saran: "Ubah ke Lebih suka kooperatif, ubah suasana ke Bebas, dan naikkan waktu ke 45 menit → 1 permainan" |
| Minimalitas pelonggaran | Katalog kecil, 4 pemain, 30 menit, wajib, tebak & gertak: satu saran, "Ubah suasana ke Bebas dan naikkan waktu ke 45 menit → 1 permainan" (Pandemic). Kombinasi tiga syarat tidak ditampilkan karena memuat kombinasi yang sudah berhasil |
| Saran waktu persis | Katalog kecil ditambah entri buatan berdurasi 10 menit yang memenuhi syarat lain, `menit=5`: saran "Naikkan waktu ke 10 menit → 1 permainan", bukan 15 atau 45. Katalog berisi satu entri buatan berdurasi 360 menit, `menit=300`: saran 360 menit. Katalog berisi satu entri berdurasi 700 menit: tidak ada saran waktu, dan tampil kalimat penyebab nomor 2 |
| Semi-kooperatif | Entri yang hanya berlabel `Semi-Cooperative Game` tidak lolos mode Wajib |
| Utilitas | Mode Lebih suka: non-kooperatif 7,9 di atas kooperatif 7,5 (7,9 > 7,8). Kooperatif 7,7 di atas non-kooperatif 7,9 (8,0 > 7,9) |
| Suasana | Entri berkategori `Bluffing` lolos `suasana=tebak`. Entri tanpa `Deduction` dan `Bluffing` tidak lolos |
| Pembacaan koleksi | Dari fixture koleksi: 2 ID terpakai, baris ekspansi dan `own = 0` diabaikan, baris ganda digabung dengan jumlah salinan 2, 1 ID dicatat sebagai tidak ada di katalog tanpa membuat aplikasi gagal |
| Filter koleksi | Koleksi yang hanya berisi 822, masukan skenario kedua: hanya Carcassonne |
| Semua kandidat dipakai | Skenario pertama dengan `dipakai=30549`: hasil kosong, pesan "1 permainan cocok tetapi sedang dipakai", saran "Ubah ke Lebih suka kooperatif → 1 permainan" |
| Validasi `dipakai` | `dipakai=abc` dan daftar 51 ID menghasilkan 400. `dipakai=999999999` diabaikan dan hasil sama dengan tanpa `dipakai` |
| Alternatif | Detail Pandemic dengan masukan skenario kedua: tidak ada alternatif karena kemiripan dengan Carcassonne 0. Dengan entri buatan berlabel `Cooperative Game` dan `Hand Management` yang memenuhi syarat skenario kedua: entri itu muncul dengan alasan "sama-sama Cooperative Game, Hand Management". Jika entri itu ada di `dipakai`, alternatif hilang |
| Kritik Lebih singkat | Katalog: Pandemic ditambah entri buatan A (`Cooperative Game`, `Hand Management`, 2–4 pemain, 8+, 30 menit) dan B (label dan kapasitas sama, 45 menit). Detail Pandemic dengan masukan skenario kedua dan `kritik=singkat`: hanya A, dengan alasan "30 menit (Pandemic 45 menit), sama-sama Cooperative Game, Hand Management". Tanpa `kritik`, alternatif berisi A dan B |
| Ketersediaan tombol kritik | Detail Pandemic: tombol Kooperatif tidak muncul karena Pandemic sudah kooperatif. Jika A ada di `dipakai`, tombol Lebih singkat tidak muncul. Tanpa bobot komunitas, tombol Lebih ringan tidak muncul dan `kritik=ringan` diabaikan |
| Kritik tidak valid dan siklus kritik | `kritik=xyz` menghasilkan status 200 tanpa bagian hasil kritik. Tautan ke A dari hasil kritik membawa parameter pencarian tanpa `kritik` |
| Penjelasan per game | Katalog kecil, masukan "Kapasitas berubah" (5 pemain, 45 menit, lebih suka). Detail Pandemic: "Tidak muncul karena jumlah pemain …" yang menyebut 2–4 pemain dan 5 pemain. Detail Carcassonne: "Cocok, peringkat ke-1 dari 1". Dengan `dipakai=822`: "Cocok, tetapi ditandai sedang dipakai". Entri buatan dengan `minage` 0 yang memenuhi syarat lain: "Mungkin cocok, tetapi data usia belum tersedia". Dengan koleksi yang hanya berisi 822, detail Pandemic: "Tidak ada di koleksi kafe" |
| Pencarian judul | Katalog kecil: `q=pan` menampilkan Pandemic dengan tautan yang membawa parameter pencarian. `q=CARC` menampilkan Carcassonne. `q=p` menampilkan pesan minimal 2 huruf. `q=zzz` menampilkan pesan tidak ada judul. Parameter pencarian tidak valid menghasilkan tautan tanpa parameter |
| Detail tanpa parameter | Tidak ada tombol Kembali ke hasil, alternatif, tombol kritik, atau bagian Kecocokan dengan pencarianmu. Ada tombol Cari permainan |
| Mekanik `NA` | Menjadi daftar kosong, tanpa galat |
| Deskripsi escape ganda | `&amp;#10;` menjadi baris baru, `Cook &amp;amp; Son` menjadi `Cook & Son` |
| ID ganda di katalog | `catalog.py` melempar `ValueError` |
| Tahun | -2200 tampil "2200 SM", 0 tampil "Belum tersedia" |
| Validasi | `pemain=abc`, `pemain=0`, `usia=150`, `cara=xyz` menghasilkan status 400 dengan pesan dan nilai tetap terisi |
| ID detail salah | `/game/999999999` dan `/game/abc` menghasilkan 404 |
| Identitas | Setiap halaman memuat nama Asobō, tagline, dan catatan tidak berafiliasi di kaki halaman. 遊ぼう berada di dalam elemen dengan `lang="ja"`. `<title>` halaman detail Pandemic adalah "Pandemic — Asobō" |
| Data belum diunduh | `create_app()` tanpa `data/` memberi pesan yang menyuruh menjalankan skrip unduh |
| Kurasi (jika dikerjakan) | Nilai dari `kurasi.csv` dipakai dan diberi keterangan sumber. ID yang tidak ada di katalog membuat aplikasi gagal saat mulai |

### Verifikasi manual dengan data penuh

Bandingkan hasil aplikasi dengan simulasi awal berikut, lalu catat hasil aktualnya di README.

**Koleksi kafe (konfigurasi bawaan):**

| Masukan | Simulasi awal |
|---|---|
| 4 pemain, 10 th, 45 menit, lebih suka, suasana bebas | 303 cocok, ditambah 9 yang mungkin cocok. 10 teratas: The Crew: The Quest for Planet Nine, Pandemic, Just One, Azul, The Quacks of Quedlinburg, 7 Wonders, The Crew: Mission Deep Sea, Mysterium, Welcome To..., Azul: Summer Pavilion (5 kooperatif) |
| Sama, tetapi cara Bebas | 4 kooperatif di 10 teratas |
| Sama, tetapi cara Wajib | 32 cocok |
| Masukan pertama, lalu 5 teratas ditandai dipakai | 10 teratas baru: 7 Wonders, The Crew: Mission Deep Sea, Mysterium, Welcome To..., Azul: Summer Pavilion, Flash Point: Fire Rescue, Splendor, Cascadia, Carcassonne, Santorini. Tersisa 298 |
| Detail Pandemic dari masukan pertama | Alternatif: Forbidden Island, Ghosts Love Candy, Kim-Joy's Magic Bakery |
| Detail Pandemic, Forbidden Island ditandai dipakai | Alternatif: Ghosts Love Candy, Kim-Joy's Magic Bakery, Forbidden Desert |
| Detail Pandemic dari masukan pertama, kritik Lebih singkat | Forbidden Island, Kim-Joy's Magic Bakery, Norsaga (semuanya 30 menit) |
| Detail Pandemic dari masukan pertama, kritik Untuk lebih banyak pemain | Ghosts Love Candy (6 pemain), Kim-Joy's Magic Bakery (5), Forbidden Desert (5) |
| Detail Just One dari masukan pertama, kritik Untuk lebih banyak pemain | Word Slam Family, Concept, Gorilla Marketing |
| Detail Pandemic, kritik Lebih ringan (hanya jika bobot komunitas dipakai) | Forbidden Island, Ghosts Love Candy, Kim-Joy's Magic Bakery |
| Cari judul "catan" dari masukan pertama | Catan, Catan Card Game, Star Trek: Catan, A Game of Thrones: Catan – Brotherhood of the Watch (urutan mengikuti `bayes_average`). Detail Catan: "Tidak muncul karena durasi 60–120 menit …" |
| Detail Codenames dari masukan pertama | "Tidak muncul karena usia minimum 14 tahun …" (pemain termuda 10 tahun) |
| Detail Dixit dari masukan pertama | "Cocok, peringkat ke-29 dari 303" |
| 6 pemain, 10 th, 30 menit, wajib, keluarga & anak | 0 cocok. Saran: lebih suka → 13, suasana bebas → 7. Tidak ada saran waktu |
| 2 pemain, 6 th, 15 menit, wajib, tebak & gertak | 0 cocok. Saran: suasana bebas → 3, lalu kombinasi lebih suka + waktu 20 menit → 1. Tidak ada kombinasi yang memuat suasana bebas |
| 4 pemain, 10 th, 30 menit, wajib, tebak & gertak | 2 cocok: Hanabi dan Shadows over Camelot: The Card Game |
| Sama, keduanya ditandai dipakai | 0 cocok, "2 permainan cocok tetapi sedang dipakai". Saran: waktu 42 menit → 1 (Mysterium), lebih suka → 30, suasana bebas → 21 |

**Katalog penuh (koleksi `None`):**

| Masukan | Simulasi awal |
|---|---|
| 4 pemain, 10 th, 45 menit, lebih suka, suasana bebas | 7.025 cocok, ditambah 679 yang mungkin cocok. 10 teratas: The Crew: The Quest for Planet Nine, Pandemic, Pandemic: Iberia, Just One, Azul, The Quacks of Quedlinburg, Crokinole, 7 Wonders, The Crew: Mission Deep Sea, Cartographers (5 kooperatif) |
| Sama, tetapi cara Bebas | 3 kooperatif di 10 teratas |
| Sama, tetapi cara Wajib | 402 cocok, 10 kooperatif |
| 5 pemain, 6 th, 15 menit, wajib, tebak & gertak | 0 cocok, 2 mungkin cocok. Saran: waktu 20 menit → 1, lebih suka → 15, suasana bebas → 23 |

Screenshot untuk laporan:
1. Formulir beserta hasil rekomendasi dari koleksi kafe.
2. Perubahan hasil setelah satu masukan diganti. Mengganti cara dari Bebas ke Lebih suka cocok untuk ini karena urutannya berubah jelas.
3. Hasil setelah beberapa game ditandai sedang dipakai.
4. Halaman detail beserta alternatif serupa dan hasil satu kritik.
5. Hasil kosong beserta saran pelonggaran.
6. Tampilan ponsel.
7. Penjelasan kenapa sebuah game tidak muncul, misalnya Catan.

## Keputusan yang masih terbuka untuk kelompok

- Nama kelompok dan anggota untuk laporan.
- Tempat repo (nama yang disarankan: `asobo`) dan cara dosen mengaksesnya (privat dengan dosen sebagai kolaborator, atau publik) sesuai ketentuan LMS.
- Apakah `data/` ikut di-commit. Bawaan brief ini: tidak, karena data diunduh dan diverifikasi checksum. Commit jika demo mungkin dijalankan tanpa internet. Ukurannya 34 MB, masih di bawah batas GitHub 100 MB per file.
- Versi Python di laptop yang dipakai saat presentasi.
- Apakah kurasi manual dikerjakan. Bawaan brief ini: tidak. Jika ya, batasi 10–30 game dan mulai dari BattleTech (maks. 4 pemain menurut BGG, dicek 6 Desember 2026).
- Apakah data komunitas dari ekspor kafe dipakai, misalnya bobot kompleksitas untuk aturan "pengalaman kelompok: pemula atau berpengalaman". Bawaan brief ini: tidak. Jika ya, beri label "data komunitas BGG, Desember 2026" dan perlakukan sebagai lapis pengetahuan terpisah dari katalog 2022. Bobot ini juga mengaktifkan kritik Lebih ringan, yang paling relevan bagi pengunjung kafe. Bobot terisi untuk 762 dari 763 game koleksi yang ada di katalog.
- Apakah mencari koleksi kafe lokal Indonesia (misalnya The Maple atau Dots di Bandung, Table Toys di Surabaya) untuk menggantikan atau melengkapi Board in the City.
- Apakah rubrik dosen menuntut konteks pembelian produk. Jika ya, framing kafe perlu dicek ulang.
- Apakah kelompok melakukan uji pengguna kecil, misalnya 5–10 orang mencoba aplikasi lalu mengisi pertanyaan pilihan dari ResQue (Pu, Chen & Hu, 2011). Bawaan brief ini: tidak. Jika ya, bab evaluasi di laporan menjadi lebih kuat karena validasi saat ini hanya tes skenario dan tingkat kecocokan dengan label rak kafe.

## Instruksi untuk agent yang melanjutkan

1. Pastikan `koleksi/boardinthecity_collection_2026-12-06.csv` ikut diterima bersama brief ini dan SHA-256-nya sama dengan tabel *Koleksi kafe*. Angka verifikasi khusus kafe bergantung pada file persis ini. Jika file belum ada, tetap mulai dari aturan dan tes dengan katalog kecil, lalu minta file tersebut sebelum verifikasi manual. Siapkan venv, `requirements.txt`, git, dan `.gitignore`.
2. Buat `scripts/download_data.py` dengan verifikasi checksum, lalu `catalog.py` (termasuk normalisasi durasi terbalik dan tiga keadaan per syarat dengan batas sebagian) dan `koleksi.py` beserta tesnya memakai fixture.
3. Tulis `knowledge.py` dan tes dari tabel skenario, lalu implementasikan `recommender.py` (syarat wajib, koleksi, game dipakai, skor utilitas, alasan, pelonggaran, alternatif, penjelasan per game) sampai tes lolos.
4. Buat `app.py` dengan `create_app`, template, CSS, gambar pengganti, bagian *Kecocokan dengan pencarianmu*, rute `/judul`, bagian *Tentang data*, dan halaman 404. Alur demo inti: isi kebutuhan kelompok → buka game yang cocok → cari Catan untuk melihat alasan gugur → tunjukkan saran saat hasil kosong.
5. Setelah alur demo inti berjalan dan lolos tes, tambahkan kritik "Mirip ini, tetapi…" beserta tesnya. Kritik Lebih ringan dikerjakan hanya jika kelompok memutuskan memakai bobot komunitas.
6. Jalankan `python -m pytest`. Jalankan web dengan katalog penuh dan koleksi kafe, cocokkan dengan tabel verifikasi manual, coba tombol Sedang dipakai, buka detail, alternatif, dan kritik, cari judul yang tidak muncul, periksa tombol kembali dan tampilan ponsel, lalu ambil screenshot.
7. Tulis `README.md` untuk dosen dengan judul "Asobō" dan tagline-nya: langkah penyiapan, hasil uji aktual (keluaran `pytest` dan verifikasi manual), screenshot, serta atribusi sumber data (TidyTuesday, BoardGameGeek, dan koleksi Board in the City). Brief ini tetap di `docs/brief.md`.
8. Siapkan laporan PDF berjudul *Asobō: Sistem Rekomendasi Board Game Berbasis Pengetahuan untuk Pengunjung Kafe*, berisi nama kelompok dan anggota, studi kasus kafe dan penggunanya, sumber data, pra-pemrosesan data (normalisasi, keputusan tidak mengimputasi, dan uji sampel ke BGG sebagai contoh akuisisi pengetahuan), representasi pengetahuan (enam lapis di atas), dasar literatur beserta keputusan desain kelompok (tabel *Dasar literatur*), tabel aturan, tingkat kecocokan aturan dengan label rak kafe (bukan akurasi rekomendasi), alur interaksi termasuk kritik dan penjelasan per game, screenshot input dan keluaran, serta hasil uji. Sertakan tautan source code yang dapat diakses akun dosen. Satu anggota mengunggah PDF. Tenggat 17 Desember 2026 pukul 23.59, presentasi 18 Desember 2026.
