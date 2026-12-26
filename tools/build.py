# -*- coding: utf-8 -*-
# 321認識宇宙：python3 tools/build.py
# 來源：src/read.txt、solar.txt、ladder.txt、galaxies.txt、sky.txt、quiz.txt
# 產出：data/text.json、index.html、sw.js、version.json、sc/
import json, re, os, io, time, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUV = '/home/claude/cuv'
VER = '1.0.' + time.strftime('%Y%m%d%H%M', time.gmtime(time.time() + 8 * 3600))
def rd(p): return io.open(ROOT + '/' + p, encoding='utf-8').read()
def lines(p): return [l.rstrip('\n') for l in rd(p).split('\n') if l.strip() and not (l.startswith('#') and not l.startswith('##'))]
toc = json.load(io.open(CUV + '/toc.json', encoding='utf-8'))
AB = {}
for b in toc: AB[b['azh']] = b; AB[b['zh']] = b
SH = {}
def book(b):
    if b['shard'] not in SH: SH[b['shard']] = json.load(io.open(CUV + '/%s.json' % b['shard'], encoding='utf-8'))
    return SH[b['shard']][b['id']]
def clean(t): return re.sub(r'\s+', '', re.sub(u'〔[^〕]*〕', '', t))
def verse(b, c, v):
    chs = book(b)
    if c < 1 or c > len(chs): return None
    out = []; cur = None
    for para in chs[c - 1]:
        i = 1
        while i < len(para) - 1:
            n, t = para[i], para[i + 1]; i += 2
            if n != 0: cur = n
            if cur == v: out.append(t)
    return clean(''.join(out)) if out else None
REF = re.compile(r'^(\S+?) ?(\d+):(\d+)(?:-(\d+))?$')
VERSES = {}; BAD = []
def getref(r):
    r = r.strip()
    if r in VERSES: return r
    m = REF.match(r)
    if not m or m.group(1) not in AB: BAD.append(r); return None
    b = AB[m.group(1)]; c = int(m.group(2)); v1 = int(m.group(3)); v2 = int(m.group(4) or v1)
    ts = [verse(b, c, v) for v in range(v1, v2 + 1)]
    if not all(ts): BAD.append(r); return None
    VERSES[r] = [b['zh'] + ' ' + str(c) + ':' + str(v1) + ('-' + str(v2) if v2 != v1 else ''), ''.join(ts)]
    return r
# 讀本
READ = []; cur = None
for l in lines('src/read.txt'):
    if l.startswith('## '):
        p = l[3:].split('|'); cur = {'id': p[0].strip(), 't': p[1].strip(), 's': p[2].strip(), 'b': [], 'ask': [], 'pray': ''}; READ.append(cur)
    elif l.startswith('V:'):
        r = getref(l[2:])
        if r: cur['b'].append(['v', r])
    elif l.startswith('ASK:'): cur['ask'].append(l[4:].strip())
    elif l.startswith('PRAY:'): cur['pray'] = l[5:].strip()
    else: cur['b'].append(['p', l.strip()])
# 其他各篇：## 代號|名稱|英文|類別|顏色|一句話
def sections(f):
    out = []; cur = None
    for l in lines(f):
        if l.startswith('## '):
            p = [x.strip() for x in l[3:].split('|')]
            if len(p) != 6: print('!! 標題格式', f, l[:30]); continue
            cur = {'id': p[0], 'n': p[1], 'en': p[2], 'k': p[3], 'c': p[4], 's': p[5], 'f': [], 'p': [], 'v': [], 'x': {}}; out.append(cur)
        elif l.startswith('N:'):
            for kv in l[2:].split():
                k, v = kv.split('='); cur['x'][k] = float(v) if re.match(r'^[\d.]+$', v) else v
        elif l.startswith('F:'): cur['f'].append([x.strip() for x in l[2:].split('|', 1)])
        elif l.startswith('V:'):
            r = getref(l[2:])
            if r: cur['v'].append(r)
        else: cur['p'].append(l.strip())
    return out
PHOTO = {}
for l in lines('src/photos.txt'):
    p = [x.strip() for x in l.split('|')]
    if len(p) != 6 or not os.path.exists(ROOT + '/img/nasa/' + p[1] + '.jpg'): print('!! 照片', l[:30]); continue
    PHOTO[p[0]] = p
def addph(secs, kind, lang=0):
    for x in secs:
        p = PHOTO.get(kind + '.' + x['id'])
        if p: x['ph'] = [p[1], p[3], p[5] if lang else p[4], p[2]]
    return secs
SOLAR = sections('src/solar.txt'); LADDER = sections('src/ladder.txt'); GAL = sections('src/galaxies.txt'); SKY = sections('src/sky.txt')
CONS = {}
for l in lines('src/const.txt'):
    p = [x.strip() for x in l.split('|')]
    if len(p) != 4: print('!! 星座介紹格式', l[:20]); continue
    CONS[p[0]] = p[1:]
SKYD = json.load(io.open(ROOT + '/src/gen/sky.json', encoding='utf-8'))
for k in CONS:
    if k not in [c['id'] for c in SKYD['con']]: print('!! 星座代號', k)
DSO = []
for l in lines('src/deepsky.txt'):
    p = [x.strip() for x in l.split('|')]
    if len(p) != 8: print('!! 深空天體格式', l[:20]); continue
    DSO.append({'id': p[0], 'n': p[1], 'k': p[2], 'ra': round(float(p[3]) * 15, 2), 'dec': float(p[4]), 'how': p[5], 'd': p[6], 'g': p[7]})
MET = []
for l in lines('src/meteors.txt'):
    p = [x.strip() for x in l.split('|')]
    if len(p) != 6: print('!! 流星雨格式', l[:20]); continue
    MET.append({'n': p[0], 'pk': p[1], 'per': p[2], 'c': p[3], 'zhr': int(p[4]), 'd': p[5]})
QUIZ = []
for l in lines('src/quiz.txt'):
    p = [x.strip() for x in l.split('|')]
    if len(p) != 5 or len(set(p[1:])) != 4: print('!! 題庫格式', l[:30]); continue
    QUIZ.append(p)
addph(SOLAR, 'b'); addph(GAL, 'g'); addph(SKY, 'k'); addph(LADDER, 'w')
TEXT = {'read': READ, 'solar': SOLAR, 'ladder': LADDER, 'gal': GAL, 'sky': SKY, 'quiz': QUIZ, 'cons': CONS, 'dso': DSO, 'met': MET, 'verses': VERSES}
def dump(d, name, obj, conv=None):
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    if conv: s = conv(s)
    if not os.path.isdir(d): os.makedirs(d)
    io.open(d + '/' + name, 'w', encoding='utf-8').write(s)
dump(ROOT + '/data', 'text.json', TEXT); dump(ROOT + '/data', 'sky.json', SKYD)
tpl = rd('tools/index.html').replace('@@VER@@', VER)
io.open(ROOT + '/index.html', 'w', encoding='utf-8').write(tpl.replace('@@LANG@@', 'tc'))
io.open(ROOT + '/sw.js', 'w', encoding='utf-8').write(rd('tools/sw.js').replace('@@VER@@', VER))
io.open(ROOT + '/version.json', 'w', encoding='utf-8').write(json.dumps({'v': VER}))
# 簡體版：只轉字，另換幾個大陸通行的天文名詞
try:
    from opencc import OpenCC
    cc = OpenCC('tw2s')
    PM = dict(x.split('=') for x in lines('src/words_sc.txt'))
    PRE = re.compile('|'.join(sorted((re.escape(x) for x in PM), key=lambda x: -len(x))))
    def sc(s): return PRE.sub(lambda m: PM[m.group(0)], cc.convert(s))
    dump(ROOT + '/sc/data', 'text.json', TEXT, sc); dump(ROOT + '/sc/data', 'sky.json', SKYD, sc)
    h = sc(tpl)
    for x, y in [('lang="zh-TW"', 'lang="zh-CN"'), ('href="favicon.png"', 'href="../favicon.png"'), ('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"'),
                 ('href="spk.css', 'href="../spk.css'), ('src="tts321.js', 'src="../tts321.js'), ('src="bgm321.js', 'src="../bgm321.js'),
                 ('img/cover-tc.jpg', '../img/cover-sc.jpg'), ('img/nasa/', '../img/nasa/'), ('@@LANG@@', 'sc'), ("icon:'icon-512.png'", "icon:'../icon-512.png'"), ("'version.json?t='", "'../version.json?t='"),
                 ("register('sw.js',", "register('../sw.js',"), ("REF321.init({lang:'tc'})", "REF321.init({lang:'sc'})"), ("script:'tc'", "script:'sc'"), ("STD321='tw'", "STD321='cn'"), ("lang:'zh-TW'", "lang:'zh-CN'")]:
        if x not in h: print('!! 簡體版樣板找不到', x)
        h = h.replace(x, y)
    io.open(ROOT + '/sc/index.html', 'w', encoding='utf-8').write(h)
    man = json.load(io.open(ROOT + '/manifest.json', encoding='utf-8'))
    man.update({'name': u'321认识宇宙', 'short_name': u'321认识宇宙', 'description': u'认识神所造的宇宙、银河系、太阳系，和地球的位置', 'lang': 'zh-CN'})
    for ic in man['icons']: ic['src'] = '../' + ic['src']
    json.dump(man, io.open(ROOT + '/sc/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False)
except ImportError:
    print('!! 沒有 opencc，略過簡體版')
exec(io.open(ROOT + '/tools/en_build.py', encoding='utf-8').read())
print('版本', VER, '讀本', len(READ), '太陽系', len(SOLAR), '宇宙地址', len(LADDER), '星系', len(GAL), '星空', len(SKY), '題庫', len(QUIZ), '經文', len(VERSES))
if BAD: print('!! 取不到的出處：', BAD)
if '--verses' in sys.argv:
    for k in VERSES: print(k, VERSES[k][1])
