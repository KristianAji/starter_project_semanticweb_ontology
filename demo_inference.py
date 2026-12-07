import rdflib
from rdflib.namespace import RDF
import owlrl


def run_inference():
    print("Memuat ontologi Musik.owl...")
    g = rdflib.Graph()
    # Muat file ontologi Musik.owl
    g.parse("data/Musik.owl", format="xml")

    print(f"Jumlah triple sebelum inferensi: {len(g)}")

    # Menjalankan reasoner OWL-RL (simulasi inferensi OWL)
    print("\nMenjalankan reasoner OWL-RL...")
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)

    print(f"Jumlah triple setelah inferensi: {len(g)}")

    # Namespace ontologi Musik
    BASE = rdflib.Namespace("http://www.semanticweb.org/kelompok/ontologies/2026/Musik#")

    print("\n=== HASIL INFERENSI ===")

    # 1. Inferensi Transitive Property (terinspirasiDari)
    # Olivia_Rodrigo -> Taylor_Swift -> Backstreet_Boys
    # Seharusnya Olivia_Rodrigo juga terdeteksi terinspirasiDari Backstreet_Boys
    print("\n1. Inferensi Inspirasi Transitive (Olivia Rodrigo):")
    inspirasi = sorted(o.split("#")[-1] for o in g.objects(BASE.Olivia_Rodrigo, BASE.terinspirasiDari))
    for item in inspirasi:
        print(f" - Terinspirasi Dari: {item}")

    # 2. Inferensi Inverse Property (menyanyikan vs dinyanyikanOleh & terdapatDiPlaylist vs hasLagu)
    # All_I_Ask dinyanyikanOleh Adele, maka Adele menyanyikan All_I_Ask
    print("\n2. Inferensi Inverse Property (Lagu yang dinyanyikan Adele & Playlist tempat All_I_Ask berada):")
    lagu_adele = sorted(o.split("#")[-1] for o in g.objects(BASE.Adele, BASE.menyanyikan))
    for item in lagu_adele:
        print(f" - Adele menyanyikan: {item}")

    playlist_lagu = sorted(o.split("#")[-1] for o in g.objects(BASE.All_I_Ask, BASE.terdapatDiPlaylist))
    for item in playlist_lagu:
        print(f" - All_I_Ask terdapatDiPlaylist: {item}")

    # 3. Inferensi SubClass (PenyanyiSolo / GrupMusik -> Musisi & Subgenre -> Lagu)
    # Adele adalah PenyanyiSolo, seharusnya Adele juga terdeteksi sebagai Musisi
    print("\n3. Inferensi SubClass (Total Anggota Kelas Induk Musisi & Lagu):")
    daftar_musisi = sorted(s.split("#")[-1] for s in g.subjects(RDF.type, BASE.Musisi))
    daftar_lagu = sorted(s.split("#")[-1] for s in g.subjects(RDF.type, BASE.Lagu))
    print(f" - Total Musisi terdeteksi : {len(daftar_musisi)} musisi")
    print(f" - Total Lagu terdeteksi   : {len(daftar_lagu)} lagu")


if __name__ == "__main__":
    try:
        run_inference()
    except ImportError:
        print("Pastikan Anda sudah menginstall library 'owlrl'")
        print("Jalankan: pip install owlrl")