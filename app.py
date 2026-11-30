from __future__ import annotations
import io
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import duckdb

ROOT = Path(__file__).parent
DATA = ROOT / 'data' / 'demo_transactions.csv'
DB = ROOT / 'data' / 'ara22.duckdb'

st.set_page_config(page_title='ARA 22 • CFO Pessoal', page_icon='🪙', layout='wide', initial_sidebar_state='expanded')

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--ink:#162321;--muted:#77847e;--line:#e9eeea;--green:#1e6b51;--mint:#e8f3ed;--bg:#f7f9f7}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:var(--bg)} .block-container{padding:1.5rem 2.3rem 3rem;max-width:1480px}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
[data-testid="stSidebar"] .block-container{padding:1.4rem 1rem}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.035em}
h1{font-size:2rem!important;font-weight:800!important} h2{font-size:1.2rem!important}
.brand{display:flex;align-items:center;gap:11px;margin:0 0 28px}.brand-mark{width:38px;height:38px;border-radius:13px;background:#1e6b51;color:white;display:grid;place-items:center;font:800 17px Manrope;box-shadow:0 6px 14px #1e6b512c}.brand-name{font:800 19px Manrope;letter-spacing:-.05em}.brand-sub{font-size:11px;color:#7b8982;margin-top:1px}
.eyebrow{color:#6b7c74;font-size:.76rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px}
.metric{background:white;border:1px solid var(--line);border-radius:16px;padding:18px 19px;min-height:112px;box-shadow:0 2px 8px #182b1c05}.metric-label{font-size:12px;color:#718078;font-weight:600}.metric-value{font:800 25px Manrope;letter-spacing:-.04em;margin:9px 0 3px}.metric-note{font-size:11px;color:#88948e}
.card{background:white;border:1px solid var(--line);border-radius:16px;padding:18px 20px;box-shadow:0 2px 8px #182b1c05}
.insight{background:#eaf4ee;border:1px solid #dcebe2;border-radius:16px;padding:17px 20px;color:#28513f}.insight-title{font:700 14px Manrope;margin-bottom:5px}.insight p{font-size:13px;line-height:1.55;margin:0;color:#416451}
.tag{display:inline-block;border-radius:999px;padding:5px 10px;font-size:11px;font-weight:700;background:#f0f3f1;color:#5c6962}.tag-green{background:#e8f3ed;color:#23684f}.tag-amber{background:#fff3dd;color:#94651b}
[data-testid="stMetric"]{background:white;border:1px solid var(--line);border-radius:15px;padding:14px 16px}
[data-testid="stMetricLabel"]{color:#718078} [data-testid="stMetricValue"]{font-family:Manrope;letter-spacing:-.04em}
.stButton>button{border-radius:10px;border:1px solid #dce4de;font-weight:700}.stButton>button[kind="primary"]{background:#1e6b51;border-color:#1e6b51}
.stTabs [data-baseweb="tab-list"]{gap:8px;background:transparent}.stTabs [data-baseweb="tab"]{border-radius:10px;padding:9px 14px;background:#eef2ef}.stTabs [aria-selected="true"]{background:#e1eee6;color:#1e6b51}
footer{visibility:hidden} #MainMenu{visibility:hidden}
</style>''', unsafe_allow_html=True)

@st.cache_data
def load_demo():
    df = pd.read_csv(DATA, parse_dates=['date'])
    return df

def setup_db(df):
    con=duckdb.connect(str(DB))
    con.register('transactions_df',df)
    con.execute('CREATE OR REPLACE TABLE transactions AS SELECT * FROM transactions_df')
    con.close()

def money(v): return f'R$ {v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')

def db_totals(period):
    con=duckdb.connect(str(DB),read_only=True)
    result=con.execute("SELECT COALESCE(SUM(CASE WHEN type='income' THEN amount ELSE 0 END),0), COALESCE(SUM(CASE WHEN type='expense' THEN amount ELSE 0 END),0) FROM transactions WHERE strftime(date, '%Y-%m') = ?",[period]).fetchone()
    con.close()
    return float(result[0]),float(result[1])
def classify(desc, original=''):
    s=(str(desc)+' '+str(original)).lower()
    rules={'Moradia':['aluguel','condomínio','energia','água','internet'], 'Alimentação':['mercado','supermercado','padaria','hortifruti'], 'Delivery':['ifood','rappi','delivery'], 'Transporte':['uber','99app','combustível','posto'], 'Assinaturas':['netflix','spotify','prime video','youtube premium','icloud','gympass'], 'Saúde':['farmácia','consulta','drogaria'], 'Lazer':['cinema','show','steam','livraria'], 'Educação':['curso','faculdade','livro'], 'Renda':['salário','freelance','pix recebido']}
    for cat,terms in rules.items():
        if any(t in s for t in terms): return cat
    return str(original) if pd.notna(original) and str(original).strip() else 'Outros'

def fmt_date(d): return d.strftime('%d/%m/%Y')

if 'transactions' not in st.session_state:
    st.session_state.transactions=load_demo()
    setup_db(st.session_state.transactions)
df=st.session_state.transactions.copy()
df['category']=df.apply(lambda r: classify(r['description'],r.get('category','')),axis=1)

with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-mark">22</div><div><div class="brand-name">ARA 22</div><div class="brand-sub">CFO pessoal, no seu ritmo</div></div></div>',unsafe_allow_html=True)
    page=st.radio('MENU',['Visão geral','Lançamentos','Assinaturas','Simulador','Conversa com ARA'],label_visibility='collapsed')
    st.markdown('<div style="height:16px"></div><div class="eyebrow">SEU ESPAÇO</div>',unsafe_allow_html=True)
    st.caption('🔒 Seus dados ficam neste dispositivo')
    st.markdown('<div style="height:14px"></div>',unsafe_allow_html=True)
    upload=st.file_uploader('Importar extrato CSV',type=['csv'],help='Formato: date, description, amount, type (income/expense), category')
    if upload:
        try:
            incoming=pd.read_csv(upload)
            required={'date','description','amount','type'}
            if not required.issubset(set(incoming.columns)): st.error('Faltam colunas obrigatórias: date, description, amount e type.')
            else:
                incoming['date']=pd.to_datetime(incoming['date'],dayfirst=True,errors='coerce')
                def parse_amount(value):
                    if pd.isna(value): return 0.0
                    if isinstance(value,(int,float)): return float(value)
                    raw=str(value).replace('R$','').replace(' ','').strip()
                    if ',' in raw: raw=raw.replace('.','').replace(',','.')
                    return float(raw)
                incoming['amount']=incoming['amount'].map(parse_amount)
                incoming['type']=incoming['type'].astype(str).str.strip().str.lower().replace({'entrada':'income','receita':'income','despesa':'expense','saída':'expense','saida':'expense'})
                if 'category' not in incoming: incoming['category']=''
                incoming['category']=incoming.apply(lambda r:classify(r.description,r.category),axis=1)
                st.session_state.transactions=incoming.dropna(subset=['date']).copy(); setup_db(st.session_state.transactions); st.success(f'{len(incoming)} lançamentos importados.'); st.rerun()
        except Exception as e: st.error(f'Não consegui ler esse CSV: {e}')
    if st.button('↺ Restaurar demo'):
        st.session_state.transactions=load_demo(); setup_db(st.session_state.transactions); st.rerun()

# Data controls
periods=sorted(df['date'].dt.to_period('M').astype(str).unique())
current=periods[-1] if periods else ''
month=st.selectbox('Período',periods,index=max(0,len(periods)-1),label_visibility='collapsed') if periods else ''
cur=df[df.date.dt.to_period('M').astype(str)==month] if month else df
expenses=cur[cur.type=='expense']; income=cur[cur.type=='income']
earned,spent=db_totals(month) if month else (0.0,0.0); balance=earned-spent

if page=='Visão geral':
    st.markdown('<div class="eyebrow">SEGUNDA-FEIRA, 30 DE NOVEMBRO</div>',unsafe_allow_html=True)
    st.title('Seu dinheiro, mais claro.')
    st.markdown('<p style="color:#708078;margin-top:-12px">Um resumo simples do que entrou, saiu e pode melhorar neste mês.</p>',unsafe_allow_html=True)
    c1,c2,c3,c4=st.columns(4)
    for col,label,value,note in [(c1,'Entradas',money(earned),'recebimentos no período'),(c2,'Despesas',money(spent),'gastos no período'),(c3,'Saldo do mês',money(balance),'entradas menos despesas'),(c4,'Guardado',f'{(balance/earned*100 if earned else 0):.0f}%','da renda ainda disponível')]:
        col.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',unsafe_allow_html=True)
    st.markdown('<div style="height:18px"></div>',unsafe_allow_html=True)
    left,right=st.columns([1.38,1])
    with left:
        st.markdown('<div class="card">',unsafe_allow_html=True)
        st.subheader('Para onde foi seu dinheiro')
        bycat=expenses.groupby('category',as_index=False).amount.sum().sort_values('amount',ascending=False)
        fig=px.pie(bycat,values='amount',names='category',hole=.68,color_discrete_sequence=['#1e6b51','#6fa48a','#bdd7c5','#e7c968','#e69a58','#b4a6cc','#92a9bc','#e0a6a6'])
        fig.update_traces(textposition='outside',textinfo='percent',marker=dict(line=dict(color='white',width=3)))
        fig.update_layout(height=285,margin=dict(l=10,r=10,t=10,b=0),showlegend=True,legend=dict(orientation='h',y=-.1,font=dict(size=10)),paper_bgcolor='white',plot_bgcolor='white')
        st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
        st.markdown('</div>',unsafe_allow_html=True)
    with right:
        st.markdown('<div class="card">',unsafe_allow_html=True); st.subheader('Ritmo de gastos')
        daily=expenses.groupby(expenses.date.dt.day).amount.sum().reset_index(); daily.columns=['dia','total']
        fig2=px.area(daily,x='dia',y='total',color_discrete_sequence=['#348363']); fig2.update_traces(line_width=2,fillcolor='rgba(52,131,99,.12)')
        fig2.update_layout(height=285,margin=dict(l=0,r=0,t=10,b=0),xaxis_title=None,yaxis_title=None,paper_bgcolor='white',plot_bgcolor='white',font=dict(color='#77847e',size=10),showlegend=False)
        fig2.update_xaxes(showgrid=False,zeroline=False); fig2.update_yaxes(showgrid=True,gridcolor='#edf1ee',zeroline=False,tickprefix='R$ ',tickformat=',.0f')
        st.plotly_chart(fig2,use_container_width=True,config={'displayModeBar':False}); st.markdown('</div>',unsafe_allow_html=True)
    monthly_delivery=expenses[expenses.category=='Delivery'].amount.sum()
    st.markdown('<div style="height:16px"></div>',unsafe_allow_html=True)
    st.markdown(f'<div class="insight"><div class="insight-title">✦ Uma ideia para este mês</div><p>Delivery soma <b>{money(monthly_delivery)}</b> no período. Se você reduzir esse gasto pela metade, libera cerca de <b>{money(monthly_delivery/2)}</b> agora — sem precisar cortar tudo de uma vez.</p></div>',unsafe_allow_html=True)
    st.markdown('<div style="height:18px"></div>',unsafe_allow_html=True); st.subheader('Últimos lançamentos')
    latest=cur.sort_values('date',ascending=False).head(6).copy(); latest['Data']=latest.date.dt.strftime('%d/%m'); latest['Valor']=latest.apply(lambda r: ('+' if r.type=='income' else '−')+money(r.amount),axis=1)
    st.dataframe(latest[['Data','description','category','Valor']].rename(columns={'description':'Descrição','category':'Categoria'}),hide_index=True,use_container_width=True)

elif page=='Lançamentos':
    st.markdown('<div class="eyebrow">MOVIMENTAÇÕES</div>',unsafe_allow_html=True); st.title('Seus lançamentos')
    st.caption('Pesquise, filtre e encontre qualquer movimentação. Importe seu próprio CSV pela barra lateral.')
    q=st.text_input('Buscar por descrição ou categoria',placeholder='Ex.: mercado, aluguel, streaming')
    fc1,fc2=st.columns(2); catlist=['Todas']+sorted(df.category.dropna().unique().tolist()); cat=fc1.selectbox('Categoria',catlist); kind=fc2.selectbox('Tipo',['Todos','Despesas','Entradas'])
    view=cur.copy()
    if q: view=view[view.description.str.contains(q,case=False,na=False)|view.category.str.contains(q,case=False,na=False)]
    if cat!='Todas': view=view[view.category==cat]
    if kind!='Todos': view=view[view.type==('expense' if kind=='Despesas' else 'income')]
    view=view.sort_values('date',ascending=False).copy(); view['Data']=view.date.dt.strftime('%d/%m/%Y'); view['Valor']=view.apply(lambda r: ('+' if r.type=='income' else '−')+money(r.amount),axis=1)
    st.dataframe(view[['Data','description','category','Valor']].rename(columns={'description':'Descrição','category':'Categoria'}),hide_index=True,use_container_width=True,height=480)
    st.caption(f'{len(view)} lançamentos encontrados')

elif page=='Assinaturas':
    st.markdown('<div class="eyebrow">GASTOS RECORRENTES</div>',unsafe_allow_html=True); st.title('Assinaturas que passam despercebidas')
    st.caption('Encontramos cobranças recorrentes na sua amostra. Confira se todas ainda fazem sentido para você.')
    subs=df[(df.category=='Assinaturas')&(df.type=='expense')].groupby('description').agg(valor=('amount','median'),vezes=('amount','count'),ultima=('date','max')).reset_index().sort_values('valor',ascending=False)
    sub1,sub2,sub3=st.columns(3); total=subs.valor.sum(); sub1.metric('Por mês (estimativa)',money(total)); sub2.metric('Serviços identificados',len(subs)); sub3.metric('Projeção anual',money(total*12))
    st.markdown('<div style="height:10px"></div>',unsafe_allow_html=True)
    for _,r in subs.iterrows():
        a,b,c=st.columns([2,1,1]); a.markdown(f'**{r.description}**  \n<small style="color:#78857e">Cobrança recorrente identificada</small>',unsafe_allow_html=True); b.write(money(r.valor)+' / mês'); c.write(f'{money(r.valor*12)} / ano')
        st.markdown('<hr style="border:0;border-top:1px solid #e9eeea;margin:5px 0 13px">',unsafe_allow_html=True)
    st.info('A identificação é feita localmente pelo nome e repetição das cobranças. Confira os lançamentos antes de tomar qualquer decisão.')

elif page=='Simulador':
    st.markdown('<div class="eyebrow">PLANEJE SEM PRESSÃO</div>',unsafe_allow_html=True); st.title('E se eu mudar um hábito?')
    st.caption('Veja como uma pequena mudança pode se acumular ao longo do tempo.')
    delivery=df[(df.category=='Delivery')&(df.type=='expense')]
    monthly_avg=delivery.groupby(delivery.date.dt.to_period('M')).amount.sum().mean() if not delivery.empty else 0
    col1,col2=st.columns([1,1.2])
    with col1:
        st.markdown('<div class="card">',unsafe_allow_html=True); st.subheader('Sua simulação')
        st.write(f'Gasto médio mensal com delivery: **{money(monthly_avg)}**')
        cut=st.slider('Quanto quer reduzir?',0,100,40,step=5,format='%d%%'); months=st.slider('Por quanto tempo?',1,24,6)
        invested=st.toggle('Considerar rendimento de 0,5% ao mês',value=False)
        st.markdown('</div>',unsafe_allow_html=True)
    saved=monthly_avg*cut/100
    total_saved=saved*months if not invested else saved*((1.005**months-1)/.005)
    with col2:
        st.markdown('<div class="card">',unsafe_allow_html=True); st.subheader('O que isso pode virar?')
        st.markdown(f'<div style="font:800 34px Manrope;color:#1e6b51;margin:15px 0 2px">{money(total_saved)}</div><div style="color:#77847e;font-size:13px">em {months} {"mês" if months==1 else "meses"} guardando {money(saved)} por mês</div>',unsafe_allow_html=True)
        vals=[saved*i if not invested else saved*((1.005**i-1)/.005) for i in range(1,months+1)]
        ff=px.area(x=list(range(1,months+1)),y=vals,color_discrete_sequence=['#348363']); ff.update_traces(line_width=2,fillcolor='rgba(52,131,99,.13)'); ff.update_layout(height=200,margin=dict(l=0,r=0,t=12,b=0),xaxis_title='Mês',yaxis_title=None,paper_bgcolor='white',plot_bgcolor='white',showlegend=False); ff.update_xaxes(showgrid=False); ff.update_yaxes(showgrid=True,gridcolor='#edf1ee',tickprefix='R$ ',tickformat=',.0f')
        st.plotly_chart(ff,use_container_width=True,config={'displayModeBar':False}); st.markdown('</div>',unsafe_allow_html=True)
    st.markdown('<div style="height:16px"></div>',unsafe_allow_html=True)
    st.markdown(f'<div class="insight"><div class="insight-title">✦ Em palavras simples</div><p>Reduzindo delivery em {cut}%, você libera aproximadamente <b>{money(saved)}</b> por mês. Em {months} meses, isso chega a <b>{money(total_saved)}</b>{" com rendimento estimado" if invested else ""}. Uma meta pequena e constante já faz diferença.</p></div>',unsafe_allow_html=True)

else:
    st.markdown('<div class="eyebrow">CONVERSE COM SEU CFO</div>',unsafe_allow_html=True); st.title('Pode perguntar. Eu traduzo os números.')
    st.caption('Respostas demonstrativas, calculadas localmente a partir dos lançamentos carregados.')
    deliveries=df[(df.category=='Delivery')&(df.type=='expense')]
    subscriptions=df[(df.category=='Assinaturas')&(df.type=='expense')]
    avg_delivery=deliveries.groupby(deliveries.date.dt.to_period('M')).amount.sum().mean() if not deliveries.empty else 0
    avg_sub=subscriptions.groupby(subscriptions.date.dt.to_period('M')).amount.sum().mean() if not subscriptions.empty else 0
    def answer(question):
        q=question.lower()
        if any(word in q for word in ['delivery','ifood','rappi']):
            reduction=avg_delivery*.5
            return f"Na amostra, delivery fica em média em **{money(avg_delivery)} por mês**. Se você reduzir pela metade, libera cerca de **{money(reduction)} por mês** — ou **{money(reduction*6)} em seis meses**, sem contar rendimento."
        if any(word in q for word in ['assinatura','streaming','netflix','spotify']):
            return f"As cobranças recorrentes identificadas somam aproximadamente **{money(avg_sub)} por mês** ({money(avg_sub*12)} no ano). Vale conferir quais você ainda usa antes de cancelar qualquer uma."
        if any(word in q for word in ['saldo','sobrou','guardado','disponível']):
            return f"Neste período entraram **{money(earned)}** e saíram **{money(spent)}**. A diferença é um saldo de **{money(balance)}**. Isso é uma fotografia da amostra, não uma previsão do próximo mês."
        if any(word in q for word in ['gasto','despesa','maior','categoria']):
            if expenses.empty: return 'Ainda não encontrei despesas nesse período. Confira o período selecionado ou importe seu CSV.'
            top=expenses.groupby('category').amount.sum().sort_values(ascending=False)
            return f"Sua maior categoria no período é **{top.index[0]}**, com **{money(top.iloc[0])}**. No total, as despesas somam **{money(spent)}**."
        return f"Posso ajudar a entender delivery, assinaturas, saldo e categorias. Neste período, suas despesas somam **{money(spent)}** e o saldo calculado é **{money(balance)}**. Pergunte, por exemplo: *quanto gasto com delivery?*"
    if 'chat_history' not in st.session_state: st.session_state.chat_history=[]
    for item in st.session_state.chat_history:
        with st.chat_message(item['role']): st.markdown(item['content'])
    if not st.session_state.chat_history:
        with st.chat_message('assistant'): st.markdown('Oi! Posso explicar seus gastos sem complicar. Experimente perguntar: **“Se eu cortar delivery, quanto sobra em 6 meses?”**')
    question=st.chat_input('Pergunte sobre seus gastos…')
    if question:
        st.session_state.chat_history.append({'role':'user','content':question})
        st.session_state.chat_history.append({'role':'assistant','content':answer(question)})
        st.rerun()
    if st.button('Limpar conversa'):
        st.session_state.chat_history=[]; st.rerun()

st.markdown('<div style="height:28px"></div><div style="color:#96a199;font-size:11px;text-align:center">ARA 22 · Demo com dados fictícios · Não é aconselhamento financeiro</div>',unsafe_allow_html=True)
