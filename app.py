from flask import Flask, render_template, request
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF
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


@app.route("/")
def index():
    return render_template(
        "index.html",
        lecturers=[],
        courses=[],
        semesters=[],
        ontology_path=ONTOLOGY_PATH,
    )


if __name__ == "__main__":
    app.run(debug=True)