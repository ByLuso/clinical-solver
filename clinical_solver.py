#!/usr/bin/env python3
"""
Clinical Solver - UPP y Heridas Crónicas
Basado en:
  - Guía para la Prevención y Manejo de las UPP y Heridas Crónicas (INGESA 2015)
  - Documento Técnico GNEAUPP nº II: Clasificación-categorización de las lesiones
    relacionadas con la dependencia (2014)
"""
import sys


# ─── ANSI helpers ─────────────────────────────────────────────────────────────
def bold(t):    return f"\033[1m{t}\033[0m"
def green(t):   return f"\033[32m{t}\033[0m"
def yellow(t):  return f"\033[33m{t}\033[0m"
def red(t):     return f"\033[31m{t}\033[0m"
def cyan(t):    return f"\033[36m{t}\033[0m"
def magenta(t): return f"\033[35m{t}\033[0m"
def header(t):  return f"\n{bold(cyan('═' * 60))}\n{bold(cyan(t))}\n{bold(cyan('═' * 60))}"
def section(t): return f"\n{bold(yellow('▶ ' + t))}"
def bullet(t):  return f"  {green('•')} {t}"
def warn(t):    return f"  {yellow('⚠')} {t}"
def danger(t):  return f"  {red('!')} {t}"


# ─── I/O helper ───────────────────────────────────────────────────────────────
def ask(prompt, choices=None, default=None):
    """Prompt the user; validate against choices if given."""
    while True:
        suffix = ""
        if choices:
            suffix = " [" + "/".join(str(c) for c in choices) + "]"
        if default is not None:
            suffix += f" (default={default})"
        raw = input(f"{bold(prompt)}{suffix}: ").strip()
        if not raw and default is not None:
            return default
        if choices is None:
            return raw
        if raw in [str(c) for c in choices]:
            return raw
        print(warn(f"Respuesta no válida. Elija entre: {choices}"))


def ask_yn(prompt, default="s"):
    return ask(prompt, choices=["s", "n"], default=default) == "s"


def pause():
    input(f"\n  {cyan('Presione Enter para continuar...')}")


# ─── BRADEN SCALE ─────────────────────────────────────────────────────────────
BRADEN_ITEMS = [
    {
        "key": "percepcion",
        "label": "Percepción sensorial",
        "desc": "Capacidad de responder ante molestia relacionada con la presión",
        "options": {
            "1": "Completamente limitada – sin respuesta al dolor",
            "2": "Muy limitada – responde solo a estímulos dolorosos",
            "3": "Ligeramente limitada – responde a órdenes verbales aunque no siempre",
            "4": "Sin limitaciones – responde a órdenes verbales, sin déficit sensorial",
        },
    },
    {
        "key": "humedad",
        "label": "Exposición a la humedad",
        "desc": "Grado de exposición de la piel a la humedad",
        "options": {
            "1": "Constantemente húmeda – cada vez que se mueve o se le cambia de posición",
            "2": "A menudo húmeda – ropa de cama mojada al menos una vez por turno",
            "3": "Ocasionalmente húmeda – ropa de cama cambiada aproximadamente una vez/día",
            "4": "Raramente húmeda – piel generalmente seca; ropa de cama cambiada a intervalos rutinarios",
        },
    },
    {
        "key": "actividad",
        "label": "Actividad",
        "desc": "Grado de actividad física",
        "options": {
            "1": "Encamado – confinado a la cama",
            "2": "En silla – capacidad de deambulación muy limitada o inexistente",
            "3": "Deambula ocasionalmente – durante el día al menos 2 veces, pero distancias muy cortas",
            "4": "Deambula frecuentemente – fuera de la habitación al menos 2 veces/día",
        },
    },
    {
        "key": "movilidad",
        "label": "Movilidad",
        "desc": "Capacidad para cambiar y controlar la posición del cuerpo",
        "options": {
            "1": "Completamente inmóvil – no hace ningún movimiento",
            "2": "Muy limitada – hace algunos cambios ocasionales de posición del cuerpo o extremidades",
            "3": "Ligeramente limitada – hace frecuentes aunque ligeros cambios de posición",
            "4": "Sin limitaciones – hace importantes y frecuentes cambios de posición sin ayuda",
        },
    },
    {
        "key": "nutricion",
        "label": "Nutrición",
        "desc": "Patrón usual de ingesta alimentaria",
        "options": {
            "1": "Muy pobre – nunca come una comida completa; raramente toma más de ½ porción",
            "2": "Probablemente inadecuada – come raramente una comida completa; toma ½ de cualquier comida",
            "3": "Adecuada – come más de la mitad de las comidas; ingiere proteínas 3 veces/día",
            "4": "Excelente – toma cada comida; nunca rechaza; no requiere suplementos",
        },
    },
    {
        "key": "roce",
        "label": "Roce y peligro de lesiones cutáneas",
        "desc": "Riesgo de lesión por roce o fricción",
        "options": {
            "1": "Problema – requiere asistencia moderada o máxima para moverse; espasticidad, contracturas",
            "2": "Problema potencial – se mueve con poca o moderada asistencia; puede haber deslizamiento",
            "3": "Sin problema aparente – se mueve en la cama y silla con independencia suficiente",
        },
    },
]


def run_braden():
    print(header("ESCALA DE BRADEN – Valoración del Riesgo de UPP"))
    print(
        "\nEsta escala valora 6 factores de riesgo. Cada uno se puntúa según el nivel "
        "observado en el paciente.\n"
        "  ≤ 12 = Riesgo ALTO   |  13–15 = Riesgo MEDIO   |  ≥ 16 = Riesgo BAJO\n"
    )

    scores = {}
    for item in BRADEN_ITEMS:
        print(section(f"{item['label']}  –  {item['desc']}"))
        max_score = max(int(k) for k in item["options"])
        for k in sorted(item["options"]):
            print(f"    {bold(k)}) {item['options'][k]}")
        valid = [str(i) for i in range(1, max_score + 1)]
        scores[item["key"]] = int(ask("  Puntuación", choices=valid))

    total = sum(scores.values())
    print(header("RESULTADO ESCALA DE BRADEN"))
    for item in BRADEN_ITEMS:
        k = item["key"]
        print(f"  {item['label']:40s}  {scores[k]}")
    print(f"\n  {'PUNTUACIÓN TOTAL':40s}  {bold(str(total))}")

    if total <= 12:
        level = "ALTO"
        color = red
        reassess = "cada 24 h"
    elif total <= 15:
        level = "MEDIO"
        color = yellow
        reassess = "cada 3 días"
    else:
        level = "BAJO"
        color = green
        reassess = "cada 7 días"

    print(f"\n  {bold('Nivel de riesgo:')} {color(bold(level))}")
    print(f"  {bold('Reevaluación recomendada:')} {reassess}")

    print(section("Recomendaciones de prevención según riesgo"))
    _print_prevention(level, scores)

    return total, level, scores


def _print_prevention(level, scores):
    always = [
        "Realizar cambios posturales: alternar decúbito lateral derecho, supino y lateral izquierdo",
        "Posición semi-Fowler 30° como decúbito supino; nunca superar 30° de lateralización",
        "Elevar cabecero máximo 30° y el mínimo tiempo posible",
        "Usar entremetida o sábana travesera para movilizar; elevar, no arrastrar",
        "Proteger prominencias óseas (talones, sacro, trocánteres, codos, maléolos)",
        "Revisar estado de la piel en cada cambio postural",
        "Higiene diaria con jabón de bajo potencial irritativo (pH neutro); no usar alcohol",
        "Mantener hidratación adecuada: ≥30 cc/kg/día",
        "Garantizar aporte proteico suficiente (proteínas, vitaminas, zinc)",
        "Aplicar Ácidos Grasos Hiperoxigenados (AGHO) en piel de riesgo – sin masaje",
    ]
    if level in ("ALTO", "MEDIO"):
        always += [
            "Implementar Superficie Especial para el Manejo de la Presión (SEMP) adecuada",
            "Proteger con apósitos espuma de poliuretano o hidrocoloides en zonas de riesgo",
            "Limitar tiempo en sedestación sin alivio de presión (SEMP de asiento obligatoria)",
        ]
    if level == "ALTO":
        always += [
            red("Riesgo ALTO: revisión diaria obligatoria de la piel"),
            "Colchón de espuma viscoelástica: permite cambios posturales cada 4 h en lugar de 2 h",
            "Valorar derivación a fisioterapia para plan de rehabilitación",
        ]

    # Specific by Braden subscale
    if scores.get("humedad", 4) <= 2:
        always += [
            "Humedad elevada: usar barreras cutáneas (films, cremas barrera) ante incontinencia/exudado",
            "Cambiar pañal/ropa de cama de inmediato tras episodio de incontinencia",
        ]
    if scores.get("nutricion", 4) <= 2:
        always += [
            "Nutrición deficiente: evaluar con dietista; valorar suplementos orales hiperproteicos",
            "Si ingesta oral insuficiente, considerar nutrición enteral o parenteral",
        ]

    always += [
        bold(red("CONTRAINDICADO: flotadores (tipo donut), masajes en prominencias óseas, alcohol-colonia, fricciones vigorosas")),
    ]

    for rec in always:
        print(bullet(rec))


# ─── WOUND CLASSIFICATION ─────────────────────────────────────────────────────
def run_classification():
    print(header("CLASIFICACIÓN DE LAS LESIONES RELACIONADAS CON LA DEPENDENCIA"))
    print(
        "\nEste módulo guía la clasificación según el modelo teórico GNEAUPP 2014\n"
        "(García-Fernández et al.) que distingue 4 mecanismos etiológicos:\n"
        "  1) Presión / Cizalla\n"
        "  2) Humedad (LESCAH)\n"
        "  3) Roce-Fricción\n"
        "  4) Lesiones combinadas / multicausales\n"
    )

    results = []

    # Step 1 – Etiological factor identification
    print(section("Paso 1 – Identifique el/los factor(es) etiológico(s) predominante(s)"))
    print()
    has_pressure  = ask_yn("¿Hay evidencia de presión prolongada / cizalla sobre prominencias óseas o dispositivos clínicos?")
    has_moisture  = ask_yn("¿Hay exposición continua a humedad (incontinencia, exudado, sudor, saliva)?")
    has_friction  = ask_yn("¿Hay evidencia de roce o fricción (movilizaciones, arrastre, deslizamiento)?")

    etiologies = []
    if has_pressure: etiologies.append("presión/cizalla")
    if has_moisture: etiologies.append("humedad")
    if has_friction: etiologies.append("roce-fricción")

    if len(etiologies) == 0:
        print(warn("No se identificó factor etiológico. Revise la evaluación clínica."))
        return []
    if len(etiologies) > 1:
        print(yellow(f"\n  Lesión combinada / multicausal detectada: {', '.join(etiologies)}"))

    # Step 2 – Classify each active etiology
    if has_pressure:
        cat = _classify_pressure()
        results.append(("UPP/Cizalla", cat))

    if has_moisture:
        cat = _classify_moisture()
        results.append(("LESCAH/Humedad", cat))

    if has_friction:
        cat = _classify_friction()
        results.append(("Roce-Fricción", cat))

    # Step 3 – Summary
    print(header("RESULTADO DE CLASIFICACIÓN"))
    for wound_type, cat in results:
        print(f"\n  {bold(wound_type)}: {bold(cyan(cat['label']))}")
        print(f"    {cat['definition']}")
        if cat.get("alert"):
            print(danger(cat["alert"]))

    if len(results) > 1:
        labels = " + ".join(f"{t} ({c['short']})" for t, c in results)
        print(f"\n  {bold('Lesión combinada:')} {magenta(labels)}")
        print(warn("Describir de la forma más detallada posible (mejor con imagen). "
                   "Indicar factor etiológico predominante."))

    print(section("Recomendaciones de tratamiento"))
    for wound_type, cat in results:
        print(f"\n  {bold('── ' + wound_type + ' ──')}")
        _print_treatment(wound_type, cat)

    return results


def _classify_pressure():
    print(section("Clasificación UPP / Cizalla (GNEAUPP 2014)"))
    print("""
  Categoría I  – Eritema no blanqueable, piel íntegra
  Categoría II – Pérdida parcial del grosor dérmico (abrasión, ampolla, cráter superficial)
  Categoría III– Pérdida total del grosor de la piel; grasa subcutánea visible, sin hueso/tendón expuesto
  Categoría IV – Pérdida total del espesor con hueso, tendón o músculo expuesto
  LTP          – Lesión de Tejidos Profundos (doble eritema púrpura/marrón, desplazada 30-45° de prominencia ósea)
""")
    opt = ask("Categoría observada", choices=["1", "2", "3", "4", "LTP", "ltp"],
              default="1").upper()
    cats = {
        "1": {
            "label": "Categoría I – Eritema no blanqueable",
            "short": "UPP-I",
            "definition": "Piel íntegra con enrojecimiento no blanqueable sobre prominencia ósea. "
                          "Puede presentar dolor, edema, induración o cambios de temperatura.",
            "alert": None,
        },
        "2": {
            "label": "Categoría II – Úlcera de espesor parcial",
            "short": "UPP-II",
            "definition": "Pérdida parcial de dermis; úlcera abierta poco profunda con lecho rojo-rosado. "
                          "Sin esfacelos. Puede confundirse con lesión por humedad o fricción.",
            "alert": None,
        },
        "3": {
            "label": "Categoría III – Pérdida total del grosor",
            "short": "UPP-III",
            "definition": "Pérdida total de dermis. Grasa subcutánea visible. Puede haber esfacelos, "
                          "necrosis, cavitaciones y tunelizaciones. Hueso/tendón NO expuesto.",
            "alert": "Estadio avanzado: aumentar aporte hídrico ≥30 cc/kg/día. Evaluar nutrición.",
        },
        "4": {
            "label": "Categoría IV – Pérdida total del espesor tisular",
            "short": "UPP-IV",
            "definition": "Pérdida total con hueso, tendón o músculo EXPUESTO. Riesgo de osteomielitis. "
                          "Frecuentes cavitaciones y tunelizaciones.",
            "alert": "GRAVE. Riesgo de osteomielitis y sepsis. Derivación urgente a equipo especializado.",
        },
        "LTP": {
            "label": "Lesión de Tejidos Profundos",
            "short": "LTP",
            "definition": "Forma irregular con doble eritema (segundo más oscuro, púrpura/marrón), "
                          "desplazada 30-45° de la prominencia ósea. Puede evolucionar rápidamente.",
            "alert": "Evolución rápida incluso con tratamiento óptimo. Monitorizar diariamente.",
        },
    }
    return cats[opt]


def _classify_moisture():
    print(section("Clasificación LESCAH – Lesiones Cutáneas Asociadas a la Humedad (GNEAUPP 2014)"))
    print("""
  Fuentes: incontinencia urinaria/fecal, exudado de heridas, efluentes de estoma/fístula, sudor, saliva/moco.
  Localización típica: glúteos, zona perianal, pliegues; bordes difusos/irregulares, 'en espejo'.

  Categoría 1A – Eritema sin pérdida de integridad: piel rosada (leve-moderado)
  Categoría 1B – Eritema sin pérdida de integridad: piel rosa oscuro / rojo (intenso)
  Categoría 2A – Eritema CON pérdida de integridad: erosión < 50% del área eritematosa
  Categoría 2B – Eritema CON pérdida de integridad: erosión ≥ 50% del área eritematosa
""")
    opt = ask("Categoría observada", choices=["1A", "1B", "2A", "2B", "1a", "1b", "2a", "2b"],
              default="1A").upper()
    cats = {
        "1A": {
            "label": "Categoría 1A – Eritema leve-moderado, piel íntegra",
            "short": "LESCAH-1A",
            "definition": "Piel rosada, íntegra. Puede confundirse con UPP Cat. I. "
                          "Valorar localización y forma para diferenciar.",
            "alert": None,
        },
        "1B": {
            "label": "Categoría 1B – Eritema intenso, piel íntegra",
            "short": "LESCAH-1B",
            "definition": "Piel roja/rosa oscuro, íntegra. Eritema puede ser no blanqueable.",
            "alert": None,
        },
        "2A": {
            "label": "Categoría 2A – Erosión < 50% del eritema",
            "short": "LESCAH-2A",
            "definition": "Pérdida parcial de dermis, lecho rojo-rosado. Bordes perilesionales macerados "
                          "(blanco-amarillentos). Erosión menor al 50% del área eritematosa.",
            "alert": None,
        },
        "2B": {
            "label": "Categoría 2B – Erosión ≥ 50% del eritema",
            "short": "LESCAH-2B",
            "definition": "Pérdida parcial extensa. Mezcla de rojo-rosado y blanco-amarillento. "
                          "Riesgo de sobreinfección bacteriana/fúngica (especialmente en pliegues).",
            "alert": "Evaluar sobreinfección. Valorar tratamiento antimicótico o antibacteriano tópico.",
        },
    }
    return cats[opt]


def _classify_friction():
    print(section("Clasificación Lesiones por Roce-Fricción (GNEAUPP 2014)"))
    print("""
  Mecanismo: roce entre la piel y superficie paralela en sentido contrario (similar a quemadura).
  Localización: zona escapular, glúteos, sacro, maléolos, talones (cara externa).

  Categoría I   – Eritema sin flictena: eritema lineal no blanqueable siguiendo planos de deslizamiento
  Categoría II  – Flictena intacta (vesícula/ampolla) con contenido seroso o hemático
  Categoría III – Lesión abierta (flictena rota): úlcera poco profunda, bordes levantados/dentados
""")
    opt = ask("Categoría observada", choices=["1", "2", "3"], default="1")
    cats = {
        "1": {
            "label": "Categoría I – Eritema lineal sin flictena",
            "short": "FR-I",
            "definition": "Piel íntegra con eritema no blanqueable de formas lineales. "
                          "Puede confundirse con UPP Cat. I en estadio inicial.",
            "alert": None,
        },
        "2": {
            "label": "Categoría II – Flictena intacta",
            "short": "FR-II",
            "definition": "Vesícula o ampolla intacta con líquido seroso o hemático. "
                          "Si contenido hemático, descartar lesión de tejidos profundos combinada.",
            "alert": "No romper la flictena si es posible; proteger con apósito no adherente.",
        },
        "3": {
            "label": "Categoría III – Lesión abierta con pérdida de integridad",
            "short": "FR-III",
            "definition": "Flictena rota; úlcera poco profunda rojo-rosada. Bordes levantados/dentados, "
                          "posibles restos de piel de la flictena. Puede confundirse con LESCAH o UPP.",
            "alert": None,
        },
    }
    return cats[opt]


# ─── TREATMENT RECOMMENDATIONS ────────────────────────────────────────────────
def _print_treatment(wound_type, cat):
    short = cat["short"]

    # Common to all wounds
    common = [
        "Cura en ambiente húmedo (CAH) – evidencia superior a cura seca",
        "Limpiar la herida con suero fisiológico 0,9% o Polihexamida (Prontosán)",
        "Higiene de manos: 5 momentos OMS antes de cualquier procedimiento",
        "No apoyar sobre la zona lesionada",
        "Reevaluar la lesión al menos cada 7 días (o ante cualquier cambio)",
    ]
    for r in common:
        print(bullet(r))

    # UPP-specific
    if "UPP" in short or short == "LTP":
        if short == "UPP-I":
            extras = [
                "AGHO: aplicar sobre el eritema sin masaje – evidencia en Cat. I",
                "Apósito de espuma de poliuretano o hidrocoloide fino para protección",
                "Eliminar totalmente la presión sobre la zona: cambios posturales estrictos",
                "No masajear el eritema ni usar alcohol",
            ]
        elif short == "UPP-II":
            extras = [
                "Apósito hidrocoloide o de hidrofibra de hidrocoloide (si exudado moderado)",
                "Si ampolla intacta: proteger con apósito; si rota, tratar como herida abierta",
                "Evaluar necesidad de desbridamiento si hay tejido desvitalizado",
                "Aplicar barrera cutánea en piel perilesional",
            ]
        elif short == "UPP-III":
            extras = [
                "Desbridamiento del tejido no viable (preferir autolítico con hidrogel si no infectado)",
                "  – Enzimático (colagenasa) si esfacelos adheridos",
                "  – Cortante/quirúrgico si necrosis extensa o urgente",
                "Rellenar cavidades/tunelizaciones entre ½ y ¾ de su capacidad (evitar abscesos)",
                "Apósito hidropolimérico o hidrofibra según exudado",
                "Si signos de infección: apósito de plata + control bacteriológico (hisopo o punción)",
                "Modulador de proteasas si herida crónica estancada",
                "Aumento proteico/hídrico: ≥30 cc/kg/día, suplemento hiperproteico oral o enteral",
            ]
        elif short == "UPP-IV":
            extras = [
                red("DERIVACIÓN URGENTE a equipo especializado / cirugía si procede"),
                "Desbridamiento quirúrgico o cortante de necrosis extensa",
                "Cultivo bacteriológico (aspiración percutánea de preferencia) – tratar infección sistémica",
                "Valorar sistema de presión negativa (VAC) si herida compleja con tunelizaciones",
                "Apósito según exudado; rellenar cavidades parcialmente",
                "Soporte nutricional agresivo: enteral o parenteral si oral insuficiente",
                "Descartar osteomielitis con imagen y/o biopsia ósea",
            ]
        elif short == "LTP":
            extras = [
                "No aplicar presión sobre la lesión; SEMP de máxima capacidad de redistribución",
                "Monitorizar diariamente: evolución puede ser rápida a categorías profundas",
                "AGHO para proteger piel perilesional",
                "Si piel se necrosa o rompe: reclasificar a UPP-III/IV y tratar en consecuencia",
            ]
        for e in extras:
            print(bullet(e))

    # LESCAH-specific
    elif "LESCAH" in short:
        if short in ("LESCAH-1A", "LESCAH-1B"):
            extras = [
                "Identificar y eliminar/reducir la fuente de humedad (incontinencia, exudado, etc.)",
                "Barrera cutánea: crema barrera o film polimérico sobre área de riesgo",
                "Cambio inmediato de absorbente/ropa de cama tras episodio de incontinencia",
                "Limpiar con agua tibia y jabón de pH neutro; secar sin frotar",
            ]
            if short == "LESCAH-1B":
                extras.append("Eritema intenso: valorar inicio de tratamiento tópico emoliente con zinc o dimeticona")
        else:
            extras = [
                "Limpiar la herida con suero fisiológico; apósito de hidrofibra o espuma absorbente",
                "Proteger piel perilesional macerada con barrera cutánea no oclusiva",
                "Corregir la fuente de humedad (valorar catéter urinario, colectores, etc.)",
            ]
            if short == "LESCAH-2B":
                extras += [
                    "Sobreinfección frecuente en pliegues: vigilar signos de infección fúngica (candidiasis)",
                    "Si candidiasis confirmada: antifúngico tópico (nistatina, clotrimazol)",
                ]
        for e in extras:
            print(bullet(e))

    # Friction-specific
    elif "FR" in short:
        if short == "FR-I":
            extras = [
                "Proteger zona con apósito de espuma de poliuretano o film transparente",
                "AGHO aplicado suavemente sin masaje",
                "Eliminar la causa del roce: revisar movilizaciones, ropa de cama, dispositivos",
            ]
        elif short == "FR-II":
            extras = [
                "Mantener flictena íntegra si es posible – apósito no adherente/hidrocoloide fino",
                "Si contenido hemático: descartar lesión combinada presión-fricción de tejidos profundos",
                "No pinchar/romper; si se rompe espontáneamente → tratar como FR-III",
            ]
        elif short == "FR-III":
            extras = [
                "Cura húmeda: apósito de hidrofibra o hidrocoloide según exudado",
                "Retirar restos de piel de la flictena con instrumental estéril",
                "Bordes levantados/dentados: vigilar maceración perilesional",
            ]
        for e in extras:
            print(bullet(e))

    # Dressings cheat-sheet
    print(f"\n    {bold('Guía rápida de apósitos:')}")
    dressings = {
        "Suero fisiológico 0,9%":          "Limpieza de todas las heridas",
        "Polihexamida (Prontosán)":         "Limpieza en heridas colonizadas/infectadas",
        "AGHO":                             "Prevención; Cat. I; piel perilesional",
        "Hidrocoloide":                     "Exudado leve-moderado; UPP II; FR-II",
        "Hidrofibra de hidrocoloide":       "Exudado moderado-alto; UPP III",
        "Hidrogel":                         "Desbridamiento autolítico; herida seca/escasa",
        "Espuma de poliuretano (foam)":     "Exudado moderado-alto; heridas cavitadas",
        "Apósito de plata":                 "Heridas infectadas o con elevada carga bacteriana",
        "Modulador de proteasa":            "Heridas crónicas estancadas; exceso de exudado",
        "Colagenasa":                       "Desbridamiento enzimático de esfacelos/necrosis",
        "Film polimérico (barrera)":        "Piel perilesional; prevención de maceración",
        "Sistema VAC (presión negativa)":   "UPP IV; heridas complejas con tunelizaciones",
    }
    for name, use in dressings.items():
        print(f"      {cyan(name):45s} → {use}")

    print(bullet("Cambiar apósito cuando exudado alcance 1-2 cm del borde"))
    print(bullet("Registrar y reevaluar la lesión con instrumento validado (ej. RESVECH 2.0)"))


# ─── COMPLICATIONS ────────────────────────────────────────────────────────────
def run_complications():
    print(header("COMPLICACIONES DE LAS UPP Y HERIDAS CRÓNICAS"))
    complications = {
        "1": ("Dolor",
              "Valorar con escala numérica (0-10). En cura: EMLA, morfina tópica, IBU oral/IV. "
              "Planificar analgesia 30 min antes del cambio de apósito. "
              "Utilizar apósitos atraumáticos (silicona suave)."),
        "2": ("Celulitis",
              "Eritema caliente y doloroso alrededor de la herida. "
              "Tratamiento antibiótico sistémico según cultivo. "
              "Vigilar extensión del eritema con rotulador."),
        "3": ("Osteomielitis",
              "Sospechar si UPP IV o herida con hueso/tendón expuesto y no cicatrización. "
              "Diagnóstico por imagen (RMN > TC > Rx). Biopsia ósea para cultivo. "
              "Antibioterapia prolongada y/o desbridamiento quirúrgico."),
        "4": ("Sepsis",
              "Criterios: fiebre/hipotermia, taquicardia, taquipnea, leucocitosis/leucopenia. "
              "Hemocultivos antes de antibiótico. Tratamiento IV urgente. Ingreso hospitalario."),
        "5": ("Retraso en la cicatrización",
              "Revisar: carga bacteriana, nutrición, control de humedad, oxigenación tisular, "
              "adherencia al plan de curas. Reclasificar y ajustar apósito. "
              "Valorar modulador de proteasa o VAC si herida estancada > 2 semanas."),
    }
    for k, (name, desc) in complications.items():
        print(f"\n  {bold(k)}. {bold(yellow(name))}")
        print(f"     {desc}")


# ─── PALLIATIVE CARE NOTE ─────────────────────────────────────────────────────
def run_palliative():
    print(header("UPP EN CUIDADOS PALIATIVOS"))
    print("""
  En pacientes con expectativa de vida limitada, los objetivos cambian:
  el bienestar y la dignidad del paciente son prioritarios sobre la cicatrización.

  Principios guía:
""")
    items = [
        "Control del dolor: planificar analgesia antes de cada cura; usar apósitos atraumáticos",
        "Control del olor: apósitos de carbón activo o metronidazol tópico si herida maloliente",
        "Control del exudado: apósito absorbente cambiado antes de saturación",
        "Mínima manipulación: espaciar curas al máximo tolerable",
        "Comunicación con paciente y familia: explicar limitaciones y objetivos reales",
        "Registro completo en informe de enfermería al alta / traslado",
    ]
    for i in items:
        print(bullet(i))


# ─── MAIN MENU ────────────────────────────────────────────────────────────────
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--help":
        print(__doc__)
        print("\nUso: python3 clinical_solver.py\n")
        sys.exit(0)

    print(header("CLINICAL SOLVER – UPP y Heridas Crónicas"))
    print("""
  Herramienta de apoyo clínico para la valoración, prevención
  y tratamiento de úlceras por presión y heridas crónicas.

  Basado en:
    • Guía INGESA 2015 (Prevención y Manejo UPP y Heridas Crónicas)
    • Documento Técnico GNEAUPP nº II (Clasificación 2014)

  ─────────────────────────────────────────────────────────────
  Esta herramienta es de apoyo; no reemplaza el juicio clínico.
  ─────────────────────────────────────────────────────────────
""")

    while True:
        print(section("MENÚ PRINCIPAL"))
        print("    1) Valoración del riesgo – Escala de Braden")
        print("    2) Clasificación de la lesión (GNEAUPP 2014)")
        print("    3) Complicaciones")
        print("    4) Cuidados paliativos")
        print("    5) Sesión completa (Braden + Clasificación)")
        print("    0) Salir")
        opt = ask("\n  Opción", choices=["0", "1", "2", "3", "4", "5"])

        if opt == "0":
            print(f"\n{green(bold('Hasta luego.'))}\n")
            break
        elif opt == "1":
            run_braden()
        elif opt == "2":
            run_classification()
        elif opt == "3":
            run_complications()
        elif opt == "4":
            run_palliative()
        elif opt == "5":
            total, level, scores = run_braden()
            pause()
            has_wound = ask_yn("\n¿El paciente presenta alguna lesión activa que clasificar?")
            if has_wound:
                run_classification()

        pause()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{yellow('Sesión interrumpida.')}\n")
        sys.exit(0)
