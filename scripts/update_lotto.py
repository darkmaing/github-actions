import json, urllib.request
from datetime import datetime, timedelta

def get_latest_round():
    first_draw = datetime(2002, 12, 7)
    now = datetime.utcnow() + timedelta(hours=9)  # KST
    days_back = (now.weekday() + 2) % 7           # 지난 토요일
    last_sat = now - timedelta(days=days_back)
    weeks = (last_sat.replace(hour=0,minute=0,second=0,microsecond=0) - first_draw).days // 7
    return weeks + 1

def fetch_round(n):
    url = f'https://www.dhlottery.co.kr/common.do?method=getLottoNumber&drwNo={n}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read())
            if d.get('returnValue') == 'success':
                return {k: d[k] for k in
                        ['drwNo','drwNoDate','drwtNo1','drwtNo2','drwtNo3',
                         'drwtNo4','drwtNo5','drwtNo6','bnusNo']}
    except Exception as e:
        print(f'  round {n} failed: {e}')
    return None

latest = get_latest_round()
print(f'Latest round: {latest}')

draws = []
for i in range(20):
    d = fetch_round(latest - i)
    if d:
        draws.append(d)
        print(f'  OK {d["drwNo"]}회 {d["drwNoDate"]}')

draws.sort(key=lambda x: x['drwNo'])

with open('lotto-data.json', 'w', encoding='utf-8') as f:
    json.dump(draws, f, ensure_ascii=False, indent=2)

print(f'Saved {len(draws)} rounds.')
