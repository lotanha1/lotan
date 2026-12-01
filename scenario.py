"""Independent fictional classroom service model; no geographic or utility data."""
SCENARIOS = {'normal': (100, 'פעילות רגילה'), 'availability': (65, 'אי־זמינות מדומה'), 'integrity': (85, 'אי־עקביות במדידה'), 'communications': (80, 'אובדן תקשורת מדומה')}
OPTIONS = {'observe': (0, 0, 'ניטור ואימות'), 'support': (20, 3, 'משאבי גיבוי מדומים'), 'combined': (35, 6, 'אימות ותוכנית המשכיות')}
def simulate(mode='availability'):
    if mode not in SCENARIOS: raise ValueError('unknown scenario')
    capacity, label = SCENARIOS[mode]
    result=[]
    for key,(gain,cost,name) in OPTIONS.items():
        rows=[]
        for t in range(13):
            service=100 if t<3 else min(100,capacity+(gain*min(1,max(0,t-3)/5)))
            rows.append({'step':t,'service':round(service,2)})
        result.append({'id':key,'name':name,'cost':cost,'rows':rows,'final':rows[-1]['service'],'gap':round(sum(100-r['service'] for r in rows)/len(rows),2)})
    best=min(result,key=lambda r:r['gap']+r['cost'])
    return {'scenario':label,'options':result,'recommended':best['id'],'note':'מדד השוואה לימודי: פער שירות ממוצע בתוספת עלות יחסית. אין אומדן סיכון אמיתי או הוראות הפעלה.'}
