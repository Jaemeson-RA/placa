# -*- coding: utf-8 -*-
"""Equilibra el largo de las opciones del quiz (la correcta no debe ser la más larga)."""
import json, pathlib

P = pathlib.Path(__file__).resolve().parent.parent / 'web' / 'content' / 'quiz.json'
FIX = {
    'pos-001': {0: 'A T3, a la altura de la escotadura yugular del esternón',
                3: 'A T12, a la altura de la punta del apéndice xifoides'},
    'pos-011': {0: 'Para evitar el uso de la parrilla y reducir a la mitad el tiempo de exposición',
                3: 'Para poder incluir en la misma placa la columna dorsal alta completa hasta T6'},
    'fis-003': {1: 'Cuadruplica aproximadamente la exposición del receptor',
                2: 'Reduce aproximadamente a la mitad la exposición del receptor'},
    'fis-007': {0: 'Para prolongar la vida útil del tubo de rayos X',
                3: 'Para reducir la radiación dispersa que llega al receptor'},
    'tc-005': {0: 'Porque así se puede trabajar con un pitch más alto y barrer más rápido',
               3: 'Porque de eso depende el retardo de cada una de las fases de contraste'},
    'tc-016': {0: 'Para hidratar al paciente y proteger la función renal después del estudio',
               3: 'Para diluir el contraste en la vena y disminuir el riesgo de reacción alérgica'},
    'tc-017': {0: 'Portal venosa, a unos 65–80 segundos',
               2: 'De equilibrio o tardía, a unos 3–5 minutos'},
    'rm-004': {0: 'Solo cuando hay un paciente acostado dentro del túnel',
               3: 'Solo mientras la consola del operador está encendida'},
    'rm-013': {1: 'Que es seguro siempre que hayan pasado más de seis semanas desde la cirugía',
               3: 'Que es seguro únicamente en los equipos abiertos de bajo campo magnético'},
    'pro-002': {1: 'Colimación, filtración y blindaje del haz primario',
                3: 'Identificación, justificación y registro de dosis'},
    'pro-014': {0: 'Enrollado y apretado sobre una repisa del depósito',
                2: 'Apoyado sobre el respaldo de una silla de la sala'},
    'pro-018': {0: 'Alejar el intensificador de imagen del paciente',
                3: 'Abrir la colimación hasta el campo completo'},
    'con-003': {0: 'El antecedente de hipertensión arterial en tratamiento',
                1: 'El uso de antisépticos con yodo sobre la piel del paciente'},
    'con-011': {0: 'Reinyectar por el mismo acceso con un caudal más bajo y vigilar la presión',
                1: 'Masajear la zona con fuerza para dispersar el contraste en el tejido'},
    'con-012': {0: 'Gusto metálico, náuseas y sensación de calor generalizado durante la inyección',
                1: 'Enrojecimiento leve y sensación de frío en el sitio de punción, sin dolor'},
    'cal-003': {0: 'Escalones en los bordes de los reformateos coronales',
                2: 'Bandas brillantes en la periferia del cuerpo del paciente'},
    'cal-005': {1: 'Reconstruir con cortes más finos y kernel de pulmón',
                3: 'Bajar el kV de 120 a 80 para mejorar el contraste'},
    'cal-008': {0: 'Pedirle al paciente que mantenga mejor la apnea y repetir la adquisición',
                3: 'Volver a centrar al paciente en el isocentro y repetir el topograma completo'},
    'cal-009': {1: 'A que la cabeza quedó parcialmente fuera del campo de medición',
                3: 'A un detector descalibrado que repite el error en cada rotación'},
    'cal-018': {1: 'Susceptibilidad magnética: aumentar el tiempo de eco de la secuencia',
                3: 'Volumen parcial: aumentar el espesor de corte y el campo de visión'},
    'pac-010': {0: 'De la técnica radióloga, porque es quien realiza el estudio',
                2: 'Del familiar o allegado que acompaña al paciente al servicio'},
    'pac-013': {0: 'Pasar entre el cirujano y la mesa de instrumental para ahorrar tiempo de cirugía',
                3: 'Mover el arco por encima del campo quirúrgico sin avisarle antes al equipo'},
    'pro-013': {3: 'Uno propio de 50 mSv por año, fijado por separado para cada modalidad de imagen'},
    'con-020': {1: 'Puede recibirlo solo si se dializa dentro de la primera hora posterior al estudio'},
}

d = json.loads(P.read_text(encoding='utf-8'))
done = 0
for q in d['questions']:
    f = FIX.get(q['id'])
    if not f:
        continue
    for i, t in f.items():
        assert i != q['answer'], q['id']
        q['options'][i] = t
    done += 1
P.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')

n = 0
for q in d['questions']:
    L = [len(o) for o in q['options']]
    a = q['answer']
    if L[a] == max(L) and L[a] > 1.1 * sorted(L)[-2]:
        n += 1
print('corregidas', done, '| siguen netamente más largas:', n)
