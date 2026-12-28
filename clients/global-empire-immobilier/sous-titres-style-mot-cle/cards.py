import json,re
W=json.load(open('words_fixed.json'))
FUNC=set("""le la les l' un une des de du d' à au aux en et ou je il nous vous on ce cette c' qui que qu' pour par sur avec dans est a me se mon ma mes notre votre vos y ne pas plus s' bien suis sommes avons avez veut doit pouvez voulons voulez donc alors m. il est c'est s'il ce qui""".split())
def isfunc(t):
    b=re.sub(r'[,.:;!?]','',t).lower()
    return b in FUNC and not t.endswith(('.',','))
cards=[];lead=[]
i=0
while i<len(W):
    s,e,t=W[i]
    if re.fullmatch(r'\d+',t) and i+1<len(W):
        t=t+' '+W[i+1][2]; e=W[i+1][1]; i+=1
    if isfunc(t) and len(lead)<3:
        lead.append((s,e,t)); i+=1; continue
    cards.append({'lead':' '.join(x[2] for x in lead),'ls':lead[0][0] if lead else s,'ks':s,'ke':e,'key':t})
    lead=[]; i+=1
if lead: cards[-1]['key']+=' '+' '.join(x[2] for x in lead)
for k,c in enumerate(cards):
    nxt=cards[k+1]['ls'] if k+1<len(cards) else c['ke']+0.6
    c['end']=min(nxt, c['ke']+0.6)
json.dump(cards,open('cards.json','w'),ensure_ascii=False,indent=0)
print(len(cards))
for c in cards: print(f"{c['ls']:6.2f} {c['ks']:6.2f}-{c['end']:6.2f} [{c['lead']}] {c['key']}")
