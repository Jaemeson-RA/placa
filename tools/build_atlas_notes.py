# -*- coding: utf-8 -*-
"""Genera web/content/atlas_notes.json y verifica los "match" contra _parts.tsv.

Convención de "match" (sobre el nombre INGLÉS del TSV, tal cual, en minúsculas) :
  - "texto"   -> la ficha se aplica si el nombre contiene esa subcadena ;
  - "=texto"  -> la ficha se aplica solo si el nombre es EXACTAMENTE ese texto
                 (necesario p. ej. para "left tibia", que es subcadena de
                 "left tibialis anterior", o para las vértebras, cuyo nombre
                 está contenido en el de su disco intervertebral).
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(HERE, "_parts.tsv")
OUT = os.path.join(HERE, "..", "web", "content", "atlas_notes.json")

NOTES = []


def N(match, title, what, rx, tc, rm, patho):
    NOTES.append({"match": match, "title": title, "what": what,
                  "rx": rx, "tc": tc, "rm": rm, "patho": patho})


def LR(x):
    return ["=left " + x, "=right " + x]


ORD = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh",
       "eighth", "ninth", "tenth", "eleventh", "twelfth"]

# =====================================================================
# CRÁNEO Y CARA
# =====================================================================
N(["frontal bone"], "Hueso frontal",
  "Hueso impar que forma la frente y el techo de las órbitas. Contiene los senos frontales y se articula con los parietales por la sutura coronal.",
  "Cráneo frente y perfil; los senos frontales se estudian en frontonasoplaca (Caldwell). Los senos son muy variables en tamaño y pueden ser asimétricos o estar ausentes.",
  "Método de elección en trauma (ventana ósea, reconstrucciones multiplanares y 3D). Importa diferenciar el compromiso de la pared anterior y de la pared posterior del seno frontal.",
  "Poco útil para la cortical; se usa para valorar complicaciones intracraneales u orbitarias de una sinusitis o un tumor.",
  ["Fractura de la bóveda o del seno frontal", "Sinusitis frontal", "Osteoma del seno frontal", "Mucocele"])

N(["parietal bone"], "Hueso parietal",
  "Hueso par que forma la mayor parte de la bóveda craneal. Se une al frontal por la sutura coronal, al contralateral por la sagital y al occipital por la lambdoidea.",
  "Cráneo frente y perfil. No confundir suturas ni surcos vasculares (arteria meníngea media) con trazos de fractura: la fractura es más radiolúcida, de bordes netos y no tiene bordes esclerosos.",
  "TC sin contraste con ventana ósea es el estudio inicial en trauma de cráneo; con ventana de parénquima muestra el hematoma asociado.",
  "La médula ósea del diploe se valora en T1; útil ante sospecha de lesión infiltrativa.",
  ["Fractura lineal o con hundimiento", "Hematoma extradural asociado a fractura", "Lesiones líticas (metástasis, mieloma)", "Cefalohematoma calcificado"])

N(["occipital bone"], "Hueso occipital",
  "Hueso impar posteroinferior del cráneo. Rodea el foramen magno y sus cóndilos se articulan con el atlas; la protuberancia occipital externa es palpable.",
  "Incidencia de Towne (frontal con angulación caudal) y perfil. En niños hay suturas accesorias y huesos wormianos que simulan fracturas.",
  "Evalúa fracturas de la escama y de los cóndilos occipitales y la unión craneocervical con reconstrucciones sagitales y coronales.",
  "Estudio de la unión craneocervical y de la fosa posterior (plano sagital).",
  ["Fractura occipital", "Fractura de cóndilo occipital", "Malformación de Chiari (descenso amigdalino por el foramen magno)", "Invaginación basilar"])

N(["temporal bone"], "Hueso temporal",
  "Hueso par de la base y la pared lateral del cráneo. Aloja el oído medio e interno en el peñasco; incluye la apófisis mastoides (palpable detrás de la oreja) y la cavidad glenoidea de la articulación temporomandibular.",
  "Las incidencias clásicas de mastoides (Schüller, Stenvers) han sido reemplazadas casi por completo por la TC.",
  "TC de alta resolución de peñascos, cortes finos (≤1 mm) con algoritmo óseo y reconstrucciones axiales y coronales: cadena osicular, celdas mastoideas, conducto auditivo interno.",
  "RM de ángulo pontocerebeloso y conducto auditivo interno con secuencias T2 de alta resolución y T1 con gadolinio para nervios VII y VIII y laberinto.",
  ["Fractura del peñasco", "Otomastoiditis", "Colesteatoma", "Schwannoma vestibular"])

N(["sphenoid bone"], "Esfenoides",
  "Hueso impar central de la base del cráneo. Su cuerpo contiene el seno esfenoidal y la silla turca (aloja la hipófisis); las alas mayores y menores forman parte de la órbita y de la fosa craneal media.",
  "En el perfil de cráneo se ve la silla turca y el seno esfenoidal.",
  "Valora fracturas de base de cráneo, neumatización del seno y forámenes (canal óptico, redondo, oval). Indispensable antes de la cirugía endoscópica.",
  "Estudio de la región selar y de los senos cavernosos (cortes finos sagitales y coronales).",
  ["Fractura de base de cráneo", "Sinusitis esfenoidal", "Agrandamiento o erosión de la silla turca por adenoma hipofisario", "Meningioma del ala esfenoidal"])

N(["ethmoid"], "Etmoides",
  "Hueso impar, liviano, situado entre las órbitas. La lámina cribosa forma el techo de las fosas nasales; las masas laterales contienen las celdillas etmoidales.",
  "Frontonasoplaca y mentonasoplaca dan una visión limitada por superposición.",
  "TC de senos paranasales sin contraste con reconstrucción coronal: complejo osteomeatal, lámina papirácea y lámina cribosa. Es el mapa prequirúrgico de la cirugía endoscópica.",
  "Diferencia secreciones de tumor y valora la extensión orbitaria o intracraneal.",
  ["Sinusitis etmoidal", "Poliposis nasosinusal", "Fractura de la pared medial de la órbita (lámina papirácea)", "Fístula de LCR por la lámina cribosa"])

N(["maxilla"], "Maxilar",
  "Hueso par del tercio medio de la cara. Contiene el seno maxilar, forma el piso de la órbita y la mayor parte del paladar duro, y aloja los dientes superiores.",
  "Mentonasoplaca (Waters) para senos maxilares y piso de órbita; radiografía panorámica para la arcada dentaria.",
  "TC de macizo facial con reconstrucciones coronales y 3D en trauma; TC de senos paranasales para patología inflamatoria.",
  "Caracteriza masas y su extensión a partes blandas.",
  ["Sinusitis maxilar (nivel hidroaéreo, engrosamiento mucoso)", "Fracturas de Le Fort", "Fractura del piso de la órbita (blow-out)", "Quiste de retención o pólipo"])

N(["zygomatic bone"], "Hueso cigomático (malar)",
  "Hueso par que forma el pómulo y parte del reborde y la pared lateral de la órbita. Su apófisis temporal se une al temporal para formar el arco cigomático.",
  "Mentonasoplaca (Waters) y submentovértex (Hirtz) para los arcos cigomáticos.",
  "TC de macizo facial con reconstrucción 3D: define el desplazamiento del complejo cigomático-maxilar.",
  None,
  ["Fractura del complejo cigomático-maxilar (trípode)", "Fractura aislada del arco cigomático"])

N(["nasal bone"], "Huesos nasales (propios de la nariz)",
  "Dos pequeños huesos que forman el dorso óseo de la nariz; se articulan con el frontal y con la apófisis frontal del maxilar.",
  "Perfil de huesos propios con técnica de partes blandas (bajo kV) y, como complemento, mentonasoplaca. Las suturas y el surco del nervio nasociliar no deben confundirse con fracturas.",
  "Indicada si se sospechan fracturas asociadas del macizo facial o del tabique.",
  None,
  ["Fractura de huesos propios", "Fractura naso-órbito-etmoidal", "Desviación o hematoma del tabique asociados"])

N(["mandible"], "Mandíbula",
  "Único hueso móvil de la cara. Consta de cuerpo, ángulo, rama, apófisis coronoides y cóndilo, que se articula con el temporal (ATM). El conducto mandibular lleva el nervio alveolar inferior.",
  "Radiografía panorámica (ortopantomografía) como base; PA de mandíbula, oblicuas laterales y Towne para cóndilos. Por ser un arco, suele fracturarse en dos sitios: buscar siempre el segundo trazo.",
  "TC con reconstrucciones multiplanares y 3D en trauma; TC de haz cónico (cone beam) en odontología e implantes.",
  "RM de ATM (boca cerrada y abierta) para el disco articular; también para la médula ósea y tumores.",
  ["Fractura de cóndilo, ángulo o parasínfisis", "Luxación temporomandibular", "Quistes y tumores odontogénicos", "Osteomielitis / osteonecrosis"])

N(["hyoid bone"], "Hueso hioides",
  "Hueso impar en forma de U, situado en el cuello a la altura de C3, sin articulación con otros huesos. Da inserción a los músculos supra e infrahioideos.",
  "Visible en el perfil de columna cervical y de cuello con técnica de partes blandas.",
  "Reparo anatómico en TC de cuello (separa los compartimentos supra e infrahioideo). Las fracturas se ven mejor en TC.",
  None,
  ["Fractura (trauma cervical, estrangulamiento)", "Quiste tirogloso en relación con el hioides"])

N(["tooth"], "Dientes (dentición permanente)",
  "La dentición permanente completa tiene 32 piezas: por hemiarcada, 2 incisivos, 1 canino, 2 premolares y 3 molares. El modelo representa hasta el segundo molar. Nomenclatura FDI: cuadrante (1 a 4) + pieza (1 a 8).",
  "Radiografía panorámica como visión global; periapicales y bite-wing (aleta de mordida) para detalle; telerradiografía de perfil en ortodoncia.",
  "TC de haz cónico (cone beam) para implantes, piezas retenidas y relación con el conducto mandibular. Los metales (amalgamas, implantes) producen artefactos en TC.",
  "Los materiales dentales metálicos generan artefactos de susceptibilidad en RM de cara y cráneo.",
  ["Caries", "Lesión periapical (granuloma, absceso)", "Piezas retenidas o impactadas (terceros molares)", "Enfermedad periodontal con pérdida ósea"])

N(["thyroid cartilage"], "Cartílago tiroides (laringe)",
  "Mayor cartílago de la laringe, formado por dos láminas que se unen adelante en la prominencia laríngea (nuez de Adán), aproximadamente a la altura de C4-C5. Protege las cuerdas vocales. La glándula tiroides se ubica por debajo, a los lados de la tráquea (no está representada en el modelo).",
  "En el perfil de cuello puede verse calcificado u osificado en el adulto, de forma irregular: no confundir con un cuerpo extraño.",
  "TC de cuello con contraste: referencia para estadificar el cáncer de laringe (invasión del cartílago) y para el trauma laríngeo.",
  "Mayor sensibilidad que la TC para la invasión tumoral del cartílago.",
  ["Fractura laríngea", "Invasión por carcinoma de laringe", "Osificación fisiológica asimétrica (variante normal)"])

# =====================================================================
# COLUMNA
# =====================================================================
N(["=atlas"], "Atlas (C1)",
  "Primera vértebra cervical. No tiene cuerpo ni apófisis espinosa: es un anillo con dos masas laterales que se articulan arriba con los cóndilos occipitales y abajo con el axis.",
  "Frente transoral (boca abierta): las masas laterales deben alinearse con las del axis y ser simétricas respecto de la odontoides. En el perfil, el espacio atlanto-odontoideo anterior mide hasta 3 mm en el adulto (hasta 5 mm en el niño).",
  "Estudio de elección en trauma cervical: cortes finos con reconstrucciones sagital y coronal.",
  "Valora el ligamento transverso, la médula y las partes blandas.",
  ["Fractura de Jefferson (estallido del anillo)", "Subluxación atlantoaxoidea (trauma, artritis reumatoidea)", "Fusión occipitoatloidea congénita"])

N(["=axis"], "Axis (C2)",
  "Segunda vértebra cervical. Su apófisis odontoides (diente) se proyecta hacia arriba y actúa como pivote sobre el que rota el atlas. Su apófisis espinosa es grande y bífida.",
  "Frente transoral para la odontoides y perfil. La superposición de los incisivos o del occipital puede simular una fractura de la base de la odontoides (efecto Mach).",
  "TC con reconstrucciones sagital y coronal: clasifica las fracturas de odontoides y de los pedículos.",
  "Médula, ligamentos y edema óseo; útil para datar una fractura.",
  ["Fractura de odontoides (tipo II la más frecuente)", "Fractura del ahorcado (espondilolistesis traumática de C2)", "Os odontoideum"])

N(["=%s cervical vertebra" % o for o in ORD[2:7]], "Vértebras cervicales (C3–C7)",
  "Vértebras pequeñas con foramen transverso (paso de la arteria vertebral, habitualmente de C6 hacia arriba), apófisis unciformes y espinosas bífidas. C7 es la vértebra prominente, palpable en la base del cuello.",
  "Frente, perfil (debe verse hasta el borde superior de T1; si no, incidencia del nadador) y oblicuas para los forámenes. En el perfil se controlan las líneas vertebral anterior, vertebral posterior y espinolaminar y las partes blandas prevertebrales.",
  "Primera elección en trauma con criterios de riesgo: detecta fracturas que la radiografía no muestra. Reconstrucciones sagitales y coronales.",
  "Médula, discos, ligamentos y raíces. Sagital T1, T2 y STIR; axial T2.",
  ["Fracturas y luxaciones facetarias", "Uncoartrosis y artrosis facetaria con estenosis foraminal", "Hernia de disco cervical", "Mielopatía cervical espondilótica"])

N(["=%s thoracic vertebra" % o for o in ORD], "Vértebras torácicas (T1–T12)",
  "Doce vértebras con carillas costales en el cuerpo y en las apófisis transversas para articularse con las costillas. Forman la cifosis torácica. Referencias: T4-T5 ángulo esternal y carina; T7 ángulo inferior de la escápula.",
  "Frente y perfil. La columna torácica alta queda superpuesta por los hombros en el perfil (incidencia del nadador). En el frente, buscar los pedículos de cada vértebra: su borramiento sugiere lesión lítica.",
  "Caracteriza fracturas (compromiso del muro posterior y del canal) con reconstrucciones sagitales.",
  "Diferencia fractura osteoporótica de patológica y valora médula y espacio epidural. El STIR muestra el edema óseo de una fractura reciente.",
  ["Fractura por compresión osteoporótica (acuñamiento)", "Metástasis vertebrales", "Espondilodiscitis", "Enfermedad de Scheuermann"])

N(["=%s lumbar vertebra" % o for o in ORD[:5]], "Vértebras lumbares (L1–L5)",
  "Cinco vértebras de cuerpo grande, sin carillas costales. Referencias: L1 cono medular y plano transpilórico; L4 plano de las crestas ilíacas y bifurcación de la aorta.",
  "Frente y perfil; el perfil localizado de L5-S1 y las oblicuas («perrito escocés», con el cuello en la pars interarticularis) son complementarios. Son frecuentes las vértebras de transición lumbosacra: aclarar cómo se numeró.",
  "Fracturas, espondilólisis y estenosis ósea del canal; reconstrucciones sagitales y coronales.",
  "Estudio de elección para lumbalgia con signos de alarma o radiculopatía: sagital T1 y T2, axial T2, STIR si se sospecha fractura, infección o tumor.",
  ["Espondilólisis y espondilolistesis", "Fractura por compresión o estallido", "Artrosis facetaria y estenosis de canal", "Metástasis / espondilodiscitis"])

N(["sacrum"], "Sacro",
  "Cinco vértebras fusionadas que forman la pared posterior de la pelvis. Se articula con L5, con ambos ilíacos (articulaciones sacroilíacas) y con el cóccix, que no está representado en el modelo. El promontorio es su borde anterosuperior.",
  "Frente con angulación craneal del rayo (aprox. 15°) y perfil; incidencia de Ferguson para sacroilíacas. El gas y el contenido intestinal dificultan la lectura: las fracturas por insuficiencia pasan inadvertidas con frecuencia.",
  "Muy superior a la radiografía para fracturas del sacro y del anillo pelviano posterior.",
  "Sacroilíacas en plano coronal oblicuo con T1 y STIR: edema óseo en sacroilitis. Detecta fracturas por insuficiencia.",
  ["Fractura traumática o por insuficiencia", "Sacroilitis (espondiloartritis)", "Lumbarización / sacralización", "Tumores (cordoma, metástasis)"])

N(["intervertebral disk"], "Discos intervertebrales",
  "Fibrocartílago entre dos cuerpos vertebrales, con un núcleo pulposo central y un anillo fibroso periférico. No hay disco entre el occipital, el atlas y el axis; el primero es C2-C3. Se nombran por las vértebras que unen (p. ej. L4-L5).",
  "El disco no se ve en la radiografía: se evalúa de forma indirecta por la altura del espacio intervertebral, la esclerosis de los platillos, los osteofitos y el fenómeno de vacío (gas).",
  "Muestra hernias, calcificaciones y gas discal; alternativa cuando la RM está contraindicada.",
  "Método de elección. El disco normal es hiperintenso en T2; la degeneración lo deshidrata y lo vuelve hipointenso («disco negro»). Sagital T1/T2 y axial T2; gadolinio en columna operada o sospecha de infección.",
  ["Protrusión y extrusión discal (hernia)", "Discopatía degenerativa", "Espondilodiscitis", "Cambios Modic en los platillos vertebrales"])

# =====================================================================
# TÓRAX ÓSEO
# =====================================================================
N(["manubrium", "body of sternum", "xiphoid process"], "Esternón",
  "Hueso plano anterior del tórax formado por manubrio, cuerpo y apófisis xifoides. El ángulo esternal (de Louis), entre manubrio y cuerpo, es palpable, corresponde al segundo cartílago costal y se proyecta a la altura de T4-T5.",
  "Perfil estricto y oblicua anterior derecha (proyecta el esternón sobre la sombra cardíaca). En el frente queda superpuesto a la columna y al mediastino.",
  "Método de elección para fracturas, articulaciones esternoclaviculares y control posesternotomía; reconstrucción sagital.",
  "Útil en infección (osteomielitis) y tumores.",
  ["Fractura de esternón (trauma por volante o cinturón)", "Dehiscencia y mediastinitis posesternotomía", "Pectus excavatum / carinatum", "Luxación esternoclavicular"])

N([" rib"], "Costillas",
  "Doce pares. Las 7 primeras son verdaderas (se unen al esternón por su propio cartílago), de la 8.ª a la 10.ª falsas (se unen al cartílago superior) y la 11.ª y 12.ª flotantes. Cada una tiene un arco posterior, casi horizontal, y uno anterior, oblicuo hacia abajo.",
  "Parrilla costal frente y oblicuas, más tórax frente para descartar neumotórax o hemotórax. En un tórax bien inspirado se cuentan 9-10 arcos posteriores sobre el diafragma. Las costillas bajas requieren técnica de abdomen (mayor kV, en espiración). Las fracturas sin desplazamiento a menudo no se ven en la primera radiografía.",
  "Mucho más sensible para fracturas y lesiones asociadas (pulmón, hígado, bazo); las reconstrucciones 3D ayudan a contarlas.",
  None,
  ["Fracturas costales simples o múltiples (tórax inestable)", "Metástasis y mieloma", "Costilla cervical", "Muescas costales en la coartación de aorta"])

N(["costal cartilage"], "Cartílagos costales",
  "Cartílago hialino que prolonga cada costilla hacia adelante. Los siete primeros se unen al esternón; los de las costillas 8 a 10 se unen entre sí formando el reborde costal.",
  "Son radiolúcidos y solo se ven cuando se calcifican, algo habitual con la edad; el primero es el que antes lo hace. La calcificación del primer cartílago puede simular un nódulo pulmonar apical.",
  "Muestra fracturas del cartílago y calcificaciones.",
  None,
  ["Calcificación fisiológica", "Fractura condral o disyunción condrocostal", "Condrosarcoma (raro)"])

# =====================================================================
# MIEMBRO SUPERIOR
# =====================================================================
N(["clavicle"], "Clavícula",
  "Hueso largo en forma de S itálica, subcutáneo y palpable en toda su longitud. Une el esternón (articulación esternoclavicular) con el acromion (articulación acromioclavicular).",
  "Frente y frente con angulación craneal del rayo (15-30°), que la despeja de las costillas y la escápula. Para la acromioclavicular, frente comparativo de ambos lados.",
  "Indicada para el tercio medial y la articulación esternoclavicular, mal vistos en radiografía.",
  "Lesiones ligamentarias acromioclaviculares y osteólisis distal.",
  ["Fractura del tercio medio (la más frecuente)", "Luxación acromioclavicular", "Luxación esternoclavicular", "Osteólisis distal de clavícula"])

N(LR("scapula"), "Escápula (omóplato)",
  "Hueso plano triangular apoyado sobre la pared posterior del tórax, entre la 2.ª y la 7.ª costilla. Presenta la espina, el acromion, la apófisis coracoides y la cavidad glenoidea, que se articula con la cabeza humeral.",
  "Frente y perfil de escápula (en Y); la incidencia en Y muestra además la relación de la cabeza humeral con la glena.",
  "Método de elección para fracturas del cuerpo, del cuello y de la glena, con reconstrucción 3D.",
  "Labrum y reborde glenoideo en el estudio de la inestabilidad (RM o artro-RM).",
  ["Fractura del cuerpo o del cuello (trauma de alta energía)", "Fractura del reborde glenoideo (Bankart óseo)", "Os acromiale", "Escápula alada"])

N(LR("humerus"), "Húmero",
  "Hueso del brazo. Proximal: cabeza, cuello anatómico, tubérculos mayor y menor (troquíter y troquín) y cuello quirúrgico. Distal: epicóndilos palpables, tróclea y cóndilo (capítulo). El nervio radial recorre la cara posterior de la diáfisis.",
  "Húmero frente y perfil incluyendo ambas articulaciones. Hombro: frente verdadero (Grashey), axilar o Y escapular; ante una luxación se necesitan siempre dos planos. Codo: frente y perfil a 90°.",
  "Planificación de fracturas articulares del húmero proximal y distal, con reconstrucciones 3D.",
  "Manguito rotador, labrum y médula ósea; detecta fracturas ocultas del troquíter.",
  ["Fractura del cuello quirúrgico", "Luxación glenohumeral anterior (lesión de Hill-Sachs)", "Fractura supracondílea en el niño", "Fractura de la diáfisis con lesión del nervio radial"])

N(LR("radius"), "Radio",
  "Hueso lateral del antebrazo (lado del pulgar). La cabeza se articula con el cóndilo humeral y con el cúbito; el extremo distal, ancho, se articula con el escafoides y el semilunar y termina en la apófisis estiloides.",
  "Antebrazo frente y perfil con ambas articulaciones; muñeca frente y perfil. En el perfil, la superficie articular distal tiene una inclinación palmar normal de unos 11°. En el codo, el signo de la almohadilla grasa posterior indica derrame y obliga a buscar una fractura oculta.",
  "Fracturas articulares del radio distal y de la cabeza del radio.",
  "Fracturas ocultas, fibrocartílago triangular y ligamentos.",
  ["Fractura de Colles (desplazamiento dorsal)", "Fractura de Smith", "Fractura de la cabeza del radio", "Fractura de Galeazzi"])

N(LR("ulna"), "Cúbito (ulna)",
  "Hueso medial del antebrazo (lado del meñique). El olécranon forma la punta del codo y es palpable, igual que todo su borde posterior; distalmente termina en la cabeza y la apófisis estiloides.",
  "Antebrazo frente y perfil incluyendo codo y muñeca: una fractura aislada de un hueso del antebrazo obliga a descartar la luxación de la articulación vecina.",
  "Fracturas complejas del olécranon y de la apófisis coronoides.",
  "Fibrocartílago triangular y síndromes de impactación cubital.",
  ["Fractura de olécranon", "Fractura de Monteggia (cúbito + luxación de la cabeza del radio)", "Fractura de la estiloides cubital", "Fractura por golpe directo de la diáfisis"])

N(["scaphoid"], "Escafoides (carpo)",
  "Hueso más lateral de la fila proximal del carpo; se palpa en el fondo de la tabaquera anatómica. Su irrigación entra por el polo distal, de modo que el polo proximal queda expuesto a la necrosis tras una fractura.",
  "Muñeca frente y perfil más incidencias de escafoides (PA con desviación cubital y oblicuas). Una radiografía inicial normal no descarta fractura: con clínica positiva se inmoviliza y se repite a los 10-14 días o se indica RM o TC.",
  "Cortes finos en el eje largo del escafoides: desplazamiento, consolidación y seudoartrosis.",
  "Método más sensible para la fractura oculta (edema óseo) y para valorar la vitalidad del polo proximal.",
  ["Fractura de la cintura del escafoides", "Seudoartrosis", "Necrosis avascular del polo proximal", "Disociación escafolunar"])

N(["lunate", "triquetral", "pisiform", "trapezium", "trapezoid", "capitate", "hamate"], "Huesos del carpo",
  "Ocho huesos en dos filas. Proximal, de lateral a medial: escafoides, semilunar, piramidal y pisiforme. Distal: trapecio, trapezoide, grande y ganchoso. El pisiforme se palpa en la base de la eminencia hipotenar.",
  "Muñeca frente (PA), perfil y oblicua. En el frente se trazan los tres arcos de Gilula, que deben ser continuos; en el perfil estricto, radio, semilunar, hueso grande y tercer metacarpiano quedan alineados. Incidencia del túnel carpiano para la apófisis unciforme del ganchoso y el pisiforme.",
  "Fracturas ocultas (apófisis unciforme del ganchoso, piramidal) y luxaciones complejas.",
  "Ligamentos intrínsecos, necrosis del semilunar y túnel carpiano.",
  ["Luxación del semilunar y luxación perilunar", "Fractura dorsal del piramidal", "Enfermedad de Kienböck (necrosis del semilunar)", "Rizartrosis (articulación trapeciometacarpiana)"])

N(["metacarpal bone"], "Metacarpianos",
  "Cinco huesos largos que forman el esqueleto de la palma; se numeran del 1 (pulgar) al 5 (meñique). Cada uno tiene base, diáfisis y cabeza (nudillo).",
  "Mano frente (PA) y oblicua; el perfil estricto sirve para valorar la angulación y las luxaciones carpometacarpianas. El pulgar necesita sus propias incidencias (frente y perfil del primer rayo).",
  "Fracturas articulares de la base y luxaciones carpometacarpianas.",
  None,
  ["Fractura del cuello del 5.º metacarpiano (del boxeador)", "Fractura de Bennett y de Rolando (base del 1.º)", "Fracturas diafisarias espiroideas", "Luxación carpometacarpiana"])

N(["finger", "thumb"], "Falanges de la mano",
  "Catorce falanges: proximal, media y distal en cada dedo, salvo el pulgar, que solo tiene proximal y distal.",
  "Dedo frente y perfil estricto del dedo aislado (la mano de perfil superpone los dedos). Buscar pequeñas avulsiones en las bases de las falanges.",
  None,
  "Poleas, tendones y ligamentos colaterales (p. ej. ligamento colateral cubital del pulgar).",
  ["Fractura del penacho de la falange distal", "Dedo en martillo (avulsión del extensor)", "Avulsión de la placa volar", "Artrosis interfalángica / erosiones de artritis"])

# =====================================================================
# PELVIS Y MIEMBRO INFERIOR
# =====================================================================
N(["hip bone"], "Hueso coxal (ilíaco)",
  "Formado por la fusión de ilion, isquion y pubis, que confluyen en el acetábulo. Reparos palpables: cresta ilíaca (su punto más alto está a la altura de L4), espina ilíaca anterosuperior, tuberosidad isquiática y sínfisis del pubis.",
  "Pelvis frente con rotación interna de los pies de unos 15°. Oblicuas alar y obturatriz (Judet) para el acetábulo; inlet y outlet para el anillo pelviano. En el frente se revisan las líneas iliopectínea e ilioisquiática y la simetría de los agujeros obturadores.",
  "Indispensable en fracturas de acetábulo y de anillo pelviano (reconstrucciones 3D); con contraste en el politraumatizado para detectar sangrado activo.",
  "Fracturas ocultas, sacroilíacas, edema óseo y tumores.",
  ["Fractura de ramas ilio e isquiopubianas", "Fractura de acetábulo", "Avulsiones apofisarias en adolescentes", "Metástasis / enfermedad de Paget"])

N(["femur"], "Fémur",
  "Hueso más largo del cuerpo. Proximal: cabeza, cuello y trocánteres mayor (palpable) y menor. Distal: cóndilos medial y lateral. El ángulo cervicodiafisario normal ronda los 125-130°.",
  "Cadera: pelvis frente con rotación interna de 15° y perfil (axial o Lauenstein). Fémur frente y perfil incluyendo cadera y rodilla. Ante sospecha de fractura no se fuerza la posición de rana: se hace perfil axial con rayo horizontal. Mirar la continuidad del arco de Shenton.",
  "Fracturas de cabeza y cuello, conminución y planificación quirúrgica.",
  "Método de elección para la fractura oculta de cadera y la necrosis avascular: T1 y STIR coronales.",
  ["Fractura del cuello femoral y pertrocantérea", "Necrosis avascular de la cabeza femoral", "Coxartrosis y gonartrosis", "Epifisiólisis de la cabeza femoral en el adolescente"])

N(["patella"], "Rótula (patela)",
  "Mayor hueso sesamoideo del cuerpo, incluido en el tendón del cuádriceps. Su cara posterior, cartilaginosa, se articula con la tróclea femoral.",
  "Rodilla frente y perfil más axial de rótula. Una rótula bipartita (fragmento superolateral de bordes redondeados y corticados, a menudo bilateral) no debe confundirse con una fractura. En el perfil con rayo horizontal, un nivel grasa-líquido indica fractura intraarticular.",
  "Fracturas conminutas y estudio de la alineación femoropatelar.",
  "Cartílago rotuliano, retináculos y tendones cuadricipital y rotuliano.",
  ["Fractura transversa de rótula", "Luxación lateral de rótula", "Condropatía rotuliana", "Rótula alta o baja"])

N(LR("tibia"), "Tibia",
  "Hueso medial y de carga de la pierna. Su cara anteromedial y la tuberosidad anterior son subcutáneas y palpables; distalmente forma el maléolo medial y el pilón tibial.",
  "Pierna frente y perfil incluyendo rodilla y tobillo. Rodilla: frente y perfil; tobillo: frente, mortaja (rotación interna de 15-20°) y perfil. Las fracturas del platillo tibial pueden ser muy sutiles: buscar lipohemartrosis en el perfil con rayo horizontal.",
  "Fracturas de platillo tibial y de pilón: mide el hundimiento articular; reconstrucciones coronales, sagitales y 3D.",
  "Fracturas por estrés, edema óseo, meniscos y ligamentos de la rodilla.",
  ["Fractura de platillo tibial", "Fractura de la diáfisis (a menudo expuesta)", "Fractura por estrés", "Enfermedad de Osgood-Schlatter"])

N(LR("fibula"), "Peroné (fíbula)",
  "Hueso lateral y delgado de la pierna, que casi no soporta carga. Su cabeza se palpa bajo la rodilla (el nervio peroneo común la rodea por el cuello) y su extremo distal forma el maléolo lateral.",
  "Pierna frente y perfil con ambas articulaciones. Ante una fractura del maléolo medial o un ensanchamiento de la mortaja sin fractura distal del peroné, radiografiar toda la pierna para descartar una fractura proximal.",
  "Sindesmosis tibioperonea y fracturas complejas de tobillo.",
  "Ligamentos del tobillo y sindesmosis.",
  ["Fractura del maléolo lateral (clasificación de Weber)", "Fractura de Maisonneuve", "Fractura del cuello con lesión del nervio peroneo común", "Fractura por estrés"])

N(["talus"], "Astrágalo (talus)",
  "Hueso del tarso que transmite el peso de la tibia al pie; no tiene inserciones musculares. Consta de cabeza, cuello y cuerpo, cuya cúpula se articula con la mortaja tibioperonea. Su irrigación es precaria.",
  "Tobillo frente, mortaja y perfil. Las lesiones osteocondrales de la cúpula y las fracturas de la apófisis lateral pasan inadvertidas con facilidad.",
  "Define las fracturas del cuello y del cuerpo y el compromiso subastragalino.",
  "Lesiones osteocondrales, edema óseo y necrosis.",
  ["Fractura del cuello del astrágalo", "Necrosis avascular", "Lesión osteocondral de la cúpula", "Fractura de la apófisis lateral"])

N(["calcaneus"], "Calcáneo",
  "Mayor hueso del tarso; forma el talón y recibe la inserción del tendón de Aquiles. Se articula con el astrágalo (articulación subastragalina) y con el cuboides.",
  "Perfil y axial de calcáneo. En el perfil se mide el ángulo de Böhler (normal aproximadamente 20-40°): su disminución indica hundimiento por fractura. En caídas de altura, estudiar también el otro calcáneo y la columna toracolumbar.",
  "Indispensable para clasificar las fracturas intraarticulares (plano coronal de la faceta posterior).",
  "Fracturas por estrés, fascitis plantar y entesopatía aquílea.",
  ["Fractura por compresión axial (caída de altura)", "Fractura por estrés", "Espolón calcáneo / entesopatía", "Coalición calcaneonavicular"])

N(["navicular bone", "cuboid", "cuneiform"], "Huesos del tarso medio (navicular, cuboides y cuñas)",
  "El navicular se ubica medialmente, delante del astrágalo; el cuboides lateralmente, delante del calcáneo; las tres cuñas (medial, intermedia y lateral) se articulan con los tres primeros metatarsianos. Forman con ellos la articulación tarsometatarsiana (de Lisfranc).",
  "Pie frente (dorsoplantar), oblicua y perfil. El borde medial del 2.º metatarsiano debe alinearse con el borde medial de la cuña intermedia en el frente; si hay duda, radiografías con carga. Huesos accesorios frecuentes: navicular accesorio, os peroneum.",
  "Lesiones de Lisfranc y fracturas del mediopié, subestimadas en la radiografía.",
  "Fractura por estrés del navicular y lesión del ligamento de Lisfranc.",
  ["Fractura-luxación de Lisfranc", "Fractura por estrés del navicular", "Navicular accesorio sintomático", "Artropatía neuropática (pie de Charcot)"])

N(["metatarsal bone"], "Metatarsianos",
  "Cinco huesos largos del antepié, numerados de medial (1.º, el más grueso) a lateral (5.º). La base del 5.º tiene una tuberosidad palpable en el borde lateral del pie, donde se inserta el peroneo corto.",
  "Pie frente, oblicua y perfil. En la base del 5.º, la fractura es transversal al eje del hueso; la apófisis normal del niño es paralela al eje. Las fracturas por estrés pueden no verse al inicio y manifestarse después por el callo perióstico.",
  None,
  "Detecta la fractura por estrés antes que la radiografía (edema óseo).",
  ["Fractura por avulsión de la base del 5.º", "Fractura de Jones", "Fractura por estrés (de la marcha) del 2.º o 3.º", "Hallux valgus"])

N(["toe"], "Falanges del pie",
  "Catorce falanges: el dedo gordo tiene dos (proximal y distal) y los demás tres. En el 5.º dedo, la falange media y la distal están fusionadas con frecuencia (variante normal).",
  "Antepié frente y oblicua; el perfil es poco útil por la superposición.",
  None,
  None,
  ["Fractura de falange por trauma directo", "Luxación interfalángica", "Osteomielitis en el pie diabético", "Artropatía gotosa del dedo gordo"])

N(["sesamoid bone"], "Sesamoideos del pie",
  "Dos pequeños huesos (medial y lateral) situados bajo la cabeza del primer metatarsiano, dentro de los tendones del flexor corto del dedo gordo.",
  "Pie frente y oblicua; incidencia axial de sesamoideos. El sesamoideo bipartito (más a menudo el medial, de bordes lisos y corticados) no debe confundirse con una fractura.",
  None,
  "Diferencia sesamoiditis, fractura por estrés y necrosis (edema óseo).",
  ["Sesamoiditis", "Fractura o fractura por estrés", "Sesamoideo bipartito (variante normal)"])

# =====================================================================
# TÓRAX: VÍA AÉREA, PULMÓN, CORAZÓN Y GRANDES VASOS
# =====================================================================
N(["lobe of left lung", "lobe of right lung", "lobe of lung"], "Pulmones",
  "El pulmón derecho tiene tres lóbulos (superior, medio e inferior), separados por las cisuras mayor (oblicua) y menor (horizontal); el izquierdo tiene dos (superior, con la língula, e inferior), separados por la cisura mayor. Los vértices sobrepasan la clavícula.",
  "Tórax frente (PA) en bipedestación e inspiración profunda y perfil izquierdo. Criterios de calidad: escápulas fuera de los campos, clavículas equidistantes de las espinosas, 9-10 arcos posteriores visibles. Signo de la silueta: una opacidad que borra un borde (corazón, diafragma) está en contacto con él. El lóbulo medio y la língula borran el borde cardíaco; los lóbulos inferiores, el diafragma.",
  "Ventana de pulmón para el parénquima y ventana de mediastino para el resto. TC de alta resolución (cortes finos) para intersticio; con contraste para estadificación; angio-TC para tromboembolismo; TC de baja dosis para tamizaje de cáncer de pulmón.",
  "Papel limitado en el parénquima por su baja densidad de protones y los artefactos de movimiento.",
  ["Neumonía (consolidación con broncograma aéreo)", "Neumotórax y derrame pleural", "Nódulo y cáncer de pulmón", "Atelectasia / enfisema"])

N(["trachea"], "Tráquea",
  "Tubo de unos 10-12 cm sostenido por anillos cartilaginosos en C abiertos hacia atrás. Va del cartílago cricoides (C6) a la carina, donde se bifurca a la altura de T4-T5.",
  "Columna aérea central en el tórax frente; el arco aórtico la desplaza levemente a la derecha. Controlar su posición (desviación) y calibre. El extremo de un tubo endotraqueal debe quedar unos 3-5 cm por encima de la carina, con la cabeza en posición neutra.",
  "Estenosis, tumores y compresiones extrínsecas; las reconstrucciones multiplanares y la broncoscopía virtual muestran la extensión.",
  None,
  ["Desviación traqueal (bocio, masa mediastinal, neumotórax hipertensivo)", "Estenosis posintubación", "Cuerpo extraño", "Tumores traqueales"])

N(["bronchus"], "Bronquios",
  "La tráquea se divide en la carina en dos bronquios principales. El derecho es más corto, ancho y vertical, por lo que los cuerpos extraños y la intubación selectiva se producen más a menudo de ese lado. Luego se dividen en bronquios lobares (3 a la derecha, 2 a la izquierda) y segmentarios.",
  "Normalmente solo se ven los bronquios principales. El broncograma aéreo (bronquios visibles dentro de una opacidad) indica ocupación alveolar. Ante sospecha de cuerpo extraño radiolúcido, radiografías en inspiración y espiración muestran el atrapamiento aéreo.",
  "La TC de alta resolución muestra bronquiectasias (bronquio más ancho que su arteria acompañante: signo del anillo de sello) y engrosamiento parietal.",
  None,
  ["Bronquiectasias", "Aspiración de cuerpo extraño", "Carcinoma broncogénico central con atelectasia", "Impactación mucosa"])

N(["wall of heart"], "Corazón",
  "Órgano muscular de cuatro cavidades situado en el mediastino medio, con el ápex dirigido a la izquierda. En el frente, el borde derecho corresponde a la aurícula derecha y el izquierdo, de arriba abajo, al botón aórtico, el tronco pulmonar, la orejuela izquierda y el ventrículo izquierdo. El ventrículo derecho es anterior y la aurícula izquierda, posterior.",
  "Tórax PA y perfil. El índice cardiotorácico normal es menor de 0,5 en la PA en bipedestación; la proyección AP y el decúbito magnifican la silueta, y la inspiración insuficiente también la agranda falsamente.",
  "TC cardíaca sincronizada con el ECG: puntaje de calcio coronario (sin contraste) y angio-TC coronaria. Requiere frecuencia cardíaca baja y regular y buena apnea.",
  "RM cardíaca sincronizada: secuencias cine para función y volúmenes, y realce tardío con gadolinio para fibrosis e infarto.",
  ["Cardiomegalia e insuficiencia cardíaca", "Derrame pericárdico", "Infarto y miocardiopatías", "Calcificaciones valvulares o pericárdicas"])

N(["mitral valve", "tricuspid valve", "pulmonary valve"], "Válvulas cardíacas",
  "Las válvulas auriculoventriculares (mitral, a la izquierda, con dos valvas; tricúspide, a la derecha, con tres) y las sigmoideas (aórtica y pulmonar) aseguran el flujo unidireccional. Las cuerdas tendinosas unen las valvas auriculoventriculares a los músculos papilares.",
  "No se ven salvo que estén calcificadas o reemplazadas por una prótesis. La ecocardiografía es el método de primera línea.",
  "Muestra calcificaciones valvulares y del anillo mitral; la angio-TC sincronizada se usa en la planificación del implante valvular aórtico percutáneo.",
  "Cine y secuencias de contraste de fase cuantifican flujos y regurgitaciones.",
  ["Estenosis e insuficiencia valvular", "Calcificación del anillo mitral", "Endocarditis", "Disfunción protésica"])

N(["coronary artery"], "Arterias coronarias",
  "Nacen de la aorta ascendente, por encima de la válvula aórtica. El tronco de la coronaria izquierda se divide en descendente anterior (interventricular anterior) y circunfleja; la coronaria derecha recorre el surco auriculoventricular derecho y, en la mayoría de las personas, da la descendente posterior (dominancia derecha).",
  "No se ven, salvo calcificaciones extensas. La coronariografía (hemodinamia, bajo radioscopía) es el estudio invasivo de referencia y permite la angioplastia.",
  "Puntaje de calcio (Agatston) sin contraste y angio-TC coronaria con contraste yodado en fase arterial y sincronización con el ECG.",
  "La RM de estrés y el realce tardío evalúan la isquemia y la viabilidad del miocardio.",
  ["Aterosclerosis y estenosis coronaria", "Oclusión aguda (infarto)", "Anomalías de origen o trayecto", "Aneurismas coronarios (enfermedad de Kawasaki)"])

N(["ascending aorta"], "Aorta ascendente",
  "Primer segmento de la aorta, de unos 5 cm, desde la válvula aórtica hasta el origen del tronco braquiocefálico. De su raíz nacen las arterias coronarias. Está casi toda dentro del pericardio.",
  "Forma parte del borde derecho del mediastino solo cuando está dilatada o elongada.",
  "Angio-TC de aorta en fase arterial, idealmente sincronizada con el ECG para evitar artefactos de pulsación en la raíz; una fase previa sin contraste permite ver el hematoma intramural. Diámetro habitual por debajo de 4 cm.",
  "Angio-RM y cine para seguimiento sin radiación.",
  ["Aneurisma de aorta ascendente", "Disección tipo A de Stanford", "Hematoma intramural", "Dilatación en válvula aórtica bicúspide o síndrome de Marfan"])

N(["arch of aorta"], "Arco aórtico (cayado)",
  "Segmento curvo que pasa por delante y a la izquierda de la tráquea. Da habitualmente tres ramas: tronco braquiocefálico, carótida común izquierda y subclavia izquierda. Variante frecuente: origen común del tronco braquiocefálico y la carótida izquierda.",
  "Forma el botón aórtico, primer arco del borde izquierdo del mediastino en el tórax frente. En trauma, un mediastino ensanchado o un botón aórtico borrado obligan a indicar angio-TC.",
  "Angio-TC en fase arterial con reconstrucciones sagitales oblicuas (en «bastón de caramelo») y 3D.",
  "Angio-RM como alternativa.",
  ["Lesión traumática de la aorta (istmo)", "Aneurisma del arco", "Disección aórtica", "Arco aórtico derecho y otras anomalías"])

N(["descending aorta"], "Aorta descendente (torácica y abdominal)",
  "Continúa el arco desde el istmo, desciende por el mediastino posterior a la izquierda de la columna, atraviesa el diafragma a la altura de T12 y, ya como aorta abdominal, se bifurca en las ilíacas comunes a la altura de L4. Ramas abdominales principales: tronco celíaco, mesentéricas superior e inferior y arterias renales.",
  "En el tórax frente, su borde izquierdo forma la línea paraaórtica. En el abdomen, las calcificaciones parietales pueden delinear un aneurisma (mejor en el perfil).",
  "Angio-TC en fase arterial: mide el diámetro (aorta abdominal normal hasta 3 cm) y muestra trombo mural, disección y signos de rotura. Fase tardía en el control de endoprótesis (endofugas).",
  "Angio-RM con o sin gadolinio para seguimiento.",
  ["Aneurisma de aorta abdominal", "Disección tipo B de Stanford", "Rotura de aneurisma (hematoma retroperitoneal)", "Ateromatosis y trombosis"])

N(["vena cava"], "Venas cavas",
  "La vena cava superior se forma por la unión de las dos venas braquiocefálicas y drena cabeza, cuello y miembros superiores en la aurícula derecha. La inferior se forma por la unión de las ilíacas comunes a la altura de L5, asciende a la derecha de la aorta, pasa por detrás del hígado y cruza el diafragma a la altura de T8.",
  "La cava superior forma el borde superior derecho del mediastino. El extremo de un catéter venoso central debe proyectarse sobre la cava superior, cerca de su unión con la aurícula derecha.",
  "Se opacifican en fase venosa. En fase arterial o portal precoz, la mezcla de sangre con y sin contraste en la cava inferior produce defectos de relleno falsos que no deben interpretarse como trombos.",
  "Venografía por RM como alternativa sin radiación.",
  ["Síndrome de vena cava superior (compresión tumoral, trombosis)", "Trombosis de vena cava inferior", "Invasión tumoral (carcinoma renal)", "Filtro de vena cava: control de posición"])

N(["pulmonary artery"], "Arterias pulmonares",
  "El tronco pulmonar sale del ventrículo derecho y se divide, por debajo del arco aórtico, en arteria pulmonar derecha e izquierda, que llevan sangre desoxigenada a los pulmones y se ramifican junto con los bronquios.",
  "Forman los hilios pulmonares (el izquierdo normalmente algo más alto que el derecho). El tronco pulmonar es el segundo arco del borde cardíaco izquierdo.",
  "Angio-TC de arterias pulmonares: adquisición cuando el contraste opacifica el tronco pulmonar (seguimiento del bolo), con apnea sin maniobra de Valsalva. El émbolo se ve como defecto de relleno. Un tronco pulmonar de más de 3 cm aproximadamente sugiere hipertensión pulmonar.",
  "Angio-RM en casos seleccionados.",
  ["Tromboembolismo pulmonar", "Hipertensión pulmonar", "Agrandamiento hiliar vascular vs. adenopatías"])

N(["pulmonary vein"], "Venas pulmonares",
  "Habitualmente cuatro (dos superiores y dos inferiores) que llevan sangre oxigenada de los pulmones a la aurícula izquierda. Las variantes en número y desembocadura son frecuentes.",
  "En la insuficiencia cardíaca izquierda se observa redistribución del flujo hacia los vértices, líneas B de Kerley y edema.",
  "La angio-TC cardíaca sirve de mapa anatómico antes de la ablación de la fibrilación auricular.",
  "Angio-RM como alternativa para el mapeo de venas pulmonares.",
  ["Congestión venosa pulmonar", "Retorno venoso pulmonar anómalo", "Estenosis de venas pulmonares posablación"])

N(["common carotid artery"], "Arterias carótidas comunes",
  "La derecha nace del tronco braquiocefálico y la izquierda directamente del arco aórtico. Ascienden por el cuello junto a la vena yugular interna y el nervio vago y se bifurcan en carótida interna y externa aproximadamente a la altura de C4 (borde superior del cartílago tiroides).",
  "Pueden verse calcificaciones de la bifurcación en el perfil cervical o en la radiografía panorámica.",
  "Angio-TC de vasos de cuello en fase arterial, desde el arco aórtico hasta el polígono de Willis: grado de estenosis, placas y disección.",
  "Angio-RM (TOF o con gadolinio); secuencias T1 con supresión grasa para el hematoma mural de la disección. La ecografía Doppler es el estudio inicial.",
  ["Estenosis ateromatosa de la bifurcación", "Disección carotídea", "Oclusión", "Tumor del cuerpo carotídeo"])

N(["subclavian artery", "brachiocephalic artery"], "Tronco braquiocefálico y arterias subclavias",
  "El tronco braquiocefálico es la primera rama del arco aórtico y se divide en carótida común y subclavia derechas; la subclavia izquierda nace directamente del arco. Cada subclavia da la arteria vertebral y la torácica interna y continúa como arteria axilar al cruzar la primera costilla.",
  None,
  "Angio-TC en fase arterial. Inyectar el contraste por el brazo contrario al lado de interés reduce los artefactos por contraste denso en las venas.",
  "Angio-RM con gadolinio.",
  ["Estenosis con robo de la subclavia", "Arteria subclavia derecha aberrante (lusoria)", "Síndrome del opérculo torácico", "Lesión traumática"])

N(["brachiocephalic vein", "internal jugular vein", "subclavian vein"], "Venas yugulares internas, subclavias y braquiocefálicas",
  "La yugular interna drena el encéfalo y desciende por fuera de la carótida; se une a la subclavia detrás de la articulación esternoclavicular para formar la vena braquiocefálica. La braquiocefálica izquierda, más larga, cruza por delante de las ramas del arco aórtico; ambas forman la vena cava superior.",
  "Son las vías habituales de acceso venoso central: tras la colocación se hace un tórax frente para controlar la posición del catéter y descartar neumotórax.",
  "Se opacifican en fase venosa; durante la inyección, el contraste denso en la vena del lado inyectado produce artefactos en estrella.",
  None,
  ["Trombosis asociada a catéter", "Estenosis venosa central", "Malposición de catéter"])

# =====================================================================
# ABDOMEN Y PELVIS
# =====================================================================
N(["=diaphragm"], "Diafragma",
  "Músculo en cúpula que separa el tórax del abdomen y es el principal músculo inspiratorio. Tiene tres orificios principales: vena cava (T8), esófago (T10) y aorta (T12). Sus pilares se insertan en las vértebras lumbares.",
  "En el tórax frente, la cúpula derecha suele estar 1-2 cm más alta que la izquierda. Los senos costofrénicos deben ser agudos. El aire libre bajo las cúpulas (neumoperitoneo) se busca en el tórax de pie; no confundir con la cámara gástrica a la izquierda.",
  "Las reconstrucciones coronales y sagitales muestran hernias y roturas.",
  "RM dinámica en casos seleccionados para estudiar la motilidad.",
  ["Hernia hiatal", "Rotura traumática (más frecuente a la izquierda)", "Parálisis o elevación de un hemidiafragma", "Neumoperitoneo subdiafragmático"])

N(["esophagus"], "Esófago",
  "Tubo muscular de unos 25 cm que va de la faringe (C6) al estómago; atraviesa el diafragma a la altura de T10. Presenta estrechamientos fisiológicos a nivel del cricoides, del arco aórtico y bronquio izquierdo, y del hiato.",
  "Esofagograma (tránsito esofágico) con bario bajo radioscopía. Si se sospecha perforación se usa contraste yodado hidrosoluble.",
  "TC con contraste para estadificar el cáncer y ante sospecha de perforación (neumomediastino).",
  None,
  ["Hernia hiatal y reflujo", "Cáncer de esófago", "Acalasia", "Perforación / cuerpo extraño"])

N(["stomach"], "Estómago",
  "Víscera hueca del hipocondrio izquierdo y el epigastrio, con cardias, fundus, cuerpo, antro y píloro. El píloro se proyecta aproximadamente a la altura de L1.",
  "La cámara gástrica (aire en el fundus) se ve bajo el hemidiafragma izquierdo en bipedestación. Seriada esofagogastroduodenal con bario bajo radioscopía.",
  "TC con contraste endovenoso y distensión con agua como contraste oral negativo: muestra el engrosamiento parietal y estadifica tumores.",
  None,
  ["Úlcera gástrica y perforación", "Cáncer gástrico", "Hernia hiatal", "Dilatación gástrica / vólvulo"])

N(["duodenum"], "Duodeno",
  "Primera porción del intestino delgado, en forma de C alrededor de la cabeza del páncreas. Tiene cuatro porciones; en la segunda desembocan el colédoco y el conducto pancreático (papila mayor). Salvo su primera porción es retroperitoneal y termina en el ángulo duodenoyeyunal (de Treitz).",
  "Seriada esofagogastroduodenal: el bulbo duodenal es triangular. En el recién nacido, el signo de la doble burbuja indica obstrucción duodenal.",
  "TC con contraste: úlceras perforadas (gas retroperitoneal), hematomas y tumores periampulares. La tercera porción pasa entre la aorta y la arteria mesentérica superior.",
  "La colangiopancreatografía por RM muestra la región ampular.",
  ["Úlcera duodenal", "Perforación (retroneumoperitoneo)", "Hematoma duodenal traumático", "Atresia duodenal en el neonato"])

N(["jejunum", "ileum"], "Yeyuno e íleon",
  "Intestino delgado móvil, de varios metros, sujeto por el mesenterio. El yeyuno ocupa sobre todo el cuadrante superior izquierdo y tiene pliegues (válvulas conniventes) numerosos; el íleon ocupa el cuadrante inferior derecho y la pelvis, con menos pliegues, y termina en la válvula ileocecal.",
  "Abdomen de pie y en decúbito. En la obstrucción, las asas dilatadas (más de 3 cm) son centrales, con pliegues que cruzan todo el diámetro, y muestran niveles hidroaéreos en la placa de pie.",
  "TC con contraste endovenoso: identifica la zona de transición y los signos de sufrimiento de asa. Entero-TC con contraste oral neutro para enfermedad de Crohn.",
  "Entero-RM: sin radiación, de elección para el seguimiento de la enfermedad de Crohn en pacientes jóvenes.",
  ["Obstrucción de intestino delgado (bridas, hernias)", "Enfermedad de Crohn (íleon terminal)", "Isquemia mesentérica", "Invaginación intestinal"])

N(["colon, nsn"], "Colon",
  "Intestino grueso: ciego, colon ascendente, ángulo hepático, transverso, ángulo esplénico, descendente y sigmoides. El ascendente y el descendente son retroperitoneales; el transverso y el sigmoides, móviles. Se reconoce por las haustras y las tenias.",
  "En la radiografía de abdomen se ubica en la periferia, con haustras que no cruzan todo el diámetro y contenido fecal moteado. Colon por enema con bario o doble contraste; contraste hidrosoluble si se sospecha perforación.",
  "TC con contraste: diverticulitis, tumores, colitis y obstrucción. La colonoscopía virtual (colono-TC) requiere preparación e insuflación con aire o CO2.",
  None,
  ["Diverticulosis y diverticulitis", "Cáncer colorrectal", "Vólvulo de sigmoides o de ciego", "Colitis / megacolon tóxico"])

N(["appendix"], "Apéndice vermiforme",
  "Divertículo tubular que nace del ciego, por debajo de la válvula ileocecal, en la fosa ilíaca derecha. Su posición es variable; la retrocecal es la más frecuente.",
  "Poco rendimiento: a veces se ve un apendicolito calcificado en la fosa ilíaca derecha.",
  "TC con contraste endovenoso: apéndice de más de 6 mm de diámetro, con pared engrosada que realza y alteración de la grasa vecina; puede haber apendicolito, absceso o gas extraluminal.",
  "Alternativa sin radiación en embarazadas y niños cuando la ecografía no es concluyente.",
  ["Apendicitis aguda", "Apendicitis perforada con absceso o plastrón", "Mucocele apendicular"])

N(["=rectum"], "Recto",
  "Último segmento del intestino grueso, de unos 12-15 cm, situado en la concavidad del sacro; continúa al sigmoides (a la altura de S3) y termina en el conducto anal. Está rodeado por la grasa del mesorrecto y su fascia.",
  "Última porción opacificada en el colon por enema; la defecografía estudia la dinámica de la evacuación.",
  "TC de tórax, abdomen y pelvis para la estadificación a distancia del cáncer de recto.",
  "Método de elección para la estadificación local del cáncer de recto: T2 de alta resolución sin supresión grasa, en planos perpendicular y paralelo al eje del tumor, más difusión. También para fístulas perianales.",
  ["Cáncer de recto", "Fístula y absceso perianal", "Prolapso / rectocele", "Proctitis"])

N(["liver"], "Hígado",
  "Mayor órgano sólido del abdomen, en el hipocondrio derecho bajo el diafragma. Se divide en ocho segmentos (de Couinaud) según las venas hepáticas y las ramas portales. Tiene doble irrigación: vena porta (alrededor del 75 %) y arteria hepática.",
  "Solo se aprecia su silueta; pueden verse calcificaciones o aire en la vía biliar o en la porta.",
  "Densidad normal de unos 50-65 UH sin contraste, algo mayor que la del bazo; en la esteatosis es menor. Estudio trifásico: arterial tardía (aprox. 35 s), portal (aprox. 70 s) y tardía (3-5 min). El hepatocarcinoma realza en fase arterial y lava en las siguientes.",
  "T1 en fase y fuera de fase (grasa), T2, difusión y dinámico con gadolinio; los contrastes hepatoespecíficos agregan una fase hepatobiliar.",
  ["Esteatosis y cirrosis", "Metástasis hepáticas", "Hepatocarcinoma", "Hemangioma y quistes"])

N(["gallbladder"], "Vesícula biliar",
  "Saco piriforme en la cara inferior del hígado que almacena y concentra la bilis. Consta de fondo, cuerpo y cuello, que continúa con el conducto cístico hasta unirse al conducto hepático común y formar el colédoco.",
  "Solo una minoría de los cálculos biliares son radiopacos. La ecografía es el método de primera línea.",
  "Muestra complicaciones (colecistitis enfisematosa, perforación, absceso) y masas; muchos cálculos tienen la misma densidad que la bilis y no se ven.",
  "Colangiopancreatografía por RM (secuencias muy ponderadas en T2, sin contraste): el líquido biliar es brillante y los cálculos aparecen como defectos de señal. Requiere ayuno.",
  ["Litiasis vesicular", "Colecistitis aguda", "Coledocolitiasis", "Pólipos y cáncer de vesícula"])

N(["pancreas, nsn", "pancreatic duct"], "Páncreas",
  "Glándula retroperitoneal dispuesta transversalmente a la altura de L1-L2: la cabeza queda en el marco duodenal, el cuerpo cruza por delante de la aorta y la cola llega al hilio del bazo. La vena esplénica corre por su cara posterior. El conducto pancreático principal (de Wirsung) desemboca con el colédoco en la papila mayor.",
  "Solo se ven calcificaciones en la pancreatitis crónica, proyectadas a la altura de L1-L2.",
  "Protocolo pancreático: fase pancreática o arterial tardía (aprox. 40-45 s), en la que el adenocarcinoma se ve hipodenso respecto del parénquima, y fase portal. En la pancreatitis aguda, la TC con contraste muestra necrosis y colecciones; rinde más pasadas las primeras 48-72 h.",
  "La colangiopancreatografía por RM muestra los conductos; T1 con supresión grasa (el páncreas normal es hiperintenso) y dinámico con gadolinio.",
  ["Pancreatitis aguda (necrosis, colecciones)", "Pancreatitis crónica con calcificaciones", "Adenocarcinoma de páncreas", "Lesiones quísticas"])

N(["spleen"], "Bazo",
  "Órgano linfoide del hipocondrio izquierdo, protegido por las costillas 9 a 11. Mide hasta unos 12-13 cm de longitud en el adulto. Los bazos accesorios son una variante frecuente.",
  "Una esplenomegalia puede desplazar la cámara gástrica y el ángulo esplénico del colon.",
  "En fase arterial realza de forma heterogénea («atigrado»), aspecto normal que no debe confundirse con una lesión; se homogeneiza en fase portal, que es la indicada para evaluar el trauma.",
  "Caracteriza lesiones focales y sobrecarga de hierro.",
  ["Laceración y hematoma traumático", "Esplenomegalia", "Infarto esplénico", "Bazo accesorio (variante)"])

N(["kidney"], "Riñones",
  "Órganos retroperitoneales situados a ambos lados de la columna, entre T12 y L3; el derecho queda algo más bajo por el hígado. Miden unos 10-12 cm. El seno renal contiene la pelvis, los cálices, los vasos y grasa.",
  "En la radiografía simple de abdomen se ven las siluetas renales, delineadas por la grasa perirrenal, y los cálculos radiopacos. El urograma excretor fue reemplazado en gran medida por la uro-TC.",
  "TC sin contraste: de elección en el cólico renal. Con contraste: fase corticomedular (aprox. 30-40 s), nefrográfica (aprox. 90-100 s, la mejor para detectar masas) y excretora (a partir de 5 min) para la vía urinaria. Evaluar la función renal antes de administrar contraste yodado.",
  "Caracteriza masas y quistes complejos; uro-RM cuando la TC está contraindicada.",
  ["Litiasis renal e hidronefrosis", "Quistes renales (clasificación de Bosniak)", "Carcinoma de células renales", "Pielonefritis / traumatismo renal"])

N(["ureter"], "Uréteres",
  "Conductos retroperitoneales de unos 25 cm que llevan la orina de la pelvis renal a la vejiga. Descienden sobre el psoas, cruzan los vasos ilíacos y entran en la pelvis. Tienen tres estrechamientos donde suelen detenerse los cálculos: unión pieloureteral, cruce con los vasos ilíacos y unión ureterovesical.",
  "En la radiografía simple, su trayecto se proyecta sobre las puntas de las apófisis transversas lumbares. Los flebolitos pelvianos (redondos, con centro radiolúcido) pueden simular cálculos.",
  "TC sin contraste, con dosis baja, para el cólico renal: detecta casi todos los cálculos y los signos de obstrucción. La fase excretora de la uro-TC opacifica la luz y muestra tumores uroteliales.",
  "Uro-RM con secuencias muy ponderadas en T2 (embarazo, niños).",
  ["Litiasis ureteral", "Hidroureteronefrosis", "Tumor urotelial", "Lesión iatrogénica"])

N(["urinary bladder"], "Vejiga",
  "Reservorio muscular situado en la pelvis, detrás de la sínfisis del pubis; al llenarse asciende hacia el abdomen. Los uréteres desembocan en los ángulos posteriores del trígono y la uretra nace en su vértice inferior.",
  "Cistografía y cistouretrografía miccional con contraste yodado bajo radioscopía (reflujo vesicoureteral, rotura vesical).",
  "Cisto-TC con llenado retrógrado en el trauma pelviano: distingue la rotura intraperitoneal de la extraperitoneal. La fase excretora muestra defectos de relleno.",
  "Estadifica localmente el cáncer de vejiga (invasión del músculo).",
  ["Cáncer de vejiga", "Litiasis vesical", "Rotura vesical traumática", "Vejiga de lucha / divertículos"])

N(["prostate"], "Próstata",
  "Glándula situada debajo de la vejiga, que rodea la uretra prostática, por delante del recto. Se distinguen la zona periférica (donde asienta la mayoría de los cánceres), la zona de transición (donde se desarrolla la hiperplasia benigna) y la zona central.",
  None,
  "Valora el tamaño y la extensión ganglionar u ósea, pero no la arquitectura interna.",
  "RM multiparamétrica: T2 de alta resolución, difusión con mapa de ADC y dinámico con gadolinio; informe con el sistema PI-RADS. La zona periférica normal es hiperintensa en T2 y el cáncer aparece hipointenso con restricción de la difusión.",
  ["Hiperplasia prostática benigna", "Cáncer de próstata", "Prostatitis / absceso", "Metástasis óseas blásticas del cáncer de próstata"])

N(["adrenal gland"], "Glándulas suprarrenales",
  "Glándulas endocrinas retroperitoneales situadas sobre el polo superior de cada riñón. La derecha es piramidal y queda detrás de la vena cava inferior; la izquierda tiene forma de semiluna. Constan de corteza y médula.",
  None,
  "Se ven como una Y o una V invertida. Un nódulo de menos de 10 UH sin contraste corresponde a un adenoma rico en lípidos; si no, se calcula el lavado del contraste con una fase tardía a los 15 min.",
  "Las secuencias en fase y fuera de fase (desplazamiento químico) detectan la grasa intracelular del adenoma por la caída de señal fuera de fase.",
  ["Adenoma (incidentaloma)", "Metástasis suprarrenal", "Feocromocitoma", "Hemorragia suprarrenal"])

N(["celiac artery", "common hepatic artery", "splenic artery", "gastric artery", "mesenteric artery"], "Tronco celíaco y arterias mesentéricas",
  "Ramas anteriores de la aorta abdominal. El tronco celíaco (T12) da la gástrica izquierda, la hepática común y la esplénica; la mesentérica superior (L1) irriga el intestino delgado y el colon derecho; la mesentérica inferior (L3), el colon izquierdo y el recto superior.",
  "La angiografía por catéter bajo radioscopía se reserva hoy para el tratamiento (embolización, angioplastia).",
  "Angio-TC en fase arterial con reconstrucciones sagitales (origen de los vasos) y MIP; se agrega fase portal para valorar la pared intestinal y las venas.",
  "Angio-RM con gadolinio.",
  ["Isquemia mesentérica aguda (embolia o trombosis)", "Estenosis ateromatosa (angina intestinal)", "Aneurisma de la arteria esplénica", "Variantes anatómicas de la arteria hepática"])

N(["renal artery"], "Arterias renales",
  "Nacen de las caras laterales de la aorta a la altura de L1-L2, por debajo de la mesentérica superior. La derecha es más larga y pasa por detrás de la vena cava inferior. Las arterias renales accesorias son frecuentes.",
  None,
  "Angio-TC en fase arterial: estenosis, arterias accesorias (mapa previo a la donación o la cirugía renal) y aneurismas.",
  "Angio-RM con o sin gadolinio.",
  ["Estenosis de la arteria renal (hipertensión renovascular)", "Displasia fibromuscular", "Aneurisma de la arteria renal", "Infarto renal"])

N(["renal vein", "splenic vein", "mesenteric vein"], "Venas renales, esplénica y mesentérica superior",
  "Las venas renales drenan en la cava inferior; la izquierda, más larga, pasa entre la aorta y la arteria mesentérica superior y recibe las venas gonadal y suprarrenal izquierdas. La vena esplénica y la mesentérica superior se unen detrás del cuello del páncreas para formar la vena porta.",
  None,
  "Se opacifican en fase portal (aprox. 70 s). La trombosis se ve como un defecto de relleno.",
  "Angio-RM venosa con gadolinio.",
  ["Trombosis venosa mesentérica o esplénica", "Trombo tumoral en la vena renal (carcinoma renal)", "Hipertensión portal con colaterales", "Compresión de la vena renal izquierda (cascanueces)"])

N(["iliac artery"], "Arterias ilíacas",
  "La aorta se bifurca a la altura de L4 en las dos ilíacas comunes; cada una se divide frente a la articulación sacroilíaca en ilíaca interna (hipogástrica, para la pelvis) e ilíaca externa, que pasa bajo el ligamento inguinal y continúa como arteria femoral común.",
  "Las calcificaciones parietales se ven a menudo en la radiografía de pelvis.",
  "Angio-TC de aorta y miembros inferiores en fase arterial; en el trauma pelviano, la extravasación de contraste indica sangrado activo.",
  "Angio-RM de miembros inferiores.",
  ["Enfermedad arterial periférica (estenosis u oclusión)", "Aneurisma ilíaco", "Sangrado activo en la fractura de pelvis"])

N(["iliac vein"], "Venas ilíacas",
  "Las venas ilíacas externa e interna se unen en la ilíaca común; ambas ilíacas comunes forman la vena cava inferior a la altura de L5. La ilíaca común izquierda pasa por detrás de la arteria ilíaca común derecha.",
  None,
  "Venografía por TC en fase venosa tardía; puede obtenerse a continuación de una angio-TC de tórax.",
  "Venografía por RM.",
  ["Trombosis venosa profunda iliofemoral", "Síndrome de May-Thurner (compresión de la ilíaca común izquierda)"])

N(["testis", "epididymis"], "Testículos y epidídimos",
  "Las gónadas masculinas se alojan en el escroto; el epidídimo se aplica sobre el borde posterior del testículo y continúa con el conducto deferente. El drenaje linfático va a los ganglios retroperitoneales paraaórticos, no a los inguinales.",
  None,
  "Sin papel en el estudio local (la ecografía Doppler es el método de elección); la TC estadifica los tumores testiculares buscando adenopatías retroperitoneales.",
  "Complemento de la ecografía en casos dudosos y para localizar un testículo no descendido.",
  ["Torsión testicular", "Orquiepididimitis", "Tumor testicular", "Criptorquidia"])

N(["lobe of thymus"], "Timo",
  "Órgano linfoide bilobulado del mediastino anterior, por delante de los grandes vasos. Es grande en el niño y se reemplaza por grasa de forma progresiva después de la pubertad.",
  "En el lactante ensancha el mediastino superior de forma normal (signo de la vela, borde ondulado): no confundir con una masa o una neumonía.",
  "En el adulto se ve como tejido graso triangular en el mediastino anterior; una masa de partes blandas sugiere timoma.",
  "Las secuencias en fase y fuera de fase ayudan a diferenciar la hiperplasia tímica del tumor.",
  ["Timo normal del lactante (variante que simula patología)", "Timoma", "Hiperplasia tímica", "Linfoma mediastinal"])

# =====================================================================
# ENCÉFALO
# =====================================================================
N(["frontal gyrus", "orbital gyri"], "Lóbulo frontal",
  "Ocupa la parte anterior del hemisferio, por delante del surco central y por encima del surco lateral (de Silvio). Comprende los giros frontales superior, medio e inferior, el giro precentral y los giros orbitarios. Funciones ejecutivas, conducta y, en el hemisferio dominante, expresión del lenguaje (área de Broca, giro frontal inferior).",
  None,
  "En la TC sin contraste se busca la diferenciación entre sustancia gris y blanca, el efecto de masa y la sangre. Las contusiones traumáticas asientan típicamente en la base de los lóbulos frontales y en los polos temporales.",
  "Protocolo básico de encéfalo: T1, T2, FLAIR, difusión y una secuencia de susceptibilidad (T2* o SWI); gadolinio ante tumor o infección.",
  ["ACV en territorio de las arterias cerebral anterior o media", "Contusión hemorrágica", "Gliomas y meningiomas", "Atrofia frontotemporal"])

N(["precentral gyrus"], "Giro precentral (corteza motora primaria)",
  "Giro situado inmediatamente por delante del surco central. Contiene la corteza motora primaria, con representación somatotópica: miembro inferior en la cara medial, mano en la convexidad y cara en la parte inferolateral.",
  None,
  "En cortes axiales altos, la región motora de la mano se reconoce por una protrusión del giro en forma de omega invertida.",
  "Su localización es clave al planificar la cirugía de tumores vecinos; la RM funcional y la tractografía muestran la corteza motora y la vía corticoespinal.",
  ["Infarto con déficit motor contralateral", "Tumores en área elocuente", "Atrofia en enfermedad de motoneurona"])

N(["postcentral gyrus"], "Giro poscentral (corteza somatosensitiva primaria)",
  "Giro del lóbulo parietal situado inmediatamente por detrás del surco central. Recibe la sensibilidad del hemicuerpo contralateral con la misma organización somatotópica que la corteza motora.",
  None,
  "Territorio de la arteria cerebral media.",
  "Se identifica junto con el giro precentral a partir del surco central.",
  ["Infarto de la arteria cerebral media con déficit sensitivo", "Tumores y metástasis corticales"])

N(["supramarginal gyrus", "angular gyrus", "superior parietal lobule"], "Lóbulo parietal",
  "Situado entre el surco central y el lóbulo occipital. Además del giro poscentral incluye el lobulillo parietal superior y el inferior (giros supramarginal y angular); la precuña ocupa su cara medial. Integra la información sensitiva y espacial.",
  None,
  "Zona frecuente de infartos limítrofes entre los territorios de las arterias cerebrales media y posterior.",
  "La atrofia parietal y de la precuña se valora en T1 volumétrico (enfermedad de Alzheimer).",
  ["Infarto de la arteria cerebral media (negligencia, afasia)", "Infartos de territorio limítrofe", "Atrofia en la enfermedad de Alzheimer", "Metástasis"])

N(["temporal gyrus", "fusiform gyrus"], "Lóbulo temporal",
  "Situado por debajo del surco lateral, en la fosa craneal media. Comprende los giros temporales superior (corteza auditiva y, en el hemisferio dominante, área de Wernicke), medio e inferior, y en su cara inferior el giro fusiforme. Su parte medial aloja el hipocampo y la amígdala.",
  None,
  "Los polos temporales se evalúan mal en TC por los artefactos de endurecimiento del haz de la base del cráneo.",
  "Protocolo de epilepsia: cortes coronales finos T2 y FLAIR perpendiculares al eje del hipocampo. En la encefalitis herpética hay hiperintensidad en T2/FLAIR y restricción de la difusión temporal medial, a menudo asimétrica.",
  ["Encefalitis herpética", "Contusión del polo temporal", "Esclerosis temporal mesial", "Gliomas"])

N(["occipital lobe"], "Lóbulo occipital",
  "Polo posterior del hemisferio, apoyado sobre la tienda del cerebelo. Contiene la corteza visual primaria alrededor del surco calcarino, en la cara medial. Está irrigado por la arteria cerebral posterior.",
  None,
  "El infarto de la arteria cerebral posterior produce una hipodensidad occipital medial, con hemianopsia homónima contralateral.",
  "En el síndrome de encefalopatía posterior reversible (PRES) hay edema vasogénico parietooccipital bilateral en FLAIR.",
  ["Infarto de la arteria cerebral posterior", "PRES", "Metástasis"])

N(["insula", "accessory short gyrus"], "Ínsula",
  "Porción de corteza oculta en el fondo del surco lateral, cubierta por los opérculos frontal, parietal y temporal. Está irrigada por ramas de la arteria cerebral media.",
  None,
  "La pérdida de la cinta insular (borramiento de la diferenciación entre la corteza insular y la sustancia blanca) es un signo precoz del infarto de la arteria cerebral media en la TC sin contraste.",
  "La difusión muestra el infarto agudo como restricción (hiperintenso en DWI, hipointenso en el mapa de ADC).",
  ["Infarto agudo de la arteria cerebral media", "Gliomas insulares", "Encefalitis herpética (compromiso insular)"])

N(["cingulate gyrus"], "Giro del cíngulo",
  "Giro de la cara medial del hemisferio que rodea al cuerpo calloso. Forma parte del sistema límbico.",
  None,
  "En la herniación subfalcina, el giro del cíngulo se desplaza por debajo de la hoz del cerebro, con desviación de la línea media.",
  "Se ve mejor en los planos sagital y coronal.",
  ["Herniación subfalcina por efecto de masa", "Infarto de la arteria cerebral anterior", "Gliomas"])

N(["hippocampus", "parahippocampal gyrus"], "Hipocampo y giro parahipocampal",
  "El hipocampo es una estructura cortical enrollada en la parte medial del lóbulo temporal, en el piso del asta temporal del ventrículo lateral; el giro parahipocampal se ubica por debajo. Son esenciales para la memoria.",
  None,
  "Mal evaluado por TC.",
  "Cortes coronales finos, perpendiculares al eje mayor del hipocampo, en T2, FLAIR y T1 volumétrico. La esclerosis temporal mesial se manifiesta por atrofia e hiperintensidad en T2/FLAIR del hipocampo.",
  ["Esclerosis temporal mesial (epilepsia temporal)", "Atrofia en la enfermedad de Alzheimer", "Encefalitis límbica o herpética", "Amnesia global transitoria (focos puntiformes en difusión)"])

N(["amygdala"], "Amígdala cerebral",
  "Núcleo en forma de almendra situado en la parte anteromedial del lóbulo temporal, por delante del hipocampo. Pertenece al sistema límbico.",
  None,
  None,
  "Se estudia con el mismo protocolo coronal que el hipocampo.",
  ["Encefalitis límbica", "Esclerosis temporal mesial", "Tumores temporales mediales"])

N(LR("thalamus"), "Tálamo",
  "Masa ovoide de sustancia gris a cada lado del tercer ventrículo; es la principal estación de relevo de las vías sensitivas hacia la corteza. Lateralmente limita con el brazo posterior de la cápsula interna. Está irrigado por ramas perforantes de la circulación posterior.",
  None,
  "Junto con los núcleos basales es una localización típica de la hemorragia hipertensiva, que puede abrirse al sistema ventricular.",
  "La difusión detecta los infartos lacunares agudos. La afectación bilateral de ambos tálamos sugiere causas particulares (trombosis venosa profunda, infarto de la arteria de Percheron).",
  ["Hemorragia hipertensiva", "Infarto lacunar", "Infarto talámico bilateral", "Gliomas talámicos"])

N(["caudate nucleus", "putamen", "globus pallidus"], "Núcleos basales (caudado, putamen y globo pálido)",
  "Núcleos grises profundos del hemisferio. La cabeza del caudado protruye en el asta frontal del ventrículo lateral; el putamen y el globo pálido forman el núcleo lenticular, separado del caudado y del tálamo por la cápsula interna. Intervienen en el control del movimiento.",
  None,
  "El putamen es la localización más frecuente de la hemorragia hipertensiva. El borramiento del núcleo lenticular es un signo precoz de infarto de la arteria cerebral media. Las calcificaciones del globo pálido son un hallazgo frecuente y habitualmente sin significado en el adulto mayor.",
  "El globo pálido es normalmente algo hipointenso en T2 por su contenido de hierro. Las secuencias de susceptibilidad muestran hierro, calcio y microhemorragias.",
  ["Hemorragia hipertensiva putaminal", "Infartos lacunares", "Encefalopatía hipóxico-isquémica / intoxicación por monóxido de carbono (globo pálido)", "Atrofia del caudado en la enfermedad de Huntington"])

N(["internal capsule"], "Cápsula interna",
  "Lámina de sustancia blanca en forma de V en el corte axial: el brazo anterior queda entre la cabeza del caudado y el núcleo lenticular; la rodilla y el brazo posterior (no representados aparte en el modelo), entre el lenticular y el tálamo. Por el brazo posterior desciende la vía corticoespinal.",
  None,
  "Se ve como una banda hipodensa entre los núcleos grises.",
  "Sitio frecuente de infartos lacunares, visibles en difusión en la fase aguda.",
  ["Infarto lacunar (síndrome motor puro)", "Extensión de una hemorragia de los núcleos basales", "Lesiones desmielinizantes"])

N(["corpus callosum"], "Cuerpo calloso",
  "Mayor comisura de sustancia blanca; une ambos hemisferios. De adelante hacia atrás se distinguen el pico, la rodilla, el cuerpo y el esplenio.",
  None,
  None,
  "Se ve completo en el plano sagital medio en T1. Las lesiones desmielinizantes de la esclerosis múltiple afectan su cara inferior y se disponen perpendiculares a los ventrículos (FLAIR sagital).",
  ["Agenesia o disgenesia", "Esclerosis múltiple", "Lesión axonal difusa traumática", "Glioblastoma «en alas de mariposa» / linfoma"])

N(["white matter structure"], "Sustancia blanca de los hemisferios cerebrales",
  "Conjunto de fibras mielinizadas situado bajo la corteza y alrededor de los ventrículos (centro semioval, corona radiada). Comprende fibras de asociación, comisurales y de proyección.",
  None,
  "Es algo más hipodensa que la sustancia gris. La hipodensidad periventricular difusa en el adulto mayor (leucoaraiosis) refleja enfermedad de pequeños vasos.",
  "En T1 es más brillante que la sustancia gris; en T2 y FLAIR, más oscura. El FLAIR es la secuencia clave para detectar lesiones; la tractografía por tensor de difusión muestra los haces.",
  ["Leucoaraiosis (enfermedad de pequeños vasos)", "Esclerosis múltiple", "Edema vasogénico peritumoral", "Lesión axonal difusa"])

N(["lateral ventricle", "third ventricle", "fourth ventricle", "cerebral aqueduct", "interventricular foramen"], "Sistema ventricular",
  "Cavidades del encéfalo que contienen líquido cefalorraquídeo. Cada ventrículo lateral (astas frontal, occipital y temporal, cuerpo y atrio) se comunica por el foramen interventricular (de Monro) con el tercer ventrículo, situado entre los tálamos; el acueducto del mesencéfalo (de Silvio) lo une al cuarto ventrículo, ubicado entre el tronco y el cerebelo.",
  None,
  "El LCR es hipodenso (0-15 UH). Se valoran el tamaño y la simetría, la desviación de la línea media y la presencia de sangre, que sedimenta en las astas occipitales. El control de una derivación ventricular incluye la posición del catéter.",
  "El LCR es hipointenso en T1 y FLAIR e hiperintenso en T2. El sagital T2 de alta resolución muestra el acueducto.",
  ["Hidrocefalia obstructiva o comunicante", "Hemorragia intraventricular", "Dilatación por atrofia (ex vacuo)", "Quiste coloide del tercer ventrículo"])

N(["choroid plexus"], "Plexos coroideos",
  "Estructuras vasculares de los ventrículos que producen el líquido cefalorraquídeo. Los más voluminosos están en los atrios de los ventrículos laterales (glomus).",
  None,
  "Sus calcificaciones, bilaterales y simétricas en los atrios, son normales en el adulto; no confundir con sangre intraventricular. Realzan con el contraste.",
  "Realzan con gadolinio; los quistes del plexo coroideo son un hallazgo frecuente.",
  ["Calcificación fisiológica", "Quistes del plexo coroideo", "Papiloma del plexo coroideo (niños)"])

N(["pineal body"], "Glándula pineal",
  "Pequeña glándula de la línea media, situada detrás del tercer ventrículo y por encima de los colículos superiores. Secreta melatonina.",
  "Cuando está calcificada puede verse en la radiografía de cráneo; antes de la TC, su desplazamiento servía como signo de efecto de masa.",
  "Su calcificación es habitual en el adulto y marca la línea media.",
  "Los quistes pineales simples son un hallazgo incidental frecuente.",
  ["Calcificación fisiológica", "Quiste pineal", "Tumores de la región pineal (germinoma)"])

N(["pituitary gland"], "Hipófisis",
  "Glándula endocrina alojada en la silla turca del esfenoides, unida al hipotálamo por el tallo hipofisario. Por encima está el quiasma óptico y a los lados, los senos cavernosos con las carótidas internas.",
  "El perfil de cráneo muestra la silla turca: su agrandamiento o erosión sugiere una lesión expansiva.",
  "Alternativa cuando la RM está contraindicada y para valorar el hueso antes de la cirugía transesfenoidal.",
  "Método de elección: cortes finos sagitales y coronales T1 y T2 centrados en la silla y dinámico con gadolinio; el microadenoma realza menos y más tarde que la glándula normal. La neurohipófisis es espontáneamente hiperintensa en T1.",
  ["Microadenoma y macroadenoma", "Silla turca vacía", "Apoplejía hipofisaria", "Craneofaringioma"])

N(["optic chiasm", "optic nerve", "optic tract"], "Vía óptica (nervios, quiasma y tractos ópticos)",
  "Los nervios ópticos salen de la órbita por el canal óptico y se unen en el quiasma, donde se cruzan las fibras nasales de cada retina; de él parten los tractos ópticos hacia los cuerpos geniculados laterales. El quiasma se ubica por encima de la hipófisis.",
  None,
  "La TC de órbitas valora el nervio en el trauma y las fracturas del canal óptico.",
  "RM de órbitas con cortes finos coronales T2 con supresión grasa (o STIR) y T1 con gadolinio y supresión grasa. La compresión del quiasma por un macroadenoma se ve en el plano coronal.",
  ["Neuritis óptica (esclerosis múltiple)", "Compresión del quiasma por macroadenoma (hemianopsia bitemporal)", "Glioma de la vía óptica", "Meningioma de la vaina del nervio óptico"])

N(["hypothalamus", "mammillary body", "tuber cinereum"], "Hipotálamo",
  "Región situada por debajo del tálamo que forma el piso y la parte inferior de las paredes del tercer ventrículo. Incluye el tuber cinereum, del que nace el tallo hipofisario, y los cuerpos mamilares. Regula funciones endocrinas y autonómicas.",
  None,
  None,
  "Se estudia en los planos sagital y coronal con cortes finos. En la encefalopatía de Wernicke hay alteración de señal de los cuerpos mamilares, la región periacueductal y los tálamos mediales.",
  ["Encefalopatía de Wernicke", "Hamartoma del tuber cinereum", "Craneofaringioma / glioma hipotalámico"])

N(["midbrain, nsn", "peduncle of midbrain", "colliculus", "interpeduncular fossa"], "Mesencéfalo",
  "Porción superior del tronco cerebral, entre el diencéfalo y el puente. Hacia adelante presenta los pedúnculos cerebrales, separados por la fosa interpeduncular (de donde emerge el III par); hacia atrás, la lámina cuadrigémina con los colículos superiores e inferiores. Lo atraviesa el acueducto.",
  None,
  "Las cisternas que lo rodean (interpeduncular, ambiens, cuadrigémina) deben verse libres; su borramiento indica herniación transtentorial y la sangre en ellas, hemorragia subaracnoidea.",
  "En el corte axial tiene forma de «Mickey Mouse». En el plano sagital medio, su atrofia da el signo del colibrí (parálisis supranuclear progresiva).",
  ["Herniación transtentorial (uncal)", "Hemorragia de Duret", "Infarto mesencefálico", "Atrofia en la parálisis supranuclear progresiva"])

N(["=pons"], "Puente (protuberancia)",
  "Porción media y más voluminosa del tronco cerebral, por delante del cuarto ventrículo. Se une al cerebelo por los pedúnculos cerebelosos medios. La arteria basilar recorre su cara anterior; de él emergen los pares craneales V a VIII.",
  None,
  "La fosa posterior se evalúa con dificultad por los artefactos de endurecimiento del haz entre los peñascos. Una arteria basilar hiperdensa sugiere trombosis.",
  "Método de elección para el tronco cerebral: difusión para el infarto agudo, T2 y FLAIR para lesiones desmielinizantes y tumores.",
  ["Infarto pontino (ramas perforantes de la basilar)", "Hemorragia pontina hipertensiva", "Mielinólisis central pontina (desmielinización osmótica)", "Glioma difuso del tronco en niños"])

N(["medulla oblongata"], "Bulbo raquídeo (médula oblongada)",
  "Porción inferior del tronco cerebral; se continúa con la médula espinal a la altura del foramen magno. Contiene los centros respiratorio y cardiovascular y los núcleos de los pares IX a XII. En su cara anterior se encuentran las pirámides.",
  None,
  "Muy limitada por los artefactos de la base del cráneo.",
  "El plano sagital muestra la unión bulbomedular y el foramen magno. El infarto bulbar lateral (síndrome de Wallenberg) se detecta por difusión.",
  ["Infarto bulbar lateral (síndrome de Wallenberg)", "Compresión en la malformación de Chiari", "Lesiones desmielinizantes", "Siringobulbia"])

N(["cerebellum"], "Cerebelo",
  "Ocupa la fosa posterior, por debajo de la tienda del cerebelo y por detrás del tronco. Consta de dos hemisferios y el vermis en la línea media; las amígdalas cerebelosas son su parte más inferior. Coordina el movimiento y el equilibrio. Lo irrigan las arterias cerebelosas superior, anteroinferior y posteroinferior (PICA).",
  None,
  "Un infarto o un hematoma cerebeloso con efecto de masa puede comprimir el cuarto ventrículo y causar hidrocefalia aguda: es una urgencia.",
  "Muy superior a la TC para la fosa posterior. En el plano sagital, las amígdalas no deben descender más de unos 5 mm por debajo del foramen magno.",
  ["Infarto cerebeloso (territorio de la PICA)", "Hematoma cerebeloso", "Malformación de Chiari tipo I", "Metástasis (adulto) / meduloblastoma (niño)"])

# =====================================================================
# MÚSCULOS Y TENDONES
# =====================================================================
N(["psoas major", "iliacus"], "Psoas ilíaco",
  "El psoas mayor nace de los cuerpos y las apófisis transversas de T12 a L5, desciende junto a la columna y se une al músculo ilíaco, que tapiza la fosa ilíaca; ambos se insertan en el trocánter menor. Es el principal flexor de la cadera.",
  "En la radiografía de abdomen, el borde lateral del psoas se ve como una línea oblicua gracias a la grasa retroperitoneal. Su borramiento es un signo inespecífico de patología retroperitoneal y puede faltar en personas normales.",
  "Muestra con claridad hematomas (hiperdensos en fase aguda, frecuentes en pacientes anticoagulados) y abscesos (colección con pared que realza, a veces con gas).",
  "El área del psoas a nivel de L3 se usa como indicador de sarcopenia. La RM diferencia absceso, hematoma y tumor y muestra la espondilodiscitis asociada.",
  ["Absceso del psoas (espondilodiscitis, enfermedad de Crohn)", "Hematoma espontáneo en el paciente anticoagulado", "Infiltración tumoral", "Bursitis del iliopsoas"])

N(["supraspinatus"], "Supraespinoso (manguito rotador)",
  "Nace en la fosa supraespinosa de la escápula, pasa por debajo del acromion y se inserta en la faceta superior del troquíter. Inicia la abducción del brazo. Es el tendón del manguito rotador que se lesiona con más frecuencia.",
  "Hombro frente verdadero (Grashey) con rotaciones y perfil de escápula en Y (outlet), que muestra la forma del acromion. Un espacio subacromial menor de unos 7 mm sugiere rotura crónica extensa. La tendinopatía calcificante se ve como una calcificación junto al troquíter.",
  "La artro-TC es una alternativa cuando la RM está contraindicada.",
  "Coronal oblicuo paralelo al tendón, en T2 o densidad protónica con supresión grasa: la rotura completa se ve como una brecha con señal de líquido. El sagital oblicuo T1 valora la retracción, la atrofia y la infiltración grasa del músculo. La ecografía es una buena alternativa.",
  ["Tendinopatía", "Rotura parcial o completa", "Tendinopatía calcificante", "Síndrome de pinzamiento subacromial"])

N(["infraspinatus"], "Infraespinoso (manguito rotador)",
  "Nace en la fosa infraespinosa de la escápula y se inserta en la faceta media del troquíter. Es el principal rotador externo del hombro.",
  None,
  None,
  "Se ve en los planos axial y coronal oblicuo posterior. El sagital oblicuo T1 muestra la atrofia grasa del vientre muscular.",
  ["Rotura posterosuperior del manguito (extensión de una rotura del supraespinoso)", "Atrofia por compresión del nervio supraescapular (quiste paralabral)", "Tendinopatía"])

N(["subscapularis"], "Subescapular (manguito rotador)",
  "Nace en la cara anterior de la escápula (fosa subescapular) y se inserta en el troquín. Es el rotador interno del hombro y el único componente anterior del manguito.",
  "La incidencia axilar muestra el troquín y sus avulsiones.",
  None,
  "Se evalúa en el plano axial. Su rotura se asocia a luxación medial del tendón de la cabeza larga del bíceps, fuera de la corredera bicipital.",
  ["Rotura del tendón subescapular", "Luxación de la cabeza larga del bíceps asociada", "Avulsión del troquín"])

N(["teres minor"], "Redondo menor (manguito rotador)",
  "Nace del borde lateral de la escápula y se inserta en la faceta inferior del troquíter. Rotador externo, junto con el infraespinoso. Está inervado por el nervio axilar.",
  None,
  None,
  "El sagital oblicuo T1 muestra su trofismo. La atrofia aislada sugiere compromiso del nervio axilar en el espacio cuadrilátero.",
  ["Atrofia aislada (síndrome del espacio cuadrilátero)", "Rotura (poco frecuente)"])

N(["deltoid"], "Deltoides",
  "Músculo superficial que da su contorno redondeado al hombro. Tiene tres porciones (clavicular, acromial y espinal) que convergen en la tuberosidad deltoidea del húmero. Es el principal abductor del brazo; lo inerva el nervio axilar.",
  "La pérdida del contorno redondeado del hombro (hombro en charretera) acompaña a la luxación glenohumeral anterior.",
  None,
  "La atrofia del deltoides se ve en la lesión del nervio axilar. Es el sitio habitual de inyección intramuscular en el brazo.",
  ["Atrofia por lesión del nervio axilar (luxación, fractura del cuello quirúrgico)", "Desgarro o contusión", "Entesopatía en la inserción humeral"])

N(["biceps brachii"], "Bíceps braquial",
  "Tiene dos cabezas: la larga nace del tubérculo supraglenoideo y del labrum superior y recorre la articulación y la corredera bicipital; la corta nace de la apófisis coracoides. Ambas se insertan en la tuberosidad del radio. Flexiona el codo y supina el antebrazo.",
  None,
  None,
  "En el plano axial del hombro, el tendón de la cabeza larga debe verse dentro de la corredera bicipital: una corredera vacía indica rotura o luxación. Para el tendón distal se usa la posición FABS (codo flexionado, hombro en abducción, antebrazo supinado).",
  ["Tendinopatía y rotura de la cabeza larga (signo de Popeye)", "Luxación del tendón (con rotura del subescapular)", "Rotura del tendón distal", "Lesión SLAP del labrum superior"])

N(["rectus femoris", "vastus"], "Cuádriceps femoral",
  "Formado por el recto femoral (biarticular, nace en la espina ilíaca anteroinferior) y los vastos lateral, medial e intermedio, que nacen del fémur. Convergen en el tendón del cuádriceps, que engloba la rótula y continúa como tendón rotuliano hasta la tuberosidad anterior de la tibia. Extiende la rodilla.",
  "En el perfil de rodilla, una rótula baja sugiere rotura del tendón del cuádriceps y una rótula alta, rotura del tendón rotuliano. En el adolescente puede verse la avulsión de la espina ilíaca anteroinferior.",
  "La miositis osificante muestra calcificación periférica («en cáscara»), que la diferencia de un tumor.",
  "Las secuencias sensibles al líquido (STIR, T2 con supresión grasa) muestran el edema del desgarro, típicamente en la unión miotendinosa; el recto femoral es el más afectado.",
  ["Desgarro del recto femoral", "Rotura del tendón del cuádriceps", "Contusión y miositis osificante", "Avulsión de la espina ilíaca anteroinferior"])

N(["biceps femoris", "semitendinosus", "semimembranosus"], "Isquiotibiales",
  "Grupo posterior del muslo: semitendinoso, semimembranoso y cabeza larga del bíceps femoral nacen de la tuberosidad isquiática; la cabeza corta del bíceps nace del fémur. El bíceps se inserta en la cabeza del peroné; los otros dos, en la cara medial de la tibia. Extienden la cadera y flexionan la rodilla.",
  "En el adolescente, la pelvis frente puede mostrar la avulsión de la apófisis de la tuberosidad isquiática.",
  None,
  "Método de elección para graduar los desgarros: edema en «pluma» en la unión miotendinosa en STIR o T2 con supresión grasa. La cabeza larga del bíceps femoral es la más afectada. Incluir el origen isquiático para descartar avulsión tendinosa.",
  ["Desgarro miotendinoso", "Avulsión del tendón proximal o de la tuberosidad isquiática", "Tendinopatía proximal"])

N(["gluteus"], "Glúteos (mayor, medio y menor)",
  "El glúteo mayor, superficial, extiende la cadera y se inserta en el tracto iliotibial y el fémur. El medio y el menor, profundos, se insertan en el trocánter mayor y son los abductores que estabilizan la pelvis durante la marcha.",
  "Pueden verse calcificaciones junto al trocánter mayor (tendinopatía calcificante) o en el espesor de los glúteos (secuelas de inyecciones).",
  "Muestra hematomas, abscesos y colecciones posinyección.",
  "El coronal y el axial con supresión grasa muestran la tendinopatía y las roturas de los tendones glúteos medio y menor y la bursitis trocantérea; el T1 valora la atrofia grasa.",
  ["Tendinopatía y rotura de los glúteos medio y menor (síndrome doloroso del trocánter mayor)", "Bursitis trocantérea", "Absceso o hematoma glúteo", "Atrofia grasa"])

N(["piriformis"], "Piriforme",
  "Nace de la cara anterior del sacro, sale de la pelvis por el foramen ciático mayor y se inserta en el trocánter mayor. El nervio ciático emerge habitualmente por debajo de él.",
  None,
  None,
  "RM de pelvis con planos axial y coronal: asimetría del músculo y relación con el nervio ciático.",
  ["Síndrome del piriforme", "Variantes del trayecto del nervio ciático"])

N(["gastrocnemius", "soleus"], "Tríceps sural (gastrocnemios y sóleo)",
  "Las cabezas medial y lateral del gastrocnemio («gemelos») nacen de los cóndilos femorales; el sóleo, más profundo, nace de la tibia y el peroné. Los tres convergen en el tendón calcáneo (de Aquiles). Realizan la flexión plantar del tobillo.",
  "La fabela es un sesamoideo inconstante en la cabeza lateral del gastrocnemio, visible por detrás del cóndilo lateral en el perfil de rodilla: no confundir con un cuerpo libre.",
  None,
  "El desgarro típico («pierna de tenista») afecta la unión miotendinosa distal de la cabeza medial del gastrocnemio, con líquido entre este y el sóleo. La ecografía también lo muestra y permite descartar una trombosis venosa.",
  ["Desgarro del gastrocnemio medial (pierna de tenista)", "Desgarro del sóleo", "Quiste de Baker roto (diagnóstico diferencial)"])

N(["calcaneal tendon"], "Tendón calcáneo (de Aquiles)",
  "Tendón más grueso y resistente del cuerpo. Reúne el gastrocnemio y el sóleo y se inserta en la tuberosidad posterior del calcáneo. Carece de vaina sinovial; por delante tiene el triángulo graso de Kager. La zona menos vascularizada está 2-6 cm por encima de la inserción.",
  "En el perfil de tobillo con técnica de partes blandas, el borramiento del triángulo de Kager y el engrosamiento del tendón sugieren rotura. Pueden verse entesofitos y la deformidad de Haglund.",
  None,
  "Sagital T1 y STIR o T2 con supresión grasa, más axial. El tendón normal es hipointenso en todas las secuencias y tiene cara anterior plana o cóncava en el plano axial; la rotura se ve como una brecha con líquido. La ecografía es una alternativa dinámica.",
  ["Rotura completa", "Tendinopatía no insercional", "Tendinopatía insercional y deformidad de Haglund", "Bursitis retrocalcánea"])

N(["rectus abdominis", "external oblique", "internal oblique", "transversus abdominis"], "Músculos de la pared abdominal",
  "Los rectos del abdomen son verticales, a ambos lados de la línea alba, dentro de su vaina. Lateralmente hay tres capas: oblicuo externo, oblicuo interno y transverso del abdomen. La arteria epigástrica inferior corre por detrás del recto.",
  None,
  "Método de elección para hernias de la pared (a veces con maniobra de Valsalva) y para el hematoma de la vaina del recto, hiperdenso en fase aguda. La extravasación de contraste indica sangrado activo.",
  "Útil en lesiones deportivas y en la endometriosis de la pared.",
  ["Hernia ventral, incisional o de Spiegel", "Hematoma de la vaina del recto (anticoagulados)", "Diástasis de los rectos", "Desgarro muscular"])

N(["sternocleidomastoid"], "Esternocleidomastoideo",
  "Va del manubrio del esternón y la clavícula a la apófisis mastoides. Divide el cuello en los triángulos anterior y posterior y cubre el paquete vascular (carótida y yugular interna).",
  None,
  "Reparo para describir los niveles ganglionares cervicales en la TC de cuello con contraste.",
  None,
  ["Tortícolis muscular congénita (fibromatosis colli, se estudia con ecografía)", "Adenopatías adyacentes", "Hematoma o desgarro"])

N(["masseter", "pterygoid", "=left temporalis", "=right temporalis"], "Músculos masticadores",
  "Masetero, temporal y pterigoideos medial y lateral; todos se insertan en la mandíbula y están inervados por el nervio mandibular (V3). El pterigoideo lateral se inserta en el cuello del cóndilo y en el disco de la ATM.",
  None,
  "Delimitan el espacio masticador en la TC de cuello con contraste; los abscesos de origen dentario se extienden a él y producen trismo.",
  "La RM de ATM muestra el pterigoideo lateral y el disco. La atrofia unilateral de los masticadores sugiere lesión del V3.",
  ["Absceso odontogénico del espacio masticador", "Hipertrofia benigna del masetero", "Atrofia por denervación"])


# ---------------------------------------------------------------------
def matches(pattern, name):
    if pattern.startswith("="):
        return name == pattern[1:]
    return pattern in name


def main():
    rows = [l.rstrip("\n").split("\t") for l in io.open(TSV, encoding="utf-8") if l.strip()]
    names = [r[1].strip().lower() for r in rows]
    ok = True
    owner = {}
    verbose = "-v" in sys.argv
    for i, n in enumerate(NOTES):
        hit = [x for x in names if any(matches(p, x) for p in n["match"])]
        for p in n["match"]:
            if not any(matches(p, x) for x in names):
                print("!! patrón sin coincidencia:", n["title"], repr(p)); ok = False
        if not hit:
            print("!! ficha sin estructuras:", n["title"]); ok = False
        for x in hit:
            owner.setdefault(x, []).append(n["title"])
        if verbose:
            print("[%d] %s (%d)" % (i + 1, n["title"], len(hit)))
            seen = set()
            for x in hit:
                b = re.sub(r"\b(left|right)\b", "@", x)
                if b not in seen:
                    seen.add(b); print("      ", b)
    multi = {k: v for k, v in owner.items() if len(v) > 1}
    for k, v in sorted(multi.items()):
        print("!! estructura con varias fichas:", k, v); ok = False
    for n in NOTES:
        assert all(p == p.lower() for p in n["match"])
        assert isinstance(n["patho"], list) and 2 <= len(n["patho"]) <= 4, n["title"]
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"notes": NOTES}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("%d fichas, %d/%d estructuras con ficha -> %s" % (
        len(NOTES), len(owner), len(names), os.path.normpath(OUT)))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
