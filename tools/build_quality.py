# -*- coding: utf-8 -*-
"""Control de calidad: radiografías bien hechas y con defectos.

Parte de radiografías normales del catálogo y reproduce digitalmente defectos
técnicos clásicos (el defecto es simulado y así se indica en la app).
Escribe web/img/cal/*.jpg, agrega las entradas 'cal-*' (qc: true) a images.json
y genera content/calidad.json. Uso: python tools/build_quality.py
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WEB = Path(__file__).resolve().parent.parent / 'web'
OUT = WEB / 'img' / 'cal'
RNG = np.random.default_rng(7)
SIDE = 1000

DEFECTS = [
    ('ruido', 'Subexposición: imagen con ruido',
     'Llegaron pocos fotones al detector. La imagen queda granulada (moteado cuántico) y se pierde el detalle fino y el contraste en las zonas densas. El procesado no lo recupera.',
     'Se repite con más mAs (o más kV si la región es gruesa). Revisá el índice de exposición, la cámara del exposímetro elegida y que el centrado sea correcto.'),
    ('quemada', 'Sobreexposición: zonas saturadas',
     'Llegó tanta radiación que el detector se saturó en las partes finas: quedan negras y sin información, y la ventana no las recupera. En digital la sobreexposición leve no se nota en la imagen, solo en el índice de exposición y en la dosis.',
     'Se repite bajando el mAs. Ajustá la técnica al espesor real de la región y controlá el índice de exposición en cada placa.'),
    ('movimiento', 'Borrosidad por movimiento',
     'Los bordes del hueso y la trama se ven dobles o desdibujados en toda la imagen. El paciente se movió o respiró durante la exposición.',
     'Se repite con el menor tiempo de exposición posible (más mA, menos tiempo), buena inmovilización e instrucciones claras. Ensayá la apnea antes de disparar.'),
    ('corte', 'Anatomía cortada',
     'Falta parte de la región que la proyección debe incluir. Lo que no está en la imagen no se puede informar.',
     'Se repite corrigiendo el centrado y la colimación. Colimar ajustado es correcto; cortar anatomía de interés no.'),
    ('artefacto', 'Artefacto por un objeto externo',
     'Un objeto denso del paciente quedó dentro del campo y se superpone a la anatomía. Puede tapar o simular una lesión.',
     'Se repite después de retirar el objeto. Antes de posicionar, preguntá y mirá: collares, aros, anillos, relojes, cierres, monedas, broches y trenzas.'),
    ('doble', 'Doble exposición',
     'Hay dos imágenes superpuestas en el mismo receptor. Pasa con chasis de radiografía computada que se exponen dos veces sin leerse entre una y otra.',
     'Se repite con un chasis borrado. Ordená los chasis usados y los limpios en lugares distintos y leé cada uno apenas lo exponés.'),
    ('grilla', 'Corte de grilla',
     'Un lado de la imagen pierde densidad y contraste de forma progresiva. La grilla absorbió parte del haz primario porque el tubo estaba descentrado, angulado contra las láminas o fuera de la distancia focal.',
     'Se repite alineando el rayo central con el centro de la grilla, sin angular en contra de las láminas y a la distancia que indica la grilla.'),
    ('rotacion', 'Rotación del paciente',
     'El paciente quedó girado respecto del receptor. En el tórax, las apófisis espinosas dejan de estar a la misma distancia de los extremos internos de las dos clavículas. La rotación deforma la silueta del corazón y del mediastino y hace que un pulmón se vea más oscuro que el otro.',
     'Se repite con los dos hombros y las dos caderas apoyados por igual contra el receptor. Antes de disparar, mirá al paciente desde atrás y comprobá que el plano coronal quede paralelo al detector.'),
    ('inspiracion', 'Inspiración insuficiente',
     'La placa se tomó sin una inspiración profunda. Se cuentan menos de nueve o diez arcos costales posteriores por encima del diafragma, el corazón parece más grande y los vasos se amontonan en las bases y simulan opacidades.',
     'Se repite en inspiración máxima sostenida. Explicá la maniobra, ensayala una vez y disparás al final de la segunda inspiración profunda.'),
]

# Radiografías reales con defecto (Wikimedia Commons). Los archivos ya están en web/img/real/.
# (id, defecto, base de comparación, parte, entra en el quiz, anotada, texto)
REAL = [
    ('real-torax-collar', 'artefacto', 'rx-torax-pa-normal', 'Tórax PA', True, False, 'Un collar grande quedó dentro del campo y tapa los vértices pulmonares y las clavículas.'),
    ('real-torax-cadena', 'artefacto', 'rx-torax-pa-normal', 'Tórax PA', True, False, 'Una cadena fina cruza los vértices y la parte alta del mediastino.'),
    ('real-torax-corpino', 'artefacto', 'rx-torax-pa-normal', 'Tórax PA', True, False, 'Los aros metálicos y el broche del corpiño se proyectan sobre las bases pulmonares.'),
    ('real-torax-corpino-abdomen', 'artefacto', 'rx-torax-pa-normal', 'Tórax y abdomen', True, False, 'Los aros, los reguladores y los ganchos del corpiño se superponen a las bases pulmonares y al abdomen superior.'),
    ('real-torax-broches', 'artefacto', 'rx-torax-pa-normal', 'Tórax PA', True, False, 'Cuatro broches metálicos de la ropa se proyectan sobre las bases: pueden confundirse con nódulos calcificados.'),
    ('real-torax-bolsillos', 'artefacto', 'rx-torax-pa-normal', 'Tórax PA', True, False, 'Quedaron puestos la ropa y lo que había en los bolsillos: monedas, llaves, un alfiler de gancho, broches y un colgante en el cuello.'),
    ('real-torax-saturada', 'quemada', 'rx-torax-pa-normal', 'Tórax AP portátil', True, False, 'El pulmón derecho quedó negro y sin trama: el detector se saturó por sobreexposición y esa zona no se puede valorar.'),
    ('real-torax-rotada', 'rotacion', 'rx-torax-pa-normal', 'Tórax PA', False, True, 'La apófisis espinosa no queda centrada entre los extremos internos de las clavículas. Además está poco inspirada y con ruido: el corazón y el botón aórtico parecen más grandes de lo que son. Las anotaciones del autor están en inglés.'),
    ('real-torax-inspiracion', 'inspiracion', 'rx-torax-pa-normal', 'Tórax AP sentado', False, True, 'Con tan poco aire, los hilios parecen agrandados y los vasos amontonados en las bases simulan opacidades. Las anotaciones del autor están en inglés.'),
    ('real-torax-lat-sabanas', 'artefacto', 'rx-torax-lat-normal', 'Tórax lateral', False, True, 'Los pliegues de la sábana, debajo del paciente, dibujan líneas que simulan opacidades reticulares del pulmón (flecha).'),
]
REAL_META = [
    ('real-torax-inspiracion', 'Apparent enlargement of hilum and air space opacities at lung bases due to under inspiration.jpg', 'Cerevisae', 'CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0', 'https://commons.wikimedia.org/wiki/File:Apparent_enlargement_of_hilum_and_air_space_opacities_at_lung_bases_due_to_under_inspiration.jpg'),
    ('real-torax-lat-sabanas', 'Bed sheets artifact on lateral chest radiograph.jpg', 'Mikael Häggström', 'CC0', 'https://creativecommons.org/publicdomain/zero/1.0/deed.en', 'https://commons.wikimedia.org/wiki/File:Bed_sheets_artifact_on_lateral_chest_radiograph.jpg'),
    ('real-torax-collar', 'Chest X-ray 1300274 cr.jpg', 'Nevit Dilmen', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0', 'https://commons.wikimedia.org/wiki/File:Chest_X-ray_1300274_cr.jpg'),
    ('real-torax-saturada', 'Image saturation due to overexposure on chest X-ray.jpg', 'Cerevisae', 'CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0', 'https://commons.wikimedia.org/wiki/File:Image_saturation_due_to_overexposure_on_chest_X-ray.jpg'),
    ('real-torax-broches', 'Medical X-Ray imaging APN02 nevit.jpg', 'Nevit Dilmen', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0', 'https://commons.wikimedia.org/wiki/File:Medical_X-Ray_imaging_APN02_nevit.jpg'),
    ('real-torax-bolsillos', 'Medical X-Ray imaging BDH02 nevit.jpg', 'Nevit Dilmen', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0', 'https://commons.wikimedia.org/wiki/File:Medical_X-Ray_imaging_BDH02_nevit.jpg'),
    ('real-torax-corpino-abdomen', 'Medical X-Ray imaging PCN06 nevit.jpg', 'Nevit Dilmen', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0', 'https://commons.wikimedia.org/wiki/File:Medical_X-Ray_imaging_PCN06_nevit.jpg'),
    ('real-torax-corpino', 'Medical X-Ray imaging PDL06 nevit.jpg', 'Nevit Dilmen', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0', 'https://commons.wikimedia.org/wiki/File:Medical_X-Ray_imaging_PDL06_nevit.jpg'),
    ('real-torax-cadena', 'Medical X-Ray imaging PTD06 nevit.jpg', 'Nevit Dilmen', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0', 'https://commons.wikimedia.org/wiki/File:Medical_X-Ray_imaging_PTD06_nevit.jpg'),
    ('real-torax-rotada', 'Normal chest radiograph which is under-inspired and is rotated.jpg', 'Cerevisae', 'CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0', 'https://commons.wikimedia.org/wiki/File:Normal_chest_radiograph_which_is_under-inspired_and_is_rotated.jpg'),
]

GOOD = {
    'rx-torax-pa-normal': ('Tórax PA', 'Entran los vértices y los dos senos costofrénicos, no hay objetos superpuestos, los bordes del corazón y del diafragma son nítidos y la trama vascular se sigue hasta la periferia.'),
    'rx-torax-lat-normal': ('Tórax lateral', 'Entra todo el tórax, desde los vértices hasta los senos costofrénicos posteriores, con el esternón y la columna en el campo, bordes nítidos y sin objetos superpuestos.'),
    'rx-mano-pa-normal': ('Mano PA', 'Entra toda la mano, desde la punta de los dedos hasta el radio y el cúbito distales, con los dedos separados, el trabeculado óseo visible y sin anillos ni reloj.'),
    'rx-muneca-pa-normal': ('Muñeca PA', 'Se ven los huesos del carpo, los metacarpianos proximales y el radio y el cúbito distales, con trabeculado nítido y partes blandas visibles.'),
    'rx-muneca-lat-normal': ('Muñeca lateral', 'El radio y el cúbito se superponen, el carpo queda alineado con ellos y el trabeculado se ve nítido.'),
    'rx-codo-ap-normal': ('Codo AP', 'La articulación queda en el centro, con húmero distal y antebrazo proximal incluidos, bordes nítidos y exposición pareja.'),
    'rx-codo-lat-normal': ('Codo lateral', 'El codo está flexionado a 90°, con la articulación en el centro, bordes óseos nítidos y partes blandas visibles.'),
    'rx-hombro-ap-normal': ('Hombro AP', 'Entran la cabeza humeral, la glenoides, el acromion y la clavícula lateral, con trabeculado visible y sin borrosidad.'),
    'rx-rodilla-ap-normal': ('Rodilla AP', 'La interlínea articular queda en el centro y abierta, con fémur distal y tibia proximal incluidos y trabeculado nítido.'),
    'rx-rodilla-lat-normal': ('Rodilla lateral', 'La articulación queda en el centro, con la rótula de perfil, bordes nítidos y partes blandas visibles.'),
    'rx-tobillo-ap-normal': ('Tobillo AP', 'Entran los dos maléolos y el astrágalo, con la articulación en el centro y el trabeculado bien definido.'),
    'rx-tobillo-lat-normal': ('Tobillo lateral', 'Entran la tibia y el peroné distales, el astrágalo y el calcáneo, con bordes nítidos.'),
    'rx-pie-normal': ('Pie dorsoplantar', 'Entra todo el pie, desde los dedos hasta el tarso, y los dedos conservan detalle sin verse quemados.'),
    'rx-pelvis-ap-normal': ('Pelvis AP', 'Entran las dos crestas ilíacas, las dos caderas y los fémures proximales, sin cierres, botones ni objetos en los bolsillos.'),
    'rx-cervical-lat-normal': ('Columna cervical lateral', 'Se ven las siete vértebras cervicales hasta la unión con la primera dorsal, sin aros ni cadenas y con los cuerpos vertebrales nítidos.'),
}

# (base, defecto, sufijo, texto específico)
BAD = [
    ('rx-torax-pa-normal', 'ruido', '', 'La trama pulmonar se pierde en el granulado y detrás del corazón no se distingue nada.'),
    ('rx-torax-pa-normal', 'quemada', '', 'Los pulmones quedaron negros: se perdió la trama vascular periférica, justo donde hay que buscar un neumotórax o un nódulo.'),
    ('rx-torax-pa-normal', 'movimiento', '', 'El diafragma, el borde del corazón y las costillas se ven dobles: el paciente respiró durante el disparo.'),
    ('rx-torax-pa-normal', 'corte', 'bases', 'Faltan los dos senos costofrénicos. Sin ellos no se puede descartar un derrame pleural.'),
    ('rx-torax-pa-normal', 'corte', 'vertices', 'Faltan los vértices pulmonares, una zona donde asientan lesiones que solo se ven ahí.'),
    ('rx-torax-pa-normal', 'artefacto', '', 'Una cadena con dije se superpone al mediastino superior y a los vértices.'),
    ('rx-torax-pa-normal', 'doble', '', 'Sobre el tórax se ve una segunda imagen, la de una mano: el chasis se expuso dos veces.'),
    ('rx-torax-pa-normal', 'grilla', '', 'Un hemitórax se ve mucho más pálido y sin contraste que el otro, sin que haya una causa anatómica.'),
    ('rx-torax-lat-normal', 'movimiento', '', 'Los cuerpos vertebrales y el diafragma perdieron nitidez en toda la imagen.'),
    ('rx-torax-lat-normal', 'corte', 'bases', 'Faltan los senos costofrénicos posteriores, el lugar donde primero se junta el líquido pleural.'),
    ('rx-torax-lat-normal', 'ruido', '', 'El perfil atraviesa más espesor que el frente: con la misma técnica queda corto y granulado.'),
    ('rx-mano-pa-normal', 'artefacto', '', 'Un anillo tapa parte de una falange y un reloj se superpone al carpo.'),
    ('rx-mano-pa-normal', 'quemada', '', 'Las falanges distales y las partes blandas desaparecieron: no se puede valorar una fractura de penacho ni un cuerpo extraño.'),
    ('rx-mano-pa-normal', 'corte', 'dedos', 'Faltan las puntas de los dedos: las falanges distales quedaron fuera del campo.'),
    ('rx-mano-pa-normal', 'movimiento', '', 'El trabeculado se borró y las corticales se ven dobles: la mano no estaba apoyada ni sujeta.'),
    ('rx-muneca-pa-normal', 'movimiento', '', 'Los huesos del carpo perdieron sus bordes. Una fractura fina de escafoides sería invisible.'),
    ('rx-rodilla-ap-normal', 'ruido', '', 'El trabeculado del fémur y de la tibia desaparece en el granulado.'),
    ('rx-rodilla-lat-normal', 'quemada', '', 'La rótula y las partes blandas anteriores quedaron negras: no se puede valorar un derrame articular.'),
    ('rx-rodilla-ap-normal', 'grilla', '', 'Un lado de la rodilla se ve lavado y sin contraste: el tubo no estaba centrado con la grilla.'),
    ('rx-tobillo-ap-normal', 'movimiento', '', 'Los maléolos y el astrágalo se ven con doble contorno.'),
    ('rx-hombro-ap-normal', 'ruido', '', 'El hombro es una región gruesa: con técnica corta el trabeculado de la cabeza humeral se pierde en el ruido.'),
    ('rx-hombro-ap-normal', 'movimiento', '', 'El contorno de la cabeza humeral y de la clavícula está desdibujado.'),
    ('rx-pie-normal', 'quemada', '', 'Los dedos desaparecieron. El pie tiene espesores muy distintos: la técnica del tarso satura el antepié.'),
    ('rx-pelvis-ap-normal', 'artefacto', '', 'El cierre y el botón del pantalón se proyectan sobre la pelvis, y hay monedas en un bolsillo.'),
    ('rx-pelvis-ap-normal', 'corte', 'lateral', 'Una de las caderas quedó cortada en el borde: falta el trocánter mayor de ese lado.'),
    ('rx-pelvis-ap-normal', 'doble', '', 'Hay una segunda imagen superpuesta a la pelvis: el chasis ya estaba expuesto.'),
    ('rx-cervical-lat-normal', 'artefacto', '', 'Un aro se proyecta sobre las primeras vértebras y una cadena cruza la base del cuello.'),
    ('rx-cervical-lat-normal', 'corte', 'c7', 'No entra la unión cervicodorsal: faltan las últimas vértebras cervicales, donde se esconden lesiones graves.'),
    ('rx-codo-lat-normal', 'quemada', '', 'Las partes blandas quedaron negras: no se pueden ver las almohadillas grasas, que son el signo indirecto de fractura.'),
]


def load(base):
    im = Image.open(WEB / 'img' / f'{base}.jpg').convert('L')
    im.thumbnail((SIDE, SIDE), Image.LANCZOS)
    return im


def arr(im):
    return np.asarray(im, dtype=np.float32)


def img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'L')


def ruido(im, base):
    a = arr(im)
    a = a * 0.82 + 26 + RNG.normal(0, 26, a.shape)
    return img(a).filter(ImageFilter.GaussianBlur(0.5))


def quemada(im, base):
    a = arr(im) / 255
    a = np.clip((a - 0.42) / 0.58, 0, 1) ** 1.25
    return img(a * 255)


def movimiento(im, base):
    a = arr(im)
    n = max(9, int(a.shape[1] * 0.028)) | 1
    pad = np.pad(a, ((0, 0), (n // 2, n // 2)), mode='edge')
    c = np.cumsum(np.pad(pad, ((0, 0), (1, 0))), axis=1)
    b = (c[:, n:] - c[:, :-n]) / n
    m = max(3, n // 4) | 1  # un poco de componente vertical
    pad = np.pad(b, ((m // 2, m // 2), (0, 0)), mode='edge')
    c = np.cumsum(np.pad(pad, ((1, 0), (0, 0))), axis=0)
    return img((c[m:, :] - c[:-m, :]) / m)


CROPS = {  # fracción (izq, arriba, der, abajo) que se conserva
    ('rx-torax-pa-normal', 'bases'): (0, 0, 1, 0.77),
    ('rx-torax-pa-normal', 'vertices'): (0, 0.2, 1, 1),
    ('rx-torax-lat-normal', 'bases'): (0, 0, 1, 0.76),
    ('rx-mano-pa-normal', 'dedos'): (0, 0.17, 1, 1),
    ('rx-pelvis-ap-normal', 'lateral'): (0.2, 0, 1, 1),
    ('rx-cervical-lat-normal', 'c7'): (0, 0, 1, 0.5),
}


def corte(im, base, suf):
    l, t, r, b = CROPS[(base, suf)]
    w, h = im.size
    return im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))


def metal(d, w, h):
    """Devuelve utilidades para dibujar objetos metálicos (blancos) en coordenadas relativas."""
    def dot(x, y, r, fill=250):
        d.ellipse([x * w - r, y * h - r, x * w + r, y * h + r], fill=fill)

    def chain(pts, r=2.4, step=7):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot((x1 - x0) * w, (y1 - y0) * h) / step))
            for k in range(n + 1):
                dot(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, r, 245)
    return dot, chain


def artefacto(im, base):
    w, h = im.size
    layer = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(layer)
    dot, chain = metal(d, w, h)
    if base == 'rx-torax-pa-normal':
        pts = []
        for k in range(41):
            t = -1 + 2 * k / 40  # -1 … 1
            pts.append((0.5 + 0.12 * t, 0.0 + 0.215 * (1 - t * t) ** 0.6))
        chain(pts, r=2.2, step=6)
        d.polygon([(0.5 * w, 0.215 * h), (0.478 * w, 0.25 * h), (0.5 * w, 0.275 * h), (0.522 * w, 0.25 * h)], fill=252)
    elif base == 'rx-mano-pa-normal':
        x, y = 0.405, 0.43  # anillo en el anular
        d.rounded_rectangle([(x - 0.047) * w, (y - 0.013) * h, (x + 0.047) * w, (y + 0.013) * h], radius=7, fill=252)
        cx, cy, r = 0.47 * w, 0.90 * h, 0.085 * w  # reloj en la muñeca
        d.rectangle([0.22 * w, cy - 0.5 * r, 0.74 * w, cy + 0.5 * r], fill=70)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=250)
        d.ellipse([cx - 0.72 * r, cy - 0.72 * r, cx + 0.72 * r, cy + 0.72 * r], fill=185)
        d.rectangle([cx + r, cy - 5, cx + r + 9, cy + 5], fill=250)
    elif base == 'rx-pelvis-ap-normal':
        dot(0.5, 0.40, 13)
        d.ellipse([0.5 * w - 7, 0.40 * h - 7, 0.5 * w + 7, 0.40 * h + 7], fill=170)
        y = 0.43
        while y < 0.66:  # dientes del cierre
            d.rectangle([0.5 * w - 7, y * h, 0.5 * w - 1, y * h + 3], fill=248)
            d.rectangle([0.5 * w + 1, y * h + 3, 0.5 * w + 7, y * h + 6], fill=248)
            y += 7 / h
        d.rectangle([0.5 * w - 9, 0.66 * h, 0.5 * w + 9, 0.69 * h], fill=250)
        dot(0.17, 0.50, 17, 246)
        dot(0.20, 0.535, 14, 240)
        dot(0.155, 0.545, 15, 250)
    elif base == 'rx-cervical-lat-normal':
        cx, cy, r = 0.50 * w, 0.115 * h, 0.05 * w
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=250, width=5)
        dot(0.50, 0.115 - 0.05 * w / h, 5)
        chain([(0.16 + 0.68 * k / 30, 0.60 + 0.05 * math.sin(math.pi * k / 30)) for k in range(31)], r=2.2, step=6)
    layer = layer.filter(ImageFilter.GaussianBlur(0.8))
    return img(np.maximum(arr(im), arr(layer)))


def doble(im, base):
    other = load('rx-mano-pa-normal' if base == 'rx-torax-pa-normal' else 'rx-rodilla-ap-normal')
    w, h = im.size
    k = max(w / other.width, h / other.height)  # cubre todo el receptor, sin bordes
    other = other.resize((math.ceil(other.width * k), math.ceil(other.height * k)), Image.LANCZOS)
    x, y = (other.width - w) // 2, (other.height - h) // 2
    o = other.crop((x, y, x + w, y + h))
    a, b = arr(im) / 255, arr(o) / 255
    return img((0.55 * a + 0.55 * b) * 255 * 0.95)


def grilla(im, base):
    a = arr(im)
    h, w = a.shape
    g = np.clip((np.linspace(0, 1, w) - 0.30) / 0.70, 0, 1) ** 1.3 * 0.85
    g = np.tile(g, (h, 1))
    a = a + g * (205 - a) + RNG.normal(0, 1, a.shape) * 16 * g
    a += 5 * np.sin(np.arange(w) * 2 * np.pi / 5)[None, :]
    return img(a)


FX = {'ruido': ruido, 'quemada': quemada, 'movimiento': movimiento, 'artefacto': artefacto, 'doble': doble, 'grilla': grilla}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob('*.jpg'):
        f.unlink()
    cat_path = WEB / 'content' / 'images.json'
    cat = json.loads(cat_path.read_text(encoding='utf-8'))
    cat['images'] = [i for i in cat['images'] if not i['id'].startswith(('cal-', 'real-'))]
    by = {i['id']: i for i in cat['images']}
    names = {d[0]: d[1] for d in DEFECTS}
    items = []
    for base, (part, text) in GOOD.items():
        assert base in by, base
        items.append({'id': base, 'part': part, 'ok': True, 'text': text})
    for base, defect, suf, text in BAD:
        src = by[base]
        im = load(base)
        out = corte(im, base, suf) if defect == 'corte' else FX[defect](im, base)
        iid = 'cal-' + base[3:].replace('-normal', '') + '-' + defect + ('-' + suf if suf else '')
        assert not any(i['id'] == iid for i in items), iid
        out.save(OUT / f'{iid}.jpg', quality=84, optimize=True)
        part = GOOD[base][0]
        cat['images'].append({
            'id': iid, 'file': f'img/cal/{iid}.jpg', 'w': out.width, 'h': out.height, 'modality': 'rx',
            'region': src['region'], 'normal': False, 'qc': True, 'annotated': False,
            'finding': f'{part}: {names[defect].lower()}. Defecto técnico simulado digitalmente sobre una radiografía normal, con fines didácticos.',
            'title': src['title'], 'author': f"{src['author']} (imagen original); defecto simulado para Placa",
            'license': src['license'], 'licenseUrl': src.get('licenseUrl'), 'source': src['source']})
        items.append({'id': iid, 'base': base, 'part': part, 'ok': False, 'defect': defect, 'text': text})
    rmeta = {m[0]: m for m in REAL_META}
    for iid, defect, base, part, quiz, annotated, text in REAL:
        assert defect in names and base in by and iid in rmeta, iid
        _, title, author, lic, lic_url, source = rmeta[iid]
        w, h = Image.open(WEB / 'img' / 'real' / f'{iid}.jpg').size
        cat['images'].append({
            'id': iid, 'file': f'img/real/{iid}.jpg', 'w': w, 'h': h, 'modality': 'rx',
            'region': by[base]['region'], 'normal': False, 'qc': True, 'real': True, 'annotated': annotated,
            'finding': f'{part}: {names[defect].lower()}. Radiografía real. {text}',
            'title': title, 'author': author + ' (reducida y en escala de grises para Placa)',
            'license': lic, 'licenseUrl': lic_url, 'source': source})
        it = {'id': iid, 'base': base, 'part': part, 'ok': False, 'defect': defect, 'real': True, 'text': 'Radiografía real. ' + text}
        if not quiz:
            it['quiz'] = False
        items.append(it)
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    doc = {'defects': [{'id': a, 'name': b, 'what': c, 'fix': d} for a, b, c, d in DEFECTS], 'items': items}
    (WEB / 'content' / 'calidad.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    size = sum(f.stat().st_size for f in OUT.glob('*.jpg'))
    print(len(items), 'imágenes:', sum(i['ok'] for i in items), 'bien hechas,', sum(not i['ok'] for i in items), 'con defecto;', round(size / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()
