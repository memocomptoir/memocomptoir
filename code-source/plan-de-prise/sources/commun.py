"""Lecture des deux sources et règles de rapprochement (substance + dosage + forme + libération)."""
import re, unicodedata
from collections import defaultdict
from pathlib import Path
import openpyxl

def N(s):
    s = unicodedata.normalize('NFD', s.replace('œ', 'oe').replace('Œ', 'OE').replace('’', "'")).encode('ascii', 'ignore').decode().upper()
    return re.sub(r'\s+', ' ', s).strip()

SELS = set('''CHLORHYDRATE DICHLORHYDRATE MONOCHLORHYDRATE BROMHYDRATE HYDROBROMURE BROMURE MALEATE HYDROGENOMALEATE FUMARATE HEMIFUMARATE
TARTRATE HEMITARTRATE BITARTRATE HYDROGENOTARTRATE SUCCINATE HEMISUCCINATE HYDROGENOSUCCINATE MESILATE MESYLATE BESILATE ESILATE TOSILATE
OLAMINE SODIQUE DISODIQUE MONOSODIQUE POTASSIQUE CALCIQUE HEMICALCIQUE MAGNESIQUE PHOSPHATE DIHYDROGENOPHOSPHATE SULFATE HYDROGENOSULFATE
CITRATE ACETATE NITRATE OXALATE LACTATE PAMOATE BENZOATE ANHYDRE HYDRATE HYDRATEE MONOHYDRATE MONOHYDRATEE DIHYDRATE DIHYDRATEE TRIHYDRATE
TRIHYDRATEE HEMIHYDRATE HEMIHYDRATEE HEMIPENTAHYDRATE SESQUIHYDRATE TETRAHYDRATE PENTAHYDRATE DECAHYDRATE MICRONISE MICRONISEE BASE SEL
ERBUMINE ARGININE TERT-BUTYLAMINE MEDOXOMIL CILEXETIL ETEXILATE DISOPROXIL PIVOXIL PROXETIL AXETIL MOFETIL TROMETAMOL ACIDE DE DU SODIUM
POTASSIUM CALCIUM MAGNESIUM ETHANOLATE DIMALEATE DITARTRATE MALATE PROPANEDIOL HYCLATE DIPOTASSIQUE DESSECHE CARBONATE TOSYLATE'''.split())
ALIAS = {'ALENDRONATE': 'ALENDRONIQUE', 'RISEDRONATE': 'RISEDRONIQUE', 'IBANDRONATE': 'IBANDRONIQUE', 'CLAVULANATE': 'CLAVULANIQUE',
         'VALPROATE': 'VALPROIQUE', 'URSODEOXYCHOLIQUE': 'URSODESOXYCHOLIQUE',
         'FOLINATE': 'FOLINIQUE', 'CLODRONATE': 'CLODRONIQUE', 'MERCAPTAMINE': 'CYSTEAMINE', 'CYAMEPROMAZINE': 'CYAMEMAZINE',
         'THIAMAZOL': 'THIAMAZOLE'}

def subst(s):
    s = re.sub(r'\([^)]*\)', ' ', N(s)).replace("D'", ' ').replace("L'", ' ')
    mots = [ALIAS.get(x, x) for x in re.split(r'[ ,]+', s) if x and x not in SELS]
    return ' '.join(mots) or re.sub(r'^(ACIDE|SEL) ', '', N(s))

def libere(t):
    if re.search(r'PROLONGEE|\bL\.?P\b|OSMOT', t): return 'LP'
    if re.search(r'GASTRO|\bGR\b', t): return 'GR'
    if re.search(r'MODIFIEE|\bLM\b', t): return 'LM'
    return ''

def forme(t):
    """(type, libération) pour les formes couvertes par la liste OMéDIT ; None sinon."""
    t = N(t)
    if re.search(r'ORODISP|EFFERV|DISPERSIB|LYOPH|CROQUER|SUCER|SUBLING|SOLUTION|SUSPENSION|SIROP|POUDRE|GOMME|PATE', t): return None
    k = 'C' if 'COMPRIME' in t else 'G' if 'GELULE' in t else 'M' if 'CAPSULE' in t else 'GR' if 'GRANUL' in t else None
    return k and (k, libere(t))

def lire(f):
    return [l.rstrip('\r\n').split('\t') for l in open(f, encoding='cp1252', errors='replace') if l.strip()]

F = {'MG': 1, 'G': 1000}
def dose_nom(nom):
    d = re.sub(r'(?<=\d) (?=(?:500 )?000\b)', '', N(nom.replace('µ', 'micro')))
    d = re.sub(r'\([^)]*RAPPORT[^)]*\)|\b[BD] ?\d+\b', '', d)
    p = re.search(r'\((\d[^)]*MG[^)]*)\)', d)
    if p: d = p[1]                       # MODOPAR 125 (100 mg/25 mg)
    q = [(float(a.replace(',', '.')), u) for a, u in re.findall(r'(\d+(?:[,.]\d+)?) ?(MG|G|MICROGRAMMES?)?(?= ?/|\b)', d)]
    u = [x for _, x in q if x]
    return tuple(sorted(round(a * F.get(x or u[-1], .001), 5) for a, x in q)) if u else None

def omedit(f):
    R = []
    for i, r in enumerate(openpyxl.load_workbook(f, data_only=True)['Liste nationale'].iter_rows(min_row=2, values_only=True), 2):
        if not r[0]: continue
        a = N(r[0].replace('µ', 'micro')); marques = re.findall(r'\(([^)]*)\)', a)
        corps = re.sub(r'\([^)]*\)', '', a).strip(); m = re.match(r'^(.*?)\s*(\d.*)$', corps)
        doses = set()
        if m:
            k = 1000 if re.search(r'\d ?G\b', m[2]) else .001 if 'MICRO' in m[2] else 1
            for p in re.split(r';| ET |, ', m[2]):
                v = tuple(sorted(round(float(x.replace(',', '.')) * k, 5) for x in re.findall(r'\d+(?:,\d+)?', p)))
                if v: doses.add(v)
        nom = re.sub(r'\b(LP|LM|GR)\b', '', m[1] if m else corps)
        R.append(dict(ligne=i, brut=r, subs=frozenset(subst(x) for x in nom.split('/')), doses=doses, forme=forme(r[1] or ''),
                      marques=[x.strip() for b in marques for x in re.split(r',| ET ', b) if x.strip()]))
    return R

def compositions(f):
    c = defaultdict(dict)
    for l in lire(f): c[l[0]].setdefault((l[1], l[7]), {}).setdefault(l[6], []).append(l[3])
    return c

def cles(comp):
    """Deux lectures possibles : fraction thérapeutique, puis substance active."""
    return {frozenset(subst(x) for v in comp.values() for x in (v.get(p) or v.get('SA') or v.get('ST'))) for p in ('ST', 'SA')} if comp else set()

def marque_citee(nom, ligne):
    n = N(nom)
    return any(len(b) > 2 and b != 'GENERIQUES' and re.match(re.escape(b.split(' ')[0]) + r'(?![A-Z0-9])', n) for b in ligne['marques'])

def marque_exacte(nom, ligne):
    """Le nom avant le dosage ou la virgule est exactement une marque de la ligne."""
    n = re.sub(r'\bL\.P\.?(?= |$)', 'LP', N(nom)); n = re.split(r' ?\d|,', n)[0].strip()
    return n in ligne['marques']

def rapprocher(s, comp, lignes, index):
    """Lignes OMéDIT retenues pour une spécialité : [(ligne, marque citée ?)]. Au moindre écart : rien."""
    f = forme(s[2])
    if not f: return None                # forme non concernée par la liste
    d = dose_nom(s[1]); r = {}
    for k in cles(comp.get(s[0])):
        for o in index.get(k, []):
            if o['forme'] == f and d in o['doses']: r[o['ligne']] = o
    for o in lignes:                     # marque exacte : la substance peut être écrite autrement
        if o['forme'] == f and marque_exacte(s[1], o) and (d in o['doses'] or (d is None and not re.search(r'\d', s[1].split(',')[0])) or 'TOUS DOSAGES' in N(o['brut'][0])):
            r[o['ligne']] = o
    L = [(o, marque_citee(s[1], o)) for o in r.values()]
    exactes = [x for x in L if x[1]]
    return exactes or L
