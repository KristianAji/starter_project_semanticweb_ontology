# Aplikasi Web Semantik — Ontologi Domain Musik

Aplikasi web semantik berbasis **Flask**, **RDFLib**, **OWL-RL**, dan **Protégé** untuk mengeksplorasi **Knowledge Graph Domain Musik** dengan dukungan penalaran otomatis **OWL 2 RL**, kueri **SPARQL** berparameter (`prepareQuery` + `initBindings`), pemeriksaan kualitas data, serta fitur tambahan **JSON-LD (`schema.org`)**, **API JSON**, dan **Visualisasi Graf Interaktif**.

Proyek ini dikembangkan dari starter project [`starter_project_semanticweb_ontology`](https://github.com/dirkoruindungan/starter_project_semanticweb_ontology) oleh **Dirko G. S. Ruindungan, S.T., M.Eng.** (Mata Kuliah Semantic Web, S1 Teknik Informatika, Universitas Sam Ratulangi, 2026).

---

## Anggota Kelompok & Pembagian Peran

| Nama | NIM | Akun GitHub | Peran |
| :--- | :--- | :--- | :--- |
| **Kristian Aji Suseno** | 240211060070 | `Kristian` | Ketua / Integrator & Pengembang Web (`app.py`, `data/Musik.owl`, integrasi PR, `README.md`) |
| **Gretchen Makarewa** | 240211060039 | `gretchen` | Ontology Engineer & SPARQL / Data (`docs/diagram_kelas.svg`, `docs/ontograf_protege.png`, `docs/pertanyaan_kompetensi.md`) |
| **Sofi Tulangow** | 240211060009 | `sofi` | Dokumentasi & QA (`templates/`, `static/img/hero.jpg`, `docs/hasil_uji.md`, `docs/screenshots/`, `docs/Laporan Semantic.pdf`) |

---

## Video Demo

- **Tautan Video Demo (maks. 5 menit):** `[Lengkapi tautan YouTube / Google Drive di sini]`

---

## Ringkasan Ontologi (`data/Musik.owl`)

- **Namespace:** `http://www.semanticweb.org/kelompok/ontologies/2026/Musik#`
- **Format:** RDF/XML (hasil Protégé)
- **Statistik Graf:**
  - `raw_graph` (fakta eksplisit): **1.569 triple**
  - `inferred_graph` (setelah `owlrl.OWLRL_Semantics`, di-cache saat startup): **4.840 triple**
- **Komponen:**
  - **16 Kelas** (hierarki 3 tingkat: `AktorMusik` → `Musisi` (`PenyanyiSolo`, `GrupMusik`), `Pendengar`; `KaryaMusik` → `AlbumMusik`, `Lagu` (`Balada`, `DancePop`, `Pop`, `PopKlasik`, `PopRock`, `RnB`, `Rock`); serta `Playlist`)
  - **9 Object Property** (seluruhnya memiliki `rdfs:domain` dan `rdfs:range`)
  - **5 Datatype Property** (`Nama`, `Artis`, `Album`, `Tahun_Rilis`, `Negara_Asal`)
  - **257 Individu** (`98` lagu, `67` musisi, `86` album musik, `3` playlist, `3` pendengar)
- **Aksioma Inferensi:** `rdfs:subClassOf`, `owl:TransitiveProperty` (`terinspirasiDari`), `owl:inverseOf` (`dinyanyikanOleh` ↔ `menyanyikan`, `hasLagu` ↔ `terdapatDiPlaylist`, `hasPlaylist` ↔ `dimilikiOleh`, `termasukDalamAlbum` ↔ `memilikiLagu`), dan `owl:AllDisjointClasses`.

![Diagram Kelas Musik](docs/diagram_kelas.svg)

---

## Struktur Folder

```text
.
├── app.py                      # Backend Flask, caching raw_graph & inferred_graph, route & SPARQL
├── demo_inference.py           # Skrip demonstrasi inferensi OWL-RL di terminal
├── requirements.txt            # Dependensi Python (Flask, rdflib, owlrl)
├── data/
│   └── Musik.owl               # File ontologi domain Musik (RDF/XML)
├── docs/
│   ├── Laporan Semantic.pdf    # Laporan lengkap proyek (10 halaman)
│   ├── diagram_kelas.svg       # Diagram kelas terstruktur
│   ├── ontograf_protege.png    # Visualisasi OntoGraf dari Protégé
│   ├── pertanyaan_kompetensi.md# Daftar pertanyaan kompetensi, SPARQL, & kualitas data
│   ├── hasil_uji.md            # Daftar hasil uji QA seluruh route
│   └── screenshots/            # Kumpulan screenshot fitur aplikasi
├── static/
│   ├── style.css               # Stylesheet aplikasi
│   └── img/hero.jpg            # Aset gambar halaman utama
└── templates/                  # Template HTML Jinja2 (mewarisi base.html)
```

---

## Cara Menjalankan

1. **Clone repositori** dan masuk ke folder proyek:
   ```bash
   git clone https://github.com/KristianAji/starter_project_semanticweb_ontology.git
   cd starter_project_semanticweb_ontology
   ```
2. **Buat dan aktifkan virtual environment** *(opsional tapi disarankan)*:
   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   ```
3. **Install dependensi:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Jalankan aplikasi Flask:**
   ```bash
   python app.py
   ```
5. **Buka di browser:** `http://127.0.0.1:5000`

---

## Daftar Fitur & Route

| Route | Fitur | Penjelasan Teknis |
| :--- | :--- | :--- |
| `/` | Beranda & Hierarki Kelas | Dropdown dinamis dari `inferred_graph`, statistik triple (`1.569` vs `4.840`), dan tabel hierarki 16 kelas. |
| `/genre` | Filter Genre & Tahun Rilis | Pencarian lagu per subgenre maupun kelas induk `Musik:Lagu` (`rdfs:subClassOf`) + `FILTER (?tahunRilis <= ?maxTahun)`. |
| `/musisi` | Profil Musisi & **JSON-LD `schema.org`** | Daftar lagu via `owl:inverseOf` (`menyanyikan`), rantai inspirasi via `owl:TransitiveProperty` (`terinspirasiDari`), serta blok `application/ld+json` (`Person`/`MusicGroup`). |
| `/playlist` | Penelusuran Playlist Dua Arah | Menelusuri `Pendengar → Playlist → Lagu` sekaligus arah balik `Lagu → Playlist → Pendengar` via `owl:inverseOf` ganda. |
| `/statistik` | Statistik Agregasi & Kualitas Data | Agregasi `COUNT` + `GROUP BY` (musisi per negara & lagu per genre) serta 2 kueri pemeriksaan kualitas data (`0` anomali, `0` lagu tanpa playlist). |
| `/perbandingan-reasoning` | Perbandingan Tanpa vs Dengan Reasoning | Membandingkan hasil `raw_graph` vs `inferred_graph` pada 4 kasus (`Q2`: `0 → 43`, `Q3`: `0 → 5`, `Q4`: `1 → 2`, `Q5`: `0 → 99`) beserta aksioma penyebabnya. |
| `/graf` | **Visualisasi Graf Interaktif** | Graf entitas & relasi di browser menggunakan `vis-network`, membedakan fakta eksplisit (biru solid) dan hasil inferensi OWL 2 RL (merah putus-putus). |
| `/api/lagu` | **API JSON** | Endpoint REST JSON yang mengembalikan daftar lagu dari `inferred_graph` (mendukung filter `?genre=`). |

### Contoh Request API JSON (`/api/lagu`)
```bash
# Ambil seluruh daftar lagu (98 lagu)
curl http://127.0.0.1:5000/api/lagu

# Filter lagu berdasarkan genre tertentu (mis. Pop, Rock, Balada, RnB)
curl "http://127.0.0.1:5000/api/lagu?genre=Pop"
```

---

## Dokumentasi & Screenshot

Dokumentasi lengkap tersedia di folder `docs/`:
- [Laporan Proyek (PDF)](docs/Laporan%20Semantic.pdf)
- [Pertanyaan Kompetensi, SPARQL, & Kualitas Data](docs/pertanyaan_kompetensi.md)
- [Daftar Hasil Uji QA](docs/hasil_uji.md)

### Cuplikan Tampilan Aplikasi

| Beranda & Hierarki Kelas (`/`) | Filter Genre & Tahun (`/genre`) |
| :---: | :---: |
| ![Beranda](docs/screenshots/01c_beranda_hierarki.png) | ![Genre](docs/screenshots/02_genre.png) |

| Profil Musisi (`/musisi`) | JSON-LD `schema.org` (`/musisi`) |
| :---: | :---: |
| ![Musisi](docs/screenshots/03a_daftar_lagu.png) | ![JSON-LD](docs/screenshots/03b_JSON-LD.png) |

| Penelusuran Playlist (`/playlist`) | Statistik & Kualitas Data (`/statistik`) |
| :---: | :---: |
| ![Playlist](docs/screenshots/04_playlist.png) | ![Statistik](docs/screenshots/05_statistik_qc.png) |

| Perbandingan Reasoning (`/perbandingan-reasoning`) | Visualisasi Graf (`/graf`) |
| :---: | :---: |
| ![Perbandingan Q2](docs/screenshots/06a_perbandingan_reasoning_Q2.png) | ![Graf](docs/screenshots/08_graf_visualisasi.png) |

| API JSON (`/api/lagu`) |
| :---: |
| ![API JSON](docs/screenshots/07_api_lagu.png) |

---

## Sumber & Penggunaan Alat Bantu AI
- **Kerangka Awal:** `starter_project_semanticweb_ontology` oleh Dirko G. S. Ruindungan, S.T., M.Eng. (UNSRAT).
- **Referensi:** W3C OWL 2 RL, W3C SPARQL 1.1, RDFLib, OWL-RL, Schema.org, dan `vis-network`.
- **Penggunaan AI:** Proyek ini menggunakan asisten AI pemrograman sebagai alat bantu peninjauan struktur ontologi `Musik.owl`, penyempurnaan template HTML/CSS, validasi JSON-LD `schema.org`, dan penyusunan dokumentasi; seluruh desain, pengujian, dan validasi akhir dilakukan oleh anggota kelompok.
