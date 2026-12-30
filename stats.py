import json, math, os, sys, urllib.request
from xml.sax.saxutils import escape as e
BG,CARD,P,C,T,M="#14080B","#241015","#9E1B32","#FF4D5E","#F7E9EA","#C39AA0"
CORES=["#FF4D5E","#9E1B32","#FF8A65","#E57399","#FFC1C7","#7A3B47"]
Q="""query($u:String!){user(login:$u){
 pullRequests{totalCount} issues{totalCount}
 repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST,ISSUE]){totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{stargazerCount
  languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection{totalCommitContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""

def buscar():
    req=urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query":Q,"variables":{"u":os.environ["USUARIO"]}}).encode(),
        headers={"Authorization":"bearer "+os.environ["GITHUB_TOKEN"]})
    r=json.load(urllib.request.urlopen(req))
    if "errors" in r: sys.exit(str(r["errors"]))
    return r["data"]["user"]

def txt(x,y,s,size=13,fill=T,extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{e(str(s))}</text>'
def box(x,y,w,h): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{CARD}" stroke="{P}"/>'
def salvar(nome,h,corpo):
    open("assets/"+nome,"w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" font-family="Consolas, Menlo, monospace"><rect width="900" height="{h}" rx="10" fill="{BG}"/>{"".join(corpo)}</svg>')

def gerar(u):
    repos=u["repositories"]["nodes"]; cc=u["contributionsCollection"]
    tam={}
    for r in repos:
        for l in r["languages"]["edges"]: tam[l["node"]["name"]]=tam.get(l["node"]["name"],0)+l["size"]
    top=sorted(tam.items(),key=lambda kv:-kv[1])[:6]; total=sum(v for _,v in top) or 1
    # gráfico de pizza das linguagens
    pizza=["#FF4D5E","#FFD6A0","#7FD1C7","#B79CFF","#FF8A65","#C39AA0"]
    b=[box(30,16,840,330),txt(52,52,"Linguagens que eu uso",20,C,'font-weight="bold"'),txt(848,52,"% do código nos repositórios públicos",11,M,'text-anchor="end"')]
    cx,cy,rd,ang=200,200,122,-math.pi/2
    for i,(n,v) in enumerate(top):
        frac=v/total
        if frac>=0.9999: b.append(f'<circle cx="{cx}" cy="{cy}" r="{rd}" fill="{pizza[i]}"/>'); continue
        fim=ang+2*math.pi*frac
        b.append(f'<path d="M{cx} {cy} L{cx+rd*math.cos(ang):.2f} {cy+rd*math.sin(ang):.2f} A{rd} {rd} 0 {1 if frac>0.5 else 0} 1 {cx+rd*math.cos(fim):.2f} {cy+rd*math.sin(fim):.2f} Z" fill="{pizza[i]}"/>'); ang=fim
    passo=min(62,248//max(len(top),1))
    for i,(n,v) in enumerate(top):
        y=96+i*passo; pc=100*v/total
        b+=[f'<rect x="386" y="{y-15}" width="18" height="18" rx="4" fill="{pizza[i]}"/>',txt(418,y,n,17,T),
            txt(848,y,f"{pc:.1f}%".replace(".",","),22,pizza[i],'text-anchor="end" font-weight="bold"'),
            f'<rect x="418" y="{y+10}" width="430" height="6" rx="3" fill="{BG}"/>',
            f'<rect x="418" y="{y+10}" width="{max(6,430*v/total):.1f}" height="6" rx="3" fill="{pizza[i]}"/>']
    linhas=[("Estrelas",sum(r["stargazerCount"] for r in repos)),("Commits no ano",cc["totalCommitContributions"]),
        ("Pull requests",u["pullRequests"]["totalCount"]),("Issues",u["issues"]["totalCount"]),("Contribuiu em",u["repositoriesContributedTo"]["totalCount"])]
    b.append(box(30,360,840,90))
    for i,(k,v) in enumerate(linhas):
        x=114+i*168
        b+=[txt(x,403,v,24,T,'text-anchor="middle" font-weight="bold"'),txt(x,428,k,12,M,'text-anchor="middle"')]
    salvar("stats.svg",466,b)

    dias=[d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]][-31:]
    mx=max([d["contributionCount"] for d in dias]+[1])
    pts=[(60+i*(790/max(len(dias)-1,1)),170-110*d["contributionCount"]/mx) for i,d in enumerate(dias)]
    linha=" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    b=[box(30,16,840,190),txt(48,42,"Atividade de contribuições · últimos 31 dias",14,C),txt(48,64,mx,11,M),txt(48,174,0,11,M),
       f'<polygon points="60,170 {linha} {pts[-1][0]:.1f},170" fill="{P}" opacity="0.35"/>',
       f'<polyline points="{linha}" fill="none" stroke="{C}" stroke-width="2"/>']
    for i in range(0,len(dias),5):
        a,m,d=dias[i]["date"].split("-"); b.append(txt(f"{pts[i][0]:.1f}",192,f"{d}/{m}",11,M,'text-anchor="middle"'))
    salvar("atividade.svg",222,b)

if __name__=="__main__": gerar(buscar())
