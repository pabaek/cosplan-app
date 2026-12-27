#!/usr/bin/env python3
"""Fetch public Korean cosplay & subculture events into calendar-data.json.
Splits into:
  - events (tier='core'): major cosplay-centric events (Comic World, Illustar, Cos&Comic, acosta!, AGF, G-STAR, Comiket, etc.)
  - events (tier='minor'): non-cosplay-main subculture events (TCG/card, furry, doujin-book/only-events, single-game fests)
  - subEvents: subculture popup/collab-cafe/exhibition candidates (pickable when adding events)
Drops unrelated general museums/boardgames/doll fairs. Zero external deps."""
import datetime, hashlib, json, os, re, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL_PATH = os.path.join(ROOT, 'calendar-data.json')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'

DROP_KW = [
    '운코', '보드게임', '아쿠아리움', '화석 박물관', '지브리', '짱구는 못말려',
    '해리포터', '삼백퍼센트', '300%', 'live pixel market', 'lucky bake',
    '프로젝트돌', '일러스트레이션페어', '일러스트코리아', 't1 in the sky',
    '문구전', '베이비페어', '도서전', '아트페어',
]

# Non-cosplay-main keywords: never promoted to core even if combined with '페스티벌' etc.
NON_COS_TAGS = [
    ('퍼리', ['하울수프', '퍼리조아', '퍼리', 'furry', '퍼슈트']),
    ('카드', ['t-con', '트레이딩', 'tcg', '카드 페어', '카드페어', '포켓몬 카드']),
    ('회지·온리전', ['온리전', '디.페스타', '디. 페스타', '디페스타']),
    ('웹툰·기타', ['리니지', '웹툰']),
]

# Core cosplay-centric events (shown prominently & on calendar by default)
CORE_KW = [
    '코믹월드', '일러스타', '코스앤코믹', '코코페', '아코스타', 'acosta',
    'agf', '지스타', 'g-star', '코믹마켓', '코믹 마켓',
    '호요랜드', '플레이엑스포', 'playx4', '서울팝콘', '코스프레',
]

# Minor subculture/doujin/game events (shown in events tab as non-main, hidden from calendar by default)
MINOR_KW = [
    '디.페스타', '디. 페스타', '디페스타', '하울수프', '퍼리조아', '퍼리',
    't-con', '온리전', '팬페스티벌', '팬페스타', '페스티벌', '몰루제', '애니송',
    '팝콘',
]

def fetch(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ko-KR,ko;q=0.9'})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode('utf-8', 'ignore')
    except Exception:
        r = subprocess.run(['curl', '-fsSL', '--max-time', '20', '-A', UA, url], capture_output=True, text=True, check=True)
        return r.stdout

def norm_key(s):
    s = re.sub(r'\(.*?\)', '', str(s or ''))
    s = re.sub(r'제\s*(\d+)\s*회', r'\1', s)
    s = re.sub(r'[^0-9a-zA-Z가-힣]', '', s).lower()
    return s

def short_name(title):
    t = re.sub(r'\s+', ' ', title).strip()
    m = re.search(r'코믹월드\s*\d+\s*([가-힣]+)', t)
    if m: return f'{m.group(1)} 코믹'
    m = re.search(r'일러스타\s*페스\s*(\d+)', t)
    if m: return f'일페 {m.group(1)}'
    if '코스앤코믹' in t or '코코페' in t: return '코스앤코믹'
    if '아코스타' in t or 'acosta' in t.lower(): return '아코스타'
    if '디. 페스타' in t or '디.페스타' in t or '디페스타' in t: return '디페스타'
    m = re.search(r'코믹\s*마켓\s*(\d+)', t)
    if m: return f'C{m.group(1)}'
    m = re.search(r'(?:지스타|g-?star)\s*(\d{4})', t, re.I)
    if m: return f'지스타 {m.group(1)}'
    m = re.search(r'agf(?:\s*korea)?\s*(\d{4})', t, re.I)
    if m: return f'AGF {m.group(1)}'
    if '하울수프' in t: return '하울수프'
    if '파이널판타지14' in t and '팬페' in t: return '파판14 팬페'
    if '엔드필드' in t: return '엔드필드'
    if '호요랜드' in t: return '호요랜드'
    t = re.sub(r'^제\d+회\s*', '', t)
    t = re.sub(r'\s*\([^)]*\)', '', t)
    t = re.sub(r'[『』《》「」\[\]]', '', t).strip()
    return t[:12] + ('…' if len(t) > 12 else '')

def norm_region(raw, place='', country=''):
    s = f'{raw} {place} {country}'
    if country and country.upper() != 'KR':
        return '해외'
    if any(k in s for k in ['도쿄', '일본', '오사카', '미국', '대만', '중국', '상하이', '해외']):
        return '해외'
    if any(k in s for k in ['서울', '경기', '인천', '일산', '고양', '수원', '성남', '과천', '킨텍스', '코엑스', '양재', '용산', '홍대', '성수', '잠실', '동대문', '강남', 'seoul', 'gyeonggi', 'incheon']):
        return '수도권'
    if any(k in s for k in ['부산', '대구', '대전', '광주', '울산', '청주', '충북', '충남', '경북', '경남', '전북', '전남', '강원', '제주', '세종', '벡스코', '엑스코', '오스코', 'busan', 'daegu', 'daejeon', 'jeju']):
        return '지방'
    return ''

def days_between(a, b):
    return abs((datetime.date.fromisoformat(a) - datetime.date.fromisoformat(b)).days)

def minor_tag(ev):
    tl = ev['name'].lower()
    for tag, kws in NON_COS_TAGS:
        if any(k in tl for k in kws):
            return tag
    if ev.get('kind') == '게임':
        return '게임'
    return '서브컬처'

def classify(ev):
    """Return ('drop', None), ('core', None), ('minor', tag), or ('sub', None)."""
    tl = ev['name'].lower()
    if any(k in tl for k in DROP_KW):
        return 'drop', None
    dur = days_between(ev['start'], ev['end'])
    if ev['kind'] in ('카페·팝업', '전시') or dur > 4:
        return 'sub', None
    for tag, kws in NON_COS_TAGS:
        if any(k in tl for k in kws):
            return 'minor', tag
    if any(k in tl for k in CORE_KW):
        return 'core', None
    if any(k in tl for k in MINOR_KW):
        return 'minor', minor_tag(ev)
    return 'sub', None

def parse_comicw():
    html = fetch('https://comicw.net/c')
    out = []
    for raw in re.findall(r'\{"id":\d+,"title":".*?"\}', html):
        try:
            o = json.loads(raw)
        except Exception:
            continue
        cat = o.get('category', '')
        if cat == '온라인':
            continue
        title = (o.get('title') or '').strip()
        start = (o.get('start') or '')[:10]
        end = (o.get('end') or start)[:10]
        if not title or not re.match(r'^\d{4}-\d{2}-\d{2}$', start):
            continue
        place = (o.get('place') or '').strip()
        reg = norm_region(o.get('region', ''), place)
        if '카페' in title or '팝업' in title:
            kind = '카페·팝업'
        elif cat == '전시·체험':
            kind = '전시'
        elif any(k in title.lower() for k in ['게임', '호요', '원신', '스타레일', '블루아카이브', '명조', '니케', '엔드필드', '파판', '파이널판타지', '롤', '포켓몬', 'g-star', '지스타', 'agf', '플레이엑스포']):
            kind = '게임'
        else:
            kind = '동인'
        u = o.get('url', '')
        src = ('https://comicw.net' + u) if u.startswith('/') else (u or 'https://comicw.net/c')
        out.append({
            'id': f"cw_{o['id']}",
            'name': title,
            'short': short_name(title),
            'start': start,
            'end': end if end >= start else start,
            'region': reg,
            'place': place,
            'kind': kind,
            'status': 'confirmed',
            'source': src,
        })
    return out

def parse_duckcal():
    html = fetch('https://duckcal.net/category/event')
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"([\s\S]*?)"\]\)', html)
    full = ''.join(json.loads('"' + c + '"') for c in chunks)
    idx = full.find('"items":[{"id":')
    if idx < 0:
        return []
    start_arr = full.rfind('[{"id":"20', 0, idx)
    if start_arr < 0:
        return []
    dec = json.JSONDecoder()
    months, _ = dec.raw_decode(full, start_arr)
    out = []
    for m in months:
        for e in m.get('items', []):
            title = (e.get('title') or '').strip()
            start = (e.get('start') or '')[:10]
            end = (e.get('end') or start)[:10]
            if not title or not re.match(r'^\d{4}-\d{2}-\d{2}$', start):
                continue
            sub = e.get('subcategory', '')
            cat = e.get('category', '')
            if sub in ('esports', 'stream', 'release'):
                continue
            venue = e.get('venue') or {}
            if isinstance(venue, dict):
                vname = (venue.get('name') or '').strip()
                vcity = (venue.get('city') or '').strip()
                vreg = (venue.get('region') or '').strip()
                vcnt = (venue.get('country') or '').strip()
            else:
                vname, vcity, vreg, vcnt = str(venue), '', '', ''
            reg = norm_region(f'{vreg} {vcity}', vname, vcnt)
            if reg == '해외' and not any(k in title.lower() for k in ['코믹마켓', '도쿄 게임쇼', 'tgs', '아코스타', 'acosta']):
                continue
            if sub in ('popup', 'collab-cafe') or '팝업' in title or '카페' in title:
                kind = '카페·팝업'
            elif sub == 'exhibition' or cat == 'exhibition':
                kind = '전시'
            elif any(k in title.lower() for k in ['코믹월드', '일러스타', '코스앤코믹', '코코페', '아코스타', 'acosta', '디. 페스타', '디페스타', '하울수프', '온리전', '코믹마켓']):
                kind = '동인'
            else:
                kind = '게임'
            slug = re.sub(r'[^a-zA-Z0-9_-]', '', str(e.get('id') or ''))[:40]
            if not slug:
                slug = hashlib.md5(f'{start}:{title}'.encode()).hexdigest()[:10]
            act_url = (e.get('action') or {}).get('url') or ''
            src = act_url if act_url.startswith('http') else f'https://duckcal.net/event/{slug}'
            st = 'confirmed' if e.get('dateStatus') == 'confirmed' else 'check'
            out.append({
                'id': f'dc_{slug}',
                'name': title,
                'short': short_name(title),
                'start': start,
                'end': end if end >= start else start,
                'region': reg,
                'place': vname or vcity,
                'kind': kind,
                'status': st,
                'source': src,
            })
    return out

def brand_sig(ev):
    t = ev['name'].lower()
    if '지스타' in t or 'g-star' in t or 'gstar' in t: return 'gstar'
    if 'agf' in t: return 'agf'
    if '코믹월드' in t: return 'comicworld'
    if '일러스타' in t: return 'illustar'
    if '코스앤코믹' in t or '코코페' in t: return 'coscomic'
    if '아코스타' in t or 'acosta' in t: return 'acosta'
    if '코믹마켓' in t or '코믹 마켓' in t: return 'comiket'
    return ''

def is_same_event(a, b):
    if days_between(a['start'], b['start']) > 2:
        return False
    ba, bb = brand_sig(a), brand_sig(b)
    if ba and ba == bb:
        # Comic World can hold two regional events on the same weekend; check region if both set
        if ba == 'comicworld' and a.get('region') and b.get('region') and a['region'] != b['region']:
            return False
        return True
    na, nb = norm_key(a['name']), norm_key(b['name'])
    if na == nb or (len(na) >= 4 and (na in nb or nb in na)):
        return True
    sa, sb = norm_key(a.get('short', '')), norm_key(b.get('short', ''))
    if len(sa) >= 4 and sa == sb:
        return True
    return False

def merge_into(pool, ev):
    hit = next((x for x in pool if is_same_event(x, ev)), None)
    if hit:
        if len(ev.get('name', '')) > len(hit.get('name', '')) and not hit['id'].startswith(('cw3', 'illustar', 'c10', 'ff14', 'endfield')):
            hit['name'] = ev['name']
        if not hit.get('place') and ev.get('place'): hit['place'] = ev['place']
        if not hit.get('region') and ev.get('region'): hit['region'] = ev['region']
        if hit.get('status') == 'check' and ev.get('status') == 'confirmed': hit['status'] = 'confirmed'
        if ev.get('end', '') > hit.get('end', ''): hit['end'] = ev['end']
        if ev.get('tier') == 'core':
            hit['tier'] = 'core'
            hit.pop('tag', None)
    else:
        pool.append(ev)

def apply_tier(ev, cls, tag):
    o = dict(ev)
    o['short'] = short_name(o['name'])
    o['tier'] = cls
    tl = o['name'].lower()
    if any(k in tl for k in ['지스타', 'g-star', 'agf', '플레이엑스포', 'playx4', '호요랜드']):
        o['kind'] = '게임'
    if cls == 'minor' and tag:
        o['tag'] = tag
    else:
        o.pop('tag', None)
    return o

def main():
    today_str = datetime.date.today().isoformat()
    cutoff = (datetime.date.fromisoformat(today_str) - datetime.timedelta(days=45)).isoformat()
    with open(CAL_PATH, encoding='utf-8') as f:
        cal = json.load(f)

    fetched = []
    ok_sources = 0
    for name, fn in [('comicw', parse_comicw), ('duckcal', parse_duckcal)]:
        try:
            res = fn()
            print(f'[{name}] fetched {len(res)} events')
            fetched.extend(res)
            if res:
                ok_sources += 1
        except Exception as e:
            print(f'[{name}] WARN: {e}', file=sys.stderr)

    if ok_sources == 0:
        print('No sources succeeded; keeping existing calendar-data.json unchanged.', file=sys.stderr)
        sys.exit(1)

    main_pool, sub_pool = [], []
    for e in cal.get('events', []) + cal.get('subEvents', []):
        if (e.get('end') or e.get('start', '')) < cutoff:
            continue
        cls, tag = classify(e)
        if cls in ('core', 'minor'):
            merge_into(main_pool, apply_tier(e, cls, tag))
        elif cls == 'sub':
            o = dict(e)
            o.pop('tier', None)
            o.pop('tag', None)
            merge_into(sub_pool, o)

    for ev in fetched:
        if (ev.get('end') or ev.get('start', '')) < cutoff:
            continue
        cls, tag = classify(ev)
        if cls in ('core', 'minor'):
            merge_into(main_pool, apply_tier(ev, cls, tag))
        elif cls == 'sub':
            if not any(is_same_event(x, ev) for x in main_pool):
                merge_into(sub_pool, ev)

    main_pool.sort(key=lambda e: (e['start'], e['end'], 0 if e.get('tier') == 'core' else 1, e['name']))
    sub_pool.sort(key=lambda e: (e['start'], e['end'], e['name']))
    cal['updated'] = today_str
    cal['events'] = main_pool
    cal['subEvents'] = sub_pool

    with open(CAL_PATH, 'w', encoding='utf-8') as f:
        json.dump(cal, f, ensure_ascii=False, indent=2)
        f.write('\n')

    up_c = [e for e in main_pool if e['end'] >= today_str and e.get('tier') == 'core']
    up_m = [e for e in main_pool if e['end'] >= today_str and e.get('tier') == 'minor']
    up_s = [e for e in sub_pool if e['end'] >= today_str]
    print(f'Core cosplay: {len(up_c)} upcoming | Minor: {len(up_m)} upcoming | Sub candidates: {len(up_s)} upcoming')

if __name__ == '__main__':
    main()
