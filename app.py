from flask import Flask, render_template, request, jsonify
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, XSD
from rdflib.plugins.sparql import prepareQuery
import json
import owlrl

app = Flask(__name__)

ONTOLOGY_PATH = "data/Musik.owl"
BASE = Namespace("http://www.semanticweb.org/kelompok/ontologies/2026/Musik#")

SPARQL_PREFIXES = f"""
PREFIX rdf:   <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs:  <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl:   <http://www.w3.org/2002/07/owl#>
PREFIX xsd:   <http://www.w3.org/2001/XMLSchema#>
PREFIX Musik: <{BASE}>
"""


def clean_value(value):
    text = str(value)
    if "#" in text:
        return text.split("#")[-1]
    if "/" in text:
        return text.rstrip("/").split("/")[-1]
    return text


# 1. Muat graf mentah (tanpa reasoning) sekali saat startup
raw_graph = Graph()
raw_graph.parse(ONTOLOGY_PATH, format="xml")

# 2. Salin triple ke graf baru lalu jalankan OWL 2 RL reasoner sekali saat startup
inferred_graph = Graph()
for triple in raw_graph:
    inferred_graph.add(triple)
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(inferred_graph)

print(f"[INFO] Ontologi dimuat dari {ONTOLOGY_PATH}")
print(f"[INFO] Jumlah triple raw_graph      : {len(raw_graph)}")
print(f"[INFO] Jumlah triple inferred_graph : {len(inferred_graph)}")


# 1. HELPER DROPDOWN & ROUTE / (HALAMAN UTAMA)
def get_dropdown_data():
    q_genres = prepareQuery(SPARQL_PREFIXES + """
    SELECT DISTINCT ?genre WHERE {
      ?genre rdfs:subClassOf Musik:Lagu .
      FILTER (?genre != Musik:Lagu && ?genre != owl:Nothing && isIRI(?genre))
    } ORDER BY ?genre
    """)
    q_musisi = prepareQuery(SPARQL_PREFIXES + """
    SELECT DISTINCT ?musisi ?nama WHERE {
      ?musisi rdf:type Musik:Musisi ;
              Musik:Nama ?nama .
    } ORDER BY ?nama
    """)
    q_pendengar = prepareQuery(SPARQL_PREFIXES + """
    SELECT DISTINCT ?pendengar ?nama WHERE {
      ?pendengar rdf:type Musik:Pendengar ;
                 Musik:Nama ?nama .
    } ORDER BY ?nama
    """)
    q_lagu = prepareQuery(SPARQL_PREFIXES + """
    SELECT DISTINCT ?lagu ?nama WHERE {
      ?lagu rdf:type Musik:Lagu ;
            Musik:Nama ?nama .
    } ORDER BY ?nama
    """)

    genres = [{"id": clean_value(r.genre), "label": clean_value(r.genre)} for r in inferred_graph.query(q_genres)]
    musisi = [{"id": clean_value(r.musisi), "label": str(r.nama)} for r in inferred_graph.query(q_musisi)]
    pendengar = [{"id": clean_value(r.pendengar), "label": str(r.nama)} for r in inferred_graph.query(q_pendengar)]
    lagu = [{"id": clean_value(r.lagu), "label": str(r.nama)} for r in inferred_graph.query(q_lagu)]
    return genres, musisi, pendengar, lagu


def get_class_hierarchy():
    q_classes = prepareQuery(SPARQL_PREFIXES + """
    SELECT DISTINCT ?cls ?parent WHERE {
      ?cls rdf:type owl:Class .
      FILTER (isIRI(?cls) && STRSTARTS(STR(?cls), STR(Musik:)))
      OPTIONAL {
        ?cls rdfs:subClassOf ?parent .
        FILTER (isIRI(?parent) && ?parent != owl:Thing && ?parent != ?cls && STRSTARTS(STR(?parent), STR(Musik:)))
      }
    } ORDER BY ?cls
    """)
    parents = {}
    children = {}
    all_cls = set()
    for r in raw_graph.query(q_classes):
        c = clean_value(r.cls)
        all_cls.add(c)
        if r.parent:
            p = clean_value(r.parent)
            parents[c] = p
            children.setdefault(p, []).append(c)

    counts = {
        c: len(set(inferred_graph.subjects(RDF.type, BASE[c])))
        for c in all_cls
    }
    roots = sorted(c for c in all_cls if c not in parents)

    rows = []

    def walk(node, depth):
        rows.append({
            "nama": node,
            "induk": parents.get(node, "owl:Thing"),
            "tingkat": depth,
            "jumlah": counts.get(node, 0),
        })
        for ch in sorted(children.get(node, [])):
            walk(ch, depth + 1)

    for root in roots:
        walk(root, 0)
    return rows


@app.route("/")
def index():
    genres, musisi, pendengar, lagu = get_dropdown_data()
    class_hierarchy = get_class_hierarchy()
    return render_template(
        "index.html",
        genres=genres,
        musisi=musisi,
        pendengar=pendengar,
        lagu=lagu,
        class_hierarchy=class_hierarchy,
        raw_count=len(raw_graph),
        inferred_count=len(inferred_graph),
        ontology_path=ONTOLOGY_PATH,
    )


# 2. ROUTE /genre (FILTER GENRE & TAHUN RILIS — Q1 & Q2)
@app.route("/genre")
def by_genre():
    genres, _, _, _ = get_dropdown_data()
    genre_id = request.args.get("genre", "PopRock")
    max_tahun_str = request.args.get("max_tahun", "2026")
    try:
        max_tahun = int(max_tahun_str)
    except ValueError:
        max_tahun = 2026

    query_text = SPARQL_PREFIXES + """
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
"""
    prepared = prepareQuery(query_text)
    rows = inferred_graph.query(
        prepared,
        initBindings={
            "genreUri": BASE[genre_id],
            "maxTahun": Literal(max_tahun, datatype=XSD.integer),
        },
    )
    items = [
        {
            "nama": str(r.namaLagu),
            "artis": str(r.artis),
            "album": str(r.namaAlbum),
            "tahun": int(r.tahunRilis),
        }
        for r in rows
    ]
    return render_template(
        "result.html",
        title=f"Daftar Lagu Genre '{genre_id}' (Rilis <= {max_tahun})",
        subtitle="Menggunakan rdfs:subClassOf (jika memilih 'Lagu') dan FILTER tahun rilis.",
        headers=["Judul Lagu", "Artis", "Album", "Tahun Rilis"],
        rows=[[x["nama"], x["artis"], x["album"], x["tahun"]] for x in items],
        query=query_text.strip(),
        params={"?genreUri": f"Musik:{genre_id}", "?maxTahun": max_tahun},
        genres=genres,
        selected_genre=genre_id,
        max_tahun=max_tahun,
    )


# 3. ROUTE /musisi (FITUR BARU 1 — owl:inverseOf, owl:TransitiveProperty, JSON-LD)
@app.route("/musisi")
def by_musisi():
    _, musisi_list, _, _ = get_dropdown_data()
    musisi_id = request.args.get("id", "Olivia_Rodrigo")
    musisi_uri = BASE[musisi_id]

    q_profil = prepareQuery(SPARQL_PREFIXES + """
SELECT ?nama ?negara ?tipe
WHERE {
  ?m rdf:type ?tipe ;
     Musik:Nama ?nama ;
     Musik:Negara_Asal ?negara .
  FILTER (?tipe IN (Musik:PenyanyiSolo, Musik:GrupMusik))
}
""")
    profil_rows = list(inferred_graph.query(q_profil, initBindings={"m": musisi_uri}))
    profil = {
        "nama": str(profil_rows[0].nama) if profil_rows else musisi_id,
        "negara": str(profil_rows[0].negara) if profil_rows else "-",
        "tipe": clean_value(profil_rows[0].tipe) if profil_rows else "Musisi",
    }

    q_lagu_str = SPARQL_PREFIXES + """
SELECT ?namaLagu ?namaAlbum ?tahunRilis
WHERE {
  ?m Musik:menyanyikan ?lagu .
  ?lagu Musik:Nama ?namaLagu ;
        Musik:Tahun_Rilis ?tahunRilis ;
        Musik:termasukDalamAlbum ?album .
  ?album Musik:Nama ?namaAlbum .
}
ORDER BY ?tahunRilis ?namaLagu
"""
    lagu_rows = [
        [str(r.namaLagu), str(r.namaAlbum), int(r.tahunRilis)]
        for r in inferred_graph.query(prepareQuery(q_lagu_str), initBindings={"m": musisi_uri})
    ]

    q_insp_str = SPARQL_PREFIXES + """
SELECT ?namaInspirasi ?negaraAsal ?inspirasi
WHERE {
  ?m Musik:terinspirasiDari ?inspirasi .
  ?inspirasi Musik:Nama ?namaInspirasi ;
             Musik:Negara_Asal ?negaraAsal .
}
ORDER BY ?namaInspirasi
"""
    prep_insp = prepareQuery(q_insp_str)
    direct_set = {r.inspirasi for r in raw_graph.query(prep_insp, initBindings={"m": musisi_uri})}
    insp_rows = []
    for r in inferred_graph.query(prep_insp, initBindings={"m": musisi_uri}):
        status = "Langsung (Eksplisit)" if r.inspirasi in direct_set else "Tidak Langsung (Inferensi Transitive)"
        insp_rows.append([str(r.namaInspirasi), str(r.negaraAsal), status])

    schema_type = "MusicGroup" if profil["tipe"] == "GrupMusik" else "Person"
    json_ld_obj = {
        "@context": "https://schema.org",
        "@type": schema_type,
        "name": profil["nama"],
        "track": [
            {
                "@type": "MusicRecording",
                "name": row[0],
                "inAlbum": {"@type": "MusicAlbum", "name": row[1]},
            }
            for row in lagu_rows
        ],
    }
    if schema_type == "MusicGroup":
        json_ld_obj["foundingLocation"] = {"@type": "Country", "name": profil["negara"]}
    else:
        json_ld_obj["nationality"] = {"@type": "Country", "name": profil["negara"]}
    json_ld = json.dumps(json_ld_obj, indent=2, ensure_ascii=False)

    return render_template(
        "musisi.html",
        profil=profil,
        lagu_rows=lagu_rows,
        insp_rows=insp_rows,
        query_lagu=q_lagu_str.strip(),
        query_insp=q_insp_str.strip(),
        json_ld=json_ld,
        musisi_list=musisi_list,
        selected_id=musisi_id,
    )


# 4. ROUTE /playlist (FITUR BARU 2 — Property Path & owl:inverseOf Ganda)
@app.route("/playlist")
def by_playlist():
    _, _, pendengar_list, lagu_list = get_dropdown_data()
    default_pendengar = pendengar_list[0]["id"] if pendengar_list else "Pendengar_1"
    pendengar_id = request.args.get("pendengar", default_pendengar)
    lagu_id = request.args.get("lagu", "Angels_Like_You")

    q_pl_str = SPARQL_PREFIXES + """
SELECT ?namaPendengar ?namaPlaylist ?namaLagu ?artis ?tahunRilis
WHERE {
  ?p Musik:Nama ?namaPendengar ;
     Musik:hasPlaylist ?pl .
  ?pl Musik:Nama ?namaPlaylist ;
      Musik:hasLagu ?l .
  ?l Musik:Nama ?namaLagu ;
     Musik:Artis ?artis ;
     Musik:Tahun_Rilis ?tahunRilis .
}
ORDER BY ?namaLagu
"""
    pl_rows = list(inferred_graph.query(prepareQuery(q_pl_str), initBindings={"p": BASE[pendengar_id]}))

    q_rev_str = SPARQL_PREFIXES + """
SELECT ?namaLagu ?namaPlaylist ?namaPendengar
WHERE {
  ?l Musik:Nama ?namaLagu ;
     Musik:terdapatDiPlaylist ?pl .
  ?pl Musik:Nama ?namaPlaylist ;
      Musik:dimilikiOleh ?p .
  ?p Musik:Nama ?namaPendengar .
}
ORDER BY ?namaPlaylist
"""
    rev_rows = list(inferred_graph.query(prepareQuery(q_rev_str), initBindings={"l": BASE[lagu_id]}))

    return render_template(
        "playlist.html",
        pl_rows=[[str(r.namaPendengar), str(r.namaPlaylist), str(r.namaLagu), str(r.artis), int(r.tahunRilis)] for r in pl_rows],
        rev_rows=[[str(r.namaLagu), str(r.namaPlaylist), str(r.namaPendengar)] for r in rev_rows],
        query_pl=q_pl_str.strip(),
        query_rev=q_rev_str.strip(),
        pendengar_list=pendengar_list,
        lagu_list=lagu_list,
        selected_pendengar=pendengar_id,
        selected_lagu=lagu_id,
    )


# 5. ROUTE /statistik (FITUR BARU 3 — AGREGASI COUNT & PEMERIKSAAN KUALITAS DATA)
@app.route("/statistik")
def statistik():
    q_negara = SPARQL_PREFIXES + """
SELECT ?negaraAsal (COUNT(DISTINCT ?musisi) AS ?jumlahMusisi)
WHERE {
  ?musisi rdf:type Musik:Musisi ;
          Musik:Negara_Asal ?negaraAsal .
}
GROUP BY ?negaraAsal
ORDER BY DESC(?jumlahMusisi) ?negaraAsal
"""
    negara_rows = [[str(r.negaraAsal), int(r.jumlahMusisi)] for r in inferred_graph.query(prepareQuery(q_negara))]

    q_genre = SPARQL_PREFIXES + """
SELECT ?genre (COUNT(DISTINCT ?lagu) AS ?jumlahLagu)
WHERE {
  ?genre rdfs:subClassOf Musik:Lagu .
  FILTER (?genre != Musik:Lagu && ?genre != owl:Nothing)
  ?lagu rdf:type ?genre .
}
GROUP BY ?genre
ORDER BY ?genre
"""
    genre_rows = [[clean_value(r.genre), int(r.jumlahLagu)] for r in inferred_graph.query(prepareQuery(q_genre))]

    q_qc_konsistensi = SPARQL_PREFIXES + """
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
"""
    qc_konsistensi_rows = [[clean_value(r.entitas), str(r.masalah)] for r in inferred_graph.query(prepareQuery(q_qc_konsistensi))]

    q_qc_playlist = SPARQL_PREFIXES + """
SELECT ?namaLagu ?artis ?tahunRilis
WHERE {
  ?lagu rdf:type Musik:Lagu ;
        Musik:Nama ?namaLagu ;
        Musik:Artis ?artis ;
        Musik:Tahun_Rilis ?tahunRilis .
  FILTER NOT EXISTS { ?lagu Musik:terdapatDiPlaylist ?playlist }
}
ORDER BY ?namaLagu
"""
    qc_playlist_rows = [[str(r.namaLagu), str(r.artis), int(r.tahunRilis)] for r in inferred_graph.query(prepareQuery(q_qc_playlist))]

    return render_template(
        "statistik.html",
        negara_rows=negara_rows,
        genre_rows=genre_rows,
        qc_konsistensi_rows=qc_konsistensi_rows,
        qc_playlist_rows=qc_playlist_rows,
        q_negara=q_negara.strip(),
        q_genre=q_genre.strip(),
        q_qc_konsistensi=q_qc_konsistensi.strip(),
        q_qc_playlist=q_qc_playlist.strip(),
    )


# 6. ROUTE /perbandingan-reasoning (HALAMAN WAJIB PERBANDINGAN)
@app.route("/perbandingan-reasoning")
def perbandingan_reasoning():
    cases = [
        {
            "judul": "Q2: Lagu Rilis Sebelum 2010 (via kelas induk Musik:Lagu)",
            "aksioma": "rdfs:subClassOf (Balada, DancePop, Pop, PopKlasik, PopRock, RnB, Rock ⊑ Lagu)",
            "penjelasan": "Pada graf mentah, lagu hanya bertipe subkelas spesifik sehingga pencarian Musik:Lagu menghasilkan 0. Setelah reasoning, semua subkelas diturunkan sebagai Lagu.",
            "query": SPARQL_PREFIXES + """
SELECT ?nama ?artis ?tahun WHERE {
  ?lagu rdf:type Musik:Lagu ;
        Musik:Nama ?nama ;
        Musik:Artis ?artis ;
        Musik:Tahun_Rilis ?tahun .
  FILTER (?tahun < 2010)
} ORDER BY ?tahun ?nama""",
        },
        {
            "judul": "Q3: Lagu yang Dinyanyikan Adele (via Musik:menyanyikan)",
            "aksioma": "owl:inverseOf (dinyanyikanOleh ≡ menyanyikan⁻) & rdfs:subClassOf",
            "penjelasan": "Di file OWL hanya ditulis Lagu dinyanyikanOleh Musisi. Reasoner membalikkan relasi menjadi Musisi menyanyikan Lagu.",
            "query": SPARQL_PREFIXES + """
SELECT ?namaLagu ?tahun WHERE {
  Musik:Adele rdf:type Musik:Musisi ;
              Musik:menyanyikan ?lagu .
  ?lagu Musik:Nama ?namaLagu ;
        Musik:Tahun_Rilis ?tahun .
} ORDER BY ?tahun""",
        },
        {
            "judul": "Q4: Rantai Inspirasi Olivia Rodrigo (via Musik:terinspirasiDari)",
            "aksioma": "owl:TransitiveProperty (terinspirasiDari)",
            "penjelasan": "Eksplisit hanya Olivia_Rodrigo → Taylor_Swift. Karena Taylor_Swift → Backstreet_Boys, reasoner menyimpulkan Olivia_Rodrigo → Backstreet_Boys.",
            "query": SPARQL_PREFIXES + """
SELECT ?namaInspirasi ?negara WHERE {
  Musik:Olivia_Rodrigo Musik:terinspirasiDari ?insp .
  ?insp Musik:Nama ?namaInspirasi ;
        Musik:Negara_Asal ?negara .
} ORDER BY ?namaInspirasi""",
        },
        {
            "judul": "Q5: Sebaran Lagu di Playlist & Pemiliknya (via inverse ganda)",
            "aksioma": "owl:inverseOf (terdapatDiPlaylist & dimilikiOleh)",
            "penjelasan": "Menelusuri dari sisi Lagu ke Playlist (terdapatDiPlaylist) lalu ke Pendengar (dimilikiOleh) tanpa menulis relasi balik di ontologi.",
            "query": SPARQL_PREFIXES + """
SELECT ?namaLagu ?namaPlaylist ?namaPendengar WHERE {
  ?l rdf:type Musik:Lagu ;
     Musik:Nama ?namaLagu ;
     Musik:terdapatDiPlaylist ?pl .
  ?pl Musik:Nama ?namaPlaylist ;
      Musik:dimilikiOleh ?p .
  ?p Musik:Nama ?namaPendengar .
} ORDER BY ?namaLagu ?namaPlaylist""",
        },
    ]

    results = []
    for c in cases:
        pq = prepareQuery(c["query"])
        raw_res = [[clean_value(v) if isinstance(v, URIRef) else str(v) for v in row] for row in raw_graph.query(pq)]
        inf_res = [[clean_value(v) if isinstance(v, URIRef) else str(v) for v in row] for row in inferred_graph.query(pq)]
        results.append({
            **c,
            "query": c["query"].strip(),
            "raw_count": len(raw_res),
            "inf_count": len(inf_res),
            "raw_rows": raw_res,
            "inf_rows": inf_res,
        })

    return render_template(
        "perbandingan.html",
        results=results,
        raw_total=len(raw_graph),
        inf_total=len(inferred_graph),
    )


# 7. ROUTE /api/lagu & /graf (FITUR PILIHAN: API JSON + VISUALISASI GRAF)
@app.route("/api/lagu")
def api_lagu():
    genre = request.args.get("genre")
    q_str = SPARQL_PREFIXES + """
SELECT ?id ?nama ?artis ?album ?tahun ?genre WHERE {
  ?id rdf:type ?genre ;
      Musik:Nama ?nama ;
      Musik:Artis ?artis ;
      Musik:termasukDalamAlbum ?alb ;
      Musik:Tahun_Rilis ?tahun .
  ?alb Musik:Nama ?album .
  ?genre rdfs:subClassOf Musik:Lagu .
  FILTER (?genre != Musik:Lagu && ?genre != owl:Nothing)
} ORDER BY ?nama
"""
    bindings = {"genre": BASE[genre]} if genre else {}
    data = [
        {
            "id": clean_value(r.id),
            "nama": str(r.nama),
            "artis": str(r.artis),
            "album": str(r.album),
            "tahun_rilis": int(r.tahun),
            "genre": clean_value(r.genre),
        }
        for r in inferred_graph.query(prepareQuery(q_str), initBindings=bindings)
    ]
    return jsonify({"total": len(data), "data": data})


@app.route("/graf")
def graf_view():
    nodes_map = {}
    edges = []
    target_props = {"dinyanyikanOleh", "menyanyikan", "hasLagu", "hasPlaylist", "terinspirasiDari", "termasukDalamAlbum"}

    for s, p, o in inferred_graph:
        p_name = clean_value(p)
        if p_name not in target_props or not isinstance(s, URIRef) or not isinstance(o, URIRef):
            continue
        s_id, o_id = clean_value(s), clean_value(o)
        if not str(s).startswith(str(BASE)) or not str(o).startswith(str(BASE)):
            continue
        nodes_map.setdefault(s_id, {"id": s_id, "label": s_id.replace("_", " ")})
        nodes_map.setdefault(o_id, {"id": o_id, "label": o_id.replace("_", " ")})
        is_inferred = (s, p, o) not in raw_graph
        edges.append({
            "from": s_id,
            "to": o_id,
            "label": p_name,
            "color": "#e11d48" if is_inferred else "#2563eb",
            "dashes": is_inferred,
            "title": "Hasil Inferensi OWL 2 RL" if is_inferred else "Fakta Eksplisit",
        })

    return render_template(
        "graf.html",
        nodes_json=json.dumps(list(nodes_map.values())),
        edges_json=json.dumps(edges),
    )


if __name__ == "__main__":
    app.run(debug=True)