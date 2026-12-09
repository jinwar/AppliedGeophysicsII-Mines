from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import spectrogram, windows

out=Path(__file__).resolve().parent/'assets'
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
colors=['#18556c','#d57b37','#3d8c70']
def save(fig,name):
    fig.savefig(out/name,bbox_inches='tight');plt.close(fig)
def amp(x,fs,w=None,nfft=None):
    w=np.ones(len(x)) if w is None else w
    m=len(x) if nfft is None else nfft
    a=abs(np.fft.rfft(x*w,n=m))/w.sum()
    a[1:]*=2
    if m%2==0:a[-1]/=2
    return np.fft.rfftfreq(m,1/fs),a

# Fourier decomposition: components and their sum.
t=np.arange(2000)/20000
x1=np.cos(2*np.pi*40*t);x2=.5*np.cos(2*np.pi*90*t)
fig,ax=plt.subplots(2,1,figsize=(10,5),sharex=True,layout='constrained')
ax[0].plot(t,x1,label='40 Hz, amplitude 1',color=colors[0]);ax[0].plot(t,x2,label='90 Hz, amplitude 0.5',color=colors[1]);ax[0].legend(loc='upper right');ax[0].set_title('Build a waveform by adding sinusoids')
ax[1].plot(t,x1+x2,color=colors[2]);ax[1].set_title('Their sum: x(t) = cos(2π·40t) + 0.5 cos(2π·90t)');ax[1].set_xlabel('Time (s)')
for a in ax:a.set_ylabel('Amplitude')
save(fig,'fourier-components.png')

# Exact output of the introductory code.
fs=500.;N=1000;t=np.arange(N)/fs;x=np.cos(2*np.pi*40*t)
f=np.fft.rfftfreq(N,d=1/fs);a=2*np.abs(np.fft.rfft(x))/N;a[0]/=2;a[-1]/=2
assert f[a.argmax()]==40 and np.isclose(a.max(),1)
fig,ax=plt.subplots(1,2,figsize=(10,3),layout='constrained')
ax[0].plot(t,x);ax[0].set_xlim(0,.1);ax[0].set_xlabel('Time (s)');ax[0].set_ylabel('Amplitude');ax[0].set_title('First 0.1 s of a 2 s record')
ax[1].plot(f,a);ax[1].set_xlim(0,100);ax[1].set_xlabel('Frequency (Hz)');ax[1].set_ylabel('One-sided amplitude');ax[1].set_title('40 Hz peak, amplitude 1')
save(fig,'fft-code-output.png')

# Two record lengths, same sampling rate and underlying signal.
fig,ax=plt.subplots(2,2,figsize=(11,6),layout='constrained')
for row,T in enumerate([.2,2.]):
    fs=200.;t=np.arange(round(fs*T))/fs;x=np.cos(2*np.pi*30*t)+np.cos(2*np.pi*33*t)
    f,a=amp(x,fs)
    ax[row,0].plot(t,x,color=colors[row]);ax[row,0].set(xlim=(0,T),xlabel='Time (s)',ylabel='Amplitude',title=f'Recorded waveform: T = {T:g} s')
    ax[row,1].plot(f,a,'o-',ms=3,color=colors[row]);ax[row,1].set(xlim=(15,45),xlabel='Frequency (Hz)',ylabel='One-sided amplitude',title=f'FFT bins: Δf = {1/T:g} Hz')
    for tone in [30,33]:ax[row,1].axvline(tone,color='gray',ls=':',lw=1)
save(fig,'resolution-time-frequency.png')

# A periodic extension repeats the record, not the underlying sinusoid.
fig,ax=plt.subplots(2,1,figsize=(10,5),sharex=True,layout='constrained')
for a,f0 in zip(ax,[2,2.25]):
    for j in range(3):
        u=np.linspace(0,1,1000,endpoint=False);a.plot(j+u,np.sin(2*np.pi*f0*u),color=colors[0])
    for j in [1,2]:
        a.axvline(j,color='gray',ls=':',lw=1)
        if f0==2.25:a.plot([j,j],[1,0],'--',color=colors[1],lw=2)
    a.axvspan(0,1,color=colors[2],alpha=.12);a.set(ylabel='Amplitude',title=f'{f0:g} Hz sine · repeat the same 1 s record'+(' · ends join smoothly' if f0==2 else ' · jump at each join'))
ax[1].set_xlabel('Time in repeated record (s)');save(fig,'periodic-extension.png')

# Window comparison, matching the code in the notes.
fs=500.;N=500;t=np.arange(N)/fs;x=np.sin(2*np.pi*30.25*t)
fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for w,label,color in [(np.ones(N),'Rectangular',colors[0]),(np.hanning(N),'Hann',colors[1])]:
    f,a=amp(x,fs,w)
    fine=np.linspace(24,37,5201)
    curve=2*np.abs(np.exp(-2j*np.pi*np.outer(fine,t)) @ (x*w))/w.sum()
    ax[1].semilogy(fine,curve,color=color)
    width=1 if label=='Rectangular' else 2
    h=1.7 if width==1 else 4.8
    ax[1].annotate('',(30.25-width,h),(30.25+width,h),arrowprops=dict(arrowstyle='<->',color=color))
    ax[1].text(30.25+width+.12,h,f'≈ {2*width} Hz',color=color,va='center')
    ax[0].plot(t,x*w,label=label,color=color,lw=1)
    ax[1].plot(f,a,'o' if label=='Rectangular' else '^',mfc='white',label=label,color=color)
ax[0].set(xlabel='Time (s)',ylabel='Windowed amplitude',title='30.25 Hz sine: original and tapered record')
ax[1].set(xlim=(24,37),ylim=(1e-4,8),xlabel='Frequency (Hz)',ylabel='One-sided amplitude',title='Hann: lower sidelobes, wider main peak')
for a in ax:a.legend()
save(fig,'window-time-frequency.png')

f1,a1=amp(x,fs);f2,a2=amp(x,fs,nfft=4000)
assert np.allclose(a1,a2[::8])
fig,ax=plt.subplots(1,2,figsize=(11,3.5),layout='constrained')
ax[0].plot(np.arange(4000)/fs,np.r_[x,np.zeros(3500)],color=colors[0],lw=.8);ax[0].axvline(1,color=colors[1],ls='--');ax[0].set(xlabel='Time (s)',ylabel='Amplitude',title='1 s of data followed by appended zeros');ax[0].text(3,.6,'Appended zeros ≠ additional measurements')
ax[1].plot(f2,a2,label='4000-point FFT: 0.125 Hz grid',color=colors[1]);ax[1].plot(f1,a1,'o',label='500-point FFT: 1 Hz grid',color=colors[0]);ax[1].set(xlim=(25,36),xlabel='Frequency (Hz)',ylabel='One-sided amplitude',title='More points along the same broad peak');ax[1].legend(fontsize=9)
ax[1].axvline(30.25,color='#aa4027',ls='--',label='True frequency (30.25 Hz)')
ax[1].legend(fontsize=9)
save(fig,'zero-padding.png')

# Show selected windows, their individual spectra, and stacked spectra.
fs=4000.;t=np.arange(12000)/fs;x=np.where(t<1.5,np.sin(2*np.pi*440*t),np.sin(2*np.pi*880*t));L=1024
fig=plt.figure(figsize=(11,8),layout='constrained');gs=fig.add_gridspec(3,3)
top=fig.add_subplot(gs[0,:]);top.plot(t,x,color='#9aa9ae',lw=.4);top.set(xlim=(0,3),xlabel='Time (s)',ylabel='Amplitude',title='1. Select short, overlapping windows along the waveform')
centers=[.5,1.5,2.5]
for i,c in enumerate(centers):
    start=round(c*fs)-L//2;seg=x[start:start+L];top.axvspan(start/fs,(start+L)/fs,color=colors[i],alpha=.3)
    a=fig.add_subplot(gs[1,i]);f,am=amp(seg,fs,windows.hann(L,sym=False));a.plot(f,am,color=colors[i]);a.set(xlim=(0,1200),ylim=(0,1.1),xlabel='Frequency (Hz)',ylabel='Amplitude',title=f'2. FFT of window at {c:g} s')
f,tt,S=spectrogram(x,fs=fs,window='hann',nperseg=L,noverlap=768,mode='magnitude',scaling='spectrum');db=20*np.log10(np.maximum(S/S.max(),1e-4))
bottom=fig.add_subplot(gs[2,:]);m=bottom.pcolormesh(tt,f,db,shading='auto',vmin=-60,vmax=0,cmap='magma');bottom.set(ylim=(0,1200),xlabel='Window-center time (s)',ylabel='Frequency (Hz)',title='3. Place each spectrum at its window time to form the spectrogram')
for c,col in zip(centers,colors):bottom.axvline(c,color=col,ls='--')
fig.colorbar(m,ax=bottom,label='Relative amplitude (dB)')
save(fig,'stft-steps.png')
print('Generated 7 figures. FFT amplitude and zero-padding consistency checks passed.')
