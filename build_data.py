import csv, json, math, re, sys, unicodedata, collections
dl, out = sys.argv[1], sys.argv[2]
TODAY = '20261126'
DIST = dict(zip([f'63000{n:02d}0' for n in range(1,13)],
  '松山區 信義區 大安區 中山區 中正區 大同區 萬華區 文山區 南港區 內湖區 士林區 北投區'.split()))
CN = '零一二三四五六七八九'
def cn(n):
    n=int(n)
    if n<10: return CN[n]
    return ('' if n//10==1 else CN[n//10])+'十'+(CN[n%10] if n%10 else '')
def norm(s):
    s = unicodedata.normalize('NFKC', s).replace('臺','台').replace(' ','').replace('豊','豐').replace('公館路','公舘路').replace('─','-')
    s = re.sub(r'(\d+)段', lambda m: cn(m[1])+'段', s)
    return re.sub(r'(\d+)號之(\d+)', r'\1之\2號', s).replace('-', '之')
def num(s):
    m = re.search(r'(\d+(?:之\d+)?)號', s); return m[1] if m else ''

idx, near, roads = {}, collections.defaultdict(dict), collections.defaultdict(set)
for r in csv.DictReader(open(dl+'/doorplate.csv', encoding='utf-8-sig')):
    d = DIST[r['鄉鎮市區代碼']]
    road = norm(r['街路段'] + r['地區']); lane = norm(r['巷']); alley = norm(r['弄']); n = num(norm(r['號']))
    if not n or not road: continue
    xy = (float(r['橫座標']), float(r['縱座標']))
    idx.setdefault((d, road, lane, alley, n), xy)
    near[(d, road, lane, alley)].setdefault(n, xy)
    roads[d].add(road)

def tm2ll(x, y):   # TWD97 TM2 (121E) -> 經緯度
    a=6378137.0; f=1/298.257222101; k0=.9999; e2=f*(2-f); ep=e2/(1-e2)
    mu=(y/k0)/(a*(1-e2/4-3*e2**2/64-5*e2**3/256)); e1=(1-math.sqrt(1-e2))/(1+math.sqrt(1-e2))
    p=mu+(3*e1/2-27*e1**3/32)*math.sin(2*mu)+(21*e1**2/16-55*e1**4/32)*math.sin(4*mu)+(151*e1**3/96)*math.sin(6*mu)
    C=ep*math.cos(p)**2; T=math.tan(p)**2; N=a/math.sqrt(1-e2*math.sin(p)**2); R=a*(1-e2)/(1-e2*math.sin(p)**2)**1.5; D=(x-250000)/(N*k0)
    lat=p-(N*math.tan(p)/R)*(D**2/2-(5+3*T+10*C-4*C**2-9*ep)*D**4/24+(61+90*T+298*C+45*T**2-252*ep-3*C**2)*D**6/720)
    lon=math.radians(121)+(D-(1+2*T+C)*D**3/6+(5-2*C+28*T-3*C**2+8*ep+24*T**2)*D**5/120)/math.cos(p)
    return [round(math.degrees(lon),6), round(math.degrees(lat),6)]

def locate(addr):
    s = norm(addr); m = re.match(r'台北市(..區)', s)
    if not m: return None, '', 'nodistrict'
    d = m[1]; rest = s[m.end():]
    cands = [r for r in roads[d] if r in rest]
    if not cands: return None, d, 'noroad'
    road = max(cands, key=len); tail = rest[rest.index(road)+len(road):]
    lane = alley = ''
    mm = re.match(r'(\d+巷|新生巷)', tail)
    if mm: lane, tail = mm[1], tail[mm.end():]
    mm = re.match(r'(\d+弄)', tail)
    if mm: alley, tail = mm[1], tail[mm.end():]
    mm = re.match(r'(\d+(?:之\d+)?)(?=號|[、,，.及~]|之)', tail)
    if not mm: return None, d, 'nonumber'
    n = mm[1]
    for cand in (n, n.split('之')[0]):
        if (d,road,lane,alley,cand) in idx: return idx[(d,road,lane,alley,cand)], d, 'exact' if cand==n else 'main'
    base = int(n.split('之')[0]); pool = near.get((d,road,lane,alley), {})
    same = [(abs(int(k.split('之')[0])-base), k) for k in pool if int(k.split('之')[0])%2==base%2]
    if same and min(same)[0] <= 6: return pool[min(same)[1]], d, 'near'
    return None, d, 'nomatch'

res, stat, miss = [], collections.Counter(), []
seen=set()
for r in csv.DictReader(open(dl+'/nhi_clinic.csv', encoding='utf-8-sig')):
    if not r['縣市別代碼'].startswith('63') or '牙' not in r['醫事機構種類']: continue
    end = r['終止合約或歇業日期'].strip()
    if end and end <= TODAY: continue
    if r['醫事機構代碼'] in seen: continue
    seen.add(r['醫事機構代碼'])
    xy, d, how = locate(r['地址'])
    if how == 'noroad':   # 健保清冊寫「路」、門牌檔是「街」
        alt = norm(r['地址']).replace('寶興路','寶興街').replace('忠順路','忠順街')
        xy, d, how2 = locate(alt)
        if xy: how = 'near'
    stat[how]+=1
    hours = [r2 for r2 in r['固定看診時段'].split('、') if r2]
    bits = ''.join('1' if f'星期{day}{t}看診' in hours else '0' for t in ('上午','下午','晚上') for day in '一二三四五六日')
    res.append({'n':r['醫事機構名稱'],'a':r['地址'],'t':r['電話'],'d':d,'h':bits if hours else '','m':r['備註'].strip().strip('-'),
                'p':tm2ll(*xy) if xy else None, 'x':1 if how=='near' else 0})
    if not xy: miss.append((how, r['醫事機構名稱'], r['地址']))
res.sort(key=lambda c:(c['d'],c['n']))
json.dump({'updated':'2026-11-26','clinics':res}, open(out,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print(len(res), dict(stat)); print(collections.Counter(c['d'] for c in res))
for x in miss[:30]: print(x)
pts=[c['p'] for c in res if c['p']]; print('bbox', min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
