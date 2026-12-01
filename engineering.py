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
