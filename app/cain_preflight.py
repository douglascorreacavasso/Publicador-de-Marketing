"""Editorial preflight CAIN R24: local draft segmentation, no queue or approval."""
import hashlib,json,os,re,sqlite3,subprocess
from pathlib import Path
from contextlib import closing
from .experiencia import pasta_dados
ENGINE=Path(__file__).parent/'cain24'
NS='publicador-marketing'
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def call(script,payload):
    p=subprocess.run([os.environ.get('CAIN_NODE','node'),str(ENGINE/script)],input=json.dumps(payload,ensure_ascii=False),text=True,encoding='utf8',capture_output=True,timeout=8,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode:raise ValueError('CAIN indisponivel')
    x=json.loads(p.stdout)
    if not x.get('ok'):raise ValueError('CAIN recusou')
    return x
def connect():
    p=pasta_dados(NS)/'cain24';p.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(p/'editorial.sqlite')
    db.execute('CREATE TABLE IF NOT EXISTS receipts(receipt TEXT PRIMARY KEY,project TEXT,source TEXT,target TEXT,verdict INTEGER)')
    db.execute('CREATE TABLE IF NOT EXISTS graphs(project TEXT PRIMARY KEY,state TEXT)')
    return db
def state(db,project):
    r=db.execute('SELECT state FROM graphs WHERE project=?',(project,)).fetchone()
    return json.loads(r[0]) if r else None
def base(text,limit):
    if not isinstance(text,str) or not text.strip() or len(text)>20000:raise ValueError('Legenda invalida')
    if type(limit) is not int or not 20<=limit<=20000:raise ValueError('Limite editorial local: 20 a 20000 caracteres')
    if len(text)<=limit:return {'estado':'adequado','alternativas':[],'publicado':False,'aprovado':False}
    normalized=' '.join(text.split())
    if len(normalized)<=limit:return {'estado':'ajuste_baseline','alternativas':[{'partes':[normalized],'aprovado':False}],'publicado':False,'aprovado':False}
    return {'estado':'bloqueado','alternativas':[],'publicado':False,'aprovado':False}
def preflight(text,limit,scope='local'):
    result=base(text,limit)
    if result['estado']!='bloqueado':return result
    normalized=' '.join(text.split())
    sentences=re.split(r'(?<=[.!?])\s+',normalized)
    # Never truncate or split a sentence. Bounds fail closed.
    if not 2<=len(sentences)<=12 or any(len(s)>limit for s in sentences):return result
    n=len(sentences);actions=[];chunks={}
    for i in range(n):
        for j in range(i+1,n+1):
            chunk=' '.join(sentences[i:j])
            if len(chunk)>limit:break
            aid=f'part_{i}_{j}';chunks[aid]=(i,j,chunk)
            actions.append({'id':aid,'role':aid,'requires':[[0,i,i]],'delta':[],'assign':[[0,j]]})
    if not 1<=len(actions)<=64:return result
    project=digest(['Publicador',scope]);source='editorial_limit:'+str(limit)
    q={'version':3,'goal':'plan','id':'publicador-'+digest([list(map(len,sentences)),limit])[:16],'context':{'domain':'publication-draft','initial':[0],'limits':[n],'target':[[0,n,n]],'actions':actions,'horizon':16},'constraints':{'budget':1024,'alternatives':3}}
    try:
        r=call('bridge-r24.cjs',{'action':'request','request':q})['result']
        if type(r.get('used')) is not int or not 0<=r['used']<=1024:return result
        proposals=[]
        for a in r.get('alternatives',[]):
            path=a.get('path',[]);cursor=0;parts=[];valid=True
            if not isinstance(path,list) or not 2<=len(path)<=16:continue
            for aid in path:
                if aid not in chunks or chunks[aid][0]!=cursor:valid=False;break
                _,cursor,chunk=chunks[aid];parts.append(chunk)
            if not valid or cursor!=n or a.get('state')!=[n] or ' '.join(parts)!=normalized or any(len(s)>limit for s in parts):continue
            target='parts:'+str(len(parts));receipt=digest([project,source,digest(normalized),path])
            proposals.append({'receipt':receipt,'partes':parts,'comprimentos':[len(s) for s in parts],'aprovado':False,'estado':'rascunhos_separados','publicado':False,'target':target})
        if not proposals:return result
        with closing(connect()) as db,db:
            g=state(db,project)
            if g:
                ranks=call('ccs-graph.cjs',{'action':'rank','project':project,'state':g,'source':source})['ranking']
                priority=[x['destino'] for x in ranks if x['acertos']>x['erros']]
                proposals.sort(key=lambda v:(priority.index(v['target']) if v['target'] in priority else 100,len(v['partes'])))
            for p in proposals:db.execute('INSERT OR IGNORE INTO receipts VALUES (?,?,?,?,NULL)',(p['receipt'],project,source,p['target']))
        return {'estado':'propostas_caIN_r24','alternativas':proposals,'publicado':False,'aprovado':False,'used':r['used'],'limite_local':limit,'explicacao':'Sequencia completa preservada; nenhuma parte publicada, aprovada ou agendada.'}
    except (OSError,ValueError,sqlite3.Error,subprocess.TimeoutExpired):return result
def feedback(receipt,verdict):
    if type(verdict) is not bool:raise ValueError('Feedback invalido')
    with closing(connect()) as db,db:
        row=db.execute('SELECT project,source,target,verdict FROM receipts WHERE receipt=?',(receipt,)).fetchone()
        if not row or row[3] is not None:raise ValueError('Recibo desconhecido ou avaliado')
        project,source,target,_=row
        g=call('ccs-graph.cjs',{'action':'learn','project':project,'source':source,'target':target,'receipt':receipt,'accepted':verdict,'state':state(db,project)})
        db.execute('INSERT OR REPLACE INTO graphs VALUES (?,?)',(project,json.dumps(g['state'])))
        db.execute('UPDATE receipts SET verdict=? WHERE receipt=?',(int(verdict),receipt))
        return g['stats']
