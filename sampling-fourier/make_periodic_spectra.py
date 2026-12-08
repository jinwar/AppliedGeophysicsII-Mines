from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fs=200.;N=200;t=np.arange(N)/fs
fig,axs=plt.subplots(2,2,figsize=(12,6),layout='constrained',gridspec_kw={'width_ratios':[1.45,1]})
for row,f0 in enumerate([2.,2.25]):
    left,right=axs[row]
    for j in range(3):
        u=np.linspace(0,1,1000,endpoint=False)
        left.plot(j+u,np.sin(2*np.pi*f0*u),color='#18556c')
    for j in [1,2]:
        left.axvline(j,color='gray',ls=':',lw=1)
        if f0==2.25:left.plot([j,j],[1,0],'--',color='#d57b37',lw=2)
    left.axvspan(0,1,color='#3d8c70',alpha=.12)
    left.set(xlabel='Time in repeated record (s)',ylabel='Amplitude',ylim=(-1.2,1.2),title=f'{f0:g} Hz sine: '+('smooth joins' if row==0 else 'jumps at the joins'))
    x=np.sin(2*np.pi*f0*t)
    f=np.fft.rfftfreq(N,1/fs);a=abs(np.fft.rfft(x))/N;a[1:-1]*=2
    if row==0:
        assert np.isclose(a[2],1) and np.max(np.delete(a,2))<1e-12
    else: assert a[3]>.1 and a[4]>.05
    marker,stems,base=right.stem(f,a,linefmt='-',markerfmt='o',basefmt=' ')
    plt.setp(stems,color='#18556c');plt.setp(marker,color='#18556c',markersize=5)
    right.axvline(f0,color='#d57b37',ls='--',label=f'True tone: {f0:g} Hz')
    right.set(xlim=(-.3,10.3),ylim=(0,1.15),xlabel='Frequency (Hz)',ylabel='One-sided amplitude',title='FFT of original 1 s record · 1 Hz bins')
    right.legend(fontsize=9)
fig.suptitle('Figure 5. Repeating a finite sine record and its Fourier spectrum',fontsize=15)
fig.savefig(Path(__file__).resolve().parent/'assets'/'figure-05-periodic-extension-spectra.png',dpi=170,bbox_inches='tight')
print('Figure 5 saved; integer-bin amplitude and off-bin leakage verified.')
