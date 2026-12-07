import numpy as np,wave,sys
sr=44100;bpm=104;beat=60/bpm;dur=float(sys.argv[2]);seed=int(sys.argv[3])
rng=np.random.default_rng(seed)
t=np.arange(int(sr*dur))/sr;out=np.zeros_like(t)
def n2f(n):return 440*2**((n-69)/12)
def tone(f,st,ln,amp,kind='pad'):
    i0=int(st*sr);i1=min(len(t),int((st+ln)*sr));
    if i0>=len(t):return
    tt=np.arange(i1-i0)/sr
    if kind=='pad':
        w=sum(np.sin(2*np.pi*f*k*tt*(1+0.002*k))/k**1.6 for k in range(1,6))
        env=np.minimum(1,tt/0.25)*np.minimum(1,(ln-tt)/0.4)
    elif kind=='pluck':
        w=sum(np.sin(2*np.pi*f*k*tt)/k**1.2 for k in range(1,5));env=np.exp(-tt*6)*np.minimum(1,tt/0.005)
    elif kind=='bass':
        w=np.sin(2*np.pi*f*tt)+0.3*np.sin(4*np.pi*f*tt);env=np.exp(-tt*2.5)*np.minimum(1,tt/0.01)
    out[i0:i1]+=amp*w*env
prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]] if seed%2 else [[50,53,57],[46,50,53],[53,57,60],[48,52,55]]
bar=4*beat;nb=int(dur/bar)+1
for b in range(nb):
    ch=prog[b%4]
    for n in ch: tone(n2f(n),b*bar,bar+0.3,0.10,'pad')
    tone(n2f(ch[0]-24),b*bar,beat*1.5,0.35,'bass');tone(n2f(ch[0]-24),b*bar+beat*2,beat*1.5,0.3,'bass')
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]
    for k in range(8): tone(n2f(arp[k%4]+(12 if k==6 else 0)),b*bar+k*beat/2,beat,0.13,'pluck')
# percussion: soft kick + hat
for k in range(int(dur/beat)+1):
    st=k*beat;i0=int(st*sr);n=int(0.25*sr)
    if i0+n<len(t):
        tt=np.arange(n)/sr;out[i0:i0+n]+=0.45*np.sin(2*np.pi*(50+90*np.exp(-tt*30))*tt)*np.exp(-tt*12)
    h0=int((st+beat/2)*sr);m=int(0.05*sr)
    if h0+m<len(t):out[h0:h0+m]+=0.05*rng.standard_normal(m)*np.exp(-np.arange(m)/sr*80)
fade=np.minimum(1,np.minimum(t/0.4,(dur-t)/1.5));out*=fade
out/=np.max(np.abs(out))*1.15
d=(out*32767).astype(np.int16)
w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(d.tobytes());w.close()
