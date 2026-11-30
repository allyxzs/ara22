from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
OUT=Path('ara-22-cfo-agent/screenshots'); OUT.mkdir(exist_ok=True)
W,H=1440,1040
BG='#f7f9f7'; INK='#162321'; MUT='#77847e'; LINE='#e9eeea'; GREEN='#1e6b51'; WHITE='#ffffff'; MINT='#e8f3ed'
reg='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(size,b=False): return ImageFont.truetype(bold if b else reg,size)
def rounded(d,box,r,fill,outline=None,w=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def drawbase():
 im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
 d.rectangle((0,0,250,H),fill=WHITE); d.line((249,0,249,H),fill=LINE,width=2)
 rounded(d,(29,26,72,69),13,GREEN); d.text((40,37),'22',font=f(18,True),fill=WHITE)
 d.text((83,27),'ARA 22',font=f(20,True),fill=INK); d.text((83,53),'CFO pessoal, no seu ritmo',font=f(11),fill=MUT)
 d.text((29,118),'MENU',font=f(11,True),fill='#a0aaa4')
 for i,(label,ico) in enumerate([('Visão geral','⌂'),('Lançamentos','≡'),('Assinaturas','◷'),('Simulador','↗')]):
  y=147+i*49
  if i==0: rounded(d,(18,y-8,232,y+32),10,MINT)
  d.text((36,y),ico,font=f(18),fill=GREEN if i==0 else MUT); d.text((68,y+2),label,font=f(14,i==0),fill=GREEN if i==0 else '#56645d')
 d.text((30,920),'🔒  Seus dados ficam',font=f(12),fill='#5d7065'); d.text((51,940),'neste dispositivo',font=f(12),fill='#5d7065')
 d.text((286,39),'SEGUNDA-FEIRA, 30 DE NOVEMBRO',font=f(11,True),fill='#718078')
 d.text((286,64),'Seu dinheiro, mais claro.',font=f(34,True),fill=INK)
 d.text((288,112),'Um resumo simples do que entrou, saiu e pode melhorar neste mês.',font=f(15),fill=MUT)
 d.text((1265,45),'NOVEMBRO 2026  ▾',font=f(12,True),fill=GREEN)
 return im,d
def card(d,box): rounded(d,box,16,WHITE,LINE,1)
def overview():
 im,d=drawbase(); metrics=[('Entradas','R$ 5.900,00','recebimentos no período'),('Despesas','R$ 4.831,42','gastos no período'),('Saldo do mês','R$ 1.068,58','entradas menos despesas'),('Guardado','18%','da renda ainda disponível')]
 for i,(a,b,c) in enumerate(metrics):
  x=286+i*275; card(d,(x,155,x+258,270)); d.text((x+17,173),a,font=f(12,True),fill=MUT); d.text((x+17,201),b,font=f(23,True),fill=INK); d.text((x+17,241),c,font=f(11),fill='#8a9690')
 # chart cards
 card(d,(286,290,850,648)); d.text((307,310),'Para onde foi seu dinheiro',font=f(17,True),fill=INK)
 # donut
 cx,cy=520,481; bbox=(cx-122,cy-122,cx+122,cy+122); vals=[.32,.22,.19,.12,.09,.06]; cols=[GREEN,'#6fa48a','#bdd7c5','#e7c968','#e69a58','#b4a6cc']; st=-90
 for v,c in zip(vals,cols):
  end=st+360*v; d.pieslice(bbox,st,end,fill=c); st=end
 d.ellipse((cx-74,cy-74,cx+74,cy+74),fill=WHITE); d.text((cx-46,cy-22),'Gastos',font=f(12),fill=MUT); d.text((cx-55,cy+1),'R$ 4,8 mil',font=f(17,True),fill=INK)
 labels=['Moradia','Alimentação','Delivery','Transporte','Assinaturas','Outros']
 for i,(lab,col) in enumerate(zip(labels,cols)):
  xx=690+(i%2)*102; yy=415+(i//2)*38; d.ellipse((xx,yy+3,xx+10,yy+13),fill=col); d.text((xx+16,yy),lab,font=f(10),fill='#59675f')
 card(d,(870,290,1410,648)); d.text((892,310),'Ritmo de gastos',font=f(17,True),fill=INK)
 # area chart
 x0,y0,x1,y1=910,375,1365,565
 d.line((x0,y1,x1,y1),fill=LINE,width=2); d.line((x0,430,x1,430),fill='#f0f3f1'); d.line((x0,485,x1,485),fill='#f0f3f1'); d.line((x0,540,x1,540),fill='#f0f3f1')
 pts=[]
 for i in range(30):
  yv=0.28+0.28*abs(math.sin(i*.7))+0.12*abs(math.sin(i*1.8))
  pts.append((x0+i*(x1-x0)/29,y1-yv*(y1-y0)))
 d.polygon([(x0,y1)]+pts+[(x1,y1)],fill='#e3f0e8'); d.line(pts,fill='#348363',width=4)
 for i in [0,7,14,21,29]:
  x=x0+i*(x1-x0)/29; d.text((x-7,y1+10),str(i+1),font=f(10),fill=MUT)
 d.text((307,675),'Para levar com você',font=f(18,True),fill=INK)
 rounded(d,(286,710,1410,808),16,'#eaf4ee','#dcebe2',1); d.text((310,731),'✦  UMA IDEIA PARA ESTE MÊS',font=f(11,True),fill=GREEN); d.text((310,756),'Delivery soma R$ 612,00 no período. Reduzindo esse gasto pela metade, você libera',font=f(14),fill='#416451'); d.text((310,779),'cerca de R$ 306,00 agora — sem precisar cortar tudo de uma vez.',font=f(14),fill='#416451')
 d.text((286,845),'Últimos lançamentos',font=f(18,True),fill=INK)
 card(d,(286,880,1410,1015)); d.text((310,899),'DATA',font=f(10,True),fill='#8b9690'); d.text((485,899),'DESCRIÇÃO',font=f(10,True),fill='#8b9690'); d.text((940,899),'CATEGORIA',font=f(10,True),fill='#8b9690'); d.text((1250,899),'VALOR',font=f(10,True),fill='#8b9690')
 for i,(date,desc,cat,val) in enumerate([('30/11','Supermercado Pão de Açúcar','Alimentação','− R$ 248,00'),('29/11','iFood','Delivery','− R$ 54,00'),('28/11','Salário','Renda','+ R$ 5.900,00')]):
  y=927+i*27; d.text((310,y),date,font=f(11),fill=MUT); d.text((485,y),desc,font=f(11,True),fill=INK); d.text((940,y),cat,font=f(11),fill=MUT); d.text((1250,y),val,font=f(11,True),fill=GREEN if '+' in val else INK)
 im.save(OUT/'visao-geral.png')
 return im
im=overview()
# Animated demo chart GIF, growing savings line with clean pale canvas
frames=[]
for frame in range(18):
 pic=Image.new('RGB',(900,420),'white'); d=ImageDraw.Draw(pic)
 d.text((36,24),'SIMULADOR DE HÁBITOS',font=f(14,True),fill=GREEN); d.text((36,55),'Economia acumulada em 6 meses',font=f(24,True),fill=INK)
 x0,y0,x1,y1=60,115,850,350
 for j in range(4):
  y=y0+j*(y1-y0)/3; d.line((x0,y,x1,y),fill=LINE,width=2)
 pts=[]
 for i in range(1,7):
  x=x0+(i-1)*(x1-x0)/5; y=y1-(i/6)*170*min(1,frame/17)
  pts.append((x,y))
 if len(pts)>1: d.line(pts,fill='#348363',width=5)
 for x,y in pts: d.ellipse((x-6,y-6,x+6,y+6),fill=GREEN)
 for i in range(6): d.text((x0+i*(x1-x0)/5-12,y1+15),f'M{i+1}',font=f(12),fill=MUT)
 d.text((615,82),f'R$ {int(180*(frame+1)/18):,}'.replace(',','.')+' guardados',font=f(19,True),fill=GREEN)
 frames.append(pic)
frames[0].save(OUT/'simulador.gif',save_all=True,append_images=frames[1:],duration=110,loop=0,optimize=True)
