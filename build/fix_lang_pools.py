# -*- coding: utf-8 -*-
"""Language generator cleanup:
 1. drop the dead canon-laden lonerNames array
 2. clean lonerPool (lowercase / spaces / duplicates / leader suffixes / canon names)
 3. replace the 8 hard-coded canon default cats with original pool combinations
 4. add a canonNames denylist applied inside generateName()
 5. sync the 8 hard-coded names in the page HTML
"""
import re, json, os, sys, unicodedata

APPLY = "--apply" in sys.argv

# Canon names that appear in these pools (translated book characters).
CANON = {
"de": ["Feuerstern","Blaustern","Tigerstern","Tigerkralle","Gelbfang","Silberstrom","Sturmfell",
       "Steinfell","Dunkelstreif","Ahornblatt","Mottenflügel","Schlammkralle","Spitzmauspfote",
       "Distelpfote","Fleckblatt","Einauge","Goldblume","Moosjunges","Rabenpfote","Graustreif",
       "Sandsturm","Eichhornflug","Brombeerkralle","Blattsee","Krähenfeder","Federschweif",
       "Tallstern","Einstern","Windstern","Leopardstern","Nebelstern","Schwarzstern","Bruchstern",
       "Nachtstern","Ebereschenstern","Blattstern","Wolkenstern","Himmelswächter","ScharfeKralle",
       "Echolied","Krähenpfote","Windpelz","Heideschwanz","Habichtfrost","Farnpelz","Dornkralle",
       "Hellherz","Aschenpelz","Staubpelz","Langschwanz","Weißsturm","Löwenherz","Rotschwanz",
       "Rosenschwanz","Laufwind","Mausfell","Efeusee","Stechpalmenblatt","Häherfeder","Löwenflamme",
       "Taubenflug","Rost","Schmutz","Hopps","Rabe","Hattie","Jake","Millie","Purdy","Sasha",
       "Bella","Cody","Henry","Prinzessin","Gerste","Klinge","Grit","Tansy","Fleck"],
"fr": ["Étoile de Feu","Étoile Bleue","Étoile du Tigre","Griffe du Tigre","Croc Jaune",
       "Rivière d'Argent","Pelage d'Orage","Pelage de Pierre","Rayure Noire","Feuille d'Érable",
       "Aile de Papillon","Griffe de Boue","Patte de Musaraigne","Patte de Chardon",
       "Feuille Mouchetée","Un-œil","Fleur Dorée","Petit Mousse","Patte de Corbeau","Rayure Grise",
       "Tempête de Sable","Vol de l'Écureuil","Griffe de Ronce","Lune de Feuille","Plume de Corbeau",
       "Queue de Plume","Étoile du Tigre","Étoile de la Mort","Étoile Noire","Étoile Brisée",
       "Étoile du Soir","Étoile de Feuille","Étoile des Nuages","Veilleur du Ciel","Griffe Acérée",
       "Chant d'Écho","Pelage de Bise","Queue de Bruyère","Givre de Faucon","Pelage de Fougère",
       "Griffe d'Épine","Cœur Clair","Pelage de Cendre","Pelage de Poussière","Longue Queue",
       "Tempête Blanche","Cœur de Lion","Queue Rouge","Queue de Rose","Vent Courseur","Pelage de Souris",
       "Bassin de Lierre","Feuille de Houx","Plume de Geai","Flamme de Lion","Vol de Colombe",
       "Rouille","Smudge","Bounce","Hattie","Jake","Millie","Purdy","Sasha","Bella","Cody","Henry",
       "Princesse","Orge","Lame","Grit","Tanaisie","Patch"],
"es": ["Estrella de Fuego","Estrella Azul","Estrella del Tigre","Garra del Tigre","Colmillo Amarillo",
       "Río Plateado","Pelaje de Tormenta","Pelaje de Piedra","Raya Oscura","Hoja de Arce",
       "Ala de Polilla","Garra de Barro","Pata de Musaraña","Pata de Cardo","Hoja Moteada","Un-ojo",
       "Flor Dorada","Cachorro de Musgo","Pata de Cuervo","Raya Gris","Tormenta de Arena",
       "Vuelo de Ardilla","Garra de Zarza","Luna de Hoja","Pluma de Cuervo","Cola de Pluma",
       "Estrella del Tigre","Estrella Negra","Estrella Rota","Estrella de la Noche","Estrella de Hoja",
       "Estrella de las Nubes","Vigía del Cielo","Garra Afilada","Canto de Eco","Pelaje de Brisa",
       "Cola de Brezo","Escarcha de Halcón","Pelaje de Helecho","Garra de Espina","Corazón Claro",
       "Pelaje de Ceniza","Pelaje de Polvo","Cola Larga","Tormenta Blanca","Corazón de León",
       "Cola Roja","Cola de Rosa","Viento Corredor","Pelaje de Ratón","Estanque de Hiedra",
       "Hoja de Acebo","Pluma de Arrendajo","Llama de León","Vuelo de Paloma","Óxido","Mancha",
       "Salto","Hattie","Jake","Millie","Purdy","Sasha","Bella","Cody","Henry","Princesa","Cebada",
       "Grit","Tanaceto","Parche"],
"it": ["Stella di Fuoco","Stella Blu","Stella della Tigre","Artiglio della Tigre","Zanna Gialla",
       "Ruscello d'Argento","Mantello di Tempesta","Mantello di Pietra","Striscia Scura",
       "Foglia d'Acero","Ala di Falena","Artiglio di Fango","Zampa di Toporagno","Zampa di Cardo",
       "Foglia Macchiata","Un-occhio","Fiore Dorato","Cucciolo di Muschio","Zampa di Corvo",
       "Striscia Grigia","Tempesta di Sabbia","Volo dello Scoiattolo","Artiglio di Rovo",
       "Luna di Foglia","Piuma di Corvo","Coda di Piuma","Stella della Tigre","Stella Nera",
       "Stella Spezzata","Stella della Notte","Stella di Foglia","Stella delle Nuvole",
       "Vedetta del Cielo","Artiglio Affilato","Canto d'Eco","Mantello di Brezza","Coda di Erica",
       "Gelo di Falco","Mantello di Felce","Artiglio di Spina","Cuore Chiaro","Mantello di Cenere",
       "Mantello di Polvere","Coda Lunga","Tempesta Bianca","Cuore di Leone","Coda Rossa",
       "Coda di Rosa","Vento Corridore","Mantello di Topo","Stagno d'Edera","Foglia d'Agrifoglio",
       "Piuma di Ghiandaia","Fiamma di Leone","Volo di Colomba","Ruggine","Macchia","Salto","Hattie",
       "Jake","Millie","Purdy","Sasha","Bella","Cody","Henry","Principessa","Orzo","Grit","Tanaceto",
       "Toppa"],
"pt": ["Estrela de Fogo","Estrela Azul","Estrela do Tigre","Garra do Tigre","Presa Amarela",
       "Rio Prateado","Pelagem de Tempestade","Pelagem de Pedra","Listra Escura","Folha de Bordo",
       "Asa de Mariposa","Garra de Lama","Pata de Musaranho","Pata de Cardo","Folha Malhada",
       "Um-olho","Flor Dourada","Filhote de Musgo","Pata de Corvo","Listra Cinzenta","Tempestade de Areia",
       "Voo do Esquilo","Garra de Sarça","Lua de Folha","Pena de Corvo","Rabo de Pena",
       "Estrela do Tigre","Estrela Negra","Estrela Partida","Estrela da Noite","Estrela de Folha",
       "Estrela das Nuvens","Vigia do Céu","Garra Afiada","Canto de Eco","Pelagem de Brisa",
       "Rabo de Urze","Geada de Falcão","Pelagem de Samambaia","Garra de Espinho","Coração Claro",
       "Pelagem de Cinza","Pelagem de Poeira","Rabo Longo","Tempestade Branca","Coração de Leão",
       "Rabo Vermelho","Rabo de Rosa","Vento Corredor","Pelagem de Rato","Lagoa de Hera",
       "Folha de Azevinho","Pena de Gaio","Chama de Leão","Voo de Pomba","Ferrugem","Mancha","Pulo",
       "Hattie","Jake","Millie","Purdy","Sasha","Bella","Cody","Henry","Princesa","Cevada","Grit",
       "Tanásia","Patch"],
"ru": ["Огненная Звезда","Синяя Звезда","Звезда Тигра","Коготь Тигра","Жёлтый Клык",
       "Серебряный Ручей","Грозовая Шерсть","Каменная Шерсть","Тёмная Полоса","Кленовый Лист",
       "Крыло Мотылька","Грязный Коготь","Лапка Землеройки","Чертополоховая Лапка","Пятнистый Лист",
       "Одноглазка","Золотой Цветок","Моховой Котёнок","Воронья Лапка","Серая Полоса","Песчаная Буря",
       "Полёт Белки","Ежевичный Коготь","Листовая Луна","Воронье Перо","Перьевой Хвост",
       "Звезда Тигра","Чёрная Звезда","Сломанная Звезда","Ночная Звезда","Листовая Звезда",
       "Облачная Звезда","Небесный Страж","Острый Коготь","Эхо Песни","Ветровая Шерсть",
       "Вересковый Хвост","Ястребиный Иней","Папоротниковая Шерсть","Шипастый Коготь","Светлое Сердце",
       "Пепельная Шерсть","Пыльная Шерсть","Длинный Хвост","Белая Буря","Львиное Сердце",
       "Рыжий Хвост","Розовый Хвост","Бегущий Ветер","Мышиная Шерсть","Плющевый Пруд","Падубовый Лист",
       "Сойкино Перо","Львиное Пламя","Голубиный Полёт","Ржавый","Грязнуля","Прыг","Хэтти","Джейк",
       "Милли","Пёрди","Саша","Белла","Коди","Генри","Принцесса","Ячмень","Грит","Пижма","Пятно","Ворон"],
}

# leader / rank suffixes that must never appear on a loner name
LEADER_SUFFIX = {
"de": ["stern"], "fr": ["étoile"], "es": ["estrella"], "it": ["stella"],
"pt": ["estrela"], "ru": ["звезда"],
}

def norm(s):
    s = unicodedata.normalize("NFC", s)
    return re.sub(r"\s+", " ", s).strip().lower()

report = []
for L in ["de", "fr", "es", "it", "pt", "ru"]:
    p = L + "/script.js"
    s = open(p, encoding="utf-8").read()
    canon = set(norm(x) for x in CANON[L])

    # --- 1) lonerPool cleanup -------------------------------------------------
    m = re.search(r'(var lonerPool=\[)(.*?)(\];)', s, re.S)
    items = re.findall(r'"([^"]*)"', m.group(2))
    seen, kept, dropped = set(), [], []
    for it in items:
        fixed = it.strip()
        reasons = []
        if fixed and fixed[0].islower():
            fixed = fixed[0].upper() + fixed[1:]
            reasons.append("capitalised")
        if " " in fixed:
            fixed = fixed.replace(" ", "")
            reasons.append("space removed")
        if any(fixed.lower().endswith(suf) for suf in LEADER_SUFFIX[L]):
            reasons.append("leader suffix on a loner")
        if norm(fixed) in canon:
            reasons.append("canon name")
        if norm(fixed) in seen:
            reasons.append("duplicate")
        if any(r in ("leader suffix on a loner", "canon name", "duplicate") for r in reasons):
            dropped.append((it, ", ".join(reasons)))
            continue
        seen.add(norm(fixed))
        kept.append(fixed)
    new_pool = 'var lonerPool=[' + ",".join('"%s"' % k for k in kept) + '];'
    s = s[:m.start()] + new_pool + s[m.end():]

    # --- 2) drop the dead lonerNames array -----------------------------------
    s = re.sub(r'var lonerNames=\[.*?\];\n?', "", s, count=1, flags=re.S)

    # --- 3) canon denylist + filter inside generateName() ---------------------
    if "var canonNames=" not in s:
        blob = 'var canonNames=[' + ",".join('"%s"' % c for c in CANON[L]) + '];\n'
        s = s.replace("function generateName(role){", blob + "function generateName(role){", 1)
    old_ret = '    return lonerPool[Math.floor(Math.random()*lonerPool.length)];'
    new_ret = ('    var pick=lonerPool[Math.floor(Math.random()*lonerPool.length)];\n'
               '    for(var t=0;t<8&&canonNames.indexOf(pick)!==-1;t++){\n'
               '      pick=lonerPool[Math.floor(Math.random()*lonerPool.length)];\n'
               '    }\n'
               '    return pick;')
    assert old_ret in s, L + ": loner return statement not found"
    s = s.replace(old_ret, new_ret, 1)
    old_ret2 = '  return prefixes[Math.floor(Math.random()*prefixes.length)]+pool[Math.floor(Math.random()*pool.length)];'
    new_ret2 = ('  var n="";\n'
                '  for(var t=0;t<12;t++){\n'
                '    n=prefixes[Math.floor(Math.random()*prefixes.length)]+pool[Math.floor(Math.random()*pool.length)];\n'
                '    if(canonNames.indexOf(n)===-1){break;}\n'
                '  }\n'
                '  return n;')
    assert old_ret2 in s, L + ": clan return statement not found"
    s = s.replace(old_ret2, new_ret2, 1)

    # --- 4) original default cats --------------------------------------------
    pre = re.findall(r'"([^"]*)"', re.search(r'var prefixes=\[(.*?)\];', s, re.S).group(1))
    rs = re.search(r'var roleSuffixes=\{(.*?)\};', s, re.S).group(1)
    roles = re.findall(r'"([^"]+)":\[(.*?)\]', rs, re.S)
    rolemap = {}
    for rname, body in roles:
        rolemap[rname] = re.findall(r'"([^"]*)"', body)

    dcm = re.search(r'var defaultCats=\[(.*?)\];', s, re.S)
    dcs = re.findall(r'\{name:"([^"]*)"[^}]*?role:"([^"]*)"', dcm.group(1))
    # the loner role is the only one whose pool is a single word, not a suffix
    loner_role = [r for r in rolemap if rolemap[r] == [""] or rolemap[r] == []]
    loner_role = loner_role[0] if loner_role else None

    new_cats, cat_report = [], []
    for i, (oldname, role) in enumerate(dcs):
        chosen = None
        if role == loner_role:
            for k in range(len(kept)):
                cand = kept[(k + i) % len(kept)]
                if norm(cand) not in canon and not any(norm(cand) == norm(x[0]) for x in new_cats):
                    chosen = cand
                    break
        else:
            pool = [x for x in rolemap.get(role, []) if x]
            for pi in range(len(pre)):
                for si in range(len(pool)):
                    cand = pre[(pi + i * 3) % len(pre)] + pool[(si + i) % len(pool)]
                    if norm(cand) not in canon and not any(norm(cand) == norm(x[0]) for x in new_cats):
                        chosen = cand
                        break
                if chosen:
                    break
        if not chosen:
            chosen = kept[i % len(kept)] if kept else pre[i % len(pre)]
        new_cats.append((chosen, role))
        cat_report.append((oldname, chosen, role))

    # rebuild the defaultCats array keeping fur/eyes/pattern values
    def repl(m2):
        return 'name:"%s"' % new_cats[[c[0] for c in dcs].index(m2.group(1))][0]
    block = dcm.group(1)
    for (oldname, role), (newname, _r) in zip(dcs, new_cats):
        block = block.replace('name:"%s"' % oldname, 'name:"%s"' % newname, 1)
    s = s[:dcm.start(1)] + block + s[dcm.end(1):]

    # --- 5) sync the 8 names in the page HTML --------------------------------
    hp = L + "/index.html"
    h = open(hp, encoding="utf-8").read()
    for i, (newname, role) in enumerate(new_cats, start=1):
        hm = re.search(r'(<div class="cat-name" id="catNameDisplay%d">)([^<]*)(</div>)' % i, h)
        if hm:
            h = h[:hm.start()] + hm.group(1) + newname + hm.group(3) + h[hm.end():]

    report.append((L, len(kept), dropped, cat_report))
    if APPLY:
        open(p, "w", encoding="utf-8").write(s)
        open(hp, "w", encoding="utf-8").write(h)

print("mode:", "APPLIED" if APPLY else "DRY RUN")
for L, n, dropped, cats in report:
    print("=" * 66)
    print(L, "| lonerPool kept:", n, "| dropped:", len(dropped))
    for d, why in dropped:
        print("    -", d, "  (%s)" % why)
    print("  default cats:")
    for old, new, role in cats:
        print("    %-24s -> %-24s [%s]" % (old, new, role))
