# Construit data.js (texte mot à mot, mots-clés, scènes, feux d'artifice) à partir de la transcription de la voix off.
import json
W=json.load(open('voix.words.json'))
fix={8:"s'achève.",9:None,55:"l'étude",56:None,64:'Korhogo,',82:'duplex',89:'duplex',138:'vœux'}
words=[]
for i,(s,e,t) in enumerate(W):
    if i in fix:
        if fix[i] is None: words[-1][1]=e; continue
        t=fix[i]
    words.append([s,e,t,i])
idx={w[3]:k for k,w in enumerate(words)}
def L(a,b,keys=(),cls=''):
    ws=[w for w in words if a<=w[3]<=b]
    return {'w':[[round(x[0],2),x[2],x[3] in keys] for x in ws],'cls':cls}
# blocs : (scène, début d'affichage, fin, lignes, position)
B=[
 ('A',0.0,2.85,[L(0,5),L(6,9,{8})],'center'),
 ('B',2.85,8.95,[L(10,12,{12}),L(13,15,{15}),L(16,19,{19}),L(20,23,{23}),L(24,26,{26})],'left'),
 ('C1',8.95,13.0,[L(27,31),L(32,32,{32},'big'),L(33,34,{34})],'left'),
 ('C2',13.0,17.25,[L(35,36,{36},'big'),L(37,40),L(41,43,{41,42,43})],'left'),
 ('D',17.25,23.65,[L(44,48),L(49,53,{53}),L(54,59,{59})],'top'),
 ('E',23.65,28.2,[L(60,64,{61,64}),L(65,72,{69})],'top'),
 ('F',28.2,31.3,[L(73,74,{74},'huge'),L(75,78,{78})],'center'),
 ('G1',31.3,34.25,[L(79,85,{80})],'top'),
 ('G2',34.25,37.25,[L(86,92,{87})],'top'),
 ('G3',37.25,40.4,[L(93,100,{94})],'top'),
 ('H',40.4,45.25,[L(101,103,{103}),L(104,108,{108}),L(109,110,{110}),L(111,112,{112})],'left'),
 ('I1',45.25,49.0,[L(113,119,{119}),L(120,124,{121,124})],'center'),
 ('I2',49.0,52.8,[L(125,129,{129}),L(130,136,{136})],'center'),
 ('J',52.8,58.2,[L(137,143,{141,142,143}),L(144,149)],'low'),
 ('K',58.2,63.5,[L(150,153),L(154,154,{154},'year')],'center'),
]
blocks=[{'id':k,'sc':s,'a':a,'b':b,'lines':ls,'pos':p} for k,(s,a,b,ls,p) in enumerate(B)]
# fonds : sombre (d), clair (l), photo (p)
SC=[('d',0,2.85),('d',2.85,8.95),('d',8.95,17.25),('d',17.25,23.65),('d',23.65,28.2),('d',28.2,31.3),('d',31.3,40.4),('p',40.4,45.25),('d',45.25,52.8),('d',52.8,58.2),('d',58.2,63.5)]
# feux d'artifice : (temps d'éclatement, x, y, teinte, taille)
FW=[(0.35,1450,330,230,1.0),(0.95,1650,520,65,.8),(1.7,1300,560,95,.7),(2.3,1750,300,215,.9),
    (28.9,960,330,65,1.25),(29.4,420,380,230,.9),(29.9,1500,360,215,1.0),(30.6,700,560,95,.75),
    (58.4,980,300,65,1.3),(58.9,400,360,230,1.0),(59.3,1550,330,215,1.0),(59.9,700,480,95,.9),(60.5,1250,520,65,1.1),(61.2,520,250,230,.9),(61.8,1500,560,215,.9),(62.4,960,420,65,1.0)]
json.dump({'blocks':blocks,'scenes':SC,'fw':FW},open('timeline.json','w'),ensure_ascii=False,indent=0)
open('data.js','w').write('window.DATA='+json.dumps({'blocks':blocks,'scenes':SC,'fw':FW},ensure_ascii=False)+';')
for b in blocks: print(b['sc'],b['a'],' / '.join(' '.join(('['+w[1]+']' if w[2] else w[1]) for w in l['w']) for l in b['lines']))
