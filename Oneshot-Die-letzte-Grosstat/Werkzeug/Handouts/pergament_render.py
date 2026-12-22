from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
random.seed(11)
img = Image.open('bg1.png').convert('RGB')
W,H = img.size
font = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf', 74)
ink = (58,34,14)
paras = [
 "Es ist vollbracht. #7 gefunden, genau dort, wo die alten Tafeln es #3. Es liegt #10, niemand außer uns weiß davon.",
 "#11",
 "Es ist in Valdoren. Frag in #4 nach dem Mann mit dem #6. Er bringt dich hin.",
 "Sag dem Gehörnten, er soll Nordgar halten, so lange es geht. Jeder Tag, den #10, ist Zeit, die #4",
 "Wenn es erwacht, wird kein Thron mehr #3",
]
left, right, top = 270, W-250, 300
line_h = 108; para_gap = 46
txt = Image.new('RGBA',(W,H),(0,0,0,0)); d = ImageDraw.Draw(txt)
halo = Image.new('RGBA',(W,H),(0,0,0,0)); hd = ImageDraw.Draw(halo)
core = Image.new('RGBA',(W,H),(0,0,0,0)); cd = ImageDraw.Draw(core)
def ragged(cx,cy,rx,ry,jit,n=22):
    pts=[]
    for i in range(n):
        a=2*math.pi*i/n
        r1=rx*(1+random.uniform(-jit,jit)); r2=ry*(1+random.uniform(-jit,jit))
        pts.append((cx+r1*math.cos(a), cy+r2*math.sin(a)))
    return pts
def blob(x0,y,width):
    h=70; cx=x0+width/2; cy=y+h/2
    hd.polygon(ragged(cx,cy,width/2+26,h/2+22,.22), fill=(120,75,30,150))   # Schmauch
    hd.polygon(ragged(cx,cy,width/2+8,h/2+6,.25), fill=(70,38,12,220))      # verkohlt
    cd.polygon(ragged(cx,cy,width/2-10,h/2-12,.35,16), fill=(22,10,4,255))  # Loch
    # ein paar Glutpunkte am Rand
    for _ in range(6):
        a=random.uniform(0,2*math.pi); px=cx+(width/2+4)*math.cos(a); py=cy+(h/2+2)*math.sin(a)
        hd.ellipse((px-3,py-3,px+3,py+3), fill=(150,70,20,200))
y = top
space = d.textlength(' ', font=font)
for para in paras:
    x = left
    for w in para.split(' '):
        if w.startswith('#'):
            units = int(w[1:].rstrip('.,')); width = units*40
            if x+width > right+150: y += line_h; x = left
            print('blob',x,y,width); blob(x, y-2, width); x += width + space
            if w[-1] in ',.':
                d.text((x-space+6, y), w[-1], font=font, fill=ink); x += space
            continue
        tw = d.textlength(w, font=font)
        if x+tw > right: y += line_h; x = left
        d.text((x, y+random.uniform(-2.5,2.5)), w, font=font, fill=ink)
        x += tw + space
    y += line_h + para_gap
# Unterer Teil fehlt: abgerissene, verkohlte Kante, darunter nur Tisch
by = y + 40
edge=[(0,by+random.randint(-10,10))]
xx=0
while xx<W:
    xx+=random.randint(40,140); edge.append((min(xx,W), by+random.randint(-70,70)))
edge.append((W,by)); 
tear = Image.new('L',(W,H),0); ImageDraw.Draw(tear).polygon(edge+[(W,H),(0,H)], fill=255)
tear = tear.filter(ImageFilter.GaussianBlur(1.2))
strip = img.crop((0,0,W,140))
table = Image.new('RGB',(W,H))
yy=0
while yy<H:
    table.paste(strip.transpose(Image.FLIP_TOP_BOTTOM) if (yy//140)%2 else strip,(0,yy)); yy+=140
table = table.filter(ImageFilter.GaussianBlur(1)).point(lambda v:int(v*0.72))
img = Image.composite(table, img, tear)
# verkohlter Saum entlang der Kante
sd = ImageDraw.Draw(halo)
inner=[(x_,y_) for x_,y_ in edge if 200<=x_<=W-200]
sd.line(inner, fill=(20,9,3,255), width=26)
sd.line([(x_,y_-18) for x_,y_ in inner], fill=(80,42,14,200), width=34)
sd.line([(x_,y_-40) for x_,y_ in inner], fill=(130,80,30,120), width=40)
txt = txt.filter(ImageFilter.GaussianBlur(0.7))
halo = halo.filter(ImageFilter.GaussianBlur(9))
core = core.filter(ImageFilter.GaussianBlur(2))
out = img.copy()
out.paste(txt,(0,0),txt); out.paste(halo,(0,0),halo); out.paste(core,(0,0),core)
out = out.crop((0,0,W,min(H,by+300)))
out.save('pergament.png')
out.resize((out.width//2,out.height//2)).save('preview.jpg', quality=85)
print('ok', y)
