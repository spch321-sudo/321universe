# -*- coding: utf-8 -*-
# 英文版：由 build.py 最後 exec。譯文在 src/en/*.txt（與中文來源逐行對齊），經文用 World English Bible。
def _en():
    WEB = os.environ.get('WEB321', '/home/claude/web')
    if not os.path.exists(WEB + '/bible.en.law.json'): print('!! 找不到英文聖經（WEB），略過英文版'); return
    CJK = re.compile(u'[\u3400-\u9fff]')
    def pair(zf, efs):
        z = lines(zf); e = []
        for f in efs:
            if not os.path.exists(ROOT + '/' + f): print('!! 英文缺檔', f); return None
            e += lines(f)
        if len(z) != len(e): print('!! 英文行數對不上', zf, len(z), len(e)); return None
        for i in range(len(z)):
            if z[i][:2] in ('V:', 'N:'):
                if e[i].strip() != z[i].strip(): print('!! 英文這行應照抄', zf, i + 1); e[i] = z[i]
            else:
                if CJK.search(e[i]): print('!! 英文有中文', zf, i + 1)
                for pre in ('## ', 'F:', 'ASK:', 'PRAY:'):
                    if z[i].startswith(pre) != e[i].startswith(pre): print('!! 英文行型對不上', zf, i + 1)
                if z[i].startswith('## ') and (z[i].count('|') != e[i].count('|') or z[i][3:].split('|')[0] != e[i][3:].split('|')[0]): print('!! 英文標題對不上', zf, i + 1)
        return e
    def secs(e):
        out = []; cur = None
        for l in e:
            if l.startswith('## '):
                p = [x.strip() for x in l[3:].split('|')]
                cur = {'id': p[0], 'n': p[1], 'en': p[2], 'k': p[3], 'c': p[4], 's': p[5], 'f': [], 'p': [], 'v': [], 'x': {}}; out.append(cur)
            elif l.startswith('N:'):
                for kv in l[2:].split():
                    k, v = kv.split('='); cur['x'][k] = float(v) if re.match(r'^[\d.]+$', v) else v
            elif l.startswith('F:'): cur['f'].append([x.strip() for x in l[2:].split('|', 1)])
            elif l.startswith('V:'):
                if l[2:].strip() in VERSES: cur['v'].append(l[2:].strip())
            else: cur['p'].append(l.strip())
        return out
    r = pair('src/read.txt', ['src/en/read1.txt', 'src/en/read2.txt'])
    P = [pair('src/%s.txt' % n, ['src/en/%s.txt' % n]) for n in ('solar', 'ladder', 'galaxies', 'sky')]
    q = pair('src/quiz.txt', ['src/en/quiz.txt'])
    if r is None or q is None or None in P: return
    RE = []; cur = None
    for l in r:
        if l.startswith('## '):
            p = l[3:].split('|'); cur = {'id': p[0].strip(), 't': p[1].strip(), 's': p[2].strip(), 'b': [], 'ask': [], 'pray': ''}; RE.append(cur)
        elif l.startswith('V:'):
            if l[2:].strip() in VERSES: cur['b'].append(['v', l[2:].strip()])
        elif l.startswith('ASK:'): cur['ask'].append(l[4:].strip())
        elif l.startswith('PRAY:'): cur['pray'] = l[5:].strip()
        else: cur['b'].append(['p', l.strip()])
    QE = []
    for l in q:
        p = [x.strip() for x in l.split('|')]
        if len(p) != 5 or len(set(p[1:])) != 4: print('!! 英文題庫格式', l[:40])
        QE.append(p)
    wb = {}
    for sh in ('law', 'hist', 'poet', 'proph', 'nt'): wb.update(json.load(io.open(WEB + '/bible.en.%s.json' % sh, encoding='utf-8')))
    def wverse(bid, c, v):
        cur = None; out = []
        for para in wb[bid][c - 1]:
            for i in range(1, len(para) - 1, 2):
                if para[i]: cur = para[i]
                if cur == v: out.append(para[i + 1])
        return re.sub(r'\s+', ' ', re.sub(r'\s*\[[^\]]*\]', '', ' '.join(out))).strip() if out else None
    VEN = {}
    for k in VERSES:
        m = REF.match(k); bk = AB[m.group(1)]; c = int(m.group(2)); a = int(m.group(3)); z = int(m.group(4) or a)
        ts = [wverse(bk['id'], c, x) for x in range(a, z + 1)]
        if None in ts: print('!! 英文經文取不到', k); ts = [t for t in ts if t]
        VEN[k] = ['%s %d:%s' % ({'Psalms': 'Psalm'}.get(bk['en'], bk['en']), c, str(a) if a == z else '%d-%d' % (a, z)), ' '.join(ts)]
    E = ROOT + '/en'
    CE = {}
    for l in lines('src/en/const.txt'):
        p = [x.strip() for x in l.split('|')]
        if len(p) != 4 or p[0] not in CONS or CJK.search(l): print('!! 英文星座介紹', l[:20]); continue
        CE[p[0]] = p[1:]
    if len(CE) != len(CONS): print('!! 英文星座介紹少了', len(CE), len(CONS))
    DE = []; de = lines('src/en/deepsky.txt')
    if len(de) != len(DSO): print('!! 英文深空天體行數'); return
    for i, l in enumerate(de):
        p = [x.strip() for x in l.split('|')]
        if len(p) != 5 or p[0] != DSO[i]['id'] or CJK.search(l): print('!! 英文深空天體', l[:20])
        DE.append(dict(DSO[i], n=p[1], k=p[2], how=p[3], d=p[4]))
    ME = []; me = lines('src/en/meteors.txt')
    if len(me) != len(MET): print('!! 英文流星雨行數'); return
    for i, l in enumerate(me):
        p = [x.strip() for x in l.split('|')]
        if len(p) != 3 or CJK.search(l): print('!! 英文流星雨', l[:20])
        ME.append(dict(MET[i], n=p[0], per=p[1], d=p[2]))
    SE = json.loads(json.dumps(SKYD))
    for c in SE['con']: c['n'] = c['en']
    SE['names'] = [[n[1], n[1]] for n in SE['names']]
    dump(E + '/data', 'sky.json', SE)
    dump(E + '/data', 'text.json', {'read': RE, 'solar': addph(secs(P[0]), 'b', 1), 'ladder': addph(secs(P[1]), 'w', 1), 'gal': addph(secs(P[2]), 'g', 1), 'sky': addph(secs(P[3]), 'k', 1), 'quiz': QE, 'cons': CE, 'dso': DE, 'met': ME, 'verses': VEN})
    h = re.sub(r'/\* ──.*?── \*/', '', tpl)
    for x in [x for x in rd('src/en/patch.txt').split('\n@@@@\n') if x.strip()]:
        a, b2 = x.strip('\n').split('\n====\n')
        if a not in h: print('!! 英文樣板找不到', a[:50])
        h = h.replace(a, b2)
    UI = [x.split('\t') for x in rd('src/en/ui.tsv').split('\n') if '\t' in x]
    for a, b2 in sorted(UI, key=lambda x: -len(x[0])): h = h.replace(a, b2)
    for x, y in [('lang="zh-TW"', 'lang="en"'), ('href="favicon.png"', 'href="../favicon.png"'), ('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"'),
                 ('href="spk.css', 'href="../spk.css'), ('src="tts321.js', 'src="../tts321.js'), ('src="bgm321.js', 'src="../bgm321.js'),
                 ('img/cover-tc.jpg', '../img/cover-en.jpg'), ('img/nasa/', '../img/nasa/'), ("icon:'icon-512.png'", "icon:'../icon-512.png'"), ("'version.json?t='", "'../version.json?t='"),
                 ("register('sw.js',", "register('../sw.js',"), ("REF321.init({lang:'tc'})", "REF321.init({lang:'en'})"), ('@@LANG@@', 'en'),
                 ('"PingFang TC","Noto Sans TC","Microsoft JhengHei",', '"Segoe UI",Roboto,"Helvetica Neue",')]:
        if x not in h: print('!! 英文版樣板找不到', x)
        h = h.replace(x, y)
    left = sorted(set(re.findall(u'[^\'"<>+=|,\\[\\]()]*[\u3400-\u9fff\uff00-\uffef\u3000-\u303f][^\'"<>|,\\[\\]()]*', h)) - set([u'繁體中文', u'简体中文', u'語言 · Language', u'－1 小時', u'＋1 小時', u'＋', u'－']))
    if left: print('!! 英文版還有中文：', left[:40])
    io.open(E + '/index.html', 'w', encoding='utf-8').write(h)
    man = json.load(io.open(ROOT + '/manifest.json', encoding='utf-8'))
    man.update({'name': '321 Explore the Universe', 'short_name': 'Explore the Universe', 'description': "The universe God made: galaxies, the Milky Way, the solar system, and Earth's place in it", 'lang': 'en'})
    for ic in man['icons']: ic['src'] = '../' + ic['src']
    json.dump(man, io.open(E + '/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('英文版：讀本', len(RE), '題庫', len(QE), '經文', len(VEN))
_en()
