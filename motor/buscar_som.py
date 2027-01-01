import subprocess,re,sys,html,concurrent.futures as c
def q(s):
    u='https://freesound.org/search/?q='+s.replace(' ','+')+'&f=license:%22Creative+Commons+0%22'; h=subprocess.run(['curl','-s','-m','30',u],capture_output=True,text=True).stdout
    r=list(zip(re.findall(r'data-sound-id="(\d+)"',h),re.findall(r'data-mp3="([^"]+)"',h),re.findall(r'data-title="([^"]+)"',h),re.findall(r'data-duration="([^"]+)"',h)))
    return s,r[:7]
with c.ThreadPoolExecutor(4) as e:
    for s,r in e.map(q,sys.argv[1:]):
        print('##',s); [print(i,round(float(d),1),html.unescape(t)[:60],m.split('/')[-1]) for i,m,t,d in r]
