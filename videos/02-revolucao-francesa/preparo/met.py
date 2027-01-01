import subprocess,json,sys,time,urllib.parse as u
g=lambda x:json.loads(subprocess.run(['curl','-s','-m','20','-A','asset-fetch/1.0',x],capture_output=True,text=True).stdout)
B='https://collectionapi.metmuseum.org/public/collection/v1'
for q in sys.argv[1:]:
    d=g(f'{B}.1/search?'+u.urlencode(dict(q=q,hasImages='true',limit=14,offset=0))); print('==',q,d.get('total'),d.get('message','')); 
    for i in (d.get('objectIDs') or [])[:12]:
        try: o=g(f'{B}/objects/{i}')
        except Exception: continue
        if o.get('isPublicDomain'): print(i,o['objectDate'],'|',o['title'][:80],'|',o['artistDisplayName'][:25],'|',o['medium'][:30],'|',o['primaryImage'][-60:])
