# -*- coding: utf-8 -*-
"""Collecte des candidats par id (cache dans _tmp/cands.json). Usage: find_candidates.py [id-prefix ...]"""
import json, os, sys, re
import commons as C
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_tmp", "cands.json")
Q = {
 "rx-torax-pa-normal": ["c:X-rays of normal chest"],
 "rx-abdomen-normal": ["c:X-rays of the abdomen"],
 "rx-mano-pa-normal": ["c:X-rays of normal hands"],
 "rx-muneca-pa-normal": ["c:X-rays of normal wrists"],
 "rx-codo-ap-normal": ["c:X-rays of normal elbows"],
 "rx-hombro-ap-normal": ["c:X-rays of normal shoulders"],
 "rx-rodilla-ap-normal": ["c:X-rays of normal knees"],
 "rx-tobillo-ap-normal": ["c:X-rays of normal ankles in adults"],
 "rx-pie-normal": ["c:X-rays of normal feet by dorsoplantar projection", "c:X-rays of normal feet by lateral projection"],
 "rx-pelvis-ap-normal": ["c:X-rays of normal pelvises", "c:X-rays of normal pelvises in males at 18 years by anteroposterior view", "c:X-rays of the pelvic region"],
 "rx-cadera-normal": ["c:X-rays of the hips"],
 "rx-cervical-lat-normal": ["c:X-rays of normal cervical spines in males at 20 years by lateral view", "c:X-rays of normal cervical spines in males at 20 years by anteroposterior view"],
 "rx-lumbar-lat-normal": ["c:Lateral X-rays of the lumbar spine", "c:X-rays of the spine"],
 "rx-craneo-lat-normal": ["c:Lateral x-rays of the head", "c:X-rays of the head"],
 "rx-senos-waters": ["c:X-rays of maxillary sinusitis", "c:X-rays of sinusitis", "c:X-rays of diseases and disorders of paranasal sinuses"],
 "rx-neumonia-lobar": ["c:X-rays of pneumonia", "c:X-rays of bacterial pneumonia"],
 "rx-derrame-pleural": ["c:X-rays of pleural effusion"],
 "rx-edema-pulmonar": ["c:X-rays of pulmonary edema", "c:X-rays of cardiomegaly"],
 "rx-fx-colles": ["c:X-rays of Colles' fracture", "c:X-rays of fractures of lower end of the human radius"],
 "rx-fx-escafoides": ["c:X-rays of human scaphoid fractures"],
 "rx-fx-cadera": ["c:X-rays of fractures of the human hip"],
 "rx-fx-clavicula": ["c:X-rays of fractures of the human clavicle"],
 "rx-lux-hombro-anterior": ["c:X-rays of the glenohumeral joint dislocation", "c:X-rays of shoulder luxation"],
 "rx-fx-tobillo": ["c:X-rays of bimalleolar fracture", "c:X-rays of lateral malleolus fractures", "c:X-rays of trimalleolar fracture"],
 "rx-fx-metacarpiano": ["c:X-rays of boxer fractures", "c:X-rays of human metacarpus fractures"],
 "rx-obstruccion-intestinal": ["c:X-rays of intestinal obstruction", "c:X-rays of ileus"],
 "rx-neumoperitoneo": ["c:X-rays of pneumoperitoneum"],
 "rx-cuerpo-extrano": ["c:X-rays of esophageal foreign bodies", "c:X-rays of foreign bodies in the gastrointestinal tract", "c:X-rays of abdominal foreign bodies"],
 "rx-escoliosis": ["c:X-rays of scoliosis"],
 "rx-artrosis-rodilla": ["c:X-rays of knee osteoarthritis"],
 "rx-marcapasos": ["c:X-rays of pacemakers"],
 "rx-tubo-endotraqueal": ["c:X-rays of tracheal tube"],
 "rx-fx-costal": ["c:X-rays of fractures of the human ribs"],
 "tc-cerebro-normal": ["c:Computed tomography of normal brain in axial plane (case 1)", "c:Computed tomography images of Mikael Häggström's brain"],
 "tc-hematoma-epidural": ["c:CT images of epidural hematoma"],
 "tc-hematoma-subdural": ["c:CT images of subdural hematoma"],
 "tc-hsa": ["c:CT images of subarachnoid hemorrhage"],
 "tc-acv-isquemico": ["c:CT images of cerebral infarction", "c:CT images of stroke", "c:CT images of brain ischemia"],
 "tc-torax": ["c:Computed tomography images of the thorax"],
 "tc-tep": ["c:CT images of pulmonary embolism"],
 "tc-neumotorax": ["c:CT images of pneumothorax"],
 "tc-abdomen-portal-normal": ["c:CT images of a normal abdomen and pelvis"],
 "tc-apendicitis": ["c:CT images of appendicitis"],
 "tc-litiasis-ureteral": ["c:CT images of stones in ureter", "c:CT images of kidney stone disease"],
 "tc-diseccion-aortica": ["c:CT images of aortic dissection", "c:CT images of thoracic aortic dissection"],
 "tc-aneurisma-aorta": ["c:CT images of abdominal aortic aneurysms"],
 "tc-fx-vertebral": ["c:CT images of fractures of lumbar vertebra", "c:CT images of fractures of thoracic vertebra", "c:CT images of fractures of cervical vertebra"],
 "tc-artefacto": ["c:Artifacts in computed tomography"],
 "tc-coronal-abdomen": ["c:Computed tomography of abdomen and pelvis in coronal plane"],
 "rm-cerebro-t1-axial": ["c:MRI Brain T1 Axial"],
 "rm-cerebro-t2-axial": ["c:MRI Brain T2 Axial"],
 "rm-cerebro-flair": ["c:MRI Brain Flair Axial"],
 "rm-cerebro-dwi-acv": ["c:MRI of cerebral infarction", "c:MRI of stroke", "c:MRI of brain ischemia"],
 "rm-cerebro-sagital-t1": ["c:MRI Brain T1 Sag"],
 "rm-lumbar": ["c:Magnetic resonance imaging of the lumbar spine"],
 "rm-hernia-discal": ["c:MRI of lumbar disc herniation"],
 "rm-rodilla-sagital-normal": ["c:Magnetic resonance imaging of the knee", "c:MRI of the human knee"],
 "rm-rotura-lca": ["c:MRI of anterior cruciate ligament injuries", "c:MRI of knee injuries"],
 "rm-rotura-menisco": ["c:MRI of tears of meniscus"],
 "rm-hombro": ["c:Magnetic resonance imaging of the shoulder", "c:MRI of rotator cuff tear"],
 "rm-cervical-sagital": ["c:Magnetic resonance imaging of the cervical spine", "c:MRI of cervical disc herniation"],
 "rm-artefacto": ["c:Artifacts in magnetic resonance imaging"],
 "rm-colangio": ["c:Magnetic resonance cholangiopancreatography"],
 "rm-angio-cerebral": ["c:Magnetic resonance angiography"],
 "mamo": ["c:Mammography", "c:Mammographic images of dense breasts"],
 "eco-litiasis-vesicular": ["c:Ultrasound images of cholelithiasis", "c:Ultrasound images of gallstone disease"],
 "eco-abdomen-higado-normal": ["c:Ultrasound images of normal livers", "c:Ultrasound images of livers"],
 "fluoro": ["c:Fluoroscopy", "c:Barium swallow", "c:Barium enema"],
 "dexa-densitometria": ["c:Dual-energy X-ray absorptiometry", "c:Dual-energy X-ray absorptiometry images", "c:Dual-energy X-ray absorptiometry images of osteoporosis"],
 "pet-tc": ["c:PET-CT images", "c:PET/CT imaging", "c:PET images"],
 "angiografia-dsa": ["c:Angiography"],
 "equipo-rx": ["c:Radiography equipment"],
 "equipo-tc": ["c:CT scanners", "c:Computed tomography equipment"],
 "equipo-rm": ["c:MRI scanners", "c:Magnetic resonance imaging equipment"],
 "equipo-arco-c": ["c:Fluoroscopy equipment"],
 "equipo-mamografo": ["c:Mammography facilities"],
 "equipo-ecografo": ["c:Medical ultrasound equipment", "c:Ultrasound machine"],
}
PREF = ["häggström", "hellerhoff", "heilman", "nevit", "glitzy"]
def score(it):
    s = 0
    a = it["author"].lower()
    if any(p in a for p in PREF): s += 3
    if min(it["w"] or 0, it["h"] or 0) >= 600: s += 2
    if re.search(r"annotat|labell?ed|arrow|mark|und |collage| and CT| \+ ", it["title"], re.I): s -= 3
    if it["mime"] == "image/gif": s -= 3
    return s
def main():
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    args = sys.argv[1:]
    n = int(os.environ.get("N", "7"))
    for k, qs in Q.items():
        if args and not any(k.startswith(a) for a in args): continue
        seen, items = set(), []
        for q in qs:
            if q not in cache:
                try: cache[q] = C.category(q[2:]) if q[0] == "c" else C.search(q[2:], 25)
                except C.Busy: print("  [busy]", q, file=sys.stderr); continue
                json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            for i, it in enumerate(cache[q]):
                if it["title"] in seen or not C.license_ok(it["license"]): continue
                if it["mime"] not in ("image/jpeg", "image/png", "image/tiff", "image/gif"): continue
                seen.add(it["title"]); it["_o"] = i; items.append(it)
        flt = os.environ.get("F")
        if flt: items = [it for it in items if re.search(flt, it["title"] + " " + it["desc"], re.I)]
        items.sort(key=lambda it: (-score(it), it["_o"]))
        print("##", k, f"({len(items)})")
        for it in items[:n]:
            print(f' {it["title"][5:]} | {it["w"]}x{it["h"]} | {it["license"]} | {it["author"][:10]} | {it["desc"][:int(os.environ.get("D","55"))]}')
if __name__ == "__main__":
    main()
