# -*- coding: utf-8 -*-
"""Calcula los reparos óseos de posicionamiento a partir de las mallas originales de BodyParts3D.

Cada reparo es un punto extremo de un hueso (el más alto, el más lateral, etc.), así que se
obtiene de la geometría y no de coordenadas escritas a mano.
Salida: web/model/landmarks.json   (mismos ejes que el modelo: x = izquierda del paciente, y = arriba, z = anterior)
Uso: python tools/build_landmarks.py   (después de build_model.py)
"""
import csv, json, os
import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "model-src", "bp3d", "assets", "BodyParts3D_data")
OUT = os.path.join(ROOT, "web", "model")

index = json.load(open(os.path.join(OUT, "index.json"), encoding="utf-8"))
SHIFT = np.array(index["shift"], dtype=np.float64)
HAVE = {e["en"]: e["id"] for L in index["layers"].values() for e in L}
_cache = {}


def mesh(name):
    if name not in _cache:
        m = trimesh.load(os.path.join(D, "stl", HAVE[name] + ".stl"), process=True)
        v = np.asarray(m.vertices, dtype=np.float64)
        _cache[name] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], axis=1) / 1000.0 - SHIFT
    return _cache[name]


def ext(V, d, mask=None, tol=0.004):
    """Punto extremo en la dirección d: promedio de los vértices a menos de `tol` del extremo."""
    d = np.asarray(d, dtype=np.float64)
    if mask is not None:
        V = V[mask]
    s = V @ d
    return V[s >= s.max() - tol * np.linalg.norm(d)].mean(0)


def top(V, f):      # franja proximal (fracción f de la altura)
    return V[:, 1] > V[:, 1].max() - f * np.ptp(V[:, 1])


def bottom(V, f):   # franja distal
    return V[:, 1] < V[:, 1].min() + f * np.ptp(V[:, 1])


def mid(V, w=0.008):
    return np.abs(V[:, 0] - np.median(V[:, 0])) < w


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
out = []


def add(lid, name, bone, p, level, use, side=""):
    out.append({"id": lid + ("-" + side[0] if side else ""), "name": name + ((" " + side) if side else ""),
                "bone": HAVE[bone], "p": [round(float(x), 4) for x in p], "level": level, "use": use})


# ---------- línea media
V = np.concatenate([mesh("right parietal bone"), mesh("left parietal bone")])
add("vertex", "Vértex", "right parietal bone", ext(V, Y), "",
    "Punto más alto del cráneo. Referencia de la proyección submentovértex y del borde superior del campo en cráneo.")
V = mesh("frontal bone")
add("glabela", "Glabela", "frontal bone", ext(V, Z, mid(V) & bottom(V, 0.4)), "",
    "Prominencia lisa entre las cejas. Junto con el meato auditivo externo define la línea glabelomeatal.")
V = np.concatenate([mesh("right nasal bone"), mesh("left nasal bone")])
add("nasion", "Nasión", "right nasal bone", ext(V, Y), "",
    "Unión de los huesos nasales con el frontal. En el cráneo PA el rayo central sale por el nasión.")
V = mesh("occipital bone")
add("inion", "Protuberancia occipital externa (inion)", "occipital bone", ext(V, (0, -0.35, -1), mid(V) & bottom(V, 0.6)), "",
    "Punto más saliente del occipital en la línea media. Referencia posterior para centrar el cráneo.")
V = mesh("mandible")
add("menton", "Mentón", "mandible", ext(V, (0, -1, 1), mid(V, 0.006)), "",
    "Punto más anterior e inferior de la mandíbula. En la proyección de Waters la línea mentomeatal queda perpendicular al receptor.")
V = mesh("thyroid cartilage")
add("laringe", "Prominencia laríngea (cartílago tiroides)", "thyroid cartilage", ext(V, Z), "C5",
    "Nivel aproximado de C5. Columna cervical AP: el rayo entra a la altura de C4, en el borde inferior del cartílago tiroides, con 15°–20° cefálicos.")
V = mesh("seventh cervical vertebra")
add("c7", "Vértebra prominente (C7)", "seventh cervical vertebra", ext(V, (0, 0, -1)), "C7–T1",
    "Apófisis espinosa más saliente en la base del cuello. Referencia del borde superior del tórax y de la columna cervical lateral, que debe incluir hasta C7–T1.")
V = mesh("manubrium")
add("yugular", "Escotadura yugular", "manubrium", ext(V, Y, mid(V, 0.006)), "T2–T3",
    "Borde superior del manubrio, entre las clavículas. Referencia para esternón, articulaciones esternoclaviculares y columna dorsal.")
V = mesh("body of sternum")
add("angulo-esternal", "Ángulo esternal", "body of sternum", ext(V, (0, 1, 0.4)), "T4–T5",
    "Unión del manubrio con el cuerpo del esternón, a la altura del 2.º cartílago costal. Sirve para contar costillas.")
V = mesh("xiphoid process")
add("xifoides", "Apófisis xifoides", "xiphoid process", ext(V, (0, -1, 0)), "T9–T10",
    "Extremo inferior del esternón. Referencia para el abdomen superior y para la columna dorsal baja.")

# ---------- pares
for en, es, lat in (("right", "derecho", -1), ("left", "izquierdo", 1)):
    L = (lat, 0, 0)       # lateral
    M = (-lat, 0, 0)      # medial
    fem = "derecha" if lat < 0 else "izquierda"
    V = mesh("mandible")
    add("gonion", "Ángulo de la mandíbula (gonion)", "mandible", ext(V, (0.4 * lat, -1, -1), V[:, 0] * lat > 0.02), "C3",
        "Nivel aproximado de C3. Referencia para la columna cervical y para las proyecciones de mandíbula.", es)
    V = mesh(en + " scapula")
    add("acromion", "Acromion", en + " scapula", ext(V, L), "",
        "Punto más lateral del hombro. Referencia de la articulación acromioclavicular y del borde superior del campo en hombro y húmero.", es)
    add("coracoides", "Apófisis coracoides", en + " scapula", ext(V, Z), "",
        "Se palpa por debajo del tercio lateral de la clavícula. Hombro AP: el rayo central entra unos 2,5 cm por debajo de la coracoides.", fem)
    add("angulo-escapula", "Ángulo inferior de la escápula", en + " scapula", ext(V, (0, -1, 0)), "T7",
        "Nivel de T7: centraje del tórax PA y del tórax lateral.", es)
    V = mesh(en + " tenth rib")
    add("reborde-costal", "Reborde costal inferior", en + " tenth rib", ext(V, (0, -1, 0)), "L2–L3",
        "Borde inferior de la parrilla costal. Referencia para riñones, vesícula y estómago; unos 4 cm por encima de la cresta ilíaca queda L3.", es)
    V = mesh(en + " humerus")
    add("tuberculo-mayor", "Tubérculo mayor del húmero", en + " humerus", ext(V, L, top(V, 0.12)), "",
        "Se ve de perfil, en el borde lateral, en el hombro AP con rotación externa.", es)
    add("epicondilo-lat", "Epicóndilo lateral del húmero", en + " humerus", ext(V, L, bottom(V, 0.1)), "",
        "La línea entre los epicóndilos queda paralela al receptor en el codo AP y perpendicular en el lateral.", es)
    add("epicondilo-med", "Epicóndilo medial del húmero", en + " humerus", ext(V, M, bottom(V, 0.1)), "",
        "Más saliente que el lateral. La línea entre los epicóndilos define la rotación del húmero y del codo.", es)
    V = mesh(en + " ulna")
    add("olecranon", "Olécranon", en + " ulna", ext(V, Y), "",
        "Vértice del codo. Se ve de perfil en el codo lateral con flexión de 90°.", es)
    add("estiloides-cubital", "Apófisis estiloides del cúbito", en + " ulna", ext(V, (0, -1, 0)), "",
        "Lado medial de la muñeca. En la muñeca lateral verdadera el cúbito se superpone al radio.", fem)
    V = mesh(en + " radius")
    add("estiloides-radial", "Apófisis estiloides del radio", en + " radius", ext(V, (0, -1, 0)), "",
        "Lado lateral de la muñeca. Muñeca PA: rayo central al centro del carpo, a mitad de camino entre las dos estiloides.", fem)
    V = mesh(en + " scaphoid")
    add("escafoides", "Escafoides (tabaquera anatómica)", en + " scaphoid", V.mean(0), "",
        "El dolor al palpar la tabaquera sugiere fractura de escafoides: se agrega la proyección PA con desviación cubital.", es)
    V = mesh(en + " third metacarpal bone")
    add("mcf3", "Cabeza del 3.er metacarpiano", en + " third metacarpal bone", ext(V, (0, -1, 0)), "",
        "Mano PA: el rayo central entra por la 3.ª articulación metacarpofalángica.", fem)
    V = mesh(en + " hip bone")
    add("cresta", "Cresta ilíaca", en + " hip bone", ext(V, Y), "L4–L5",
        "Abdomen en decúbito: rayo central a nivel de las crestas. Columna lumbar AP: a nivel de las crestas (L4–L5) o unos 4 cm por encima (L3), según el formato.", fem)
    add("eias", "Espina ilíaca anterosuperior (EIAS)", en + " hip bone", ext(V, Z, top(V, 0.45)), "S1–S2",
        "Referencia para pelvis, cadera y articulaciones sacroilíacas. La pelvis AP se centra a mitad de camino entre las EIAS y la sínfisis del pubis.", fem)
    add("isquion", "Tuberosidad isquiática", en + " hip bone", ext(V, (0, -1, 0)), "",
        "Punto de apoyo al sentarse, unos 4–5 cm por debajo de la sínfisis. Límite inferior en proyecciones de pelvis.", fem)
    V = mesh(en + " femur")
    add("trocanter", "Trocánter mayor", en + " femur", ext(V, (lat, 0.5, 0), top(V, 0.18)), "",
        "Se palpa en la cara lateral de la cadera, aproximadamente a la altura de la sínfisis del pubis. Con rotación interna de 15°–20° de la pierna, el cuello femoral queda paralelo al receptor.", es)
    add("epic-fem-lat", "Epicóndilo lateral del fémur", en + " femur", ext(V, L, bottom(V, 0.09)), "",
        "La línea entre los epicóndilos queda paralela al receptor en la rodilla AP y perpendicular en la lateral.", es)
    add("epic-fem-med", "Epicóndilo medial del fémur", en + " femur", ext(V, M, bottom(V, 0.09)), "",
        "Junto con el lateral define la rotación de la rodilla. En el perfil verdadero los dos cóndilos se superponen.", es)
    V = mesh(en + " patella")
    add("rotula", "Vértice de la rótula", en + " patella", ext(V, (0, -1, 0)), "",
        "Rodilla AP: el rayo central entra aproximadamente 1,5 cm por debajo del vértice de la rótula.", fem)
    V = mesh(en + " tibia")
    band = (V[:, 1] < V[:, 1].max() - 0.07 * np.ptp(V[:, 1])) & top(V, 0.2)
    add("tuberosidad-tibial", "Tuberosidad tibial", en + " tibia", ext(V, Z, band), "",
        "Inserción del tendón rotuliano, por debajo de la rodilla. Referencia para la rodilla lateral y la pierna.", fem)
    add("maleolo-med", "Maléolo medial", en + " tibia", ext(V, (0, -1, 0)), "",
        "Tobillo AP: rayo central a mitad de camino entre los maléolos. En la mortaja, rotación interna de 15°–20° hasta que la línea intermaleolar quede paralela al receptor.", es)
    V = mesh(en + " fibula")
    add("cabeza-perone", "Cabeza del peroné", en + " fibula", ext(V, Y), "",
        "Lado lateral de la rodilla, por debajo de la interlínea. En la rodilla AP queda parcialmente superpuesta a la tibia.", fem)
    add("maleolo-lat", "Maléolo lateral", en + " fibula", ext(V, (0, -1, 0)), "",
        "Más distal y posterior que el medial. Tobillo lateral: el rayo central entra por el maléolo medial.", es)
    V = mesh(en + " calcaneus")
    add("calcaneo", "Tuberosidad del calcáneo", en + " calcaneus", ext(V, (0, 0, -1)), "",
        "Talón. Calcáneo axial plantodorsal: rayo con 40° cefálicos que entra por la base del 3.er metatarsiano.", fem)
    V = mesh(en + " fifth metatarsal bone")
    add("base-5mt", "Base del 5.º metatarsiano", en + " fifth metatarsal bone", ext(V, (lat * 0.6, 0, -1)), "",
        "Tuberosidad palpable en el borde lateral del pie. Debe verse libre en el pie oblicuo; sitio frecuente de fractura.", fem)

# sínfisis: punto medio entre los dos pubis
R, Lh = mesh("right hip bone"), mesh("left hip bone")
pr = ext(R, (1, 0.3, 0.3), bottom(R, 0.5))
pl = ext(Lh, (-1, 0.3, 0.3), bottom(Lh, 0.5))
add("sinfisis", "Sínfisis del pubis", "right hip bone", (pr + pl) / 2, "cóccix",
    "Borde superior palpable en la línea media. Marca el límite inferior del abdomen y de la pelvis; el abdomen en decúbito debe incluirla.")

json.dump({"landmarks": out}, open(os.path.join(OUT, "landmarks.json"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
print(len(out), "reparos")
for o in out:
    print(f"{o['id']:22s} {o['p']}")
