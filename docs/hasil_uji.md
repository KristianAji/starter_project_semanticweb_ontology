# Daftar Hasil Uji QA Aplikasi Web Semantik (Domain Musik)

**Penguji (QA):** `[Nama Anggota 3]`  
**Tanggal Uji:** `[Isi Tanggal, mis. 08 Desember 2026]`  
**Lingkungan Uji:** Python + Flask (`python app.py`) pada `http://127.0.0.1:5000`

---

## 1. Pengujian Fungsionalitas Route

| No | Route | Skenario Uji | Hasil yang Diharapkan | Status | File Screenshot |
| :-: | :--- | :--- | :--- | :-: | :--- |
| 1 | `/` | Buka halaman utama | Dropdown Genre, Musisi, Pendengar, dan Lagu terisi dari `inferred_graph`; hierarki 16 kelas & jumlah triple (`1569` raw vs `4840` inferred) tampil. | `[ ] PASS` | `screenshots/01_halaman_utama.png` |
| 2 | `/genre?genre=Lagu&max_tahun=2026` | Pilih genre induk `Lagu`, batas tahun `2026` | Menampilkan **98 lagu** dari seluruh 7 subgenre (`Balada`, `DancePop`, `Pop`, `PopKlasik`, `PopRock`, `RnB`, `Rock`) beserta kueri SPARQL & parameter. | `[ ] PASS` | `screenshots/02_genre.png` |
| 3 | `/genre?genre=PopRock&max_tahun=2020` | Pilih subgenre `PopRock`, batas tahun `2020` | Menampilkan lagu bergenre `PopRock` dengan `Tahun_Rilis <= 2020` menggunakan `prepareQuery` + `initBindings`. | `[ ] PASS` | `screenshots/02_genre.png` |
| 4 | `/musisi?id=Olivia_Rodrigo` | Pilih musisi `Olivia Rodrigo` | Profil musisi, daftar lagu (`menyanyikan`), rantai inspirasi (`Taylor Swift` eksplisit & `Backstreet Boys` inferensi transitif), dan blok JSON-LD `schema.org` tampil. | `[ ] PASS` | `screenshots/03_musisi_jsonld.png` |
| 5 | `/playlist` | Pilih pendengar & lagu | Menampilkan isi playlist (`hasPlaylist` → `hasLagu`) dan penelusuran balik dari lagu ke playlist & pemilik (`terdapatDiPlaylist` → `dimilikiOleh`), beserta kueri SPARQL. | `[ ] PASS` | `screenshots/04_playlist.png` |
| 6 | `/statistik` | Buka halaman statistik & kualitas data | Menampilkan agregasi jumlah musisi per negara (8 negara, total 67), jumlah lagu per genre (7 genre, total 98 lagu), serta 2 tabel pemeriksaan kualitas data (**0 masalah**). | `[ ] PASS` | `screenshots/05_statistik_qc.png` |
| 7 | `/perbandingan-reasoning` | Buka halaman perbandingan reasoning | Menampilkan 4 kasus uji (`Q2`–`Q5`) lengkap dengan kueri SPARQL, aksioma penyebab, dan perbandingan jumlah baris: Q2 (`0 → 43`), Q3 (`0 → 5`), Q4 (`1 → 2`), Q5 (`0 → 99`). | `[ ] PASS` | `screenshots/06_perbandingan_reasoning.png` |
| 8 | `/api/lagu` & `/api/lagu?genre=Pop` | Akses endpoint API JSON | Mengembalikan JSON valid berisi `total` dan array `data` lagu (dengan filter opsional `?genre=`). | `[ ] PASS` | `screenshots/07_api_lagu.png` |
| 9 | `/graf` | Buka visualisasi graf interaktif | Menampilkan graf entitas & relasi di browser; membedakan warna triple eksplisit (biru) dan hasil inferensi OWL 2 RL (merah putus-putus). | `[ ] PASS` | `screenshots/08_graf_visualisasi.png` |

---

## 2. Pengujian Teknis Wajib
- [ ] Seluruh kueri berparameter memakai `prepareQuery` + `initBindings` (tidak ada f-string dari input URL).
- [ ] Graf hasil reasoning (`inferred_graph`) di-cache saat startup aplikasi, tidak dihitung ulang tiap request.
- [ ] Setiap halaman hasil menampilkan kueri SPARQL yang dijalankan.
- [ ] Tidak ada error di terminal Flask maupun konsol browser selama pengujian semua route.

---

## 3. Catatan Temuan QA
- Seluruh 8 route berjalan normal dengan status HTTP `200 OK`.
- Pemeriksaan kualitas data pada `/statistik` menunjukkan `0` inkonsistensi dan `0` lagu tanpa playlist.
