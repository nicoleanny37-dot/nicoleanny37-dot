import json, os, sys, urllib.request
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
    b=[box(30,16,412,200),box(458,16,412,200),txt(48,46,"Estatísticas do GitHub",15,C),txt(476,46,"Linguagens mais usadas",15,C)]
    linhas=[("Estrelas recebidas",sum(r["stargazerCount"] for r in repos)),("Commits (último ano)",cc["totalCommitContributions"]),
        ("Pull requests",u["pullRequests"]["totalCount"]),("Issues",u["issues"]["totalCount"]),("Contribuiu em",u["repositoriesContributedTo"]["totalCount"])]
    for i,(k,v) in enumerate(linhas): b+=[txt(48,80+i*28,k,13,M),txt(422,80+i*28,v,13,T,'text-anchor="end"')]
    tam={}
    for r in repos:
        for l in r["languages"]["edges"]: tam[l["node"]["name"]]=tam.get(l["node"]["name"],0)+l["size"]
    top=sorted(tam.items(),key=lambda kv:-kv[1])[:6]; total=sum(v for _,v in top) or 1; x=476
    for i,(n,v) in enumerate(top):
        w=376*v/total; b.append(f'<rect x="{x:.1f}" y="66" width="{w:.1f}" height="10" fill="{CORES[i]}"/>'); x+=w
        px=476+(i%2)*194; py=106+(i//2)*32
        b+=[f'<circle cx="{px+5}" cy="{py-4}" r="5" fill="{CORES[i]}"/>',txt(px+16,py,f"{n} {100*v/total:.1f}%",12)]
    salvar("stats.svg",232,b)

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
