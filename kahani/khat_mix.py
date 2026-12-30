import subprocess,numpy as np
S=48000
def g(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(S),'-'],capture_output=True,check=True).stdout,np.float32).copy()
v=g('khat1_voice.mp4'); s=g('pv.mp3')[int(13.12*S):int(26.75*S)]
X=int(2*S); w=np.sin(np.linspace(0,np.pi/2,X)); step=len(s)-X; n=len(v); bed=np.zeros(n+2*len(s),np.float32)
k=0
while k*step<n:
    y=s.copy(); y[-X:]*=w[::-1]
    if k: y[:X]*=w
    bed[k*step:k*step+len(s)]+=y; k+=1
bed=bed[:n]; a=int(.8*S); bed[:a]*=np.linspace(0,1,a); z=int(2.2*S); bed[-z:]*=np.linspace(1,0,z)
act=np.convolve((abs(v)>.02).astype(np.float32),np.ones(S//4)/(S//4),'same')>.1
r=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
bed*=10**((r(v[act])-12.5-r(bed))/20)
e=np.convolve(act.astype(np.float32),np.hanning(S)/np.hanning(S).sum(),'same'); bed*=1.35-.35*e   # a little louder in the pauses
m=v+bed; m*=min(1,.95/abs(m).max()); m.astype(np.float32).tofile('m.raw')
print('loops',k,'voice dB',r(v[act]),'bed under voice',r(bed[act]),'bed in pauses',r(bed[~act]),'voice track noise in pauses',r(v[~act]))
subprocess.run(['ffmpeg','-y','-v','error','-i','khat1_voice.mp4','-f','f32le','-ar',str(S),'-ac','1','-i','m.raw','-map','0:v','-map','1:a','-c:v','libx264','-vf','hqdn3d=3:2:6:6','-preset','veryfast','-b:v','3M','-maxrate','4M','-bufsize','8M','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart','out.mp4'],check=True)
