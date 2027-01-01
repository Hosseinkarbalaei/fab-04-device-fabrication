"""Original educational silent SOI / packaging motion. Geometry simplified; no operating recipe. Source links in docs/PROVENANCE.md."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,subprocess,numpy as np,sys
R=Path(__file__).resolve().parents[1];A=R/'assets';W,H,FPS=1280,720,24
C={'ink':'#173954','muted':'#4d687e','paper':'#fcfdff','line':'#bfd0de','blue':'#2669ae','teal':'#167d80','violet':'#6d489e','gold':'#a86a24','warm':'#d88c51','amber':'#f1c276','mint':'#c9e8e3','pale':'#e5ecf9','steel':'#8baec8','dark':'#31536b','white':'#fff','coral':'#a94937'}
fontp=A/'fonts/Vazirmatn.ttf';fonte=A/'fonts/BarlowCondensed-Bold.ttf'
fonts={}
def F(sz,fa=True,w=600):
 k=sz,fa,w
 if k not in fonts:
  f=ImageFont.truetype(str(fontp if fa else fonte),sz)
  if fa:
   try:f.set_variation_by_axes([w])
   except:pass
  fonts[k]=f
 return fonts[k]
def text(d,xy,s,size=26,fill=None,anchor='ra',fa=True,w=600):
 d.text(xy,s,font=F(size,fa,w),fill=fill or C['ink'],anchor=anchor,direction='rtl' if fa else 'ltr',language='fa' if fa else 'en')
def rr(d,b,r=13,fill='#fff',stroke=None,w=2):d.rounded_rectangle(tuple(round(x)for x in b),r,fill=fill,outline=stroke,width=w)
def line(d,a,b,c=None,w=3):d.line([tuple(a),tuple(b)],fill=c or C['ink'],width=w)
def poly(d,p,c,stroke=None,w=2):
 d.polygon(p,fill=c)
 if stroke:d.line(p+[p[0]],fill=stroke,width=w,joint='curve')
def ell(d,b,c,stroke=None,w=2):d.ellipse(tuple(round(x)for x in b),fill=c,outline=stroke,width=w)
def dot(d,x,y,r,c,stroke=None):ell(d,(x-r,y-r,x+r,y+r),c,stroke)
def arrow(d,a,b,c=C['blue'],w=4):
 line(d,a,b,c,w);v=math.atan2(b[1]-a[1],b[0]-a[0]);poly(d,[b,(b[0]-13*math.cos(v-.5),b[1]-13*math.sin(v-.5)),(b[0]-13*math.cos(v+.5),b[1]-13*math.sin(v+.5))],c)
def lerp(a,b,t):return a+(b-a)*t
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Original softly graded technical background. 
Y,X=np.mgrid[0:H,0:W];r=np.clip(np.hypot((X-1000)/1100,(Y-180)/800),0,1)
bg=np.empty((H,W,3),np.uint8)
for i,(a,b) in enumerate(zip((252,253,250),(227,241,237))):bg[:,:,i]=a+(b-a)*r
BASE=Image.fromarray(bg)
d=ImageDraw.Draw(BASE)
for xx in range(0,W,48):line(d,(xx,128),(xx,625),'#e3eeea',1)
for yy in range(128,625,48):line(d,(0,yy),(W,yy),'#e3eeea',1)

def wrap(d,s,sz,width):
 words=s.split();out=[];ln=''
 for word in words:
  t=(ln+' '+word).strip()
  if d.textlength(t,font=F(sz),direction='rtl',language='fa')>width and ln:out.append(ln);ln=word
  else:ln=t
 if ln:out.append(ln)
 return out
def base(stages,i,p,t,durs,series):
 im=BASE.copy();d=ImageDraw.Draw(im);title,en,bul,bottom,accent=stages[i]
 rr(d,(28,20,1252,117),18,'#fff',C['line'])
 rr(d,(45,36,139,100),10,accent);text(d,(92,68),f'{i+1:02}',35,'white','mm',False)
 text(d,(1222,28),title,38,C['ink'],w=780);text(d,(1220,88),en,24,accent,'ra',False)
 rr(d,(28,132,846,625),17,'#f9fcff',C['line']);rr(d,(860,132,1252,625),17,'#fff',C['line'])
 text(d,(1222,153),'منطق مهندسی',24,accent,w=780)
 yy=208
 for b in bul:
  rr(d,(1227,yy-1,1238,yy+64),5,accent)
  for ln in wrap(d,b,23,325):text(d,(1210,yy),ln,23,C['ink']);yy+=34
  yy+=27
 rr(d,(882,500,1234,609),11,'#edf3fb','#c0d0e1')
 y=516
 for ln in wrap(d,bottom,18,320):text(d,(1218,y),ln,18,C['muted']);y+=26
 n=len(durs);width=1214/n
 for j,dur in enumerate(durs):
  xx=32+j*width;rr(d,(xx,646,xx+width-8,655),4,'#d1dce8')
  if j<i:rr(d,(xx,646,xx+width-8,655),4,stages[j][-1])
  elif j==i and p>0:rr(d,(xx,646,xx+max(2,(width-8)*p),655),4,accent)
  text(d,(xx+8,669),str(j+1),18,accent,'la',False)
 text(d,(32,701),f'{t:04.1f} / {sum(durs):.0f}s',17,C['muted'],'ls',False)
 text(d,(1248,700),f'FAB ATLAS 04 • {series} • ORIGINAL MEMS MOTION',17,C['muted'],'rs',False)
 return im,d
# Original axonometric composition: top/front/right surfaces, never industrial scale.
SIL='#9eb7c9';DEV='#4a9d91';BOX='#ddaf5c';RES='#8d74b9';MET='#d5a84c';PKG='#547d9a';PCB='#448b79';EDGE='#3b6372'
def shade(hex,k):
 c=tuple(int(hex[i:i+2],16) for i in (1,3,5));return '#'+''.join(f'{min(255,int(x*k)):02x}' for x in c)
def ax(x,y,z,ox=437,oy=440,sc=1):
 return (ox+sc*(x-.65*y),oy+sc*(.28*x+.33*y-z))
def iso(d,x,y,z,w,l,h,c,ox=437,oy=440,sc=1,edge=EDGE):
 p=lambda a,b,e:ax(a,b,e,ox,oy,sc)
 a,b,c0,e=p(x,y,z),p(x+w,y,z),p(x+w,y+l,z),p(x,y+l,z)
 A,B,C0,E=p(x,y,z+h),p(x+w,y,z+h),p(x+w,y+l,z+h),p(x,y+l,z+h)
 poly(d,[e,c0,C0,E],shade(c,.83),edge,2);poly(d,[b,c0,C0,B],shade(c,.69),edge,2);poly(d,[A,B,C0,E],c,edge,2)
def outlined(d,x,y,z,w,l,c,ox=437,oy=440,sc=1,width=4):
 p=lambda a,b:ax(a,b,z,ox,oy,sc)
 d.line([p(x,y),p(x+w,y),p(x+w,y+l),p(x,y+l),p(x,y)],fill=c,width=width,joint='curve')
def chip_pattern(d,z,p=1,ox=437,oy=440,sc=1,color=DEV,thickness=18,resist=False,shift=0):
 # Both anchor islands and the movable central mass are grounded to BOX until release.
 boxes=[(-205,-104,36,208), (169,-104,36,208),(-169,-20,55,40),(114,-20,55,40),
        (-65+shift,-66,130,132)]
 # springs join central mass to outer anchors; fixed interdigitated electrode rails stay distinct.
 boxes.extend([(-115,-45,18,90),(97,-45,18,90),(-115,-45,50,12),(-115,33,50,12),(65,-45,50,12),(65,33,50,12)])
 boxes.extend([(-65+shift,-100,130,21),(-65+shift,79,130,21)])
 for j in range(5):
  xx=-54+j*25
  boxes.append((xx+shift,-78,10,18));boxes.append((xx+shift,60,10,19))
 for j in range(4):
  xx=-42+j*25
  boxes.append((xx,-123,9,36));boxes.append((xx,88,9,36))
 for b in sorted(boxes,key=lambda b:b[1]):iso(d,*b[:2],z,*b[2:],thickness,color,ox,oy,sc)
def legend(d,items,y=584):
 x=75
 for s,c in items:
  rr(d,(x,y,x+20,y+16),4,c,EDGE,1); text(d,(x+27,y+8),s,18,C['ink'],'lm',False);x+=128
def label(d,x,y,s,c=EDGE,a='mm',sz=21):
 rr(d,(x-105,y-17,x+105,y+17),7,'#ffffff',c,1);text(d,(x,y),s,sz,c,a,False)
def soi_stage(d,p,t,k):
 oxy=440;oy=443;sc=1.04
 # Use moving camera-like vertical explosion only in the first section.
 if k==0:
  oy=466;sc=.91;v=ease(p);sep=12+40*v
  iso(d,-235,-146,0,470,292,66,SIL,oxy,oy,sc)
  iso(d,-235,-146,66+sep,470,292,15,BOX,oxy,oy,sc)
  iso(d,-235,-146,81+2*sep,470,292,30,DEV,oxy,oy,sc)
  for z,s,c in [(30,'HANDLE',SIL),(66+sep+7,'BOX',BOX),(81+2*sep+16,'DEVICE',DEV)]:
   px,py=ax(235,120,z,oxy,oy,sc);x=727;y=py;line(d,(px,py),(x-58,y),EDGE,2);rr(d,(x-64,y-14,x+64,y+14),6,'#fff',c,2);text(d,(x,y),s,19,EDGE,'mm',False)
  legend(d,[('Handle',SIL),('BOX',BOX),('Device',DEV)])
  return
 iso(d,-235,-146,0,470,292,66,SIL,oxy,oy,sc)
 if k<4:iso(d,-235,-146,66,470,292,15,BOX,oxy,oy,sc)
 else:
  # BOX remains at anchor locations and fixed electrode supports, is removed only beneath moving structure.
  for x in (-235,169):iso(d,x,-146,66,66,292,15,BOX,oxy,oy,sc)
  for y in (-146,125):iso(d,-169,y,66,338,21,15,BOX,oxy,oy,sc)
  # actual void visible in center, not opaque replacement.
 if k==1:
  iso(d,-235,-146,81,470,292,29,DEV,oxy,oy,sc)
  iso(d,-235,-146,110,470,292,10+8*ease(p),RES,oxy,oy,sc)
  # symbolic mask above with transparent apertures, projected pattern.
  z=195-32*ease(p)
  for j in range(5):
   iso(d,-195+78*j,-100,z,35,200,8,'#6f8db2',oxy,oy,sc)
  for j in range(4):
   u=(-150+78*j);a=ax(u,-80,z-2,oxy,oy,sc);b=ax(u,-80,129,oxy,oy,sc)
   arrow(d,a,b,C['gold'],3)
  label(d,670,180,'PATTERN / MASK',C['blue'])
 elif k==2:
  iso(d,-235,-146,81,470,292,29,DEV,oxy,oy,sc)
  chip_pattern(d,110,ox=oxy,oy=oy,sc=sc,color=RES,thickness=10)
  label(d,656,180,'RESIST PATTERN',C['violet'])
 elif k==3:
  # Patterned device etch exposing buried oxide around structural silicon.
  chip_pattern(d,81,ox=oxy,oy=oy,sc=sc,color=DEV,thickness=29)
  if p<.8:chip_pattern(d,110,ox=oxy,oy=oy,sc=sc,color=RES,thickness=max(1,6*(1-ease(p/.8))))
  for j in range(4):
   a=ax(-145+j*95,-26,186,oxy,oy,sc);b=ax(-145+j*95,-26,81,oxy,oy,sc);arrow(d,a,b,C['gold'],3)
  label(d,655,180,'ETCH TO BOX',C['blue'])
 else:
  move=0 if k==4 else math.sin(t*2.2)*8
  chip_pattern(d,81,ox=oxy,oy=oy,sc=sc,color=DEV,thickness=29,shift=move)
  if k==4:
   for j in (-1,1):
    a=ax(j*213,-65,70,oxy,oy,sc);b=ax(j*(175-45*ease(p)),-65,70,oxy,oy,sc);arrow(d,a,b,C['coral'],4)
   label(d,678,180,'SELECTIVE RELEASE',C['coral'])
  else:
   x,y=ax(0,0,130,oxy,oy,sc);arrow(d,(x-58,y-42),(x+58,y-42),C['coral'],4);arrow(d,(x+58,y-42),(x-58,y-42),C['coral'],4)
   label(d,655,180,'MOTION CHECK',C['teal'])
 legend(d,[('Handle',SIL),('BOX',BOX),('Device',DEV),('Resist',RES)])
SOI=[
 ('معماری سه‌لایه SOI','SILICON ON INSULATOR',['سیلیکون فعال، هندسه سازه را تعریف می‌کند.','اکسید مدفون لایهٔ قربانی و تکیه‌گاه، قاب مکانیکی است.'],'ابعاد و فاصلهٔ انفجاری صرفاً برای تفکیک لایه‌هاست.',C['teal']),
 ('انتقال الگو به رزین','PHOTOLITHOGRAPHY',['ماسک مکان جرم، فنر، لنگر و جدایش الکتریکی را تعریف می‌کند.','رزین الگو را موقتاً روی سیلیکون فعال نگه می‌دارد.'],'شبیه‌سازی نوردهی، بدون پارامتر یا دستور فرایند.',C['blue']),
 ('ظهور الگوی حفاظتی','RESIST PATTERN',['قسمت‌های محافظت‌شده برای شکل سازه باقی می‌مانند.','ناحیه باز، مسیر برداشت انتخابی لایه فعال است.'],'طرح مقطع و نمای بالا شماتیک است، نه ماسک واقعی.',C['violet']),
 ('برداشت جهت‌دار سیلیکون','DEEP SILICON PATTERNING',['برداشت کنترل‌شدهٔ سیلیکون، جرم و فاصلهٔ الکترودها را جدا می‌کند.','اکسید مدفون می‌تواند توقف‌گاه هندسی باشد.'],'عمق، پروفیل و نسبت انتخاب‌گری تابع فرایند واقعی‌اند.',C['blue']),
 ('آزادسازی موضعی سازه','SACRIFICIAL RELEASE',['اکسید زیر بخش متحرک برداشته می‌شود؛ لنگرها باید باقی بمانند.','دسترسی گونه‌ها و جلوگیری از گیرکردن اهمیت دارد.'],'انتخاب شیمی و شرایط عملیاتی فقط در مرجع ایمنی و فرایند معتبر.',C['coral']),
 ('سازه معلق و آزمون','SUSPENDED STRUCTURE',['جرم متصل به فنر حرکت نسبی دارد؛ قاب و الکترود ثابت جدا هستند.','بازرسی و آزمون، آزادشدن واقعی و نبود تماس را بررسی می‌کند.'],'جابجایی نمایشی بزرگ شده؛ مدل هندسی بدون ادعای عملکرد.',C['teal'])
]
PACK=[
 ('جداسازی دای‌ها','WAFER SINGULATION',['شبکهٔ دای‌ها با مسیرهای جداسازی از هم تفکیک می‌شوند.','ذرات و تماس می‌توانند به سازه معلق آسیب بزنند.'],'ترتیب برش و آزادسازی تابع طراحی و حفاظت سازه است.',C['blue']),
 ('جای‌گذاری دای و اتصال','DIE ATTACH',['دای با روش مناسب روی بستر بسته قرار می‌گیرد.','تنش اتصال و تغییر دما می‌تواند بر پاسخ مکانیکی اثر بگذارد.'],'جای‌گذاری شماتیک، بدون مشخصه ماده یا تنظیم ابزار.',C['teal']),
 ('اتصال پد به پایه','WIRE BONDING',['پیوند الکتریکی بین پدهای تراشه و اتصال‌های بسته ایجاد می‌شود.','مسیر سیم از سازهٔ آزاد فاصله دارد.'],'سیم‌ها و مسیر ابزار نمادین‌اند؛ آزمایش اتصال ضروری است.',C['gold']),
 ('فضای حفاظت و درپوش','CAVITY PACKAGE',['درپوش، عضو متحرک را از تماس ناخواسته حفاظت می‌کند.','محیط داخل بسته ممکن است بر میرایی، تنش و رانش اثر بگذارد.'],'بسته خلأ یا آب‌بندی برای هر حسگر لازم نیست.',C['coral']),
 ('برد خوانش','PCB AND READOUT',['پایه‌ها، سیگنال خام را به مدار خوانش و تغذیه متصل می‌کنند.','خوانش و تبدیل دیجیتال با هندسه حسگر سازگار می‌شود.'],'برد مفهومی؛ نه مدار کاربرد صنعتی.',C['blue']),
 ('بازرسی، آزمون و کالیبراسیون','MEASUREMENT & QA',['پیوند، پیوستگی، حرکت آزاد و پاسخ مرجع باید جدا بررسی شوند.','نتیجه آزمون با قرارداد، شرایط، کمیت و عدم قطعیت گزارش می‌شود.'],'نمودار صرفاً نشانه آزمون کیفی؛ داده واقعی محسوب نمی‌شود.',C['teal'])
]
def wire_curve(d,a,b,c=MET,steps=50,p=1):
 pts=[]
 for t in np.linspace(0,min(1,p),steps):
  pts.append((lerp(a[0],b[0],t),lerp(a[1],b[1],t)-73*math.sin(math.pi*t)))
 if len(pts)>1:d.line(pts,fill=shade(c,.65),width=8)
 if len(pts)>1:d.line(pts,fill=c,width=5)
def pack_stage(d,p,t,k):
 ox,oy,sc=435,425,1.12
 if k==0:
  # wafer top view from a 3/4 camera; moving cut line / separated tile, no blade recipe.
  ell(d,(95,194,774,557),'#bdcfdf',EDGE,3);ell(d,(105,190,764,532),'#d3e6df',EDGE,3)
  for i in range(7):
   for j in range(5):
    x=168+i*76;y=228+j*56
    if ((x+30-437)/314)**2+((y+20-360)/153)**2<.78:
     rr(d,(x,y,x+59,y+43),3,DEV,EDGE,1);rr(d,(x+11,y+10,x+47,y+32),2,'#b9d8d1')
  x=236;y=205+311*ease(p);line(d,(x,205),(x,y),C['coral'],5);ell(d,(x-22,y-23,x+22,y+23),'#8aa2b4',EDGE,2)
  label(d,668,171,'DICING STREET',C['coral'])
  return
 if k>=4:
  iso(d,-248,-153,0,496,306,21,PCB,ox,oy,sc);iso(d,-125,-80,21,250,160,28,PKG,ox,oy,sc)
  for side in [-1,1]:
   for j in range(6):
    x=-112+45*j;y=side*106;iso(d,x,y-8,22,24,16,6,MET,ox,oy,sc)
    a=ax(x+12,side*125,27,ox,oy,sc);b=ax(x+12,side*145,27,ox,oy,sc);line(d,a,b,MET,3)
  iso(d,-100,-64,49,200,128,26,'#7b9ca9',ox,oy,sc)
  outlined(d,-103,-67,76,206,134,C['gold'],ox,oy,sc,3)
  for x,y in [(-210,-98),(150,-98),(-220,80),(152,82)]:iso(d,x,y,21,45,38,12,'#6f8db5',ox,oy,sc)
  if k==4:
   label(d,670,177,'READOUT PCB',C['blue'])
  else:
   rr(d,(76,170,318,313),12,'#fff',C['teal'],2);text(d,(197,188),'TEST',25,C['teal'],'mm',False)
   pts=[(95+j*3.3,257-31*math.sin(j*.13+t*3)) for j in range(62)]
   d.line(pts,fill=C['teal'],width=4);text(d,(197,290),'Conceptual signal',18,C['ink'],'mm',False)
   label(d,667,177,'CHECK / CALIBRATE',C['teal'])
  return
 iso(d,-230,-140,0,460,280,31,PKG,ox,oy,sc)
 iso(d,-201,-114,31,402,228,12,'#bfd2d8',ox,oy,sc)
 for side in (-1,1):
  for i in range(5):iso(d,-164+i*78,side*111-10,42,41,20,5,MET,ox,oy,sc)
 z=48+(80*(1-ease(p)) if k==1 else 0)
 iso(d,-109,-74,z,218,148,26,DEV,ox,oy,sc)
 outlined(d,-70,-45,z+27,140,90,C['blue'],ox,oy,sc,2)
 for i in range(5):iso(d,-91+i*38,48,z+26,15,15,3,MET,ox,oy,sc)
 if k==1:
  arrow(d,(432,180),(432,260),C['teal'],4);label(d,670,178,'DIE ATTACH',C['teal'])
 else:
  for i in range(5):
   a=ax(-84+i*38,55,77,ox,oy,sc);b=ax(-144+i*78,111,48,ox,oy,sc)
   wire_curve(d,a,b,p=1 if k>2 else min(1,max(0,p*6-i)))
  if k==2:label(d,670,178,'WIRE CONNECTION',C['gold'])
  else:
   q=150-39*ease(p)
   # translucent cap outline, inspection cutaway exposes wire and die.
   iso(d,-210,-120,q,420,240,10,'#a1b8c9',ox,oy,sc)
   for x,y in [(-210,-120),(210,-120),(-210,120),(210,120)]:
    a=ax(x,y,43,ox,oy,sc);b=ax(x,y,q,ox,oy,sc);line(d,a,b,EDGE,3)
   label(d,671,177,'PROTECTIVE CAP',C['coral'])
def render(stages,durs,kind,t):
 t=min(t,sum(durs)-1e-6);q=t;i=0
 while i<len(durs)-1 and q>=durs[i]:q-=durs[i];i+=1
 p=q/durs[i];im,d=base(stages,i,p,t,durs,kind)
 (soi_stage if kind=='SOI PROCESS' else pack_stage)(d,p,t,i)
 return im
def main():
 for name,stages,durs,kind in [('soi-mems-process',SOI,[7]*6,'SOI PROCESS'),('mems-packaging',PACK,[6,6,7,7,6,6],'PACKAGING')]:
  out=A/(name+'.webm');poster=A/(name+'-poster.jpg');render(stages,durs,kind,durs[0]*.65).save(poster,quality=94)
  if '--preview' in sys.argv:
   q=0
   for i,dur in enumerate(durs):render(stages,durs,kind,q+dur*.72).save(R/'python'/(name+'-preview-'+str(i+1)+'.jpg'),quality=90);q+=dur
   continue
  if '--soi-only' in sys.argv and kind!='SOI PROCESS':continue
  if '--pack-only' in sys.argv and kind!='PACKAGING':continue
  proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libvpx-vp9','-pix_fmt','yuv420p','-crf','26','-b:v','0','-deadline','good','-cpu-used','5','-row-mt','1',str(out)],stdin=subprocess.PIPE)
  for j in range(sum(durs)*FPS):
   proc.stdin.write(render(stages,durs,kind,j/FPS).tobytes())
   if j%144==0:print(name,j,flush=True)
  proc.stdin.close();assert proc.wait()==0;print('complete',name,out.stat().st_size,flush=True)
if __name__=='__main__':main()
