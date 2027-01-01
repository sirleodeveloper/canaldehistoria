# limpa.py entrada.wav saida.wav : tira chiado/sopro entre os harmônicos, equaliza como microfone de estúdio
import sys,subprocess,os,numpy as np,librosa,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
from pathlib import Path
DF=os.environ.get('DEEP_FILTER','../bin/deep-filter')
def harm(y,sr,A=12.):
    n=4096; h=480; S=librosa.stft(y,n_fft=n,hop_length=h,win_length=int(.075*sr)); fr=np.arange(S.shape[0])*sr/n
    f0,vo,pv=librosa.pyin(y,fmin=60,fmax=260,sr=sr,frame_length=4096,hop_length=h,resolution=.05); f0=np.nan_to_num(f0)[:S.shape[1]]; pv=pv[:S.shape[1]]; G=np.ones(S.shape)
    from scipy.ndimage import gaussian_filter1d
    for t in np.nonzero(f0>0)[0]:
        d=np.abs(fr/f0[t]-np.round(fr/f0[t])); k=np.clip((d-.20)/.18,0,1)**1.0; am=A*np.interp(fr,[0,100,2500,4500,7000,9000],[.4,1,1,.6,.25,0])*min(1,pv[t]*2.5); G[:,t]=10**(-am*k/20)
    G=gaussian_filter1d(G,1.0,axis=1); return librosa.istft(S*G,hop_length=h,win_length=int(.075*sr),n_fft=n,length=len(y))
def peak(x,sr,f,g,q=.8):
    A=10**(g/40); w=2*np.pi*f/sr; a=np.sin(w)/2/q; b=np.array([1+a*A,-2*np.cos(w),1-a*A]); c=np.array([1+a/A,-2*np.cos(w),1-a/A]); from scipy.signal import lfilter; return lfilter(b/c[0],c/c[0],x)
def deess(y,sr):
    b=sosfiltfilt(butter(2,[5200,9500],'bp',fs=sr,output='sos'),y); e=np.sqrt(sosfilt(butter(1,40,'lp',fs=sr,output='sos'),b**2).clip(1e-12)); th=np.percentile(e,93); g=np.minimum(1,(th/np.maximum(e,1e-9))**.6); return y-b*(1-g)
def main(i,o):
    d=Path(o).parent/'_df'; subprocess.run([DF,'-o',str(d),'-a','18','-D',i],check=True,capture_output=True); y,sr=sf.read(d/Path(i).name); y=y.astype('f8')
    y=harm(y,sr); y=sosfiltfilt(butter(2,62,'hp',fs=sr,output='sos'),y); y=peak(y,sr,130,1.5,.8); y=peak(y,sr,320,-2.,.9); y=peak(y,sr,3600,2.5,.7); y=peak(y,sr,10500,3,.6); y=deess(y,sr); sf.write(o,(y/np.abs(y).max()*.85).astype('f4'),sr)
if __name__=='__main__': main(*sys.argv[1:3])
