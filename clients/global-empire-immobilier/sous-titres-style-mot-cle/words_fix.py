import json
W=json.load(open('V.words.json'))
W=[list(w) for w in W if w[0]<93.9]           # pas de sous-titres sur le carton final
fix={68:'entreprise',11:'M.',15:'Laurent Fabrice,',39:'Lamté',40:'la Merveille,',47:'sponsoriser',49:'le',
     84:'concevons',116:'qui',117:None,118:'a',133:'Abidjan,',148:'Adiaké,',160:'Abengourou,',162:'Mélékia',165:'Botro,',
     174:'surface',182:'des',195:'Donc',196:None,201:None,202:'veut',224:'à',225:'moindre',226:None,227:'coût.',
     251:'numéro :',252:'07 09 71 85 30.',253:None,254:None,255:'Nous sommes',256:'à',257:'Cocody,',258:'Cité des Arts.',259:None,260:None,
     69:'qui',70:'doit',48:None,8:'Global Empire',9:None,10:'Immobilier,',112:'Global Empire',113:None,114:'Immobilier SARL,',115:None,
     197:'Global Empire',198:None,199:'Immobilier SARL',200:None,5:'Directeur Général',6:None,13:'Directeur Général',14:None,109:'Directeur Général',110:None,
     18:"l'applaudit",19:None,22:"s'il",23:None,32:"l'occasion",33:None,45:"l'accompagner,",46:None,93:"jusqu'à",94:None,121:"d'existence.",122:None,
     180:"c'est",181:None,203:"s'implanter",204:None,207:"aujourd'hui,",208:None,220:"d'avoir",221:None,262:'contactez-nous',263:None}
out=[]
for i,(s,e,t) in enumerate(W):
    if i in fix:
        if fix[i] is None:
            if out: out[-1][1]=max(out[-1][1],e)
            continue
        t=fix[i]
    out.append([s,e,t])
json.dump(out,open('words_fixed.json','w'),ensure_ascii=False)
print(' '.join(w[2] for w in out))
