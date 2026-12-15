from datetime import date, timedelta, datetime, timezone
from pathlib import Path
import json, os, urllib.request

def render(days, today):
    first = today - timedelta(days=175 + (today.weekday()+1)%7)
    values = [days.get((first+timedelta(days=i)).isoformat(),0) for i in range((today-first).days+1)]
    active = sum(v>0 for v in values)
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="222" viewBox="0 0 960 222"><!--orbit-settings:{{"motion":true,"probe":false,"spark":true,"color":1}}--><g id="orbit-colors" style="filter:hue-rotate(62deg)">
    <rect width="960" height="222" rx="16" fill="#0b1529"/>
    <style>text{{font-family:Consolas,monospace;fill:#cbdef2;font-size:18px}}.scan{{animation:sweep 14s linear infinite}}@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX(675px)}}}}@media(prefers-reduced-motion:reduce){{.scan{{display:none}}}}</style>
    <text x="36" y="95" style="font-size:60px;fill:#83f6ec">{sum(values)}</text>
    <text x="38" y="127">CONTRIBUTIONS</text><text x="38" y="169" style="fill:#8ea6ca">{active} ACTIVE DAY{'S' if active!=1 else ''}</text>
    <text x="248" y="38">{first}</text><text x="923" y="38" text-anchor="end">{today}</text>''']
    for i,v in enumerate(values):
        color = ['#202f4c','#385693','#577de3','#58cded','#7affdf'][min(4,v)]
        svg.append(f'<rect x="{248+i//7*26}" y="{56+i%7*21}" width="21" height="16" rx="4" fill="{color}"/>')
    svg.append('''<g class="scan"><path d="M248 51v153" stroke="#adfaff" opacity=".55"/><circle cx="248" cy="204" r="3" fill="#acffff"/></g><style id="day">@media(prefers-color-scheme:light){rect[rx="16"]{fill:#eff6ff}text{fill:#263b61!important}text[y="95"]{fill:#00647a!important}
rect[fill="#202f4c"]{fill:#d2e2f7}rect[fill="#385693"]{fill:#83c9ee}rect[fill="#577de3"]{fill:#439bdb}
rect[fill="#58cded"]{fill:#2565bd}rect[fill="#7affdf"]{fill:#47389c}.scan path{stroke:#165cc2}.scan circle{fill:#006681}}</style></g><style id="orbit-switches">.probe{display:none!important}.rotor{animation:none!important}</style></svg>''')
    Path('assets/log.svg').write_text('\n'.join(svg),encoding='utf8')

if __name__ == '__main__':
    today = datetime.now(timezone.utc).date()
    query = 'query {user(login:"Wangs1021"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':query}).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as response:
        weeks = json.load(response)['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    render({d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays']},today)
