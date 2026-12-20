"""Time curves and portrait crops for integer-rate landscape exports."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import subprocess as sp

from engine import media, plan, score, storage, speed_map
from engine.plan import number, require


def timing(curve, n, fps):
    duration = n/fps
    if curve == "steady":
        return [(i,1.0) for i in range(n)]
    if curve == "cinema":
        # Fit the 120/72 cut to the current source including frame rounding.
        length = max(1,round(n*72/120))
        result = []
        for i in range(length):
            source,velocity = speed_map.map_time(i*72/length)
            result.append((source*n/120,velocity*(n*72)/(120*length)))
        return result
    data = json.loads(Path(curve).read_text(encoding="utf-8-sig"))
    plan.keys(data,"seconds keys","curve")
    sec,keys = data["seconds"],data["keys"]
    require(number(sec, .05, 3600) and abs(round(sec*fps)-sec*fps)<1e-6,
            "曲线 seconds 必须能对应整数帧")
    require(isinstance(keys,list) and 0<len(keys)<=500, "需要 1～500 个变速点")
    for i, row in enumerate(keys):
        require(plan.vector(row,3) and number(row[1],.1,10),"每个变速点为 [输出秒数,目标速度,过渡半宽]")
        at,speed,width = row
        if i:
            require(0<width and at-width>=0 and at+width<=sec and at>keys[i-1][0],
                    f"第 {i+1} 个变速点超范围，检查顺序和过渡宽度")
        else:
            require(at==width==0,"初始变速点必须形如 [0,1,0]")
    end, _ = speed_map.map_time(sec,keys)
    require(abs(end-duration)<1e-5, f"速度曲线覆盖 {end:.6f} 秒，原片长 {duration:.6f} 秒")
    return [(s*fps,v) for s,v in (speed_map.map_time(i/fps,keys) for i in range(round(sec*fps)))]


def centers(rows, timeline, fps):
    """Evaluate the phone track on the source clock. Ease with a cubic per interval."""
    result = []
    j = 0
    for source,_ in timeline:
        t = source/fps
        while j<len(rows)-2 and t>rows[j+1][0]:
            j += 1
        a,x = rows[j]
        b,y = rows[j+1]
        u = min(1,max(0,(t-a)/(b-a)))
        result.append(x+(y-x)*u*u*(3-2*u))
    return result


def crop_box(w,h,cx):
    sw = round(h*9/16)
    require(sw<=w,"源视频过窄，请使用横版母片")
    return min(w-sw,max(0,round(w*cx-sw/2))),sw


def crop(raw,w,h,cx):
    x,sw = crop_box(w,h,cx)
    src = memoryview(raw)
    return b"".join(src[i:i+sw*3] for i in range(x*3,w*h*3,w*3))


class Optical:
    """Optional approximate forward/backward DIS interpolation of subframes."""
    def __init__(self,w,h):
        try:
            import cv2 as cv
            import numpy as np
        except ImportError as exc:
            raise ImportError("flow 需要 numpy 和 opencv-python。也可以改用 --motion nearest") from exc
        self.cv,self.np = cv,np
        self.w,self.h = w,h
        self.pw,self.ph = max(64,w//4),max(48,h//4)
        cv.setNumThreads(4)
        self.flow = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
        self.flow.setFinestScale(0)
        self.flow.setGradientDescentIterations(11)
        self.flow.setVariationalRefinementIterations(2)
        y,x = np.mgrid[0:h,0:w]
        self.grid = np.dstack((x,y)).astype(np.float32)

    def mix(self,a,b,t):
        cv,np = self.cv,self.np
        left,right = [np.frombuffer(x,np.uint8).reshape(self.h,self.w,3) for x in (a,b)]
        i,j = [cv.resize(cv.cvtColor(x,cv.COLOR_RGB2GRAY),(self.pw,self.ph),
                         interpolation=cv.INTER_AREA) for x in (left,right)]
        ab = self.flow.calc(i,j,None)
        ba = self.flow.calc(j,i,None)
        disagreement = np.minimum(1,np.sum((ab+ba)**2,axis=2)*.42)
        vector = cv.resize(ab*(1-t)-ba*t,(self.w,self.h))
        vector *= np.array([self.w/self.pw,self.h/self.ph],np.float32)
        def warp(img,dist):
            return cv.remap(img,self.grid+dist*vector,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        fused = cv.addWeighted(warp(left,-t),1-t,warp(right,1-t),t,0)
        edges = cv.resize(cv.GaussianBlur(disagreement,(5,5),.81),(self.w,self.h))*.78
        return cv.blendLinear(fused,left if t<.5 else right,1-edges,edges).tobytes()


def run(ff,source,dest,meta,args):
    n,fps = meta["frames"],int(meta["fps"])
    w,h = meta["width"],meta["height"]
    timeline = timing(args.curve,n,fps)
    require(all(x[0]<y[0] and x[1]>0 for x,y in zip(timeline,timeline[1:])),
            "曲线倒退或停止，请调整过渡范围")
    require(0<=timeline[0][0]<=timeline[-1][0]<n and timeline[-1][1]>0, "取样时间超出源视频")
    total = len(timeline)
    duration = total/fps
    phone = args.portrait
    if phone:
        project = plan.load(phone)
        require(abs(project["seconds"]-n/fps)<1e-5, "phone 时间必须覆盖原片（变速前）的完整时长")
        track = centers(project["phone"],timeline,fps)
        sw = crop_box(w,h,.5)[1]
        unit = max(1,round(min(w/16,h/9)))
        ow,oh = 2*round(9*unit/2),16*unit
    else:
        sw,ow,oh = w,w,h
        track = [.5]*total
    optical = Optical(w,h) if args.motion=="flow" else None
    music = args.music
    if music:
        require(music.is_file(), "所选配乐不存在")
    elif args.curve=="steady" and not args.silent and not args.score and meta["audio"]:
        music = source
    storage.bind(dest,dict(action="cut",source=storage.digest(source),fps=fps,portrait=bool(phone),
                           follow=track if phone else None,frames=total, engine=storage.digest(__file__),
                           motion=args.motion, timing=storage.digest(Path(speed_map.__file__)),
                           curve=args.curve if args.curve in ("steady","cinema") else storage.digest(args.curve),
                           audio=storage.digest(music) if music else storage.digest(Path(score.__file__)) if args.score else None))
    if args.score:
        music = dest/"score.wav"
        score.compose(music,duration)
    with (dest/"timeline.csv").open("w",encoding="utf-8",newline="") as f:
        csvout = csv.writer(f)
        csvout.writerow(["output_frame_0","output_s","source_s","source_frame_0","speed","center_x"])
        for i,((idx,speed),cx) in enumerate(zip(timeline,track)):
            csvout.writerow([i,*[f"{x:.6f}" for x in (i/fps,idx/fps,idx,speed,cx)]])
    target = dest/("portrait.mp4" if phone else "wide.mp4")
    temp = target.with_suffix(".part.mp4")
    raw_in = media.ff(ff)+["-threads","4","-i",str(source),"-map","0:v:0","-an","-fps_mode","passthrough",
                           "-pix_fmt","rgb24","-f","rawvideo","pipe:1"]
    raw_out = media.ff(ff)+["-f","rawvideo","-pix_fmt","rgb24","-s",f"{sw}x{h}", "-framerate",str(fps),
                            "-i","pipe:0"]
    if music:
        raw_out += ["-i",str(music),"-map","0:v:0","-map","1:a:0","-c:a","aac","-b:a","160k",
                    "-af",f"apad,atrim=end={duration},afade=t=out:st={max(0,duration-.32)}:d=0.32"]
    else:
        raw_out += ["-an"]
    raw_out += ["-vf",f"scale={ow}:{oh}:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1",
                "-t",str(duration)]+media.video_args(fps,17)+[str(temp)]
    dec = sp.Popen(raw_in,stdout=sp.PIPE,bufsize=w*h*6)
    enc = None
    try:
        enc = sp.Popen(raw_out,stdin=sp.PIPE,bufsize=sw*h*6)
        a = b = None
        index = -1
        for k,((pos,_),cx) in enumerate(zip(timeline,track)):
            while index<min(n-1,pos):
                a,b = b,dec.stdout.read(w*h*3)
                index += 1
                require(len(b)==w*h*3, f"读取源视频失败，第 {index+1} 帧")
            t = pos-index+1
            if a is None or t>=.978:
                frame = b
            elif t<=.022:
                frame = a
            elif optical:
                frame = optical.mix(a,b,t)
            else:
                frame = a if t<.5 else b
            enc.stdin.write(crop(frame,w,h,cx) if phone else frame)
            if k%300==0:
                print("CUT",k,"/",total,"source",index,flush=True)
        enc.stdin.close()
        while dec.stdout.read(1024*1024):
            pass
        require(dec.wait()==0 and enc.wait()==0,"FFmpeg 读写失败")
    finally:
        for child in (dec,enc):
            if child and child.poll() is None:
                child.kill()
                child.wait()
    result = media.inspect_video(ff,temp,total,fps,(ow,oh),bool(music))
    temp.replace(target)
    return target,result
