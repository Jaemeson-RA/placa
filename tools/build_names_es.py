# -*- coding: utf-8 -*-
"""Genera web/content/names_es.json a partir de tools/_parts.tsv.

Cada nombre inglés (FMA / BodyParts3D) se reduce a una "base" reemplazando
left/right por @ ; la base se traduce con una plantilla donde
{m} = derecho/izquierdo, {f} = derecha/izquierda, {mp}/{fp} = plurales.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(HERE, "_parts.tsv")
OUT = os.path.join(HERE, "..", "web", "content", "names_es.json")

SIDE = {
    "right": {"m": "derecho", "f": "derecha", "mp": "derechos", "fp": "derechas"},
    "left": {"m": "izquierdo", "f": "izquierda", "mp": "izquierdos", "fp": "izquierdas"},
}

ORD_EN = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh",
          "eighth", "ninth", "tenth", "eleventh", "twelfth"]
ORD_ES_M = ["Primer", "Segundo", "Tercer", "Cuarto", "Quinto"]
NUM = {w: i + 1 for i, w in enumerate(ORD_EN)}

T = {}

# ---------------------------------------------------------------- huesos
T.update({
    "@ femur": "Fémur {m}",
    "@ fibula": "Peroné (fíbula) {m}",
    "@ tibia": "Tibia {f}",
    "@ patella": "Rótula (patela) {f}",
    "@ hip bone": "Hueso coxal {m}",
    "@ humerus": "Húmero {m}",
    "@ radius": "Radio {m}",
    "@ ulna": "Cúbito (ulna) {m}",
    "@ clavicle": "Clavícula {f}",
    "@ scapula": "Escápula (omóplato) {f}",
    "@ scaphoid": "Escafoides (carpo) {m}",
    "@ lunate": "Semilunar {m}",
    "@ triquetral": "Piramidal (carpo) {m}",
    "@ pisiform": "Pisiforme {m}",
    "@ trapezium": "Hueso trapecio {m}",
    "@ trapezoid": "Trapezoide {m}",
    "@ capitate": "Hueso grande (capitado) {m}",
    "@ hamate": "Ganchoso {m}",
    "@ talus": "Astrágalo (talus) {m}",
    "@ calcaneus": "Calcáneo {m}",
    "navicular bone of @ foot": "Navicular (tarso) {m}",
    "@ cuboid bone": "Cuboides {m}",
    "@ medial cuneiform bone": "Cuneiforme medial {m}",
    "@ intermediate cuneiform bone": "Cuneiforme intermedio {m}",
    "@ lateral cuneiform bone": "Cuneiforme lateral {m}",
    "sesamoid bone of @ foot": "Sesamoideos del pie {m}",
    "@ costal cartilage": "Cartílagos costales inferiores {mp} (reborde costal)",
    "@ parietal bone": "Hueso parietal {m}",
    "@ temporal bone": "Hueso temporal {m}",
    "@ maxilla": "Maxilar {m}",
    "@ zygomatic bone": "Hueso cigomático (malar) {m}",
    "@ nasal bone": "Hueso nasal {m}",
    "@ lacrimal bone": "Hueso lagrimal {m}",
    "@ palatine bone": "Hueso palatino {m}",
    "@ inferior nasal concha": "Cornete nasal inferior {m}",
    "frontal bone": "Hueso frontal",
    "occipital bone": "Hueso occipital",
    "sphenoid bone": "Esfenoides",
    "ethmoid": "Etmoides",
    "vomer": "Vómer",
    "mandible": "Mandíbula",
    "hyoid bone": "Hueso hioides",
    "atlas": "Atlas (C1)",
    "axis": "Axis (C2)",
    "sacrum": "Sacro",
    "manubrium": "Manubrio del esternón",
    "body of sternum": "Cuerpo del esternón",
    "xiphoid process": "Apófisis xifoides",
    "thyroid cartilage": "Cartílago tiroides",
    "set of nasal cartilages": "Cartílagos nasales",
    "interosseous membrane of @ forearm": "Membrana interósea del antebrazo {m}",
    "interosseous membrane of @ leg": "Membrana interósea de la pierna {f}",
    "@ inguinal ligament": "Ligamento inguinal {m}",
    "@ long plantar ligament": "Ligamento plantar largo {m}",
    "flexor retinaculum of @ wrist": "Retináculo flexor de la muñeca {f}",
    "@ iliotibial tract": "Tracto iliotibial {m}",
    "@ calcaneal tendon": "Tendón calcáneo (de Aquiles) {m}",
    "@ intermediate tendon": "Tendón intermedio {m}",
    "linea alba": "Línea alba",
    "aponeurosis of epicranius": "Aponeurosis epicraneal (galea aponeurótica)",
    "tendinous arch of levator ani": "Arco tendinoso del elevador del ano",
})

# dientes (dentición permanente)
for jaw_en, jaw_es in (("upper", "superior"), ("lower", "inferior")):
    T["@ %s central secondary incisor tooth" % jaw_en] = "Incisivo central %s {m}" % jaw_es
    T["@ %s lateral secondary incisor tooth" % jaw_en] = "Incisivo lateral %s {m}" % jaw_es
    T["@ %s secondary canine tooth" % jaw_en] = "Canino %s {m}" % jaw_es
    T["@ %s first secondary premolar tooth" % jaw_en] = "Primer premolar %s {m}" % jaw_es
    T["@ %s second secondary premolar tooth" % jaw_en] = "Segundo premolar %s {m}" % jaw_es
    T["@ %s first secondary molar tooth" % jaw_en] = "Primer molar %s {m}" % jaw_es
    T["@ %s second secondary molar tooth" % jaw_en] = "Segundo molar %s {m}" % jaw_es

# falanges
FINGERS = {"thumb": "pulgar", "index finger": "índice", "middle finger": "dedo medio",
           "ring finger": "anular", "little finger": "meñique"}
TOES = {"big toe": "dedo gordo", "second toe": "segundo dedo del pie",
        "third toe": "tercer dedo del pie", "fourth toe": "cuarto dedo del pie",
        "little toe": "quinto dedo del pie"}
for en, es in list(FINGERS.items()) + list(TOES.items()):
    for p_en, p_es in (("proximal", "proximal"), ("middle", "media"), ("distal", "distal")):
        T["%s phalanx of @ %s" % (p_en, en)] = "Falange %s del %s {m}" % (p_es, es)

# ---------------------------------------------------------------- músculos
T.update({
    "@ abductor hallucis": "Abductor del dedo gordo {m}",
    "@ abductor pollicis brevis": "Abductor corto del pulgar {m}",
    "@ abductor pollicis longus": "Abductor largo del pulgar {m}",
    "abductor digiti minimi of @ foot": "Abductor del quinto dedo del pie {m}",
    "abductor digiti minimi of @ hand": "Abductor del meñique {m}",
    "@ adductor brevis": "Aductor corto {m}",
    "@ adductor longus": "Aductor largo {m}",
    "@ adductor magnus": "Aductor mayor {m}",
    "@ adductor minimus": "Aductor mínimo {m}",
    "oblique head of @ adductor hallucis": "Aductor del dedo gordo {m}, cabeza oblicua",
    "transverse head of @ adductor hallucis": "Aductor del dedo gordo {m}, cabeza transversa",
    "oblique head of @ adductor pollicis": "Aductor del pulgar {m}, cabeza oblicua",
    "transverse head of @ adductor pollicis": "Aductor del pulgar {m}, cabeza transversa",
    "@ anconeus": "Ancóneo {m}",
    "@ brachialis": "Braquial {m}",
    "@ brachioradialis": "Braquiorradial {m}",
    "@ buccinator": "Buccinador {m}",
    "@ cervical rotator": "Rotadores cervicales {mp}",
    "@ lumbar rotator": "Rotadores lumbares {mp}",
    "thoracic rotator": "Rotadores torácicos",
    "@ coccygeus": "Coccígeo (isquiococcígeo) {m}",
    "@ coracobrachialis": "Coracobraquial {m}",
    "@ corrugator supercilii": "Corrugador superciliar {m}",
    "@ depressor anguli oris": "Depresor del ángulo de la boca {m}",
    "@ depressor labii inferioris": "Depresor del labio inferior {m}",
    "@ depressor septi nasi": "Depresor del tabique nasal {m}",
    "@ extensor carpi radialis brevis": "Extensor radial corto del carpo {m}",
    "@ extensor carpi radialis longus": "Extensor radial largo del carpo {m}",
    "humeral head of @ extensor carpi ulnaris": "Extensor cubital del carpo {m}, cabeza humeral",
    "ulnar head of @ extensor carpi ulnaris": "Extensor cubital del carpo {m}, cabeza cubital",
    "@ extensor digiti minimi": "Extensor del meñique {m}",
    "@ extensor digitorum": "Extensor de los dedos {m}",
    "@ extensor digitorum brevis": "Extensor corto de los dedos {m}",
    "@ extensor digitorum longus": "Extensor largo de los dedos {m}",
    "@ extensor hallucis brevis": "Extensor corto del dedo gordo {m}",
    "@ extensor hallucis longus": "Extensor largo del dedo gordo {m}",
    "@ extensor indicis": "Extensor del índice {m}",
    "@ extensor pollicis brevis": "Extensor corto del pulgar {m}",
    "@ extensor pollicis longus": "Extensor largo del pulgar {m}",
    "@ external oblique": "Oblicuo externo del abdomen {m}",
    "@ internal oblique": "Oblicuo interno del abdomen {m}",
    "@ transversus abdominis": "Transverso del abdomen {m}",
    "@ rectus abdominis": "Recto del abdomen {m}",
    "@ pyramidalis": "Piramidal del abdomen {m}",
    "@ fibularis brevis": "Peroneo corto (fibular corto) {m}",
    "@ fibularis longus": "Peroneo largo (fibular largo) {m}",
    "@ fibularis tertius": "Tercer peroneo (fibular tercero) {m}",
    "@ flexor accessorius": "Cuadrado plantar (flexor accesorio) {m}",
    "@ flexor carpi radialis": "Flexor radial del carpo {m}",
    "humeral head of @ flexor carpi ulnaris": "Flexor cubital del carpo {m}, cabeza humeral",
    "ulnar head of @ flexor carpi ulnaris": "Flexor cubital del carpo {m}, cabeza cubital",
    "@ flexor digitorum brevis": "Flexor corto de los dedos {m}",
    "@ flexor digitorum longus": "Flexor largo de los dedos {m}",
    "@ flexor digitorum profundus": "Flexor profundo de los dedos {m}",
    "humeroulnar head of @ flexor digitorum superficialis": "Flexor superficial de los dedos {m}, cabeza humerocubital",
    "radial head of @ flexor digitorum superficialis": "Flexor superficial de los dedos {m}, cabeza radial",
    "@ flexor hallucis longus": "Flexor largo del dedo gordo {m}",
    "lateral head of @ flexor hallucis brevis": "Flexor corto del dedo gordo {m}, cabeza lateral",
    "medial head of @ flexor hallucis brevis": "Flexor corto del dedo gordo {m}, cabeza medial",
    "@ flexor pollicis longus": "Flexor largo del pulgar {m}",
    "deep head of @ flexor pollicis brevis": "Flexor corto del pulgar {m}, cabeza profunda",
    "superficial head of @ flexor pollicis brevis": "Flexor corto del pulgar {m}, cabeza superficial",
    "flexor digiti minimi brevis of @ foot": "Flexor corto del quinto dedo del pie {m}",
    "flexor digiti minimi brevis of @ hand": "Flexor corto del meñique {m}",
    "opponens digiti minimi of @ foot": "Oponente del quinto dedo del pie {m}",
    "opponens digiti minimi of @ hand": "Oponente del meñique {m}",
    "@ opponens pollicis": "Oponente del pulgar {m}",
    "@ frontalis": "Occipitofrontal {m}, vientre frontal",
    "@ occipitalis": "Occipitofrontal {m}, vientre occipital",
    "@ temporoparietalis": "Temporoparietal {m}",
    "@ gemellus inferior": "Gémino (gemelo) inferior {m}",
    "@ gemellus superior": "Gémino (gemelo) superior {m}",
    "@ geniohyoid": "Genihioideo {m}",
    "@ mylohyoid": "Milohioideo {m}",
    "@ stylohyoid": "Estilohioideo {m}",
    "@ omohyoid": "Omohioideo {m}",
    "@ sternohyoid": "Esternohioideo {m}",
    "@ sternothyroid": "Esternotiroideo {m}",
    "@ thyrohyoid": "Tirohioideo {m}",
    "anterior belly of @ digastric": "Digástrico {m}, vientre anterior",
    "posterior belly of @ digastric": "Digástrico {m}, vientre posterior",
    "@ gluteus maximus": "Glúteo mayor {m}",
    "@ gluteus medius": "Glúteo medio {m}",
    "@ gluteus minimus": "Glúteo menor {m}",
    "@ gracilis": "Grácil {m}",
    "@ iliacus": "Músculo ilíaco {m}",
    "@ psoas major": "Psoas mayor {m}",
    "@ iliococcygeus": "Iliococcígeo {m}",
    "@ pubococcygeus": "Pubococcígeo {m}",
    "@ puborectalis": "Puborrectal {m}",
    "external anal sphincter": "Esfínter externo del ano",
    "@ iliocostalis cervicis": "Iliocostal cervical {m}",
    "@ iliocostalis lumborum": "Iliocostal lumbar {m}",
    "@ iliocostalis thoracis": "Iliocostal torácico {m}",
    "@ longissimus capitis": "Longísimo de la cabeza {m}",
    "@ longissimus cervicis": "Longísimo del cuello {m}",
    "@ longissimus thoracis": "Longísimo torácico {m}",
    "@ spinalis cervicis": "Espinoso del cuello {m}",
    "@ spinalis thoracis": "Espinoso torácico {m}",
    "@ semispinalis capitis": "Semiespinoso de la cabeza {m}",
    "@ semispinalis cervicis": "Semiespinoso del cuello {m}",
    "@ semispinalis thoracis": "Semiespinoso torácico {m}",
    "@ splenius capitis": "Esplenio de la cabeza {m}",
    "@ splenius cervicis": "Esplenio del cuello {m}",
    "@ multifidus": "Multífido {m}",
    "@ longus capitis": "Largo de la cabeza {m}",
    "inferior oblique part of @ longus colli": "Largo del cuello {m}, porción oblicua inferior",
    "superior oblique part of @ longus colli": "Largo del cuello {m}, porción oblicua superior",
    "vertical intermediate part of @ longus colli": "Largo del cuello {m}, porción vertical",
    "@ obliquus capitis inferior": "Oblicuo inferior de la cabeza {m}",
    "@ obliquus capitis superior": "Oblicuo superior de la cabeza {m}",
    "@ rectus capitis anterior": "Recto anterior de la cabeza {m}",
    "@ rectus capitis lateralis": "Recto lateral de la cabeza {m}",
    "@ rectus capitis posterior major": "Recto posterior mayor de la cabeza {m}",
    "@ rectus capitis posterior minor": "Recto posterior menor de la cabeza {m}",
    "set of anterior cervical intertransversarii": "Intertransversos anteriores del cuello",
    "set of posterior cervical intertransversarii": "Intertransversos posteriores del cuello",
    "set of lateral lumbar intertransversarius muscles": "Intertransversos lumbares laterales",
    "set of medial lumbar intertransversarius muscles": "Intertransversos lumbares mediales",
    "set of interspinales cervicis": "Interespinosos cervicales",
    "set of interspinales thoracis": "Interespinosos torácicos",
    "set of interspinales lumborum": "Interespinosos lumbares",
    "set of @ levatores costarum breves": "Elevadores cortos de las costillas {mp}",
    "set of @ levatores costarum longi": "Elevadores largos de las costillas {mp}",
    "external intercostal muscle": "Intercostales externos",
    "internal intercostal muscle": "Intercostales internos",
    "innermost intercostal muscle": "Intercostales íntimos",
    "@ transversus thoracis": "Transverso del tórax {m}",
    "@ infraspinatus muscle": "Infraespinoso {m}",
    "@ supraspinatus": "Supraespinoso {m}",
    "@ subscapularis": "Subescapular {m}",
    "@ teres major": "Redondo mayor {m}",
    "@ teres minor": "Redondo menor {m}",
    "acromial part of @ deltoid": "Deltoides {m}, porción acromial",
    "clavicular part of @ deltoid": "Deltoides {m}, porción clavicular",
    "spinal part of @ deltoid": "Deltoides {m}, porción espinal",
    "@ latissimus dorsi": "Dorsal ancho {m}",
    "@ levator scapulae": "Elevador de la escápula {m}",
    "@ rhomboid major": "Romboides mayor {m}",
    "@ rhomboid minor": "Romboides menor {m}",
    "ascending part of @ trapezius": "Trapecio {m}, porción ascendente",
    "descending part of @ trapezius": "Trapecio {m}, porción descendente",
    "transverse part of @ trapezius": "Trapecio {m}, porción transversa",
    "@ serratus anterior": "Serrato anterior {m}",
    "@ serratus posterior inferior": "Serrato posterior inferior {m}",
    "@ serratus posterior superior": "Serrato posterior superior {m}",
    "@ pectoralis minor": "Pectoral menor {m}",
    "abdominal part of @ pectoralis major": "Pectoral mayor {m}, porción abdominal",
    "clavicular part of @ pectoralis major": "Pectoral mayor {m}, porción clavicular",
    "sternocostal part of @ pectoralis major": "Pectoral mayor {m}, porción esternocostal",
    "@ subclavius": "Subclavio {m}",
    "long head of @ biceps brachii": "Bíceps braquial {m}, cabeza larga",
    "short head of @ biceps brachii": "Bíceps braquial {m}, cabeza corta",
    "lateral head of @ triceps brachii": "Tríceps braquial {m}, cabeza lateral",
    "long head of @ triceps brachii": "Tríceps braquial {m}, cabeza larga",
    "medial head of @ triceps brachii": "Tríceps braquial {m}, cabeza medial",
    "humeral head of @ pronator teres": "Pronador redondo {m}, cabeza humeral",
    "ulnar head of @ pronator teres": "Pronador redondo {m}, cabeza cubital",
    "@ pronator quadratus": "Pronador cuadrado {m}",
    "@ supinator": "Supinador {m}",
    "@ palmaris longus": "Palmar largo {m}",
    "set of dorsal interossei of @ hand": "Interóseos dorsales de la mano {f}",
    "set of palmar interossei of @ hand": "Interóseos palmares de la mano {f}",
    "set of lumbricals of @ hand": "Lumbricales de la mano {f}",
    "set of dorsal interossei of @ foot": "Interóseos dorsales del pie {m}",
    "@ levator anguli oris": "Elevador del ángulo de la boca {m}",
    "@ levator labii superioris": "Elevador del labio superior {m}",
    "@ levator labii superioris alaeque nasi": "Elevador del labio superior y del ala de la nariz {m}",
    "@ mentalis": "Mentoniano {m}",
    "@ nasalis": "Músculo nasal {m}",
    "@ procerus": "Prócer {m}",
    "@ risorius": "Risorio {m}",
    "@ platysma": "Platisma {m}",
    "@ zygomaticus major": "Cigomático mayor {m}",
    "@ zygomaticus minor": "Cigomático menor {m}",
    "orbicularis oris": "Orbicular de la boca",
    "orbital part of @ orbicularis oculi": "Orbicular del ojo {m}, porción orbitaria",
    "palpebral part of @ orbicularis oculi": "Orbicular del ojo {m}, porción palpebral",
    "@ temporalis": "Músculo temporal {m}",
    "deep part of @ masseter": "Masetero {m}, porción profunda",
    "superficial part of @ masseter": "Masetero {m}, porción superficial",
    "@ medial pterygoid": "Pterigoideo medial {m}",
    "lower head of @ lateral pterygoid": "Pterigoideo lateral {m}, cabeza inferior",
    "upper head of @ lateral pterygoid": "Pterigoideo lateral {m}, cabeza superior",
    "@ sternocleidomastoid": "Esternocleidomastoideo {m}",
    "@ scalenus anterior": "Escaleno anterior {m}",
    "@ scalenus medius": "Escaleno medio {m}",
    "@ scalenus posterior": "Escaleno posterior {m}",
    "@ obturator externus": "Obturador externo {m}",
    "@ obturator internus": "Obturador interno {m}",
    "@ pectineus": "Pectíneo {m}",
    "@ piriformis": "Piriforme {m}",
    "@ quadratus femoris": "Cuadrado femoral {m}",
    "@ quadratus lumborum": "Cuadrado lumbar {m}",
    "@ rectus femoris": "Recto femoral {m}",
    "@ vastus intermedius": "Vasto intermedio {m}",
    "@ vastus lateralis": "Vasto lateral {m}",
    "@ vastus medialis": "Vasto medial {m}",
    "@ sartorius": "Sartorio {m}",
    "@ tensor fasciae latae": "Tensor de la fascia lata {m}",
    "long head of @ biceps femoris": "Bíceps femoral {m}, cabeza larga",
    "short head of @ biceps femoris": "Bíceps femoral {m}, cabeza corta",
    "@ semimembranosus": "Semimembranoso {m}",
    "@ semitendinosus": "Semitendinoso {m}",
    "lateral head of @ gastrocnemius": "Gastrocnemio {m}, cabeza lateral",
    "medial head of @ gastrocnemius": "Gastrocnemio {m}, cabeza medial",
    "@ soleus": "Sóleo {m}",
    "@ plantaris": "Plantar {m}",
    "@ popliteus": "Poplíteo {m}",
    "@ tibialis anterior": "Tibial anterior {m}",
    "@ tibialis posterior": "Tibial posterior {m}",
    "diaphragm": "Diafragma",
})
for i, o in enumerate(["first", "second", "third", "fourth"]):
    T["%s lumbrical of @ foot" % o] = "%s lumbrical del pie {m}" % ORD_ES_M[i]
for i, o in enumerate(["first", "second", "third"]):
    T["%s plantar interosseous of @ foot" % o] = "%s interóseo plantar del pie {m}" % ORD_ES_M[i]

# ---------------------------------------------------------------- vísceras
T.update({
    "@ adrenal gland": "Glándula suprarrenal {f}",
    "@ kidney": "Riñón {m}",
    "@ ureter": "Uréter {m}",
    "urinary bladder": "Vejiga urinaria",
    "urethra": "Uretra",
    "prostate": "Próstata",
    "@ seminal vesicle": "Vesícula seminal {f}",
    "@ deferent duct": "Conducto deferente {m}",
    "@ epididymis": "Epidídimo {m}",
    "@ testis": "Testículo {m}",
    "corpus cavernosum of penis": "Cuerpo cavernoso del pene",
    "corpus spongiosum of penis": "Cuerpo esponjoso del pene",
    "glans penis": "Glande",
    "@ lobe of thymus": "Lóbulo {m} del timo",
    "upper lobe of @ lung": "Lóbulo superior del pulmón {m}",
    "lower lobe of @ lung": "Lóbulo inferior del pulmón {m}",
    "middle lobe of lung": "Lóbulo medio del pulmón derecho",
    "trachea": "Tráquea",
    "bronchus": "Árbol bronquial (bronquios)",
    "esophagus": "Esófago",
    "stomach": "Estómago",
    "duodenum": "Duodeno",
    "jejunum": "Yeyuno",
    "ileum": "Íleon",
    "colon": "Colon",
    "appendix": "Apéndice vermiforme",
    "rectum": "Recto",
    "free taenia": "Tenia libre del colon",
    "mesocolic taenia": "Tenia mesocólica del colon",
    "omental taenia": "Tenia omental del colon",
    "liver": "Hígado",
    "gallbladder": "Vesícula biliar",
    "pancreas": "Páncreas",
    "pancreatic duct": "Conducto pancreático (de Wirsung)",
    "spleen": "Bazo",
    "gingiva of lower jaw": "Encía inferior",
    "gingiva of upper jaw": "Encía superior",
    "labial part of mouth": "Labios",
    "ear": "Oreja (pabellón auricular)",
    "eyeball": "Globo ocular",
    "skin": "Piel",
    "set of eyebrows": "Cejas",
    "set of head hairs": "Cabello",
    "set of pubic hairs": "Vello púbico",
})

# ---------------------------------------------------------------- corazón y vasos
T.update({
    "wall of heart": "Corazón (pared cardíaca)",
    "mitral valve": "Válvula mitral",
    "tricuspid valve": "Válvula tricúspide",
    "pulmonary valve": "Válvula pulmonar",
    "anterior papillary muscle of @ ventricle": "Músculo papilar anterior del ventrículo {m}",
    "posterior papillary muscle of @ ventricle": "Músculo papilar posterior del ventrículo {m}",
    "septal papillary muscle of @ ventricle": "Músculo papilar septal del ventrículo {m}",
    "papillary muscle of @ ventricle": "Músculo papilar del ventrículo {m}",
    "ascending aorta": "Aorta ascendente",
    "arch of aorta": "Arco aórtico (cayado de la aorta)",
    "descending aorta": "Aorta descendente",
    "brachiocephalic artery": "Tronco braquiocefálico",
    "@ common carotid artery": "Arteria carótida común {f}",
    "@ subclavian artery": "Arteria subclavia {f}",
    "celiac artery": "Tronco celíaco",
    "common hepatic artery": "Arteria hepática común",
    "splenic artery": "Arteria esplénica",
    "@ gastric artery": "Arteria gástrica {f}",
    "superior mesenteric artery": "Arteria mesentérica superior",
    "inferior mesenteric artery": "Arteria mesentérica inferior",
    "@ renal artery": "Arteria renal {f}",
    "@ common iliac artery": "Arteria ilíaca común {f}",
    "@ external iliac artery": "Arteria ilíaca externa {f}",
    "@ internal iliac artery": "Arteria ilíaca interna {f}",
    "pulmonary artery": "Arteria pulmonar (tronco y ramas)",
    "pulmonary vein": "Venas pulmonares",
    "superior vena cava": "Vena cava superior",
    "inferior vena cava": "Vena cava inferior",
    "@ brachiocephalic vein": "Vena braquiocefálica {f}",
    "@ internal jugular vein": "Vena yugular interna {f}",
    "@ subclavian vein": "Vena subclavia {f}",
    "@ renal vein": "Vena renal {f}",
    "@ common iliac vein": "Vena ilíaca común {f}",
    "@ external iliac vein": "Vena ilíaca externa {f}",
    "@ internal iliac vein": "Vena ilíaca interna {f}",
    "splenic vein": "Vena esplénica",
    "superior mesenteric vein": "Vena mesentérica superior",
    "coronary sinus": "Seno coronario",
    "great cardiac vein": "Vena cardíaca magna",
    "middle cardiac vein": "Vena cardíaca media",
    "set of anterior cardiac veins": "Venas cardíacas anteriores",
    "set of posterior veins of @ ventricle": "Venas posteriores del ventrículo {m}",
    "trunk of @ coronary artery": "Arteria coronaria {f} (tronco)",
    "stem of @ coronary artery": "Tronco de la arteria coronaria {f}",
    "marginal branch of @ coronary artery": "Rama marginal de la arteria coronaria {f}",
    "circumflex branch of @ coronary artery": "Arteria circunfleja (rama de la coronaria {f})",
    "anterior interventricular branch of @ coronary artery": "Arteria interventricular anterior (descendente anterior)",
    "posterior interventricular branch of @ coronary artery": "Arteria interventricular posterior (descendente posterior)",
    "set of interventricular septal branches of @ coronary artery": "Ramas interventriculares septales de la arteria coronaria {f}",
    # nombre completo: "right posterolateral branch of right coronary artery"
    "@ posterolateral branch of @ coronary artery": "Rama posterolateral de la arteria coronaria {f}",
})

# ---------------------------------------------------------------- sistema nervioso
T.update({
    "@ accessory short gyrus": "Giro corto accesorio de la ínsula {f}",
    "@ angular gyrus": "Giro angular {m}",
    "@ supramarginal gyrus": "Giro supramarginal {m}",
    "@ cingulate gyrus": "Giro del cíngulo {m}",
    "@ fusiform gyrus": "Giro fusiforme {m}",
    "@ parahippocampal gyrus": "Giro parahipocampal {m}",
    "@ precentral gyrus": "Giro precentral {m}",
    "@ postcentral gyrus": "Giro poscentral {m}",
    "@ superior frontal gyrus": "Giro frontal superior {m}",
    "@ middle frontal gyrus": "Giro frontal medio {m}",
    "@ middle temporal gyrus": "Giro temporal medio {m}",
    "@ inferior temporal gyrus": "Giro temporal inferior {m}",
    "anterior part of @ superior temporal gyrus": "Giro temporal superior {m}, porción anterior",
    "posterior part of @ superior temporal gyrus": "Giro temporal superior {m}, porción posterior",
    "@ superior parietal lobule precuneus": "Lobulillo parietal superior y precuña {mp}",
    "orbital gyri straight gyrus": "Giros orbitarios y giro recto",
    "@ occipital lobe": "Lóbulo occipital {m}",
    "@ insula": "Ínsula {f}",
    "@ amygdala": "Amígdala cerebral {f}",
    "@ hippocampus": "Hipocampo {m}",
    "@ caudate nucleus": "Núcleo caudado {m}",
    "@ putamen": "Putamen {m}",
    "@ globus pallidus": "Globo pálido {m}",
    "@ thalamus": "Tálamo {m}",
    "anterior limb of @ internal capsule": "Brazo anterior de la cápsula interna {f}",
    "@ fornix of forebrain": "Fórnix {m}",
    "commissure of fornix of forebrain": "Comisura del fórnix",
    "@ stria medullaris of thalamus": "Estría medular del tálamo {f}",
    "@ stria terminalis": "Estría terminal {f}",
    "@ lateral geniculate body": "Cuerpo geniculado lateral {m}",
    "@ medial geniculate body": "Cuerpo geniculado medial {m}",
    "@ superior colliculus": "Colículo superior {m}",
    "@ inferior colliculus": "Colículo inferior {m}",
    "brachium of @ superior colliculus": "Brazo del colículo superior {m}",
    "brachium of @ inferior colliculus": "Brazo del colículo inferior {m}",
    "@ lateral ventricle": "Ventrículo lateral {m}",
    "third ventricle": "Tercer ventrículo",
    "fourth ventricle": "Cuarto ventrículo",
    "cerebral aqueduct": "Acueducto del mesencéfalo (de Silvio)",
    "interventricular foramen": "Foramen interventricular (de Monro)",
    "choroid plexus of @ cerebral hemisphere": "Plexo coroideo del hemisferio cerebral {m}",
    "central canal of spinal cord": "Conducto central de la médula espinal",
    "@ optic nerve": "Nervio óptico {m}",
    "@ optic tract": "Tracto óptico {m}",
    "optic chiasm": "Quiasma óptico",
    "anterior commissure": "Comisura anterior",
    "posterior commissure": "Comisura posterior",
    "corpus callosum": "Cuerpo calloso",
    "septum pellucidum": "Septo pelúcido (septum pellucidum)",
    "lamina terminalis": "Lámina terminal",
    "white matter structure of cerebral hemisphere": "Sustancia blanca de los hemisferios cerebrales",
    "cerebellum": "Cerebelo",
    "midbrain": "Mesencéfalo",
    "peduncle of midbrain": "Pedúnculo cerebral",
    "interpeduncular fossa": "Fosa interpeduncular",
    "pons": "Puente (protuberancia)",
    "medulla oblongata": "Bulbo raquídeo (médula oblongada)",
    "hypothalamus": "Hipotálamo",
    "mammillary body": "Cuerpo mamilar",
    "tuber cinereum": "Tuber cinereum",
    "habenula": "Habénula",
    "pineal body": "Glándula pineal",
    "pituitary gland": "Hipófisis (glándula pituitaria)",
})

SEG = {"cervical": "C", "thoracic": "T", "lumbar": "L"}
LAST = {"C": 7, "T": 12, "L": 5}
NEXT = {"C": "T1", "T": "L1", "L": "S1"}


def translate(en):
    name = re.sub(r",\s*nsn$", "", en.strip())
    # vértebras y discos
    m = re.match(r"^(intervertebral disk of )?(\w+) (cervical|thoracic|lumbar) vertebra$", name)
    if m:
        s, n = SEG[m.group(3)], NUM[m.group(2)]
        if not m.group(1):
            return "Vértebra %s%d" % (s, n)
        below = NEXT[s] if n == LAST[s] else "%s%d" % (s, n + 1)
        return "Disco intervertebral %s%d-%s" % (s, n, below)
    if name == "intervertebral disk of axis":
        return "Disco intervertebral C2-C3"
    # costillas, cartílagos costales, metacarpianos, metatarsianos
    m = re.match(r"^(left|right) (\w+) (rib|costal cartilage|metacarpal bone|metatarsal bone)$", name)
    if m and m.group(2) in NUM:
        side, n, kind = SIDE[m.group(1)], NUM[m.group(2)], m.group(3)
        if kind == "rib":
            return "Costilla %d %s" % (n, side["f"])
        if kind == "costal cartilage":
            return "Cartílago costal %d %s" % (n, side["m"])
        if kind == "metacarpal bone":
            return "%s metacarpiano %s" % (ORD_ES_M[n - 1], side["m"])
        return "%s metatarsiano %s" % (ORD_ES_M[n - 1], side["m"])
    sides = re.findall(r"\b(left|right)\b", name)
    base = re.sub(r"\b(left|right)\b", "@", name)
    if base not in T:
        return None
    tpl = T[base]
    if "{" in tpl:
        if not sides:
            raise ValueError("plantilla con lado pero nombre sin lado: " + en)
        return tpl.format(**SIDE[sides[-1]])
    # lado implícito en el nombre español (ej. descendente anterior = coronaria izquierda)
    return tpl


def main():
    rows = [l.rstrip("\n").split("\t") for l in io.open(TSV, encoding="utf-8") if l.strip()]
    out, missing = {}, []
    for r in rows:
        es = translate(r[1])
        if es is None:
            missing.append(r[1])
        else:
            out[r[0]] = es
    if missing:
        print("SIN TRADUCIR (%d):" % len(missing))
        for x in missing:
            print("  ", x)
        sys.exit(1)
    used = set()
    for r in rows:
        used.add(re.sub(r"\b(left|right)\b", "@", re.sub(r",\s*nsn$", "", r[1])))
    unused = sorted(k for k in T if k not in used)
    if unused:
        print("plantillas no usadas:", unused)
    # dos ids distintos no deben recibir el mismo nombre
    seen = {}
    for k, v in out.items():
        seen.setdefault(v, []).append(k)
    dup = {v: k for v, k in seen.items() if len(k) > 1}
    if dup:
        print("NOMBRES DUPLICADOS:", dup)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print("%d/%d ids escritos en %s" % (len(out), len(rows), os.path.normpath(OUT)))


if __name__ == "__main__":
    main()
