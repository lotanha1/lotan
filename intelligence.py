"""Read-only analytics for an independent synthetic teaching signal."""
import math, random, statistics
from engineering import benchmark

def assessment(mode='normal'):
    if mode not in ('normal','review'): raise ValueError('unknown mode')
    result=benchmark(mode)
    # Empirical one-class nearest-neighbor model fitted to independent healthy data.
    rng=random.Random(210)
    training=sorted(rng.gauss(0,.025) for _ in range(240))
    validation=[rng.gauss(0,.025) for _ in range(120)]
    def distance(x):
        return statistics.mean(sorted(abs(x-y) for y in training)[:8])
    distances=sorted(map(distance,validation)); threshold=max(distances[math.ceil(.95*len(distances))-1],1e-8)
    rows=[dict(sample=r['sample'], novelty=round(distance(r['residual'])/threshold,5), score=r['score']) for r in result['rows']]
    count=sum(r['novelty']>1 for r in rows)
    first=result['first_review']
    return dict(mode=mode, training_count=len(training), validation_count=len(validation), novelty_count=count, sample_count=len(rows), first_review=first, rows=rows, status='נדרש אימות' if first is not None else 'לא זוהתה סטייה מצטברת', explanation='הצטברה סטייה באות הניסוי. יש לבדוק כיול, איכות מדידה ומקור מידע עצמאי.' if first is not None else 'לא התקבלה התרעת CUSUM בריצה זו. חריגות בודדות אינן הוכחה לכשל.', method='מודל שכנים קרובים חד-מחלקתי, המאומן על אות סינתטי תקין; ההמלצה מבוססת כללים. אין הסתברות מתקפה מכוילת.')

def comparison():
    from engineering import classroom_whatif
    rows=[classroom_whatif(m) for m in ('standard','busy','reserve')]
    return {'rows':rows,'note':'השוואה לימודית ביחידות יחסיות; אינה תחזית או המלצה להפעלת תשתית.'}
