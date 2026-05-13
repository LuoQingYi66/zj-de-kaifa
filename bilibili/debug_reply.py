import requests, json
bvid='BV1MN4y177PB'
headers={'user-agent':'Mozilla/5.0','referer':f'https://www.bilibili.com/video/{bvid}/'}
print('requesting view api')
r = requests.get(f'https://api.bilibili.com/x/web-interface/view?bvid={bvid}', headers=headers, timeout=10)
print('view status', r.status_code)
print(json.dumps(r.json(), ensure_ascii=False, indent=2))
if r.json().get('code')==0:
    oid=str(r.json()['data']['aid'])
    print('oid', oid)
    params={'oid':oid,'type':'1','mode':'1','pn':'1','ps':'20','plat':'1'}
    r2=requests.get('https://api.bilibili.com/x/v2/reply', params=params, headers=headers, timeout=10)
    print('reply status', r2.status_code)
    print(json.dumps(r2.json(), ensure_ascii=False, indent=2))
else:
    print('view api failed')
