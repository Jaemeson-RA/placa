# -*- coding: utf-8 -*-
# Lot 2 (execute par make_selection.py)
a("rm-cerebro-dwi-acv", "Unilateraler Anteriorinfarkt 70M - MR DWI ADC TOF - 001.jpg", "rm", "cabeza", False, "RM de cerebro (montaje de 3 imágenes): infarto de la arteria cerebral anterior izquierda. Izquierda: DWI con hiperintensidad en el lóbulo frontal izquierdo; centro: mapa ADC hipointenso (restricción de la difusión); derecha: angio-RM TOF.")
a("rm-hombro", "MRI. Anterior sublabral recess..jpg", "rm", "msup", True, "RM de hombro: receso sublabral anterior (variante anatómica).")
a("eco-litiasis-vesicular", "Gallstone 0407115810734.jpg", "eco", "abdomen", False, "Ecografía de la vesícula biliar con litiasis (cálculo biliar).")
a("eco-abdomen-higado-normal", "Ultrasonography of a normal liver.jpg", "eco", "abdomen", True, "Ecografía abdominal de un hígado normal en un varón de 31 años, plano sagital en la línea medioclavicular.")
a("dexa-densitometria", "Morbus Fabry DXA 01.jpg", "dexa", "otro", False, "Densitometría ósea (DEXA) del cuello femoral (A) y de la columna lumbar (B): T-scores de -4,2 y -4,3 en un varón de 53 años con enfermedad de Fabry.")
a("pet-tc", "Petct1.jpg", "pet", "otro", False, "Imagen PET/TC: los mapas de color muestran la actividad metabólica superpuesta a la imagen de TC.")
a("angiografia-dsa", "Angiografía selectiva renal.jpg", "angio", "abdomen", False, "Angiografía selectiva renal.")
a("fluoro-transito-baritado", "Radiology 0003 Nevit.jpg", "fluoro", "abdomen", False, "Serie gastrointestinal alta con contraste baritado.")
a("equipo-rx", "Fluoroscopy room with control space.jpg", "equipo", "otro", True, "Sala de radioscopia (fluoroscopia) con puesto de control separado por vidrio plomado.")
a("equipo-tc", "US Navy 030309-N-6077T-012 The ship's Computerized Axial Tomography, (CAT), Scan is capable of locating and imaging internal injuries.jpg", "equipo", "otro", True, "Tomógrafo computarizado (TC) a bordo del buque hospital USNS Comfort.")
a("equipo-rm", "HITACHI, Magnetic Resonance Imaging System, ECHELON OVAL,.jpg", "equipo", "otro", True, "Equipo de resonancia magnética Hitachi ECHELON OVAL.")
a("equipo-arco-c", "Mobile X-ray machine.jpg", "equipo", "otro", True, "Arco en C móvil de fluoroscopia.")
a("equipo-ecografo", "MedicalSonographicScanner.jpg", "equipo", "otro", True, "Ecógrafo Toshiba SSA-270A.")

# ---------- Corrections apres verification visuelle (planches 06-14)
_ANNOT = {"rx-fx-costal", "rx-neumoperitoneo", "tc-acv-isquemico", "tc-aneurisma-aorta", "tc-apendicitis",
          "tc-diseccion-aortica", "tc-hematoma-subdural", "tc-litiasis-ureteral", "tc-tep",
          "angiografia-dsa", "eco-litiasis-vesicular", "rm-artefacto-metal", "rm-artefacto-movimiento",
          "rm-cerebro-dwi-acv", "rm-hombro", "dexa-densitometria"}
for _e in S:
    if _e["id"] in _ANNOT: _e["annotated"] = True

_FIND = {
 "fluoro-transito-baritado": "Estudio con contraste baritado (serie gastrointestinal alta); las dos imágenes muestran el esófago opacificado con bario. Nota manuscrita en la placa: varón de 42 años con dificultad para tragar.",
 "rm-hombro": "Artro-RM de hombro derecho, cortes coronales (DP con saturación grasa y T1 con saturación grasa): receso sublabral anterior (variante anatómica), señalado con flecha.",
}
for _e in S:
    if _e["id"] in _FIND: _e["finding"] = _FIND[_e["id"]]
