"""Original four-bar felt keys and glass motif, 80 BPM. No external audio."""
from array import array
from functools import lru_cache
from math import exp, pi, sin, tanh
import sys
import wave

HZ = 24000
BEAT = .75


@lru_cache(maxsize=56)
def voice(note, kind):
    rad = 2*pi*440*2**((note-69)/12)/HZ
    buf = array('f')
    for i in range(HZ*(4 if kind == "pad" else 3)):
        t = i/HZ
        p = i*rad
        if kind == "pad":
            amp = (1-exp(-3.2*t))*exp(-.36*t)*min(1,4-t)
            value = (sin(p)+.58*sin(p*1.003)+.20*sin(2*p))*.57
        else:
            amp = (1-exp(-120*t))*exp(-1.57*t)*min(1,(3-t)*4)
            value = sin(p)+(.39*sin(2.001*p)+.18*sin(3.007*p)+.06*sin(5.02*p))*exp(-2*t)
        buf.append(amp*value)
    return buf


def compose(path, duration):
    """A clearly marked optional demo cue. Fade at the requested end time."""
    chord = [(38,57,61,66), (45,57,61,64), (40,56,59,66), (42,57,61,64)]
    tune = [(0,76), (1.5,73), (2.5,69), (3,71), (4,73), (5,76), (6.5,81),
            (7,80), (8,76), (9.5,71), (10,68), (11.5,71), (12,73), (13,69)]
    # Synthesise once. Keep a tail across each loop boundary.
    total = HZ*16
    pair = [array('f',[0])*total for _ in range(2)]

    def play(beat, note, gain, pan, kind="key"):
        index = round(beat*BEAT*HZ)
        a, b = gain*(1-pan), gain*(1+pan)
        for i,s in enumerate(voice(note,kind),index):
            if i >= total:
                break
            pair[0][i] += s*a
            pair[1][i] += s*b

    for i, notes in enumerate(chord):
        for j,n in enumerate(notes):
            play(4*i+.025*j,n,.207 if j==0 else .086,(j-1.5)*.141,"pad")
        for j in range(8):
            play(4*i+j*.5,notes[(0,1,2,3,1,2,3,2)[j]],.093 if j else .15,
                 .22*(-1)**j)
    for i,(beat,n) in enumerate(tune):
        play(beat,n,.181,.135*(-1)**i)
        play(beat+.76,n,.044,.47*(-1)**(i+1))
    n = round(HZ*duration)
    with wave.open(str(path),"wb") as out:
        out.setparams((2,2,HZ,n,"NONE","NONE"))
        for pos in range(0,n,HZ):
            raw = array('h')
            for j in range(pos,min(n,pos+HZ)):
                t = j%(12*HZ)
                fade = min(1, j/(.14*HZ), (n-j)/(.95*HZ))
                for buf in pair:
                    tail = buf[t+12*HZ] if j>=12*HZ and t<4*HZ else 0
                    raw.append(round(31000*fade*tanh((buf[t]+tail)*1.35)))
            if sys.byteorder != 'little':
                raw.byteswap()
            out.writeframesraw(raw.tobytes())
