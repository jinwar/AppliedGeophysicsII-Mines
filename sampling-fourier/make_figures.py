"""Generate reproducible teaching figures; no dependencies beyond NumPy/matplotlib."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).parent/'assets'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#12344a','text.color':'#12344a','font.family':'DejaVu Sans'})
navy,teal,orange='#12344a','#008c95','#d16b33'
def save(fig,name):
    fig.tight_layout();fig.savefig(OUT/name,dpi=170,facecolor='white');plt.close(fig)
fs=100;t=np.arange(11)/fs;dense=np.linspace(0,.1,2001)
fig,ax=plt.subplots(figsize=(10,3.4))
ax.plot(dense,np.cos(2*np.pi*80*dense),color=navy,label='80 Hz original')
ax.plot(dense,np.cos(2*np.pi*20*dense),'--',color=orange,label='20 Hz equivalent')
ax.scatter(t,np.cos(2*np.pi*80*t),color=teal,zorder=3,label='Samples at 100 Hz')
ax.set(xlabel='Time (s)',ylabel='Amplitude',xlim=(0,.1));ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.25));save(fig,'alias.png')
fig,axes=plt.subplots(1,2,figsize=(10,3.5))
for ax,T in zip(axes,[.2,2]):
    t=np.arange(round(200*T))/200;y=np.cos(2*np.pi*30*t)+np.cos(2*np.pi*33*t)
    ax.plot(np.fft.rfftfreq(len(t),1/200),2*abs(np.fft.rfft(y))/len(t),'.-',color=teal)
    ax.set(xlim=(20,45),xlabel='Frequency (Hz)',ylabel='Amplitude',title=f'T = {T:g} s; bin spacing = {1/T:g} Hz')
save(fig,'resolution.png')
fig,axes=plt.subplots(1,2,figsize=(10,3.5))
fs=200;t=np.arange(200)/fs;y=np.cos(2*np.pi*30.5*t)
for ax,w,label in zip(axes,[np.ones(len(t)),np.hanning(len(t))],['Rectangular','Hann']):
    f=np.fft.rfftfreq(8192,1/fs);a=2*abs(np.fft.rfft(y*w,n=8192))/w.sum()
    ax.plot(f,20*np.log10(np.maximum(a,1e-8)),color=teal);ax.set(xlim=(20,42),ylim=(-80,3),xlabel='Frequency (Hz)',ylabel='Amplitude (dB re 1)',title=label)
save(fig,'leakage.png')
fig,axes=plt.subplots(2,1,figsize=(10,5))
fs=4000;t=np.arange(3*fs)/fs;y=np.sin(2*np.pi*np.where(t<1.5,440,880)*t)
for ax,n in zip(axes,[128,1024]):
    ax.specgram(y,NFFT=n,Fs=fs,noverlap=int(n*.75),cmap='magma',vmin=-90,vmax=-10)
    ax.set(ylim=(0,1200),ylabel='Frequency (Hz)',title=f'Hann window: {n/fs*1000:g} ms');ax.axvline(1.5,color='cyan',ls='--',lw=1)
axes[-1].set_xlabel('Time (s)');save(fig,'spectrogram.png')
