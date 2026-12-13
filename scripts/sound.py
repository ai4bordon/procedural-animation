"""Синтез музыки с огибающими и акцентами по времени события."""
import wave
import numpy as np


def synth(path, seconds, seed, accents):
    rate = 48000
    if any(not 0 <= v < 1 for v in accents):
        raise ValueError("Привязки звука задаются долями от 0 до 1 без правой границы")
    rng = np.random.default_rng(seed)
    with wave.open(str(path), "wb") as out:
        out.setparams((2,2,rate,0,"NONE",""))
        total = round(seconds*rate)
        # Одна секунда за проход ограничивает расход памяти при длинном выпуске.
        for lo in range(0,total,rate):
            t = np.arange(lo,min(lo+rate,total))/rate
            step = max(.15, min(.48,seconds/12))
            index = np.floor(t/step).astype(int)
            q = t-index*step
            f = np.array([392,493.88,587.33,783.99,659.26,587.33,493.88,293.66])[index%8]
            phase = 2*np.pi*f*q
            envelope = np.minimum(q*95,1)*np.exp(-q*5)*np.clip((step-q)*45,0,1)
            score = (.16*np.sin(phase)+.04*np.sin(2.005*phase))*envelope
            score += .056*np.sin(2*np.pi*98*t)+.048*np.sin(2*np.pi*146.83*t)
            for accent in accents:
                u = np.maximum(0,t-seconds*accent)
                tone = np.sin(2*np.pi*(74*u+10*(1-np.exp(-u*9))))
                score += (.37*tone+.017*rng.standard_normal(len(t)))*np.minimum(170*u,1)*np.exp(-u*7)
            score *= np.clip(t*12,0,1)*np.clip((seconds-t)*6,0,1)
            pan = np.sin(2.2*t)*.15
            stereo = np.column_stack((score*(1+pan),score*(1-pan)))
            out.writeframesraw((np.tanh(1.25*stereo)*31000).astype("<i2").tobytes())
