"""Музыка и звуковые события для готовых и пользовательских сцен."""
import wave
import numpy as np

rate = 48000
pi = np.pi
sn,exp = np.sin,np.exp


def events_for(preset):
    if preset == "dragon":
        return [["drops", .01, .72],["impact", .207, .51],["impact", .376,.61],
                ["roar",.411,.64],["air",.48,.64],["impact",.575,.32]] + [
                ["wing",(.62+j*.084),gain] for j,gain in enumerate([1,.78,.61,.47,.32])]
    if preset == "lotus":
        return [["drops",.015,.72],["bell",.223,.6],["air",.38,.55],["air",.53,.4],
                ["impact",.61,.27],["bell",.667,.86],["bell",.785,.7]]
    return [["air",.14,.32],["bell",.32,.45],["impact",.68,.4],["bell",.77,.48]]


def compose(path, seconds, config):
    if seconds>120:
        raise ValueError("Кинематографическая дорожка рассчитана на эпизоды до 120 с. Выберите synth или файл.")
    N = round(seconds*rate)
    out = np.zeros((N,2))
    rng = np.random.default_rng(config.get("seed",83))
    def ticks(d):
        return np.arange(max(2,round(d*rate)))/rate
    def band(x,lo,hi):
        hz=np.fft.rfftfreq(len(x),1/rate)
        gain=1/np.sqrt(1+(lo/np.maximum(hz,.01))**6+(hz/hi)**6)
        gain[0]=0
        return np.fft.irfft(np.fft.rfft(x)*gain,n=len(x))
    def wind(q,lo,hi):
        x=band(rng.normal(size=len(q)),lo,hi)
        return x/max(1e-6,np.std(x))
    def drop(x,t,gain,pan=0):
        p=round(rate*t)
        s=x[:max(0,N-p)]*gain
        out[p:p+len(s),0]+=s*np.sqrt((1-pan)*.5)
        out[p:p+len(s),1]+=s*np.sqrt((1+pan)*.5)

    def sweep(t,d,gain,a,b,pan=0,skew=1):
        q=ticks(d)
        amp=sn(pi*q/d)**2
        drop((wind(q,a,b)*.57+wind(q,61,213)*.43)*amp**skew,t,gain,pan)
    def chime(t,f,v,pan=0,d=2):
        q=ticks(d)
        x=np.zeros_like(q)
        for m,a,h in ((1,.9,2.2),(2.008,.29,3.7),(2.687,.146,5),(3.991,.099,9),(5.37,.064,8)):
            x+=a*sn(2*pi*q*f*m)*exp(-h*q/d*2)
        drop(x*np.minimum(1,200*q)*np.minimum(1,10*(d-q)),t,v,pan)
    def impact(t,gain,f=46):
        q=ticks(2.1)
        x=2*pi*(f*q+2.7*(1-exp(-q*28))+3*(1-exp(-q*6)))
        drop((sn(x)+.38*sn(x*1.51)*exp(-q*1.7)+.10*wind(q,80,2200)*exp(-q*14))*exp(-q*3.6)*np.minimum(1,170*q),t,gain)
        sweep(t,.47,.11*gain,120,610)
    def orchestra(t,d,notes,gain,attack):
        q=ticks(d)
        env=np.minimum(1,q/attack)**1.35*np.minimum(1,(d-q)/min(1.45,d*.49))**1.55
        for j,f in enumerate(notes):
            for c in [-1,1]:
                wob=.38*sn(q*3.25+j)+.089*sn(29*q+j*1.8)
                ph=2*pi*f*(1+c*.0011)*q+wob+rng.random()*6
                x=sn(ph)+.29*sn(2*ph)+.145*sn(3*ph)+.06*sn(5*ph)+.025*sn(7*ph)
                drop(x*env*(1+.11*sn(q*3.1+c+j)),t,gain/(1+j*.15),c*.58)
    def voice(t,d,f,gain):
        q=ticks(d)
        env=np.maximum(0,sn(pi*q/d))**1.5
        for mul,pan in ((.997,-.6),(1.003,.63)):
            phase=2*pi*q*f*mul+.156*sn(28*q)+.43*sn(2.5*q)
            val=sn(phase)+.51*sn(2*phase+.09)+.26*sn(phase*3)+.097*sn(phase*4)+.14*sn(phase*5)
            drop(val*env,t,gain,pan)

    if config.get("music", True):
        for a,d,chord in [(0,.4,[36.71,73.42,110,146.83,220]),(.22,.3,[58.27,87.31,146.83]),
                (.4,.31,[65.406,98,146.83,196,246.94]),(.63,.37,[73.42,110,146.83,220,293.66,369.99])]:
            orchestra(a*seconds,d*seconds,chord,.069,.23*d*seconds)
        for j,freq in enumerate([220,293.66,329.63,440,369.99]):
            voice(j*.19*seconds,.24*seconds,freq,.047)
            chime((j*.19+.046)*seconds,freq*2,.085,rng.uniform(-.6,.6),min(seconds*.4,2))

    for name, pos, gain in config.get("events",events_for(config.get("preset"))):
        if not 0<=pos<1 or not 0<=gain<=2:
            raise ValueError("Нужна позиция в пределах [0,1) и уровень от 0 до 2")
        t=pos*seconds
        if name=="impact":
            impact(t,.66*gain)
        elif name=="air":
            sweep(t,min(1.44,.14*seconds),.2*gain,90,2250)
        elif name=="bell":
            chime(t,880,gain*.13)
            chime(t+.06,1174.66,gain*.12,.45)
        elif name=="wing":
            impact(t+.017*seconds,.61*gain)
            sweep(t,.055*seconds,.21*gain,53,465,-.47)
            sweep(t+.007*seconds,.05*seconds,.18*gain,68,591,.63)
            sweep(t+.052*seconds,.034*seconds,.097*gain,130,1330,-.12)
        elif name=="drops":
            for _ in range(min(400,max(18,round(seconds*22)))):
                q=ticks(.24)
                f=rng.choice([440,587.33,659.26,880,1174.66,1760])*rng.uniform(.95,1.05)
                ph=2*pi*f*(q-.004*(1-exp(-q*80)))
                tap=(sn(ph)+.34*sn(ph*2.05))*exp(-q*36)*np.minimum(1,480*q)
                drop(tap,t+rng.uniform(0,.35*seconds),gain*rng.uniform(.01,.062),rng.uniform(-1,1))
        elif name=="roar":
            d=min(2.6,seconds*.108)
            q=ticks(d)
            freq=48+22*sn(pi*q/d)+2*sn(87*q)+1.5*sn(231*q)
            phase=2*pi*np.cumsum(freq)/rate
            rough=np.tanh(2.6*sn(phase)+sn(2.13*phase)+.43*wind(q,54,910))
            roar=.37*rough+.44*band(rough,185,378)+.63*band(rough,427,812)+.105*wind(q,330,1120)
            drop(roar*np.maximum(0,sn(pi*q/d))**1.52,t,gain,.17)
        else:
            raise ValueError("Неизвестный эффект " + str(name))

    for ms,gain in [(87,.19),(136,.14),(234,.09)]:
        offset=int(ms*rate/1000)
        if offset<N:
            out[offset:]+=out[:-offset,::-1]*gain
    fade=np.minimum(1,np.arange(N)/(.08*rate))*np.minimum(1,np.arange(N,0,-1)/(.24*rate))
    out=fade[:,None]*np.tanh(out*1.65)
    out*=.89/max(.01,np.max(np.abs(out)))
    with wave.open(str(path),"wb") as stream:
        stream.setparams((2,2,rate,0,"NONE",""))
        stream.writeframes((out*32767).astype("<i2").tobytes())
