# Equilibra el largo de las opciones en casos donde la correcta era la más larga.
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web")
P = os.path.join(R, "content", "cases.json")
d = json.load(open(P, encoding="utf-8"))
FIX = {  # (caso, paso): {índice: texto nuevo}
    ("tec-torax-rotado", 1): {2: "Porque la rotación deforma corazón y mediastino", 0: "Porque la rotación aumenta mucho la dosis del paciente"},
    ("tec-torax-rotado", 2): {0: "Hombros hacia adelante, apoyados por igual en el receptor", 2: "Un paso hacia atrás para aumentar la distancia al receptor de imagen"},
    ("seg-rm-marcapasos", 1): {0: "Marca y modelo del generador y de los catéteres", 1: "Solo la fecha de la cirugía, para contar las seis semanas", 2: "La última radiografía de tórax, para ver si se movió"},
    ("seg-pediatrico", 0): {3: "El familiar, con delantal, fuera del haz", 0: "La técnica, porque conoce bien la posición", 2: "Nadie: se repite hasta que salga bien quieto"},
    ("con-reaccion-grave", 3): {1: "Registrar la reacción y el contraste, y avisarle", 2: "Reprogramar el mismo estudio para el día siguiente"},
    ("pac-identificacion", 1): {0: "Estudio, región y lado, contra la orden y el paciente", 1: "Solo el número de turno que figura en la planilla del día", 2: "El nombre y la matrícula del médico que firmó la orden"},
    ("pac-politrauma", 2): {0: "Descender los hombros o hacer la del nadador, si lo autorizan", 1: "Entregarlo así: lo importante es ver bien la columna alta", 3: "Subir el kV al máximo y repetir la misma proyección lateral"},
    ("pac-claustrofobia", 1): {1: "Espejo, ojos tapados, ventilación y hablarle seguido", 0: "Apagar la luz y la ventilación del túnel para calmarla", 3: "Dejar la puerta de la sala abierta durante la adquisición"},
    ("tec-tc-metal", 0): {2: "El endurecimiento del haz y la falta de fotones", 0: "El movimiento respiratorio del paciente durante el giro", 1: "Un detector descalibrado, que dibuja un anillo"},
    ("tec-tc-metal", 2): {1: "Activar la reducción de artefacto metálico y abrir la ventana", 2: "Reconstruir solo en el plano axial y con cortes más gruesos"},
}
for c in d["cases"]:
    for i, s in enumerate(c["steps"]):
        for j, t in FIX.get((c["id"], i), {}).items():
            s["options"][j] = t
json.dump(d, open(P, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)

V = os.path.join(R, "vol", "index.json")
s = open(V, encoding="utf-8").read()
s = s.replace("sin contraste endovenoso, cortes finos:", "sin contraste endovenoso:")
open(V, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
