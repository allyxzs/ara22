"""Regenerate the clearly fictional ARA 22 demo transactions."""
from datetime import date
import csv, random, calendar
random.seed(22)
rows=[]
months=[(2026,9),(2026,10),(2026,11)]
recurring=[('Aluguel',1450,'Moradia'),('Condomínio',320,'Moradia'),('Energia elétrica',146,'Moradia'),('Internet fibra',99.9,'Moradia'),('Netflix',39.9,'Assinaturas'),('Spotify Premium',21.9,'Assinaturas'),('Prime Video',19.9,'Assinaturas'),('YouTube Premium',24.9,'Assinaturas'),('iCloud+',14.9,'Assinaturas'),('Academia',89.9,'Assinaturas')]
for y,m in months:
    days=calendar.monthrange(y,m)[1]
    def add(day,desc,amount,typ,cat): rows.append([date(y,m,min(day,days)).isoformat(),desc,f'{amount:.2f}',typ,cat])
    add(5,'Salário',5900,'income','Renda')
    if m==10: add(20,'Freelance design',450,'income','Renda')
    for desc,amt,cat in recurring: add(2+random.randint(0,5),desc,amt*(1+random.uniform(-.03,.03)) if cat=='Moradia' else amt,'expense',cat)
    # realistic varied variable spend, deliberate delivery accumulation
    groups=[('Supermercado Pão de Açúcar','Alimentação',[185,248,132,96]),('Mercado bairro','Alimentação',[56,82,114]),('iFood','Delivery',[38,54,67,43,79,51]),('Uber','Transporte',[18,26,31,22]),('Posto Avenida','Transporte',[180,220]),('Drogasil','Saúde',[36,78]),('Cinema Kinoplex','Lazer',[42,68]),('Café da Praça','Alimentação',[22,35,18]),('Livraria Leitura','Educação',[64,89])]
    for name,cat,amounts in groups:
        n=random.randint(1,3) if name not in ['iFood'] else random.randint(4,6)
        for _ in range(n): add(random.randint(7,days),name,random.choice(amounts),'expense',cat)
    add(14,'Restaurante Sabor Caseiro',78,'expense','Alimentação')
    add(25,'Farmácia Popular',42,'expense','Saúde')
with open('ara-22-cfo-agent/data/demo_transactions.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['date','description','amount','type','category']); w.writerows(sorted(rows,key=lambda r:r[0]))
print(f'generated {len(rows)} rows')
