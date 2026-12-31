"""Extrait mot pour mot les rubriques 6.3 et 6.4 des fiches (rcp/) vers out/donnees-rcp.js."""
import json,re,html,collections,time,unicodedata,email.utils
from pathlib import Path
I=Path(__file__).parent; t=(I/'out/donnees-conservation.js').read_text(encoding='utf-8'); D=json.loads(t[t.index('{'):t.rindex('}')+1])
EXP=str.maketrans('0123456789-+','⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺')
def texte(h):
    h=re.sub(r'<sup>(.*?)</sup>',lambda m:re.sub('<[^>]+>','',m[1]).translate(EXP),h,flags=re.S)
    def table(m):                                   # une ligne de tableau = une ligne, cellules séparées par « | »
        L=[]
        for tr in re.findall(r'<tr.*?</tr>',m[0],re.S|re.I):
            L.append(' | '.join(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',c)).strip() for c in re.findall(r'<t[dh].*?</t[dh]>',tr,re.S|re.I)))
        return '\n@@'+'\n@@'.join(L)+'\n'
    h=re.sub(r'<table.*?</table>',table,h,flags=re.S|re.I)
    h=re.sub(r'\n(?!@@)',' ',h); h=re.sub(r'<br\s*/?>|</(p|li|div)>','\n',h,flags=re.I)
    h=html.unescape(re.sub(r'<[^>]+>','',h)).replace('@@','')
    return [x for x in (re.sub(r'\s+',' ',l).strip() for l in h.split('\n')) if x]
def rubrique(h,a,num):
    m=re.search(rf'<a name="?{a}"?>(.*?)(?=<p[^>]*><a name="?Rcp(?!{a[3:]})|<a name="?Rcp(?!{a[3:]})|$)',h,re.S)
    if not m: return None
    L=texte(m[1])
    if L and re.match(num.replace('.',r'\.'),L[0]): L=L[1:]
    return '\n'.join(L)
RENVOI=re.compile(r'^(pour|voir|en ce qui concerne)\b.*\b(rubrique|section|paragraphe)s?\b[^.]*([ \d]\.\d[^.]*)*\.?$',re.I)
def par_titres(h):                                    # secours et contrôle : repérage par le texte des titres
    i=h.find('Résumé des Caractéristiques du Produit</'); h=h[max(i,0):]; h=re.split(r'NOTICE\s*:|id="(?:onglet|tabpanel)-notice|Dénomination du médicament</',h)[0] if False else h
    ps=re.split(r'(?=<p\b)',h); pos={}
    for i,p in enumerate(ps):
        t=' '.join(texte(p))[:80]
        m=re.match(r'6\. ?([345])\. ?(Durée|Précautions part|Nature)',t)
        if m and m[1] not in pos: pos[m[1]]=i
    if not all(k in pos for k in '345') or not pos['3']<pos['4']<pos['5']: return None,None
    f=lambda a,b:'\n'.join(texte(''.join(ps[pos[a]+1:pos[b]])))
    return f('3','4'),f('4','5')
def phrases(t): return [p.strip() for l in t.split('\n') for p in re.split(r'(?<=[a-zé)\]°C])\.\s+(?=[A-ZÀÉ])',l) if p.strip()]
APRES=re.compile(r"après (la |sa |une |chaque |l.|le |toute )?(première |premier |1 ?(ère|ere|re) |toute première )?(ouverture|reconstitution|dilution|mélange|utilisation|usage|perçage|percement|ponction|préparation|prélèvement|activation|mise en service|administration)|après avoir (été )?(ouvert|reconstitu)|(une fois|dès) (le |la |l.)?.{0,25}(ouvert|reconstitu|entam)|\bentamée?\b|reconstituée?s?\b|diluée?s?\b|en cours d.(utilisation|usage)|à usage unique|(jeter|jeté|éliminer?|éliminé|utilisée?|utiliser) .{0,30}(immédiatement|après usage|après utilisation)|immédiatement après|ne (pas|doit pas|doivent pas) (être )?(ré)?(conserv|utilis)\w+ .{0,30}(après|entamé|ouvert)|à compter de la première (ouverture|utilisation)|(avant|dans|sous)(?! ouverture).{0,30}(après|suivant|qui suivent) .{0,20}ouverture|(jours?|mois|semaines?|heures?|an|ans) après (la |l.)?(première |1ère )?ouverture",re.I)
AVANT=re.compile(r"^(avant|flacons? non ouvert|non ouvert)",re.I)
FROID=re.compile(r"r[ée]frig[ée]r(ateur|ée?s?\b)|\+? ?2 ?°? ?C? ?(et|à|a|-|–|C)+ ?\+? ?8 ?(°|C\b)",re.I)
PASFROID=re.compile(r"^si |ni la r[ée]frig|(hors|dehors|sorti|retir|sortie) .{0,12}r[ée]frig|ne (pas|doit pas|jamais).{0,25}r[ée]frig",re.I)
CHAUD=re.compile(r"(25|30|40|20) ?(°|C\b)|° ?C? ?(25|30)|temp[ée]rature ambiante|hors du r[ée]frig|en dehors du r[ée]frig|sorti|retir[ée]\w* du r[ée]frig",re.I)
DUREE=re.compile(r"\d+ ?(h\b|heures?|jours?|semaines?|mois|minutes)|(un|une|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|douze|quatorze|quinze|trente|vingt.quatre|quarante.huit) (seule? )?(heures?|jours?|semaines?|mois)|jour de l.injection",re.I)
OUVERT=re.compile(r"reconstitu|une fois ouvert|dilu|ouverture|entam|(première|1ère|cours d.?) ?(utilisation|usage)|en cours d.util|mélange|après ouvert|prépar",re.I)
NEUTRE=re.compile(r"(non|pas) (encore )?(ouvert|utilisé|entamé|dilué|reconstitué)|^avant\b|avant (la |toute |l.)?(première |1ère )?(ouverture|utilisation|dilution|reconstitution)|pendant (sa|la) durée de conservation",re.I)
EXCLU=re.compile(r"stabilité (physico|physique|chimique)|la stabilité a été démontrée|utilisé.? immédiatement|non immédiate|première injection|marquage|attendez|précipit|gélifi|(rester|doi(t|vent) être laissé.?|laisser) à température ambiante|remettre le flacon| \| ",re.I)
def propre(s):
    """Caractères de la police Symbol perdus par le PDF (° ± et chiffres), et « º » ou « ˚ » employés pour « ° »."""
    if not s: return s
    s=re.sub('[\uf020-\uf0ff]',lambda m:{0xb0:'°',0xb1:'±',0xb3:'≥',0xa3:'≤',0xb7:'•'}.get(ord(m[0])&255) or (chr(ord(m[0])&255) if ord(m[0])&255<0x40 else m[0]),s).replace('\x95','•')
    return re.sub(r'(?<=\d)( ?)[º˚](?= ?C\b)',r'\1°',s)
# ─── Présentation visée par une phrase : intertitre ou sujet de la phrase qui nomme un contenant ou un dosage ───
RECIP={'seringue':r'seringue(?! doseuse|s? (en )?(polypro|plasti|jetable))','stylo':r'stylo|kwikpen|flexpen|flextouch|solostar|innolet|injecteur pr[ée]rempli|autopen|tempopen|junior','cartouche':r'cartouche|penfill|pumpcart','flacon':r'flacon','poche':r'\bpoche','ampoule':r'ampoule','unidose':r'unidose'}
STOP=re.compile(r"\b(peu(t|vent)|doi(t|vent)|est|sont|contien\w+|a été|ont|après|avant|pendant|en cours|à conserver|a conserver|conserv\w+|ne pas|jeter|utiliser|une fois|si)\b|(?<![\d,.] )\b\d+ (ans|mois|jours|semaines|heures)|:",re.I)
def vise(l,titre,marque):
    """(contenants, dosages, texte) nommés par l'intertitre l, ou par le début de la phrase l avant son verbe."""
    if not titre: l=re.sub(r"^((avant|si|en|une fois|pour|pendant|après) [^,]{3,60}), (?=(l[ea]s?|une?|chaque) )",'',l,flags=re.I)
    u=re.sub(r"(/ ?)?(après|avant) (l.)?insertion de la cartouche",'',l,flags=re.I) if titre else STOP.split(l,1)[0]
    if not titre and re.search(r"\b(dans|avec|du|de la|des|l.emballage|capuchon) *(\S+ ){0,2}$",u,re.I): return None
    if not titre and re.match(r"(voir|pour|dans|en|inscrire|la date|la stabilité|toutefois.{0,3}la)\b",u,re.I): return None
    r=frozenset(k for k,v in RECIP.items() if re.search(v,re.sub(("" if marque and sa(l).startswith(marque) else "solvant.*|")+r"(dans|transfér\w+|capuchon|emballage|bouchon|poudre en) .*",'',u,flags=re.I) if not titre else u,re.I))
    d=frozenset(x for m in re.finditer(r"(\d+(?:[.,]\d+)?)(?= ?(mg|µg|μg|microgrammes?|g\b|unités|U\.?I|%))|(\d+(?:[.,]\d+)?)(?=(?: ?mg)?(?:,| et| ou) \d+(?:[.,]\d+)? ?mg)",re.sub(r'(?<=\d) (?=\d{3}\b)','',u)) for x in doses(m[1] or m[3])) if titre or r or (marque and marque in sa(u)) else frozenset()
    if re.search(r'reconstitu|dilué|dilution|transfér|prépar(é|ation)|mélange|dans (la|une|des) seringue|pour injection directe|\bremplie|percé|administration|perfusion (intra|en )|perfusions? à|poches? (de |pour )?perf|poches? en p',u if titre else l,re.I):
        if not (marque and sa(l).startswith(marque)): return None
        r=frozenset()   # préparation, pas une présentation
    if '|' in l: return None
    if not r and not d: return None
    return r,d,u.strip()
def portees(t,marque):
    """Portée de chaque phrase de situees(t), dans le même ordre."""
    out=[];suite=tit=False;sec=None;vues=[];DUR=r'(durée de conservation ?:? ?)?\d+ (ans|mois)( pour l[ae]s? (poche|flacon)s? de \d+ ml)?\.?'   # vues : sections déjà lues, [portée, contenu réduit à une péremption]
    for l in t.split('\n'):
        titre=est_titre(l); propre_=None
        if vues and not titre and not (marque and sa(l).startswith(marque) and re.search(DUR+'$',l,re.I)):
            if re.fullmatch(DUR,l,re.I): vues[-1][1]=vues[-1][1] in (None,True)
            elif sum(v[1] is True for v in vues)>1 and all(v[1] is not False for v in vues): sec=None; vues=[]          # liste de péremptions terminée : la suite vaut pour toutes
            else:
                vues[-1][1]=False
        avant=sec
        if titre or re.search(r':$',l) and len(l)<140:
            v=vise(l,True,marque)
            if v and suite: sec=(sec[0]|v[0],sec[1]|v[1],sec[2]+' ; '+v[2])            # intertitres consécutifs : ils valent ensemble
            elif v: sec=v if v[0] or not sec else (sec[0],v[1],(sec[3] if len(sec)>3 else sec[2])+' ; '+v[2],sec[3] if len(sec)>3 else sec[2])
            suite=bool(v); tit=tit or bool(v)
        elif [suite:=False] and marque and sa(l).startswith(marque):
            v=vise(l,False,marque)
            if v and not (sec and tit and v[0]<=sec[0] and re.search(r'\d+ (ans|mois|semaines|jours|heures)\.?$',l)): sec,tit=v,False      # une ligne qui finit par sa durée, pour le même contenant, ne vaut que pour elle
        if sec is not avant and sec: vues.append([sec,True if not titre and re.search(DUR+'$',l,re.I) else None])
        for x in phrases(l):
            if titre and x==l.strip(): continue
            v=vise(x,False,marque)
            if v: propre_=v if v[0] else ((propre_ or sec or v)[0],v[1],v[2])
            if not RENVOI.match(x) or DUREE.search(x): out.append(propre_ or sec)
    return out
def presentations():
    """Contenants, volumes et mention unidose/multidose des boîtes françaises (CIS_CIP_bdpm.txt, base publique)."""
    P={}
    for l in next((I/'sources').glob('CIS_CIP*')).read_text('utf-8','replace').splitlines():
        f=l.split('\t'); P.setdefault(f[0].strip(),[]).append(re.sub(r"adaptateurs? (pour|de) flacons?|\+ ?\d+ seringues? (jetable|avec|vide|poly)[^+-]*",'',f[2]))
    return P
def contenu(nom,L):
    t=' ; '.join(L); r={x for x,v in RECIP.items() if x!='unidose' and re.search(v,nom,re.I)}
    if not r: r={x for x,v in RECIP.items() if x!='unidose' and re.search(v,re.sub(r'cartouche[^;+]* dans (un )?stylo','stylo',t),re.I)}
    return dict(r=r,vol={float(x.replace(',','.')) for x in re.findall(r'(\d+(?:,\d+)?) *ml',t,re.I)},uni='uni' if re.search('unidose',t,re.I) and not re.search('multidose',t,re.I) else 'multi' if re.search('multidose|kwikpen|flextouch',t+nom,re.I) and not re.search('unidose',t,re.I) else '')
def concerne(sc,nom,TOUS,inf=None,marque=''):
    """oui, non ou doute : la phrase de portée sc concerne-t-elle la présentation nommée ?"""
    if not sc: return 'oui'
    r,d=sc[:2]; a=doses(re.sub(r'[\d,.]+ ?mL(?![-/])','',nom,flags=re.I)); k=inf['r'] if inf else {x for x,v in RECIP.items() if re.search(v,nom,re.I)}
    txt=sa(sc[2]); r=r-{'unidose'}
    autres=[y for y in TOUS if y]
    ap=lambda z:{w for w in ('penfill','pumpcart','flexpen','flextouch','innolet','kwikpen','solostar') if w in sa(z)}
    if ap(nom) and ap(sc[2]) and not ap(nom)&ap(sc[2]) and any(ap(nom)&ap(y[2]) for y in autres): return 'non'
    if inf:
        if inf['uni']=='multi' and re.search('unidose|dose unique',txt) and not 'multidose' in txt: return 'non'
        if inf['uni']=='uni' and re.search('multidose|flextouch|kwikpen',txt) and not re.search('unidose|dose unique',txt): return 'non'
        w=re.fullmatch(r'(?:pour les )?flacons? (?:de |en )?(\d+(?:[.,]\d+)?) ?ml',txt.strip())
        if w and inf['vol'] and float(w[1].replace(',','.')) not in inf['vol']: return 'non'
    if d and a and not a&d and any(a&y[1] for y in autres): return 'non'
    if not r:      # « X 45 mg solution injectable » à côté de « X 45 mg … en seringue préremplie » : le premier est le flacon
        h=[y for y in autres if marque and sa(y[2]).startswith(marque)]
        if d and k and marque and txt.startswith(marque) and 'flacon' not in k and any(k&y[0] and a&y[1] for y in h) and not reglable(txt) and txt.count(marque)<2: return 'non'
        return 'oui'
    if k&r: return 'oui'
    if r=={'seringue'} and k=={'flacon'} and not any('prerempli' in sa(y[2]) for y in autres): return 'oui'   # seringue de préparation
    if k: return 'non' if any(k&y[0] for y in autres) or (r=={'flacon'} and not re.search('poudre|lyophilisat',nom,re.I)) or marque_seule(k,a,autres,marque) else 'doute'
    return 'doute' if len({y[0] for y in autres if y[0]})>1 else 'oui'
def marque_seule(k,a,autres,marque): return bool(k&{'flacon'} and marque and any(not y[0] and y[1]&a and sa(y[2]).startswith(marque) for y in autres))
def reglable(t): return bool(re.search(r' ; ',t))      # plusieurs intertitres réunis : on ne tranche pas
est_titre=lambda l:len(l)<140 and not re.search(r'[.;]$',l) and not DUREE.search(l) and not re.search(r'conserver|conservé|°|\d ?ans?\b|immédiat|utilisé|jet(er|é)|utiliser ',l)
def situees(t):
    """Phrases avec leur contexte : 'o' si l'intertitre qui précède parle du produit ouvert, reconstitué ou en cours d'utilisation."""
    out=[];ctx=''
    for l in t.split('\n'):
        titre=est_titre(l)
        if ctx=='o' and re.fullmatch(r'(flacon|cartouche|stylo|seringue)s?( de \d+ ?ml)?',l.strip(),re.I): continue   # précise le contenant, même contexte
        if titre or re.search(r':$',l) and len(l)<140: ctx='a' if NEUTRE.search(l) else 'o' if OUVERT.search(l) or re.search(r"(pendant|après) (l.|la )?utilisation",l,re.I) else ''
        av=''
        for x in phrases(l):
            if titre and x==l.strip(): continue
            c=av if av and re.match(r"(toutefois|cependant|alternativement|s.il n|en cas d|si le produit|ne pas|après cela)",x,re.I) else ctx
            av='o' if OUVERT.search(x) and not NEUTRE.search(x) else ''
            if not RENVOI.match(x) or DUREE.search(x): out.append((x,c))
    return out
def etat(d,p,nom='',inf=None):
    """Phrases repérées (ouvert, frigo), frigo demandé, doute (ouvert, frigo), phrases écartées car d'une autre présentation."""
    D_,P_=situees(d),situees(p); m=sa(nom).split()[0].strip(',.') if nom else ''
    if not nom: return trier(D_,P_)+((0,0),0)
    A,B=portees(d,m),portees(p,m); assert len(A)==len(D_) and len(B)==len(P_)
    T=A+B; Q=[concerne(s,nom,T,inf,m) for s in T]
    ok=[z for z,q in zip(D_+P_,Q) if q!='non']; n=sum(q!='non' for q in Q[:len(D_)])
    o,f,fr=trier(ok[:n],ok[n:]); o0,f0,_=trier(D_,P_)
    S={}
    for (x,c),s,q in zip(D_+P_,T,Q):
        if q!='non': S.setdefault(x,[]).append((s,q))
    dur=lambda x:frozenset({'imm'} if re.search('immédiatement|ne pas conserver',x,re.I) else ())|frozenset(re.sub(r'\s','',sa(y[0])).rstrip('s') for y in DUREE.finditer(x))
    def doute(L):
        L=[x for x in L if dur(x) and not re.search('microbiologique|voir rubrique',x)]
        if any(q=='doute' for x in L for s,q in S[x]): return 1
        multi=inf and len(inf['r'])>1
        cle=lambda s:(s[0] if multi else 0,frozenset(re.findall(r'(\d+) ?(ml|doses)\b',s[2].lower())),frozenset(re.findall('plastique|verre|penfill|pumpcart|flexpen|flextouch|innolet|kwikpen|solostar',sa(s[2])))) if s else None
        G={cle(s):set() for x in L for s,q in S[x]}
        for x in L:
            for s,q in S[x]: G[cle(s)]|=dur(x)
        V=[frozenset(v) for k,v in G.items() if k]
        return int(len(set(V))>1)
    return o,f,fr,(doute(o),doute(f)),(int(len(o)<len(o0)),int(len(f)<len(f0)))
def trier(D_,P_):
    o=[x for x,c in D_+P_ if APRES.search(x) and not re.match(r'avant',x,re.I)]+[x for x,c in D_+P_ if c=='o' and not APRES.search(x) and (DUREE.search(x) or re.search(r'immédiat|conserver',x))]
    ferme=lambda x,c: bool(NEUTRE.search(x)) or not OUVERT.search(x) and c!='o' and not re.search(r"(pendant|après) (l.|la )?(première )?utilisation",x,re.I)
    frigo=any(FROID.search(x) and re.search(r'conserv|stock|transport|réfrigérateur|^entre|température',x,re.I) and not PASFROID.search(x) and ferme(x,c) for x,c in P_)
    f=[x for x,c in P_+D_ if frigo and CHAUD.search(x) and DUREE.search(x) and ferme(x,c)]
    f=[x for x in f if not (EXCLU.search(x) and not re.search(r'hors du r[ée]frig|fermé|non ouvert|avant (l.)?(ouverture|reconstitution|dilution)',x,re.I))]
    f+=[x for x,c in D_+P_ if frigo and x not in f and re.search(r'après (la )?délivrance',x,re.I) and DUREE.search(x)]
    f+=[x for x,c in D_+P_ if frigo and x not in f and re.search(r'hors du r[ée]frig',x,re.I) and DUREE.search(x) and not re.search(r'reconstitu|dilu|prépar|mélange',x,re.I)]
    f=[x for x in f if not re.fullmatch(r'(avant [^:]*:)? ?\d+ (ans|mois)\.?',x,re.I)]
    return o,f,frigo
sa=lambda s:unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
def doses(s):
    s=re.sub(r'(?<=\d) (?=\d{3}\b)','',sa(s).replace(',','.')); s=re.sub(r'(\d)\.0+\b',r'\1',s)
    return set(re.findall(r'\d+(?:\.\d+)?',s))
CONT={'seringue':'seringue','stylo':'stylo','kwikpen':'stylo','flexpen':'stylo','flextouch':'stylo','solostar':'stylo','cartouche':'cartouche','penfill':'cartouche','flacon':'flacon','comprime':'cp','gelule':'gelule','buvable':'buvable','sirop':'buvable','orodispersible':'oro','poudre':'poudre','perfusion':'perf','creme':'creme','collyre':'collyre','multidose':'multi','unidose':'unidose','solvant':'solvant','inhalation':'inh','patch':'patch','dispositif transdermique':'patch'}
cont=lambda s:{v for k,v in CONT.items() if k in sa(s)}
def noms(L):                                          # une ligne qui ne recommence pas par le nom de marque continue la précédente
    m=sa(L[0]).split()[0].strip(',.') if L else ''; o=[]
    for l in L:
        l=' '.join(l.split())
        if o and not sa(l).startswith(m): o[-1]+=' '+l
        else: o.append(l)
    return o
def choisir(nom,S):
    """RCP du PDF qui couvre ce produit : (liste de RCP, sûr ?)"""
    if len({(x['d'],x['p']) for x in S})==1: return S[:1],True
    n=[]
    for x in S:
        best=0
        for y in noms(x['noms']):
            a,b,c,e=doses(nom),doses(y),cont(nom),cont(y)
            if a==b and c==e: best=3
            elif (a==b or a and a<=b) and (c<=e or e<=c): best=max(best,2)
        n.append(best)
    k=[x for x,v in zip(S,n) if v==max(n)] if max(n)>=2 else S
    u=[];[u.append(x) for x in k if (x['d'],x['p']) not in [(z['d'],z['p']) for z in u]]
    return u,len(u)==1 and max(n)>=2
if __name__=='__main__':
    T=[];pt={};R={};C=collections.Counter();ctl=[];DIFF=[];AMB=[]
    lj=lambda f:json.loads((I/f).read_text()) if (I/f).exists() else {}
    EMA=lj('ema-rcp.json'); EMP={u.rsplit('/',1)[1]:v for u,v in lj('ema-empreintes.json').items()}
    def ix(s):
        if s not in pt: pt[s]=len(T); T.append(s)
        return pt[s]
    def var(d,p,nom,inf):
        d,p=propre(d),propre(p)
        o,f,fr,dt,ec=etat(*(re.sub(r'\s*\n\s*(?=[a-z(])',' ',re.sub(r' {4,}',' | ',x[1:])) if x[:1]=='¤' else x for x in (d,p)),nom,inf)
        if '¤' in d[:1]+p[:1]: o=[x for x in o if x in d+p]; f=[x for x in f if x in d+p]
        if not o: o=[x for x in phrases(d)+phrases(p) if RENVOI.match(x) and APRES.search(x)][:1]      # à défaut, le renvoi vers la rubrique ou le tableau
        o=sorted(dict.fromkeys(o),key=lambda x:not (DUREE.search(x) and not re.search('microbiolog|responsabilité',x)) and 1+(not re.search('immédiat',x)))[:4]; f=list(dict.fromkeys(f))[:4]
        def pos(L):                                  # une phrase = position et longueur dans « 6.3 + saut de ligne + 6.4 »
            t=d+'\n'+p; r=[]
            for x in L:
                k=d.find(x); k=k if k>=0 else p.find(x)+len(d)+1
                assert t[k:k+len(x)]==x,x
                r+=[len(t[:k].encode('utf-16-le'))//2,len(x.encode('utf-16-le'))//2]
            return r
        return [ix(d),ix(p),pos(o),pos(f),int(fr)]+([[*dt,*ec]] if any(dt+ec) else []),o,f,fr
    # secours : un PDF européen couvre toutes les spécialités qui portent le même numéro d'autorisation européen
    EU={l.split('\t')[0].strip():l.split('\t')[9].strip() for l in next((I/'sources').glob('CIS_bdpm*')).read_text('cp1252').splitlines()}
    lien=lambda h:re.search(r'https?://www\.ema\.europa\.eu/[^"\s]+\.pdf',h); PAREU={}
    for cis,nom,k in D['fr']:
        q=I/f'rcp/{cis}.html'; n=EU.get(str(cis))
        if n and q.exists():
            h=q.read_text('utf-8','replace')
            if 'RcpDureeConservation' not in h and lien(h): PAREU.setdefault(n,lien(h)[0])
    CIP=presentations()
    for cis,nom,k in D['fr']:
        inf=contenu(nom,CIP.get(str(cis),[]))
        q=I/f'rcp/{cis}.html'
        if not q.exists(): C['fiche absente']+=1; continue
        h=q.read_text('utf-8','replace'); d=rubrique(h,'RcpDureeConservation','6.3.'); p=rubrique(h,'RcpPrecConservation','6.4.')
        D2,P2=par_titres(h)
        if (d is None or p is None) and D2 is not None: d,p=D2,P2; C['lu par titres seuls']+=1
        elif d is not None and D2 is not None:
            eq=lambda a,b:re.sub(r'\W','',a)==re.sub(r'\W','',b)
            if eq(d,D2) and eq(p or '',P2): C['double lecture identique']+=1
            else: d,p=D2,P2; C['double lecture différente, titres retenus']+=1; DIFF.append(nom)
        if d is not None or p is not None:
            m=re.search(r'ANSM - Mis à jour le ?: ?([\d/]+)',h); v,o,f,fr=var(d or '',p or '',nom,inf)
            R[cis]=dict(j=m[1] if m else '',v=[v]); C['RCP base publique']+=1
            C['ouvert']+=bool(o); C['hors frigo']+=bool(f); C['frigo']+=fr
            ctl.append([cis,nom,'BDPM',' // '.join(o),' // '.join(f),int(fr),d,p]); continue
        e=lien(h) or ([PAREU[EU[str(cis)]]] if EU.get(str(cis)) in PAREU else None)
        if not e: C['aucun RCP trouvé']+=1; ctl.append([cis,nom,'AUCUN','','',0,'','']); continue
        n=e[0].rsplit('/',1)[1]; S=[x for x in EMA.get(n) or [] if x.get('noms')]
        if not S or any(not x.get('noms') for x in EMA[n]): R[cis]=dict(u=e[0]); C['EMA : lien seul']+=1; continue
        S,sur=choisir(nom,S); lm=EMP.get(n,{}).get('modifie'); j=email.utils.parsedate_to_datetime(lm).strftime('%d/%m/%Y') if lm else ''
        V=[var(x['d'],x['p'],nom,inf) for x in S]; R[cis]=dict(u=n[:-len('-epar-product-information_fr.pdf')] if n.endswith('-epar-product-information_fr.pdf') else e[0],j=j,v=[v[0] for v in V])
        if not sur: R[cis]['n']=[' ; '.join(noms(x['noms']))[:300] for x in S]; AMB.append((nom,[z['noms'][0].strip()[:60] for z in S]))
        C['EMA lu']+=1; C['EMA à vérifier']+=not sur; C['EMA ouvert']+=any(v[1] for v in V); C['EMA hors frigo']+=any(v[2] for v in V); C['EMA frigo']+=any(v[3] for v in V)
        for v,x in zip(V,S): ctl.append([cis,nom,'EMA',' // '.join(v[1]),' // '.join(v[2]),int(v[3]),x['d'],x['p']])
    lu=max([p.stat().st_mtime for p in (I/'rcp').glob('*.html')])
    (I/'out/donnees-rcp.js').write_text('const RCP = '+json.dumps(dict(lu=time.strftime('%d/%m/%Y',time.localtime(lu)),t=T,r=R),ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    json.dump(ctl,open(I/'rcp-controle.json','w'),ensure_ascii=False); json.dump(AMB,open(I/'ema-ambigus.json','w'),ensure_ascii=False)
    print(C,'textes',len(T),'octets',(I/'out/donnees-rcp.js').stat().st_size)
