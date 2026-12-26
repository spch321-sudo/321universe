# -*- coding: utf-8 -*-
# 觀星用的星表：python3 tools/sky.py <d3-celestial 的 data 資料夾>
# 來源：ofrohn/d3-celestial（BSD 授權）的 stars.6.json、starnames.json、constellations.json、constellations.lines.json
# 產出：src/gen/sky.json（已放進版本庫，星表不變就不用重跑）
import json, io, os, sys
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/sky_src'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def J(f): return json.load(io.open(SRC + '/' + f, encoding='utf-8'))
ZH = dict(x.replace('_', ' ').split('=') for x in u'''Sirius=天狼星 Canopus=老人星 Rigil_Kentaurus=南門二 Shedar=王良四 Arcturus=大角星 Vega=織女星 Capella=五車二 Rigel=參宿七 Procyon=南河三 Achernar=水委一 Betelgeuse=參宿四 Hadar=馬腹一 Altair=牛郎星 Acrux=十字架二 Aldebaran=畢宿五 Antares=心宿二 Spica=角宿一 Pollux=北河三 Fomalhaut=北落師門 Deneb=天津四 Mimosa=十字架三 Regulus=軒轅十四 Adhara=弧矢七 Castor=北河二 Gacrux=十字架一 Shaula=尾宿八 Bellatrix=參宿五 Elnath=五車五 Alnilam=參宿二 Alnitak=參宿一 Mintaka=參宿三 Saiph=參宿六 Polaris=北極星 Dubhe=天樞 Merak=天璇 Phecda=天璣 Megrez=天權 Alioth=玉衡 Mizar=開陽 Alkaid=搖光 Alphard=星宿一 Denebola=五帝座一 Alcyone=昴宿六 Mirfak=天船三 Algol=大陵五 Alpheratz=壁宿二 Mirach=奎宿九 Hamal=婁宿三 Mirzam=軍市一 Wezen=弧矢一 Alnair=鶴一 Kochab=帝星 Schedar=王良四 Caph=王良一 Albireo=輦道增七 Rasalhague=候 Markab=室宿一 Scheat=室宿二 Enif=危宿三 Diphda=土司空 Menkent=庫樓三 Alhena=井宿三'''.replace('\n', ' ').split(' ') if '=' in x)
names = J('starnames.json'); stars = []; NM = []; BV = {}
def bvc(v):
    try: v = float(v)
    except Exception: return 2
    for k, lim in enumerate([-0.1, 0.15, 0.45, 0.8, 1.15, 1.5]):
        if v < lim: return k
    return 6
for f in J('stars.6.json')['features']:
    m = f['properties']['mag']
    if m > 5.7: continue
    ra, dec = f['geometry']['coordinates']
    row = [round(ra % 360, 2), round(dec, 2), round(m, 1)]
    n = names.get(str(f['id']), {}).get('name', '')
    if n and (n in ZH or m <= 2.6):
        row.append(len(NM)); NM.append([ZH.get(n, ''), n])
    BV[id(row)] = bvc(f['properties'].get('bv')); stars.append(row)
stars.sort(key=lambda r: r[2])
lines = dict((f['id'], f['geometry']['coordinates']) for f in J('constellations.lines.json')['features'])
con = []; seen = set()
for f in J('constellations.json')['features']:
    p = f['properties']; i = f['id']
    if i in seen: continue   # 巨蛇座分成兩段，只列一次
    seen.add(i)
    ra, dec = f['geometry']['coordinates']
    con.append({'id': i, 'n': p['zh'].replace(u'鱼', u'魚'), 'en': p['name'], 'c': [round(ra % 360, 1), round(dec, 1)],
                'l': [[[round(a % 360, 1), round(b, 1)] for a, b in seg] for seg in lines.get(i, [])]})
# col：每顆星一個數字（0 藍白 … 2 白 … 6 橘紅），由 B-V 色指數分級，順序與 stars 相同
out = {'stars': stars, 'names': NM, 'con': con, 'col': ''.join(str(BV[id(r)]) for r in stars)}
if not os.path.isdir(ROOT + '/src/gen'): os.makedirs(ROOT + '/src/gen')
io.open(ROOT + '/src/gen/sky.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print('星', len(stars), '有名字的', len(NM), '沒有中文名的', [n[1] for n in NM if not n[0]], '星座', len(con), os.path.getsize(ROOT + '/src/gen/sky.json') // 1024, 'KB')
