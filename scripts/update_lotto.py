import json, ssl, urllib.request
from datetime import datetime, timedelta

def get_latest_round():
    first_draw = datetime(2002, 12, 7)
    now = datetime.utcnow() + timedelta(hours=9)
    days_back = (now.weekday() + 2) % 7
    last_sat = now - timedelta(days=days_back)
    weeks = (last_sat.replace(hour=0,minute=0,second=0,microsecond=0) - first_draw).days // 7
    return weeks + 1

# SSL 검증 비활성화 (한국 정부 사이트 인증서 문제 대응)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def fetch_round(n):
    url = f'https://www.dhlottery.co.kr/common.do?method=getLottoNumber&drwNo={n}'
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://www.dhlottery.co.kr/',
        })
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            d = json.loads(r.read().decode('utf-8'))
            if d.get('returnValue') == 'success':
                print(f'  OK {n}회')
                return {k: d[k] for k in
                        ['drwNo','drwNoDate','drwtNo1','drwtNo2','drwtNo3',
                         'drwtNo4','drwtNo5','drwtNo6','bnusNo']}
            print(f'  {n}회: returnValue={d.get("returnValue")}')
    except Exception as e:
        print(f'  {n}회 오류: {type(e).__name__}: {e}')
    return None

latest = get_latest_round()
print(f'최신 회차: {latest}')

draws = []
for i in range(20):
    d = fetch_round(latest - i)
    if d:
        draws.append(d)

draws.sort(key=lambda x: x['drwNo'])
print(f'총 {len(draws)}회차 저장')

with open('lotto-data.json', 'w', encoding='utf-8') as f:
    json.dump(draws, f, ensure_ascii=False, indent=2)
