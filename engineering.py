"""Independent, dimensionless laboratory benchmark. No infrastructure control."""
import random, math, statistics

def benchmark(mode='normal'):
    if mode not in ('normal','review'): raise ValueError('unknown mode')
    rng=random.Random(78)
    calibration=[rng.gauss(0,0.025) for _ in range(80)]
    sigma=statistics.stdev(calibration); mu=statistics.mean(calibration)
    pos=neg=0.; rows=[]; first=None
    for k in range(60):
        expected=1+0.10*math.sin(k/10)
        measured=expected+rng.gauss(0,.025)
        # Abstract measurement-quality test; not a plant or attack simulation.
        if mode=='review' and k>=25: measured+=0.045
        residual=measured-expected; z=(residual-mu)/sigma
        pos=max(0.,pos+z-.5); neg=max(0.,neg-z-.5)
        score=max(pos,neg)
        if score>=5 and first is None: first=k
        rows.append(dict(sample=k,expected=round(expected,5),measured=round(measured,5),residual=round(residual,5),score=round(score,5),review=first is not None))
    return dict(mode=mode, sigma=sigma, threshold=5, first_review=first, rows=rows)


def physical_lab(mode='normal'):
    """Independent classroom bench; illustrative nominal operation only."""
    if mode not in ('normal','review'): raise ValueError('unknown mode')
    rng=random.Random(92)
    rows=[]; level=0.50
    for k in range(60):
        # Dimensionless storage integrator, not a municipal hydraulic model.
        incoming=.50+.06*math.sin(k/9); outgoing=.50+.04*math.cos(k/11)
        level+=.025*(incoming-outgoing)
        # Generic laboratory motor: balanced three-phase resistive-equivalent load.
        voltage=24.; current=.8+.12*math.sin(k/9); pf=.85
        power=math.sqrt(3)*voltage*current*pf
        rows.append(dict(sample=k,level=round(level,5),level_measured=round(level+rng.gauss(0,.002),5),power=round(power,4),power_measured=round(power+rng.gauss(0,.3),4),current=round(current,4),voltage=voltage,pf=pf))
    return {'rows':rows,'mode':mode,'signal':benchmark(mode)}


def classroom_whatif(mode='standard'):
    """Abstract service-demand exercise, unrelated to city or water network."""
    if mode not in ('standard','busy','reserve'): raise ValueError('unknown mode')
    capacity={'standard':100,'busy':100,'reserve':120}[mode]
    demand={'standard':90,'busy':115,'reserve':115}[mode]
    served=min(capacity,demand); gap=demand-served
    return dict(mode=mode,capacity=capacity,demand=demand,served=served,coverage=round(100*served/demand,2),impact=round(100*gap/demand,2),risk_label='דורש בחינה' if gap else 'אין פער במודל',recommendation='בחן חלופות שירות ואמת את הנחות המודל.' if gap else 'המשך ניטור ובדוק שהנחות המודל תקפות.', disclaimer='תרגיל קיבולת מופשט ביחידות יחסיות. לא תחזית תשתית או הסתברות כשל.')


def resilience_lab(mode='normal'):
    """Fictional isolated teaching bench; no locations, infrastructure or control commands."""
    if mode not in ('normal','measurement','bench_fault'): raise ValueError('unknown mode')
    signal=benchmark('review' if mode=='measurement' else 'normal')
    # Illustrative independent classroom reliability assumptions, not fitted probabilities.
    p=.08
    reliability=1-p
    redundant=1-p*p
    rows=signal['rows']
    return dict(mode=mode, signal=signal, bench_status='בדיקה נדרשת' if mode!='normal' else 'תקין',
        affected=['תצוגת המדידה','בדיקת עקביות'] if mode=='measurement' else (['אביזר המעבדה','מדידת מצב מקומית'] if mode=='bench_fault' else []),
        reliability=round(100*reliability,2), redundant=round(100*redundant,2),
        risk=round(100*p,2), redundant_risk=round(100*p*p,2),
        recommendation={'normal':'המשך ניטור וכיול תקופתי.','measurement':'אמת את המדידה מול מקור עצמאי; אל תסתמך על אות חשוד.','bench_fault':'עצור את הניסוי ובדוק את האביזר במעבדה לפני המשך.'}[mode])
