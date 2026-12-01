import base64, io, math, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
ROOT=Path(__file__).parent
NAVY='#071d38'; CYAN='#00d7e4'; WHITE='#ffffff'
SIZES={'weekly_match':(1080,1920),'news':(1080,1350),'testimonial':(1080,1920),'trivia':(1080,1350),'big_match':(1080,1350),'destination':(1080,1920)}
REQUIRED={'weekly_match':['background','home_crest','away_crest','home_he','away_he','date_he','time_il','venue_he'],'news':['background','headline','subheadline'],'testimonial':['background','customer_photo','exact_testimonial','customer_name','match_name'],'trivia':['background','headline','verified_explanation'],'big_match':['background','home_crest','away_crest','league_emblem','home_he','away_he','date_he','time_il','venue_he','stadium_photo'],'destination':['background','city_he','stadium_photo','fan_photo','food_photo']}
FONT=os.getenv('TICKIT_FONT','/usr/share/fonts/truetype/noto/NotoSansHebrew-Bold.ttf')
Image.MAX_IMAGE_PIXELS=32_000_000
LOGO=Image.open(ROOT/'assets/logo-white.png').convert('RGBA')

def asset(p,key):
    v=p.get(key)
    if not isinstance(v,str):raise ValueError('Missing image: '+key)
    if v.startswith('data:'):v=v.split(',',1)[1]
    raw=base64.b64decode(v,validate=True)
    if len(raw)>12_000_000:raise ValueError('Image too large: '+key)
    with Image.open(io.BytesIO(raw)) as im:
        im.load();return ImageOps.exif_transpose(im).convert('RGBA')
def cover(im,size):return ImageOps.fit(im,size,Image.Resampling.LANCZOS)
def layer(canvas,im,box,fit='cover',radius=0):
    x,y,w,h=map(int,box)
    if fit=='contain':
        a=im.copy();a.thumbnail((w,h),Image.Resampling.LANCZOS);canvas.alpha_composite(a,(x+(w-a.width)//2,y+(h-a.height)//2));return
    a=cover(im,(w,h))
    if radius:
        m=Image.new('L',(w,h));ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),radius,fill=255);a.putalpha(m)
    canvas.alpha_composite(a,(x,y))
def logo(c,y,w=215):layer(c,LOGO,((c.width-w)//2,y,w,105),'contain')
def shade(c,y0,y1,color=(4,18,41),alpha=225):
    w,h=c.size;im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
    for y in range(max(0,y0),h):
        a=int(alpha*min(1,max(0,(y-y0)/max(1,y1-y0))));d.line((0,y,w,y),fill=(*color,a))
    c.alpha_composite(im)
def text(c,value,box,size=58,color=WHITE,lines=1,align='center'):
    x,y,w,h=map(int,box);value=str(value).strip();d=ImageDraw.Draw(c)
    if not value:return
    def width(s,f):return d.textlength(s,font=f,direction='rtl')
    for s in range(size,21,-2):
        f=ImageFont.truetype(FONT,s); rows=[];cur=''
        for word in value.split():
            t=(cur+' '+word).strip()
            if lines>1 and cur and width(t,f)>w:rows.append(cur);cur=word
            else:cur=t
        if cur:rows.append(cur)
        step=int(s*1.2)
        if len(rows)<=lines and len(rows)*step<=h and all(width(r,f)<=w for r in rows):break
    else:raise ValueError('Text does not fit approved box: '+value[:70])
    yy=y+(h-step*len(rows))//2
    for row in rows:
        xx=x+w/2 if align=='center' else x+w
        d.text((xx,yy),row,font=f,fill=color,anchor='mt' if align=='center' else 'rt',direction='rtl');yy+=step

def rect(c,box,fill,outline=None,r=0,width=3):
    x,y,w,h=box;ImageDraw.Draw(c).rounded_rectangle((x,y,x+w,y+h),r,fill=fill,outline=outline,width=width)
def line(c,a,b,color=CYAN,width=3):ImageDraw.Draw(c).line([a,b],fill=color,width=width)
def details(c,p,y,h=125):
    for i,(field,label) in enumerate([('date_he','תאריך'),('time_il','שעה'),('venue_he','אצטדיון')]):
        x=55+i*325;text(c,label,(x,y,320,35),29,CYAN);text(c,p[field],(x,y+38,320,h-38),43,lines=2)
        if i<2:line(c,(x+322,y+15),(x+322,y+h-15),WHITE,2)
def photo_card(c,im,x,y,w,h,angle):
    a=Image.new('RGBA',(w+20,h+20),'white');a.alpha_composite(cover(im,(w,h)),(10,10));a=a.rotate(angle,Image.Resampling.BICUBIC,expand=True);c.alpha_composite(a,(x,y))
def render(template,p):
    if template not in SIZES:raise ValueError('Unknown template')
    missing=[k for k in REQUIRED[template] if not p.get(k)]
    if missing:raise ValueError('Missing required fields: '+', '.join(missing))
    if template=='testimonial' and p.get('consent') is not True:raise ValueError('Customer consent is required')
    w,h=SIZES[template];c=cover(asset(p,'background'),(w,h));d=ImageDraw.Draw(c)
    if template=='weekly_match':
        shade(c,700,1180,alpha=250);logo(c,65,250)
        for k,x in [('home',190),('away',690)]:
            layer(c,asset(p,k+'_crest'),(x,755,200,200),'contain');text(c,p[k+'_he'],(x-125,975,450,88),47)
        text(c,'VS',(455,830,170,100),66);line(c,(110,1100),(970,1100));details(c,p,1150,130)
        rect(c,(180,1440,720,155),'#071a30',WHITE,36,4);text(c,'לשיחה עם נציג',(235,1452,610,55),42);text(c,'050-7455844',(235,1510,610,68),58)
    elif template=='news':
        shade(c,500,1150,alpha=210);color=p.get('topic_color','#bd1225');rect(c,(420,245,630,220),color,r=10);text(c,p['headline'],(440,260,585,185),84,lines=3)
        rect(c,(425,490,625,180),'#f3f0eb',r=8);text(c,p['subheadline'],(445,505,585,150),51,NAVY,lines=3)
        if p.get('verified_fact'):rect(c,(545,770,500,125),color,r=9);text(c,p['verified_fact'],(560,775,470,115),65,lines=2)
        logo(c,1215,195);text(c,'tick-it.co.il',(730,1240,280,60),32)
    elif template=='testimonial':
        shade(c,0,600,alpha=180);logo(c,30,290);text(c,'כרטיסים לרגעים הגדולים',(100,135,880,55),30);text(c,'חוויות של לקוחות',(90,215,900,110),72)
        rect(c,(137,450,806,770),'#04bbce',r=82);layer(c,asset(p,'customer_photo'),(155,468,770,734),radius=65)
        card=Image.new('RGBA',(880,430));rect(card,(10,10,860,410),'#e9f6ff',CYAN,60,4);text(card,'❝',(340,0,200,100),78,CYAN);text(card,p['exact_testimonial'],(65,100,750,200),54,NAVY,lines=5);line(card,(90,310),(790,310),'#9db5c8',2);text(card,p['customer_name'],(60,325,760,50),42,NAVY);text(card,p['match_name'],(60,375,760,45),32,NAVY);card=card.rotate(2,Image.Resampling.BICUBIC,expand=True);c.alpha_composite(card,((w-card.width)//2,1135));logo(c,1665,200)
    elif template=='trivia':
        top=Image.new('RGBA',c.size);ImageDraw.Draw(top).rectangle((0,0,w,465),fill=(5,25,40,190));c.alpha_composite(top);rect(c,(260,50,560,145),'#ffdb00',r=8);text(c,'הידעתם?',(280,55,520,130),88,NAVY);text(c,p['headline'],(45,215,990,130),87,lines=2);text(c,p['verified_explanation'],(90,350,900,120),49,lines=3);shade(c,1130,1350,alpha=220);logo(c,1205,240)
    elif template=='big_match':
        shade(c,500,830,alpha=245);logo(c,30,190);layer(c,asset(p,'league_emblem'),(475,220,130,130),'contain')
        for k,x,col in [('home',68,'#05c8ff'),('away',552,'#fa3bce')]:
            rect(c,(x,800,460,135),'#081b3c',col,48,4);layer(c,asset(p,k+'_crest'),(x+12,807,118,118),'contain');text(c,p[k+'_he'],(x+132,806,310,120),48)
        text(c,'VS',(490,834,100,66),46,CYAN);details(c,p,950,85);layer(c,asset(p,'stadium_photo'),(100,1055,880,220),radius=30);rect(c,(355,1230,370,76),'#091d38',CYAN,34,3);text(c,'כרטיסים זמינים  ◇',(370,1235,340,65),36)
    elif template=='destination':
        rect(c,(250,230,580,115),CYAN,r=10);text(c,'היעד הבא:',(260,235,560,105),76,NAVY);rect(c,(100,340,880,290),'#f5f4ed',r=10);text(c,p['city_he'],(130,350,820,255),155,NAVY)
        photo_card(c,asset(p,'stadium_photo'),140,720,415,385,9);photo_card(c,asset(p,'fan_photo'),535,795,390,360,-11);photo_card(c,asset(p,'food_photo'),290,1180,465,350,7);shade(c,1690,1920,alpha=230);logo(c,1750,190)
    out=io.BytesIO();c.convert('RGB').save(out,'JPEG',quality=94,subsampling=0);return out.getvalue()
