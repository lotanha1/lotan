"""Fictional, non-geographic water network; read-only educational simulation."""
import argparse, csv, math, random, time
from datetime import datetime, timezone
from pathlib import Path
import networkx as nx

ZONES = {'A': 40, 'B': 30, 'C': 20}

def build_network():
    g = nx.DiGraph()
    g.add_node('Supply', kind='source')
    g.add_node('Tank', kind='storage')
    g.add_node('Pump', kind='pump')
    g.add_node('Junction', kind='junction')
    g.add_edges_from([('Supply','Tank'),('Tank','Pump'),('Pump','Junction')])
    for zone in ZONES:
        g.add_node(zone, kind='consumer')
        g.add_edge('Junction',zone)
    return g

def generate(rng, step):
    factor = 1 + .08 * math.sin(step / 12)
    demand = {z: round(v * factor + rng.uniform(-.5,.5), 2) for z,v in ZONES.items()}
    total = round(sum(demand.values()), 2)
    return {'timestamp': datetime.now(timezone.utc).isoformat(), 'sample': step,
            'inflow': total, **{f'zone_{z}':v for z,v in demand.items()},
            'pressure_demo': round(4 + .05 * math.sin(step/12) + rng.uniform(-.02,.02),2)}

def analyze(row):
    fields = ['inflow','zone_A','zone_B','zone_C','pressure_demo']
    try:
        values = [float(row[k]) for k in fields]
        if not all(math.isfinite(v) and v >= 0 for v in values):
            raise ValueError('invalid measurement')
    except (KeyError, TypeError, ValueError):
        return 'REVIEW', None, 'Verify missing or invalid measurements'
    residual = round(values[0] - sum(values[1:4]), 4)
    if abs(residual) > .05:
        return 'REVIEW', residual, 'Verify measurements with an independent source'
    return 'NORMAL', residual, 'Continue monitoring (demo only)'

def run(args):
    graph = build_network()
    nx.write_graphml(graph, args.graph)
    rng = random.Random(42)
    source = open(args.replay, newline='', encoding='utf-8') if args.replay else None
    try:
        rows = csv.DictReader(source) if source else (generate(rng,i) for i in range(1,args.samples+1))
        fields = ['timestamp','sample','inflow','zone_A','zone_B','zone_C','pressure_demo','status','balance_residual','recommendation']
        with open(args.output,'w',newline='',encoding='utf-8') as file:
            writer = csv.DictWriter(file,fieldnames=fields,extrasaction='ignore'); writer.writeheader()
            for row in rows:
                status,residual,advice = analyze(row)
                graph.nodes['Junction']['status'] = status
                graph.nodes['Junction']['last_sample'] = str(row.get('sample',''))
                writer.writerow(dict(row,status=status,balance_residual=residual,recommendation=advice)); file.flush()
                print(f"Sample {row.get('sample','?')}: {status} | balance residual={residual} | {advice}")
                time.sleep(args.interval)
        nx.write_graphml(graph,args.graph)
    finally:
        if source: source.close()

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--samples',type=int,default=20)
    p.add_argument('--interval',type=float,default=1)
    p.add_argument('--output',default='telemetry.csv')
    p.add_argument('--graph',default='network.graphml')
    p.add_argument('--replay')
    a=p.parse_args()
    if a.samples < 1 or a.interval < 0: p.error('positive sample count and nonnegative interval required')
    if a.replay and Path(a.replay).resolve()==Path(a.output).resolve(): p.error('replay and output must differ')
    run(a)
