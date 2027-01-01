import subprocess,json,sys,time,urllib.parse as u
for q in sys.argv[1:]:
    print('==',q)
    try: d=json.loads(subprocess.run(['curl','-s','-m','40','-A','asset-fetch/1.0','https://www.loc.gov/photos/?'+u.urlencode(dict(q=q,fo='json',c=25,at='results'))],capture_output=True,text=True).stdout)
    except Exception as e: print('ERRO'); continue
    for r in d['results']:
        im=[x for x in (r.get('image_url') or []) if x.startswith('http')]
        if im and (r.get('date') or '9')[:2] in('17','18','19'): print((r.get('date') or '')[:4],r['title'][:95],'|',im[-1].split('pnp/')[-1])
    time.sleep(1)
