# Integra las secciones sec_<id>.json: arma sections.json y suma sus preguntas y casos
# a quiz.json y cases.json. Se puede volver a correr sin duplicar nada.
import json, os, sys
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web", "content")
ORDER = [("contrastados", "Radioscopía: digestivo, urinario, histerosalpingografía y más"),
         ("densitometria", "DXA: posicionamiento, T-score, errores y control de calidad"),
         ("dental", "Intraorales, panorámica, telerradiografía y CBCT"),
         ("quirofano", "Arco en C, procedimientos y radiografía en cama"),
         ("pediatria", "Inmovilización, técnica y estudios por edad"),
         ("angiografia", "Sala, sustracción digital, procedimientos y dosis"),
         ("nuclear", "Radiofármacos, gammacámara, SPECT y PET-TC"),
         ("radioterapia", "Equipos, simulación, tratamiento y cuidados")]
TYPES = {"cards", "studies", "table", "artifacts"}
load = lambda n: json.load(open(os.path.join(C, n), encoding="utf-8"))
def dump(n, d): json.dump(d, open(os.path.join(C, n), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)

quiz, cases, secs, warn = load("quiz.json"), load("cases.json"), [], []
qids = {q["id"] for q in quiz["questions"]}; cids = {c["id"] for c in cases["cases"]}

def check_q(tag, opts, ans):
    if len(opts) != 4 or not (0 <= ans < 4): warn.append(f"{tag}: opciones/answer inválidos"); return
    L = [len(o) for o in opts]
    if L[ans] > 1.25 * max(l for i, l in enumerate(L) if i != ans): warn.append(f"{tag}: correcta más larga {L} ({ans})")

ONLY = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("--only=")), None)
PREV = {x["id"] for x in (load("sections.json")["sections"] if os.path.exists(os.path.join(C, "sections.json")) else [])}
for sid, sub in ORDER:
    if ONLY and sid not in ONLY and sid not in PREV: continue
    f = f"sec_{sid}.json"
    if not os.path.exists(os.path.join(C, f)): continue
    d = load(f); n_st = 0; seen = set()
    for t in d["tabs"]:
        if t.get("type") not in TYPES: warn.append(f"{sid}/{t.get('id')}: tipo {t.get('type')}")
        if t.get("type") == "studies":
            for x in t["items"]:
                n_st += 1
                if x["id"] in seen: warn.append(f"{sid}: id repetido {x['id']}")
                seen.add(x["id"])
        if t.get("type") == "table" and any(len(r) != len(t["heads"]) for r in t["rows"]): warn.append(f"{sid}/{t['id']}: filas desparejas")
    secs.append({"id": sid, "title": d["title"], "sub": sub})
    nq = nc = 0
    qf = f"quiz_{sid}.json"
    if os.path.exists(os.path.join(C, qf)):
        q = load(qf)
        if not any(t["id"] == sid for t in quiz["topics"]): quiz["topics"].append({"id": sid, "name": q.get("topic", {}).get("name") or d["title"]})
        for x in q["questions"]:
            x["topic"] = sid; check_q(x["id"], x["options"], x["answer"])
            if x["id"] not in qids: quiz["questions"].append(x); qids.add(x["id"]); nq += 1
    cf = f"cases_{sid}.json"
    if os.path.exists(os.path.join(C, cf)):
        for x in load(cf)["cases"]:
            for i, s in enumerate(x["steps"]): check_q(f"{x['id']}#{i}", s["options"], s["answer"])
            if x["id"] not in cids: cases["cases"].append(x); cids.add(x["id"]); nc += 1
    print(f"{sid}: {len(d['tabs'])} pestañas, {n_st} estudios, +{nq} preguntas, +{nc} casos")

dump("sections.json", {"sections": secs}); dump("quiz.json", quiz); dump("cases.json", cases)
print(len(quiz["questions"]), "preguntas,", len(cases["cases"]), "casos,", len(secs), "secciones")
print("\n".join(warn) if warn else "sin avisos")
if "--clean" in sys.argv:
    for sid, _ in ORDER:
        for n in (f"quiz_{sid}.json", f"cases_{sid}.json"):
            p = os.path.join(C, n)
            if os.path.exists(p): os.remove(p)
