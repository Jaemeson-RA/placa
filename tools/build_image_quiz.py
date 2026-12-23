"""Preguntas con imagen (tema "lectura") -> web/content/quiz.json
Cada pregunta usa una imagen del catálogo (web/content/images.json); la explicación empieza con la
descripción del catálogo (tomada de la fuente) y sigue con el signo a reconocer.
    python tools/build_image_quiz.py      (se puede volver a correr: reemplaza las preguntas lec-*)
"""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = "¿Qué hallazgo muestra esta imagen?"
# (imagen, pregunta, correcta, [3 distractores], signo a reconocer, nivel)
Q = [
 ("rx-neumotorax", "¿Qué hallazgo muestra esta radiografía de tórax?", "Neumotórax", ["Derrame pleural", "Neumonía lobar", "Edema pulmonar"],
  "Buscá la línea fina de la pleura visceral separada de la pared y la ausencia de trama vascular por fuera de ella.", 1),
 ("rx-neumotorax-tension", "En esta radiografía portátil, ¿qué hallazgo obliga a avisar de inmediato al médico?", "Neumotórax a tensión", ["Derrame pleural masivo", "Atelectasia lobar", "Cardiomegalia"],
  "Hemitórax hiperclaro sin trama, con el mediastino empujado hacia el lado opuesto: es una urgencia, se avisa sin esperar el informe.", 2),
 ("rx-neumonia-lobar", "¿Qué hallazgo muestra esta radiografía de tórax PA?", "Consolidación del lóbulo superior derecho (neumonía lobar)", ["Neumotórax derecho", "Derrame pleural derecho", "Edema pulmonar bilateral"],
  "Opacidad homogénea que respeta los límites del lóbulo y queda delimitada por la cisura.", 1),
 ("rx-derrame-pleural", "¿Qué hallazgo muestra esta radiografía de tórax de pie?", "Derrame pleural", ["Neumotórax", "Enfisema pulmonar", "Neumoperitoneo"],
  "El líquido borra el seno costofrénico y forma una curva de concavidad superior (menisco). Por eso el tórax se hace de pie siempre que se puede.", 1),
 ("rx-edema-pulmonar", "¿Qué patrón muestra esta radiografía de tórax?", "Edema pulmonar en alas de mariposa", ["Neumonía lobar", "Neumotórax bilateral", "Derrame pleural aislado"],
  "Opacidades bilaterales y simétricas alrededor de los hilios, que respetan la periferia.", 2),
 ("rx-fx-escafoides", "En esta radiografía de muñeca, ¿qué hueso está fracturado?", "Escafoides", ["Semilunar", "Piramidal", "Trapecio"],
  "Si la sospecha clínica sigue y la primera placa es dudosa, se agrega la proyección específica de escafoides (PA con desviación cubital).", 2),
 ("rx-fx-cadera", "¿Qué hallazgo muestra esta radiografía?", "Fractura del cuello femoral", ["Luxación de cadera", "Fractura de la diáfisis femoral", "Fractura de la rama pubiana"],
  "Mirá la interrupción de la cortical y el acortamiento del cuello. Con esta sospecha no se fuerza la rotación del miembro para posicionar.", 1),
 ("rx-fx-clavicula", "¿En qué parte de la clavícula está la fractura?", "En el tercio medio", ["En el extremo esternal", "En el extremo acromial", "En la articulación acromioclavicular"],
  "Es la localización más frecuente de las fracturas de clavícula.", 1),
 ("rx-lux-hombro-anterior", "¿Qué hallazgo muestra esta radiografía de hombro?", "Luxación anterior del hombro", ["Fractura de clavícula", "Luxación acromioclavicular", "Fractura de la escápula"],
  "La cabeza humeral pierde su relación con la glenoides y queda hacia medial e inferior, bajo la apófisis coracoides.", 1),
 ("rx-fx-tobillo", "¿Qué hallazgo muestra esta radiografía de tobillo?", "Fractura de peroné con ensanchamiento de la mortaja", ["Fractura del calcáneo", "Fractura del astrágalo", "Tobillo normal"],
  "Además del trazo, se mira si el espacio de la mortaja deja de ser uniforme: indica lesión inestable.", 2),
 ("rx-fx-metacarpiano", "¿Qué fractura muestra esta radiografía de mano?", "Fractura del quinto metacarpiano (del boxeador)", ["Fractura del escafoides", "Fractura de la falange distal del pulgar", "Fractura del primer metacarpiano"],
  "Fractura del cuello del quinto metacarpiano con angulación de la cabeza hacia palmar.", 1),
 ("rx-obstruccion-intestinal", "¿Qué muestra esta radiografía de abdomen de pie?", "Niveles hidroaéreos por obstrucción intestinal", ["Neumoperitoneo", "Abdomen normal", "Litiasis renal bilateral"],
  "Asas dilatadas con niveles líquido-aire: solo se ven con rayo horizontal (de pie o en decúbito lateral).", 2),
 ("rx-neumoperitoneo", "¿Qué hallazgo muestra esta imagen?", "Aire libre en la cavidad abdominal (neumoperitoneo)", ["Obstrucción intestinal", "Derrame pleural", "Neumotórax"],
  "El aire libre indica perforación de víscera hueca: se avisa de inmediato.", 2),
 ("rx-cuerpo-extrano", "¿Qué muestra esta radiografía de un niño?", "Cuerpo extraño radiopaco (una moneda) en el esófago", ["Electrodo de monitoreo sobre la piel", "Calcificación ganglionar", "Botón de la ropa fuera del paciente"],
  "Una imagen redonda, densa y de bordes netos proyectada sobre la línea media. Antes de disparar se retiran ropa y objetos para no confundir.", 1),
 ("rx-escoliosis", "¿Qué alteración muestra esta radiografía de columna?", "Escoliosis", ["Espondilolistesis", "Fractura por aplastamiento", "Hiperlordosis"],
  "Curvatura lateral de la columna en el plano frontal. Los estudios de escoliosis se hacen de pie.", 1),
 ("rx-artrosis-rodilla", "¿Qué muestra esta radiografía de rodilla?", "Artrosis", ["Fractura de la meseta tibial", "Luxación de rótula", "Rodilla normal"],
  "Signos clásicos: pinzamiento del espacio articular, osteofitos y esclerosis subcondral.", 1),
 ("rx-marcapasos", "¿Qué dispositivo se ve en esta radiografía de tórax?", "Marcapasos con su electrodo", ["Tubo de drenaje pleural", "Tubo endotraqueal", "Sonda nasogástrica"],
  "Generador subcutáneo en la región pectoral y electrodo que llega al corazón por vía venosa. Importa además porque condiciona una eventual resonancia.", 1),
 ("rx-tubo-endotraqueal", "¿Qué dispositivos se ven en esta radiografía de tórax?", "Tubo endotraqueal y sonda nasogástrica", ["Marcapasos y catéter venoso central", "Dos tubos de drenaje pleural", "Catéter implantable con reservorio"],
  "En las placas de control en terapia se incluye todo el recorrido de los dispositivos, porque el estudio se pide justamente para ver su posición.", 2),
 ("rx-fx-costal", "¿Qué hallazgo muestra esta radiografía de tórax?", "Fractura costal", ["Neumonía", "Derrame pleural", "Cardiomegalia"],
  "Interrupción de la cortical de un arco costal. Siempre se busca además un neumotórax asociado.", 2),
 ("rx-senos-waters", "¿Qué proyección de senos paranasales es esta?", "Waters (occipitomentoniana)", ["Caldwell (occipitofrontal)", "Lateral de cráneo", "Towne (anteroposterior axial)"],
  "En Waters los peñascos quedan proyectados por debajo de los senos maxilares, que se ven despejados.", 2),
 ("rx-hombro-ap-normal", "Esta es una AP verdadera de hombro (Grashey). ¿Qué lo confirma en la imagen?", "El espacio glenohumeral se ve abierto, sin superposición", ["La clavícula queda horizontal", "El acromion tapa la cabeza humeral", "La escápula se ve de perfil, en Y"],
  "Al rotar al paciente hacia el lado a estudiar, el rayo queda tangente a la glenoides y la interlínea se abre.", 2),
 ("rx-codo-lat-normal", "¿Qué proyección de codo es esta?", "Lateral, con el codo flexionado", ["Anteroposterior en extensión", "Oblicua externa", "Axial"],
  "En una lateral correcta los epicóndilos quedan superpuestos y el olécranon se ve de perfil.", 1),
 ("rx-muneca-lat-normal", "¿Qué proyección de muñeca es esta?", "Lateral", ["Posteroanterior", "Oblicua", "Proyección de escafoides"],
  "En la lateral, el radio y el cúbito distales se superponen y el carpo se ve de perfil.", 1),
 ("rx-cervical-lat-normal", "En una lateral de columna cervical como esta, ¿hasta dónde tiene que verse?", "Hasta la unión C7-T1", ["Hasta C5", "Hasta C6", "Alcanza con ver la odontoides"],
  "Si los hombros tapan C7-T1 se tracciona de los brazos o se agrega la proyección del nadador.", 1),
 ("tc-hematoma-epidural", "¿Qué muestra esta TC de cráneo?", "Hematoma epidural", ["Hematoma subdural", "Infarto isquémico", "Hemorragia subaracnoidea"],
  "Colección hiperdensa con forma de lente biconvexa pegada a la tabla interna.", 2),
 ("tc-hematoma-subdural", "¿Qué muestra esta TC de cráneo?", "Hematoma subdural con efecto de masa", ["Hematoma epidural", "Hidrocefalia", "Estudio normal"],
  "Colección en semiluna que sigue la convexidad del hemisferio; mirá también la desviación de la línea media.", 2),
 ("tc-hsa", "¿Qué muestra esta TC de cráneo sin contraste?", "Hemorragia subaracnoidea", ["Infarto isquémico", "Hematoma epidural", "Calcificaciones normales"],
  "La sangre aguda es hiperdensa y ocupa los espacios donde normalmente hay líquido cefalorraquídeo.", 2),
 ("tc-acv-isquemico", "¿Qué muestra esta TC de cráneo?", "Infarto isquémico en el territorio de la arteria cerebral media", ["Hematoma subdural", "Hemorragia subaracnoidea", "Estudio normal"],
  "El infarto establecido se ve hipodenso y respeta un territorio vascular.", 2),
 ("tc-tep", "¿Qué muestra esta angio-TC de tórax?", "Tromboembolismo pulmonar", ["Disección aórtica", "Neumotórax", "Neumonía"],
  "El trombo se ve como un defecto de relleno oscuro dentro de la arteria pulmonar llena de contraste.", 2),
 ("tc-neumotorax", "¿Qué muestra esta TC de tórax?", "Neumotórax", ["Derrame pleural", "Tromboembolismo pulmonar", "Consolidación pulmonar"],
  "Aire (negro, sin trama pulmonar) entre el pulmón y la pared torácica.", 1),
 ("tc-apendicitis", "¿Qué muestra esta TC de abdomen?", "Apendicitis aguda", ["Litiasis ureteral", "Aneurisma de aorta", "Estudio normal"],
  "Apéndice engrosado, de diámetro aumentado.", 2),
 ("tc-litiasis-ureteral", "¿Qué muestra esta TC de abdomen?", "Un cálculo en el uréter", ["Apendicitis aguda", "Aneurisma de aorta abdominal", "Quiste renal simple"],
  "El cálculo se ve como un punto hiperdenso en el trayecto del uréter. Este estudio se hace sin contraste, justamente para no taparlo.", 2),
 ("tc-diseccion-aortica", "¿Qué muestra esta TC de tórax con contraste?", "Disección aórtica", ["Tromboembolismo pulmonar", "Aneurisma sin disección", "Neumotórax"],
  "Una línea fina (colgajo intimal) divide la aorta en dos luces.", 3),
 ("tc-aneurisma-aorta", "¿Qué muestra esta TC de abdomen?", "Aneurisma de aorta abdominal", ["Apendicitis aguda", "Litiasis ureteral", "Obstrucción intestinal"],
  "Aorta muy dilatada; la luz con contraste es más chica que el diámetro total porque hay trombo en la pared.", 2),
 ("tc-fx-vertebral", "¿En qué plano está reconstruida esta TC de columna?", "Sagital", ["Axial", "Coronal", "Oblicuo"],
  "El plano sagital muestra la columna de perfil y es el mejor para ver la alineación y la altura de los cuerpos vertebrales.", 1),
 ("tc-artefacto-metal", "¿Qué artefacto se ve en esta TC?", "Estrías por endurecimiento del haz debidas a metal", ["Artefacto de movimiento", "Artefacto en anillo", "Volumen parcial"],
  "Bandas claras y oscuras que salen de una prótesis metálica. Se atenúan con algoritmos de reducción de artefacto metálico y subiendo el kV.", 2),
 ("tc-artefacto-movimiento", "¿Por qué este estudio de TC no es valorable?", "Por artefacto de movimiento del paciente", ["Por endurecimiento del haz", "Por falta de contraste", "Por un detector descalibrado"],
  "Contornos dobles y bandas. Se previene explicando, inmovilizando y acortando el tiempo de adquisición.", 1),
 ("tc-coronal-abdomen", "¿En qué plano está esta imagen de TC?", "Coronal", ["Axial", "Sagital", "Oblicuo"],
  "El plano coronal divide el cuerpo en anterior y posterior: se ve al paciente de frente.", 1),
 ("rm-cerebro-t1-axial", "¿Qué secuencia de RM es esta?", "T1", ["T2", "FLAIR", "Difusión"],
  "En T1 el líquido cefalorraquídeo se ve oscuro y la sustancia blanca más clara que la gris.", 1),
 ("rm-cerebro-t2-axial", "¿Qué secuencia de RM es esta?", "T2", ["T1", "FLAIR", "Densidad protónica con saturación grasa"],
  "En T2 el líquido cefalorraquídeo se ve brillante.", 1),
 ("rm-cerebro-flair", "¿Qué secuencia de RM es esta?", "FLAIR", ["T1", "T2", "Difusión"],
  "FLAIR tiene contraste tipo T2, pero con la señal del líquido cefalorraquídeo anulada (ventrículos oscuros).", 2),
 ("rm-cerebro-sagital-t1", "¿En qué plano está esta imagen de RM de cerebro?", "Sagital", ["Axial", "Coronal", "Oblicuo"],
  "El plano sagital divide en derecha e izquierda: se ve el perfil, con el cuerpo calloso y el tronco encefálico.", 1),
 ("rm-rotura-lca", "¿Qué muestra esta RM de rodilla?", "Rotura del ligamento cruzado anterior", ["Rotura del tendón rotuliano", "Rodilla normal", "Fractura de rótula"],
  "El ligamento pierde su trayecto continuo y tenso entre el fémur y la tibia.", 3),
 ("rm-cervical-sagital", "¿Qué muestra esta RM de columna cervical?", "Hernia discal", ["Fractura vertebral", "Estudio normal", "Escoliosis"],
  "El disco sobresale hacia el canal y contacta la médula.", 2),
 ("rm-colangio", "¿Qué estudio de RM es este?", "Colangiopancreatografía por RM (colangio-RM)", ["Angio-RM de aorta abdominal", "Uro-RM", "RM de columna lumbar"],
  "Secuencias muy potenciadas en T2: el líquido quieto (bilis, jugo pancreático) brilla y el resto queda oscuro. No lleva contraste.", 2),
 ("rm-lumbar-sagital-t2", "En esta RM de columna lumbar, ¿qué indica que es una secuencia T2?", "El líquido cefalorraquídeo se ve brillante", ["La grasa se ve negra", "El hueso cortical se ve brillante", "Los discos se ven todos negros"],
  "En T2 el líquido del saco dural es hiperintenso; los discos bien hidratados también se ven claros.", 1),
 ("rm-cerebro-dwi-acv", "¿Qué muestra este estudio de RM con difusión?", "Infarto cerebral agudo", ["Hematoma epidural", "Estudio normal", "Hidrocefalia"],
  "El infarto agudo restringe la difusión: brilla en DWI y se ve oscuro en el mapa ADC.", 3),
 ("mamo-mlo", "¿Qué proyección mamográfica es esta?", "Oblicua mediolateral (MLO)", ["Craneocaudal (CC)", "Lateral estricta", "Compresión localizada"],
  "En la MLO se ve el músculo pectoral como una banda oblicua en la parte superior de la imagen.", 1),
 ("mamo-cc", "¿Qué proyección mamográfica es esta?", "Craneocaudal (CC)", ["Oblicua mediolateral (MLO)", "Lateral estricta", "Proyección axilar"],
  "En la CC la mama se ve de arriba abajo, con el pezón de perfil y sin la banda oblicua del pectoral.", 1),
 ("eco-litiasis-vesicular", "¿Qué muestra esta ecografía de vesícula?", "Litiasis vesicular", ["Vesícula normal", "Quiste hepático", "Hidronefrosis"],
  "Imagen ecogénica dentro de la vesícula; lo típico del cálculo es la sombra acústica posterior.", 1),
 ("dexa-densitometria", "¿Qué estudio es este?", "Densitometría ósea (DEXA)", ["Centellograma óseo", "Radiografía panorámica", "TC de columna"],
  "Se miden la columna lumbar y el fémur proximal con dos energías de rayos X y dosis muy baja.", 1),
 ("pet-tc", "¿Qué modalidad muestra esta imagen?", "PET/TC", ["RM funcional", "Angiografía digital", "Ecografía Doppler"],
  "Fusiona el mapa metabólico del PET (en color) con la anatomía de la TC.", 1),
 ("angiografia-dsa", "¿Qué estudio muestra esta imagen?", "Angiografía selectiva con contraste", ["Urograma excretor", "Colangiografía", "TC con reconstrucción 3D"],
  "El contraste se inyecta por un catéter colocado en la arteria y dibuja solo ese árbol vascular.", 2),
 ("fluoro-transito-baritado", "¿Qué tipo de estudio es este?", "Estudio digestivo con contraste baritado", ["Urograma excretor", "Colangiografía", "Mielografía"],
  "El bario, radiopaco, moldea la luz del tubo digestivo.", 1),
]


def main():
    imgs = {i["id"]: i for i in json.load(open(os.path.join(R, "web", "content", "images.json"), encoding="utf-8"))["images"]}
    p = os.path.join(R, "web", "content", "quiz.json")
    qz = json.load(open(p, encoding="utf-8"))
    qz["questions"] = [q for q in qz["questions"] if not q["id"].startswith("lec-")]
    qz["topics"] = [t for t in qz["topics"] if t["id"] != "lectura"]
    qz["topics"].insert(0, {"id": "lectura", "name": "Lectura de imágenes"})
    seen = set()
    for n, (img, q, good, bad, sign, lvl) in enumerate(Q):
        assert img in imgs, img
        assert img not in seen, img
        seen.add(img)
        assert len(bad) == 3 and good not in bad
        k = (n * 7 + 3) % 4
        opts = bad[:k] + [good] + bad[k:]
        finding = imgs[img]["finding"].strip()
        if not finding.endswith("."): finding += "."
        qz["questions"].append({"id": "lec-" + img, "topic": "lectura", "level": lvl, "q": q, "image": img,
                                "options": opts, "answer": k, "explain": finding + " " + sign})
    json.dump(qz, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(Q), "preguntas con imagen;", len(qz["questions"]), "en total")


if __name__ == "__main__":
    main()
