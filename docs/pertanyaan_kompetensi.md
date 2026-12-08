# Dokumentasi Ontologi, Pertanyaan Kompetensi, dan Kualitas Data

| Informasi | Keterangan |
| :--- | :--- |
| **Domain** | Musik |
| **File Ontologi** | `data/Musik.owl` (RDF/XML, hasil Protégé) |
| **Namespace** | `http://www.semanticweb.org/kelompok/ontologies/2026/Musik#` |
| **Peran Penyusun** | Ontology Engineer + SPARQL & Data |
| **Statistik Graf** | `raw_graph`: **1.569 triple** → `inferred_graph` (OWL 2 RL): **4.840 triple** |

---

## Daftar Isi
1. [Ringkasan Struktur Ontologi](#1-ringkasan-struktur-ontologi)
2. [Diagram Kelas](#2-diagram-kelas)
3. [Ringkasan Pertanyaan Kompetensi & Perbandingan Reasoning](#3-ringkasan-pertanyaan-kompetensi--perbandingan-reasoning)
4. [Detail Pertanyaan Kompetensi & Kueri SPARQL (`Q1`–`Q6`)](#4-detail-pertanyaan-kompetensi--kueri-sparql-q1q6)
5. [Pemeriksaan Kualitas Data](#5-pemeriksaan-kualitas-data)

---

## 1. Ringkasan Struktur Ontologi

Ontologi `data/Musik.owl` memenuhi seluruh spesifikasi minimum:
- **16 Kelas** dengan hierarki **3 tingkat**
- **9 Object Property** (seluruhnya memiliki `rdfs:domain` dan `rdfs:range`)
- **5 Datatype Property** (seluruhnya memiliki `rdfs:domain` dan `rdfs:range`)
- **257 Individu** (seluruhnya memiliki nilai datatype property terisi)

### 1.1 Hierarki Kelas
```text
owl:Thing
├── AktorMusik
│   ├── Musisi
│   │   ├── GrupMusik
│   │   └── PenyanyiSolo
│   └── Pendengar
├── KaryaMusik
│   ├── AlbumMusik
│   └── Lagu
│       ├── Balada
│       ├── DancePop
│       ├── Pop
│       ├── PopKlasik
│       ├── PopRock
│       ├── RnB
│       └── Rock
└── Playlist
```

### 1.2 Object Property (9 Properti)
| Properti | Domain | Range | Aksioma Inferensi |
| :--- | :--- | :--- | :--- |
| `dinyanyikanOleh` | `Lagu` | `Musisi` | `owl:inverseOf menyanyikan` |
| `menyanyikan` | `Musisi` | `Lagu` | Invers dari `dinyanyikanOleh` |
| `termasukDalamAlbum` | `Lagu` | `AlbumMusik` | Invers dari `memilikiLagu` |
| `memilikiLagu` | `AlbumMusik` | `Lagu` | `owl:inverseOf termasukDalamAlbum` |
| `hasPlaylist` | `Pendengar` | `Playlist` | Invers dari `dimilikiOleh` |
| `dimilikiOleh` | `Playlist` | `Pendengar` | `owl:inverseOf hasPlaylist` |
| `hasLagu` | `Playlist` | `Lagu` | `owl:inverseOf terdapatDiPlaylist` |
| `terdapatDiPlaylist` | `Lagu` | `Playlist` | Invers dari `hasLagu` |
| `terinspirasiDari` | `Musisi` | `Musisi` | `owl:TransitiveProperty` |

### 1.3 Datatype Property (5 Properti)
| Properti | Domain | Range |
| :--- | :--- | :--- |
| `Nama` | `owl:Thing` | `xsd:string` |
| `Artis` | `Lagu` | `xsd:string` |
| `Album` | `Lagu` | `xsd:string` |
| `Tahun_Rilis` | `Lagu` | `xsd:integer` |
| `Negara_Asal` | `Musisi` | `xsd:string` |

### 1.4 Ringkasan Aksioma Penyebab Inferensi
1. **`rdfs:subClassOf`**: Individu yang hanya diberi tipe subkelas spesifik (misal `Balada`, `Pop`, `PenyanyiSolo`, `GrupMusik`) otomatis diturunkan sebagai anggota kelas induknya (`Lagu`, `Musisi`, `KaryaMusik`, `AktorMusik`).
2. **`owl:TransitiveProperty`** (`terinspirasiDari`): Jika `A → B` dan `B → C`, maka reasoner menurunkan `A → C` (contoh: `Olivia_Rodrigo → Taylor_Swift → Backstreet_Boys`).
3. **`owl:inverseOf`**: Relasi yang hanya ditulis satu arah di file OWL otomatis dibalik oleh reasoner (`Lagu dinyanyikanOleh Musisi` → `Musisi menyanyikan Lagu`; `Playlist hasLagu Lagu` → `Lagu terdapatDiPlaylist Playlist`; `Pendengar hasPlaylist Playlist` → `Playlist dimilikiOleh Pendengar`).

---

## 2. Diagram Kelas

### 2.1 Visualisasi OntoGraf (Protégé)
![OntoGraf Protégé](ontograf_protege.png)

### 2.2 Diagram Kelas Terstruktur
![Diagram Kelas Musik](diagram_kelas.svg)

---

## 3. Ringkasan Pertanyaan Kompetensi & Perbandingan Reasoning

| Kode | Pertanyaan Kompetensi | Route | Fitur / Aksioma | Tanpa Reasoning | Dengan Reasoning |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Q1** | Lagu berdasarkan genre (`Musik:Lagu`) dengan tahun rilis `<= 2026` | `/genre` | `rdfs:subClassOf` + `FILTER` | 0 | **98** |
| **Q2** | Lagu yang dirilis sebelum tahun 2010 via kelas induk `Musik:Lagu` | `/perbandingan-reasoning` | `rdfs:subClassOf` + `FILTER` | 0 | **43** |
| **Q3** | Lagu yang dinyanyikan oleh musisi tertentu (`Musik:Adele`) | `/musisi`, `/perbandingan-reasoning` | `owl:inverseOf` + `rdfs:subClassOf` | 0 | **5** |
| **Q4** | Rantai inspirasi langsung & tidak langsung (`Musik:Olivia_Rodrigo`) | `/musisi`, `/perbandingan-reasoning` | `owl:TransitiveProperty` | 1 | **2** |
| **Q5** | Penelusuran playlist & pemiliknya dari sisi lagu | `/playlist`, `/perbandingan-reasoning` | `owl:inverseOf` ganda + `rdfs:subClassOf` | 0 | **99** |
| **Q6** | Jumlah musisi per negara asal & jumlah lagu per genre | `/statistik` | `COUNT` + `GROUP BY` + `rdfs:subClassOf` | 0 | **8 negara (67 musisi)** |

---

## 4. Detail Pertanyaan Kompetensi & Kueri SPARQL (`Q1`–`Q6`)

Seluruh kueri menggunakan prefix berikut:
```sparql
PREFIX rdf:   <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs:  <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl:   <http://www.w3.org/2002/07/owl#>
PREFIX xsd:   <http://www.w3.org/2001/XMLSchema#>
PREFIX Musik: <http://www.semanticweb.org/kelompok/ontologies/2026/Musik#>
```

---

### Q1 — Daftar Lagu Berdasarkan Genre & Batas Tahun Rilis
- **Pertanyaan:** Lagu apa saja yang termasuk dalam genre tertentu (termasuk kelas induk `Musik:Lagu`) dan dirilis pada atau sebelum tahun tertentu (`?maxTahun`)?
- **Route:** `/genre` (kueri berparameter menggunakan `prepareQuery` + `initBindings`)
- **Kueri SPARQL:**
```sparql
SELECT ?namaLagu ?artis ?namaAlbum ?tahunRilis
WHERE {
  ?lagu rdf:type ?genreUri ;
        Musik:Nama ?namaLagu ;
        Musik:Artis ?artis ;
        Musik:Tahun_Rilis ?tahunRilis ;
        Musik:termasukDalamAlbum ?album .
  ?album Musik:Nama ?namaAlbum .
  FILTER (?tahunRilis <= ?maxTahun)
}
ORDER BY ?tahunRilis ?namaLagu
```
- **Hasil Uji (`?genreUri = Musik:Lagu`, `?maxTahun = 2026`):**
  - Tanpa reasoning: **0 lagu**
  - Dengan reasoning: **98 lagu**
- **Penjelasan:** Aksioma `rdfs:subClassOf` menurunkan seluruh individu dari `Balada`, `DancePop`, `Pop`, `PopKlasik`, `PopRock`, `RnB`, dan `Rock` menjadi bertipe `Musik:Lagu`, sedangkan `FILTER (?tahunRilis <= ?maxTahun)` menyaring tahun rilis.

---

### Q2 — Lagu yang Dirilis Sebelum Tahun 2010 (`rdfs:subClassOf`)
- **Pertanyaan:** Lagu apa saja yang dirilis sebelum tahun 2010 jika ditelusuri melalui kelas induk `Musik:Lagu`?
- **Route:** `/perbandingan-reasoning`
- **Kueri SPARQL:**
```sparql
SELECT ?nama ?artis ?tahun WHERE {
  ?lagu rdf:type Musik:Lagu ;
        Musik:Nama ?nama ;
        Musik:Artis ?artis ;
        Musik:Tahun_Rilis ?tahun .
  FILTER (?tahun < 2010)
}
ORDER BY ?tahun ?nama
```
- **Perbandingan Hasil:**
  - **Tanpa reasoning (`raw_graph`):** **0 baris**
  - **Dengan reasoning (`inferred_graph`):** **43 baris** (termasuk *Can't Help Falling in Love* — Elvis Presley (1961), *My Way* — Frank Sinatra (1969), *Let It Be* — The Beatles (1970), *Bohemian Rhapsody* — Queen (1975), *Larger Than Life* — Backstreet Boys (1999), *Love Story* — Taylor Swift (2008), dll.)
- **Penjelasan:** Pada `raw_graph`, setiap lagu hanya memiliki `rdf:type` ke subkelas genrenya masing-masing, sehingga pencarian `rdf:type Musik:Lagu` menghasilkan 0. Setelah reasoning `rdfs:subClassOf`, ketujuh lagu `< 2010` berhasil ditemukan.

---

### Q3 — Lagu yang Dinyanyikan oleh Musisi (`owl:inverseOf`)
- **Pertanyaan:** Lagu apa saja yang dinyanyikan oleh musisi tertentu (contoh: `Musik:Adele`) melalui properti `Musik:menyanyikan`?
- **Route:** `/musisi` & `/perbandingan-reasoning`
- **Kueri SPARQL:**
```sparql
SELECT ?namaLagu ?tahun WHERE {
  Musik:Adele rdf:type Musik:Musisi ;
              Musik:menyanyikan ?lagu .
  ?lagu Musik:Nama ?namaLagu ;
        Musik:Tahun_Rilis ?tahun .
}
ORDER BY ?tahun
```
- **Perbandingan Hasil:**
  - **Tanpa reasoning (`raw_graph`):** **0 baris**
  - **Dengan reasoning (`inferred_graph`):** **5 baris**:
    1. *Make You Feel My Love* (2008)
    2. *When We Were Young* (2015)
    3. *All I Ask* (2015)
    4. *Love in the Dark* (2015)
    5. *Easy on Me* (2021)
- **Penjelasan:** Di file OWL hanya ditulis relasi `Lagu Musik:dinyanyikanOleh Musisi` dan tipe `Musik:Adele` adalah `Musik:PenyanyiSolo`. Reasoner OWL 2 RL menerapkan `owl:inverseOf` (`dinyanyikanOleh` ≡ `menyanyikan`⁻) dan `rdfs:subClassOf` (`PenyanyiSolo` ⊑ `Musisi`).

---

### Q4 — Rantai Inspirasi Musisi (`owl:TransitiveProperty`)
- **Pertanyaan:** Siapa saja musisi yang menjadi inspirasi langsung maupun tidak langsung dari `Musik:Olivia_Rodrigo`?
- **Route:** `/musisi` & `/perbandingan-reasoning`
- **Kueri SPARQL:**
```sparql
SELECT ?namaInspirasi ?negara WHERE {
  Musik:Olivia_Rodrigo Musik:terinspirasiDari ?insp .
  ?insp Musik:Nama ?namaInspirasi ;
        Musik:Negara_Asal ?negara .
}
ORDER BY ?namaInspirasi
```
- **Perbandingan Hasil:**
  - **Tanpa reasoning (`raw_graph`):** **1 baris** (`Taylor Swift` — Amerika Serikat)
  - **Dengan reasoning (`inferred_graph`):** **2 baris**:
    1. *Backstreet Boys* — Amerika Serikat *(Hasil inferensi transitif)*
    2. *Taylor Swift* — Amerika Serikat *(Fakta eksplisit)*
- **Penjelasan:** Karena `Musik:terinspirasiDari` didefinisikan sebagai `owl:TransitiveProperty`, fakta eksplisit `Olivia_Rodrigo → Taylor_Swift` dan `Taylor_Swift → Backstreet_Boys` menghasilkan fakta baru `Olivia_Rodrigo → Backstreet_Boys`.

---

### Q5 — Sebaran Lagu di Playlist & Pemiliknya (`owl:inverseOf` Ganda)
- **Pertanyaan:** Di playlist mana saja sebuah lagu muncul dan siapa pendengar pemilik playlist tersebut?
- **Route:** `/playlist` & `/perbandingan-reasoning`
- **Kueri SPARQL:**
```sparql
SELECT ?namaLagu ?namaPlaylist ?namaPendengar WHERE {
  ?l rdf:type Musik:Lagu ;
     Musik:Nama ?namaLagu ;
     Musik:terdapatDiPlaylist ?pl .
  ?pl Musik:Nama ?namaPlaylist ;
      Musik:dimilikiOleh ?p .
  ?p Musik:Nama ?namaPendengar .
}
ORDER BY ?namaLagu ?namaPlaylist
```
- **Perbandingan Hasil:**
  - **Tanpa reasoning (`raw_graph`):** **0 baris**
  - **Dengan reasoning (`inferred_graph`):** **99 baris**
- **Penjelasan:** Di file OWL, relasi ditulis dari arah `Pendengar hasPlaylist Playlist` dan `Playlist hasLagu Lagu`. Reasoner membalikkan kedua relasi tersebut melalui `owl:inverseOf` (`terdapatDiPlaylist` dan `dimilikiOleh`) sehingga penelusuran dari arah `Lagu` dapat berjalan.

---

### Q6 — Agregasi Musisi per Negara & Lagu per Genre (`COUNT` + `GROUP BY`)
- **Pertanyaan:** Berapa jumlah musisi dari masing-masing negara asal dan berapa jumlah lagu di setiap genre?
- **Route:** `/statistik`
- **Kueri SPARQL (Musisi per Negara):**
```sparql
SELECT ?negaraAsal (COUNT(DISTINCT ?musisi) AS ?jumlahMusisi)
WHERE {
  ?musisi rdf:type Musik:Musisi ;
          Musik:Negara_Asal ?negaraAsal .
}
GROUP BY ?negaraAsal
ORDER BY DESC(?jumlahMusisi) ?negaraAsal
```
- **Hasil (pada `inferred_graph`):**
  - Amerika Serikat: **30** musisi
  - Inggris: **14** musisi
  - Indonesia: **11** musisi
  - Kanada: **5** musisi
  - Irlandia: **4** musisi
  - Australia: **1** musisi
  - Barbados: **1** musisi
  - Swedia: **1** musisi
  *(Total: 67 musisi; pada `raw_graph` menghasilkan 0 karena seluruh individu bertipe `PenyanyiSolo` atau `GrupMusik`)*

---

## 5. Pemeriksaan Kualitas Data

Pada route `/statistik`, dijalankan dua kueri pemeriksaan kualitas data terhadap `inferred_graph` untuk mendeteksi data tidak lengkap atau inkonsistensi tipe:

### 5.1 Kueri Pemeriksaan Konsistensi & Kelengkapan Relasi Inti
```sparql
SELECT ?entitas ?masalah
WHERE {
  {
    ?entitas rdf:type Musik:Lagu .
    FILTER NOT EXISTS { ?entitas Musik:dinyanyikanOleh ?m }
    BIND("Lagu tidak memiliki relasi dinyanyikanOleh" AS ?masalah)
  } UNION {
    ?entitas rdf:type Musik:Musisi .
    FILTER NOT EXISTS { ?entitas Musik:Negara_Asal ?n }
    BIND("Musisi tidak memiliki Negara_Asal" AS ?masalah)
  } UNION {
    ?entitas rdf:type Musik:Lagu ;
             rdf:type Musik:Musisi .
    BIND("Inkonsistensi domain: bertipe Lagu sekaligus Musisi" AS ?masalah)
  }
}
```
- **Hasil Pemeriksaan:** **0 masalah ditemukan** (seluruh 98 lagu memiliki `dinyanyikanOleh`, seluruh 67 musisi memiliki `Negara_Asal`, dan tidak ada individu dengan tipe ganda `Lagu` & `Musisi`).

### 5.2 Kueri Pemeriksaan Lagu Tanpa Playlist
```sparql
SELECT ?namaLagu ?artis ?tahunRilis
WHERE {
  ?lagu rdf:type Musik:Lagu ;
        Musik:Nama ?namaLagu ;
        Musik:Artis ?artis ;
        Musik:Tahun_Rilis ?tahunRilis .
  FILTER NOT EXISTS { ?lagu Musik:terdapatDiPlaylist ?playlist }
}
ORDER BY ?namaLagu
```
- **Hasil Pemeriksaan:** **0 lagu ditemukan** (seluruh 98 lagu sudah terdaftar minimal pada satu playlist melalui relasi invers `terdapatDiPlaylist`).
- **Tindak Lanjut & Verifikasi:** Data pada `data/Musik.owl` telah diverifikasi konsisten dan lengkap sebelum rilis aplikasi web.
