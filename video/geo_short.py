#!/usr/bin/env python3
"""Render an original, open-source GeoVerse vertical Short with Pillow + FFmpeg."""
from PIL import Image, ImageDraw, ImageFont
import math, os, subprocess, wave

W, H, FPS, SECONDS = 540, 960, 24, 32
OUT = "dist/geoverse_satellite_3d_short.mp4"
FRAMES = "dist/frames"
os.makedirs(FRAMES, exist_ok=True)
os.makedirs("dist", exist_ok=True)

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
    ]
    for p in candidates:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_TITLE, F_BODY, F_SMALL = font(39, True), font(23, True), font(16)
BG=(7,15,32); CYAN=(61,214,220); WHITE=(242,247,255); MUTED=(153,177,204); GOLD=(255,190,92)

def wrapped(draw, text, f, maxw):
    words=text.split(); lines=[]; line=""
    for word in words:
        test=(line+" "+word).strip()
        if draw.textbbox((0,0),test,font=f)[2] <= maxw: line=test
        else:
            if line: lines.append(line)
            line=word
    if line: lines.append(line)
    return lines

def render(i):
    t=i/FPS
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    # Subtle technical grid
    for x in range(0,W,45): d.line((x,0,x,H),fill=(14,29,51),width=1)
    for y in range(0,H,45): d.line((0,y,W,y),fill=(14,29,51),width=1)
    # Header
    d.text((34,30),"GEOVERSE  /  EARTH SYSTEMS",font=F_SMALL,fill=CYAN)
    d.line((34,62,W-34,62),fill=(35,65,91),width=2)

    scene=min(3,int(t/8))
    titles=["FROM ORBIT TO EARTH","PIXELS CAPTURE THE SURFACE","ELEVATION ADDS DEPTH","A DIGITAL 3D WORLD"]
    subtitles=[
        "How does a flat image become 3D?",
        "Satellites record reflected light.",
        "Elevation data reveals the terrain.",
        "GIS combines layers into one model."
    ]
    title=titles[scene]
    d.text((34,92),title,font=F_TITLE,fill=WHITE)
    for j,line in enumerate(wrapped(d,subtitles[scene],F_BODY,W-68)):
        d.text((36,151+j*31),line,font=F_BODY,fill=MUTED)

    cx,cy=270,505
    if scene==0:
        # Earth globe with orbit and satellite
        r=178
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(17,72,104),outline=CYAN,width=4)
        for k in range(5):
            yy=cy-120+k*58
            d.arc((cx-155,yy-35,cx+155,yy+35),0,180,fill=(48,139,145),width=3)
        # abstract continents
        d.polygon([(cx-100,cy-70),(cx-45,cy-120),(cx+5,cy-95),(cx+28,cy-35),(cx-20,cy+5),(cx-75,cy-5)],fill=(57,137,103))
        d.polygon([(cx+45,cy+25),(cx+120,cy+5),(cx+145,cy+75),(cx+88,cy+132),(cx+40,cy+90)],fill=(57,137,103))
        d.arc((cx-230,cy-225,cx+230,cy+225),195,340,fill=GOLD,width=3)
        sx=cx+int(205*math.cos(t*1.1)); sy=cy+int(205*math.sin(t*1.1))
        d.rectangle((sx-18,sy-10,sx+18,sy+10),fill=GOLD)
        d.line((sx-42,sy,sx-18,sy),fill=CYAN,width=5); d.line((sx+18,sy,sx+42,sy),fill=CYAN,width=5)
        d.text((55,760),"SATELLITE OBSERVATION",font=F_BODY,fill=CYAN)
    elif scene==1:
        # Satellite image tile
        x0,y0,x1,y1=70,320,470,700
        d.rounded_rectangle((x0,y0,x1,y1),radius=18,fill=(19,54,64),outline=CYAN,width=3)
        for y in range(y0+12,y1-10,18):
            for x in range(x0+12,x1-10,18):
                v=int((math.sin(x*.045)+math.cos(y*.037)+2)*28)
                col=(20+v//3,70+v,54+v//2)
                d.rectangle((x,y,x+15,y+15),fill=col)
        # river / roads
        pts=[(95,580),(160,535),(205,555),(270,465),(330,440),(435,350)]
        d.line(pts,fill=(94,190,214),width=9)
        d.line([(100,370),(170,420),(240,390),(315,510),(430,600)],fill=(215,187,120),width=5)
        d.text((100,735),"SPECTRAL + SPATIAL DATA",font=F_BODY,fill=CYAN)
    elif scene==2:
        # Layered terrain contour/isometric relief
        for k in range(10):
            y=370+k*26
            points=[]
            for x in range(35,510,8):
                yy=y+int(55*math.sin(x*.018+k*.38)+22*math.sin(x*.041-k*.22))
                points.append((x,yy))
            d.line(points,fill=(40+2*k,125+7*k,133+5*k),width=3)
        # mountain peaks
        d.polygon([(95,590),(190,370),(265,560)],fill=(47,121,112),outline=CYAN)
        d.polygon([(215,600),(345,335),(475,600)],fill=(57,139,120),outline=CYAN)
        d.polygon([(315,396),(345,335),(377,405)],fill=(225,236,230))
        d.text((90,735),"DEM  /  DIGITAL ELEVATION MODEL",font=F_BODY,fill=CYAN)
    else:
        # City blocks with 3D extrusions
        for row in range(4):
            for col in range(5):
                x=82+col*78+row*18; y=390+row*64-col*12
                h=35+((row*7+col*11)%5)*18
                d.polygon([(x,y),(x+40,y-17),(x+40,y+h-17),(x,y+h)],fill=(25,103,127),outline=CYAN)
                d.polygon([(x,y),(x+20,y+12),(x+60,y-5),(x+40,y-17)],fill=(56,154,165),outline=CYAN)
                d.polygon([(x+40,y-17),(x+60,y-5),(x+60,y+h-5),(x+40,y+h-17)],fill=(17,70,94),outline=CYAN)
        d.text((90,735),"GIS  /  LAYERS BECOME A 3D MODEL",font=F_BODY,fill=CYAN)

    # Timeline/progress
    d.line((34,825,W-34,825),fill=(42,65,88),width=4)
    d.line((34,825,34+int((W-68)*(t/SECONDS)),825),fill=CYAN,width=4)
    footer="FOLLOW GEOVERSE  •  MAPS / GIS / EARTH"
    d.text((34,866),footer,font=F_SMALL,fill=WHITE)
    d.text((34,910),"EDUCATIONAL VISUALIZATION  |  NOT A REAL SATELLITE SCENE",font=font(11),fill=(113,137,161))
    im.save(f"{FRAMES}/frame_{i:04d}.png",quality=92)

for i in range(FPS*SECONDS):
    render(i)

narration = (
"How does a flat satellite image become a three dimensional world? "
"First, satellites capture reflected light from Earth's surface. "
"Next, elevation data adds mountains, valleys, and the shape of the land. "
"Then, building and road data add the details of our cities. "
"Geographic information systems combine these layers into a digital model you can explore. "
"That is how we turn pixels into a three dimensional Earth. Follow GeoVerse for more."
)
with open("dist/narration.txt","w",encoding="utf-8") as f: f.write(narration)
subprocess.run(["espeak-ng","-v","en-us","-s","148","-a","165","-w","dist/narration.wav",narration],check=True)
subprocess.run([
    "ffmpeg","-y","-framerate",str(FPS),"-i",f"{FRAMES}/frame_%04d.png",
    "-i","dist/narration.wav","-vf","scale=1080:1920:flags=lanczos,format=yuv420p",
    "-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","160k",
    "-shortest","-movflags","+faststart",OUT
],check=True)
subprocess.run(["ffmpeg","-y","-i",OUT,"-vf","thumbnail,scale=720:1280","-frames:v","1","dist/thumbnail.jpg"],check=True)
print(f"Rendered: {OUT}")
