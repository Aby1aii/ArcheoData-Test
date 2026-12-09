import streamlit as st
import sqlite3, os, hmac, io, csv
from datetime import datetime, timezone
import pandas as pd

st.set_page_config(page_title='ArcheoData | Зерттеу', page_icon='🏺', layout='wide')
# Each item: question, four options, correct index, study fact (paraphrased from seed_data.py).
Q = [
('Ботай мәдениеті қандай шаруашылықтың ерте дамуын көрсетеді?', ['Егін суару','Жылқыны пайдалану','Теңіз саудасы','Мата тоқу'],1,'Солтүстік Қазақстандағы энеолиттік Ботай мәдениеті жылқыны ерте пайдаланумен ерекшеленеді.'),
('Қазақстандағы ерте палеолит тұрақтары қай жотамен байланысты?', ['Алтай','Мұғалжар','Қаратау','Ұлытау'],2,'Ежелгі адам тұрақтарының ең ерте іздері Қаратау жотасынан белгілі.'),
('Андронов пен Беғазы-Дәндібай мәдениеттері қай дәуірге жатады?', ['Қола','Ғұн','Түркі','Орта ғасыр'],0,'Андронов пен Беғазы-Дәндібай қола дәуірінің мәдениеттері.'),
('Таңбалы шатқалы немен танымал?', ['Монеталар','Қыш пештері','Жазба кітаптар','Жартас суреттері'],3,'Таңбалы жартасқа түсірілген бейнелерімен белгілі.'),
('Есік қорғанындағы Алтын адам қай дәуірдің мұрасы?', ['Түркі','Сақ','Қола','Қазақ хандығы'],1,'Есік қорғанындағы Алтын адам сақ кезеңіне жатады.'),
('Сақ өнерінің ерекшелігі қандай?', ['Аң стилі','Готика','Мозаикалық әйнек','Руналық әліпби'],0,'Сақтарға жануар бейнелеріне негізделген өнер тән.'),
('Ғұн кезеңінде оңтүстіктегі алғашқы қалалық мекендер қай өзен бойында қалыптасты?', ['Есіл','Ертіс','Сырдария','Тобыл'],2,'Ғұн, үйсін және қаңлы кезеңінде Сырдария бойында отырықшы мекендер дамыды.'),
('Түрік қағанаты қай жылы құрылды?', ['751','1465','1219','552'],3,'Түрік қағанаты 552 жылы пайда болды.'),
('Түркі мәдениетіне тән жазу қандай?', ['Латын','Руникалық','Кирилл','Иероглифтік'],1,'Түркі дәуірінің мәдени белгілеріне руникалық жазбалар кіреді.'),
('Қазақ хандығын құрған хандар кімдер?', ['Керей мен Жәнібек','Тәуке мен Абылай','Қасым мен Есім','Әбілқайыр мен Барақ'],0,'Қазақ хандығының негізін Керей мен Жәнібек қалады.'),
('Дәстүрлі дата бойынша Қазақ хандығы қай жылы құрылды?', ['1405','552','1465','1748'],2,'Хандықтың құрылуы дәстүрлі түрде 1465 жылмен белгіленеді.'),
('Абат-Байтақ кесенесі Ақтөбе облысының қай ауданында?', ['Алға','Темір','Әйтеке би','Қобда'],3,'Абат-Байтақ кесенесі Қобда ауданында орналасқан.'),
('Абат-Байтақ кесенесінің қаптамасында қандай материал қолданылған?', ['Ағаш','Күйдірілген кірпіш','Шыны','Мәрмәр'],1,'Абат-Байтақтың сырты күйдірілген кірпішпен қапталған.'),
('Қобыланды батыр мемориалдық кешені қай ауылда?', ['Жиренқопа','Бестамақ','Талдысай','Ботай'],0,'Қобыланды мемориалы Жиренқопа ауылында орналасқан.'),
('Қобыланды батыр мемориалдық кешені қай жылы ашылды?', ['1991','2015','2007','1980'],2,'Қобыланды мемориалы 2007 жылы ашылған.'),
('Хан моласы қай ханның жерленуімен байланысты?', ['Абылай','Керей','Тәуке','Әбілқайыр'],3,'Хан моласы Кіші жүз ханы Әбілқайырмен байланысты.'),
('Хан моласындағы мемориалдық кешен қай жылы тұрғызылды?', ['2007','2015','1995','2020'],1,'Хан моласының мемориалы 2015 жылы салынған.'),
('Есет батыр Көкіұлының кесенесі қай ауыл маңында?', ['Бестамақ','Жиренқопа','Талдысай','Сауран'],0,'Есет Көкіұлы кесенесі Алға ауданындағы Бестамақ маңында.'),
('Отырар қандай тарихи сауда жолымен байланысты?', ['Дала теміржолы','Теңіз жолы','Ұлы Жібек жолы','Солтүстік теңіз жолы'],2,'Отырар Ұлы Жібек жолының маңызды қаласы болған.'),
('Әмір Темір Отырарда қай жылы қайтыс болды?', ['1465','1219','751','1405'],3,'Әмір Темірдің Отырарда қайтыс болған жылы — 1405.')]
GROUPS={'A':'1-топ · ArcheoData платформасы','B':'2-топ · Мәтін'}
SOURCE='https://github.com/Aby1aii/ArcheoData/blob/main/data/seed_data.py'
SITE='https://archeodatakz.streamlit.app/'
def setting(k,default=''):
    try: return st.secrets.get(k,os.getenv(k,default))
    except Exception: return os.getenv(k,default)
DB=setting('DB_PATH','results.sqlite3')
def connect():
    c=sqlite3.connect(DB,timeout=20)
    c.execute('CREATE TABLE IF NOT EXISTS results (code TEXT PRIMARY KEY, grp TEXT NOT NULL, score INTEGER NOT NULL, answers TEXT NOT NULL, submitted TEXT NOT NULL)')
    return c

def save(code,grp,answers):
    score=sum(a==q[2] for a,q in zip(answers,Q))
    with connect() as c:
        cur=c.execute('INSERT OR IGNORE INTO results VALUES (?,?,?,?,?)',(code,grp,score,','.join(map(str,answers)),datetime.now(timezone.utc).isoformat()))
        return score,cur.rowcount==1

def read():
    with connect() as c: return pd.read_sql_query('SELECT code,grp,score,submitted FROM results ORDER BY grp,code',c)

st.markdown('''<style>.block-container{max-width:1080px;padding-top:2rem} [data-testid="stMetric"]{background:rgba(120,130,145,.09);padding:18px;border-radius:14px} </style>''',unsafe_allow_html=True)
st.title('🏺 ArcheoData | Білімді зерттеу')
st.caption('Қазақстанның тарихи-археологиялық мұрасы · 48 қатысушы · 2 топ')
mode=st.sidebar.radio('Бөлім',['Тест тапсыру','Дайындық материалы','Мұғалім панелі'])
if mode=='Дайындық материалы':
    st.header('Дайындық')
    grp=st.radio('Топ',['A','B'],format_func=GROUPS.get,horizontal=True)
    st.info('Ұсынылатын уақыт: 20 минут. Тест кезінде материалды жабыңыз.')
    if grp=='A':
        st.link_button('ArcheoData платформасын ашу',SITE)
        st.write('ArcheoTime бөліміндегі тарихи кезеңдерді, ArcheoMap пен нысан паспорттарындағы Абат-Байтақ, Қобыланды, Хан моласы, Есет батыр және Отырар материалдарын қараңыз.')
    else:
        st.subheader('Қазақстанның тарихи кезеңдері мен ескерткіштері')
        for start,end,title in [(0,7,'Ежелгі дәуір'),(7,11,'Түркі дәуірі және Қазақ хандығы'),(11,20,'Тарихи нысандар')]:
            st.markdown('**'+title+'**')
            st.write(' '.join(q[3] for q in Q[start:end]))
    st.caption('Материал негізі: '+SOURCE)
elif mode=='Тест тапсыру':
    st.header('20 сұрақ · 20 балл')
    st.write('Мұғалім берген жеке кодты енгізіңіз. Әр кодпен бір рет тапсыруға болады. Барлық сұраққа жауап беріңіз.')
    code=st.text_input('Қатысушы коды (A01–A24 немесе B01–B24)').strip().upper()
    valid=code in [f'{g}{i:02}' for g in GROUPS for i in range(1,25)]
    if valid:
        st.caption(GROUPS[code[0]])
        existing=read()
        if code in existing.code.values:
            st.success('Бұл код бойынша нәтиже тіркелген.'); st.stop()
        with st.form('quiz_'+code):
            answers=[]
            for i,(q,opts,correct,fact) in enumerate(Q):
                answers.append(st.radio(f'{i+1}. {q}',range(4),format_func=lambda j,opts=opts:opts[j],index=None,key=f'{code}_{i}'))
            submit=st.form_submit_button('Тестті аяқтау',type='primary')
        if submit:
            if None in answers: st.warning('Барлық сұраққа жауап беріңіз.')
            else:
                score,ok=save(code,code[0],answers)
                if ok: st.success('Нәтиже сақталды.'); st.metric('Сіздің нәтижеңіз',f'{score} / 20')
                else: st.warning('Бұл код бұрын пайдаланылған.')
    elif code: st.warning('Кодты A01 немесе B01 үлгісінде енгізіңіз.')
else:
    st.header('Мұғалім панелі')
    password=setting('ADMIN_PASSWORD')
    if not password: st.warning('ADMIN_PASSWORD параметрін Streamlit Secrets немесе орта айнымалысында орнатыңыз.'); st.stop()
    entered=st.text_input('Мұғалім құпиясөзі',type='password')
    if not hmac.compare_digest(entered,password): st.stop()
    df=read()
    cols=st.columns(3); cols[0].metric('Тапсырғандар',f'{len(df)}/48')
    for col,g in zip(cols[1:],GROUPS): col.metric(GROUPS[g],f'{sum(df.grp==g)}/24')
    rows=[]
    for g,label in GROUPS.items():
        s=df.loc[df.grp==g,'score']; n=len(s)
        rows.append({'Топ':label,'Қатысушы':n,'Орташа балл':float(s.mean()) if n else None,'Орташа %':float(s.mean()*5) if n else None,'Медиана':float(s.median()) if n else None,'Ең жоғары':int(s.max()) if n else None,'Ең төмен':int(s.min()) if n else None})
    stats=pd.DataFrame(rows)
    st.subheader('Топтарды салыстыру'); st.dataframe(stats,hide_index=True,use_container_width=True)
    if len(df):
        st.bar_chart(stats.set_index('Топ')['Орташа балл'].dropna(), y_label='20 баллдан')
        dist=pd.crosstab(df.score,df.grp).reindex(index=range(21),columns=['A','B'],fill_value=0).rename(columns=GROUPS)
        st.subheader('Баллдардың таралуы'); st.bar_chart(dist,x_label='Балл',y_label='Оқушы саны')
    if all(stats['Қатысушы']>0):
        diff=stats.iloc[0]['Орташа балл']-stats.iloc[1]['Орташа балл']
        st.metric('1-топ пен 2-топ айырмасы',f'{diff:+.2f} балл',f'{diff*5:+.2f} пайыздық тармақ')
        st.write('Бұл сипаттамалық салыстыру. Бастапқы білім, уақыт пен топтардың бөлінуі нәтижеге әсер етуі мүмкін.')
    if len(df)<48: st.info('Эксперимент аяқталмаған. Қорытынды алдын ала.')
    st.subheader('48 қатысушының нәтижелері')
    roster=pd.DataFrame([{'code':f'{g}{i:02}','grp':g} for g in GROUPS for i in range(1,25)])
    table=roster.merge(df,on=['code','grp'],how='left'); table['status']=table.score.notna().map({True:'Тапсырды',False:'Тапсырмады'}); table['percent']=table.score*5; table['grp']=table.grp.map(GROUPS)
    table=table.rename(columns={'code':'Қатысушы коды','grp':'Топ','score':'Балл','percent':'Пайыз','submitted':'Уақыт (UTC)','status':'Күйі'})
    st.dataframe(table,hide_index=True,use_container_width=True)
    st.download_button('Нәтижелерді CSV жүктеу',table.to_csv(index=False).encode('utf-8-sig'),'archeodata_results.csv','text/csv')
    st.download_button('Топтық статистиканы CSV жүктеу',stats.to_csv(index=False).encode('utf-8-sig'),'archeodata_groups.csv','text/csv')
