"""Shot plan for the whole film, tied to sentence numbers in out/116/timeline.json so it survives re-narration.

    python lta3d/shots.py      # writes lta3d/plan-full.json and prints gaps, clip lengths and repeats

Each row: (first sentence, last sentence, kind, shots). kind 'a' = archive stills as (set, key, caption),
'3d' = a Blender scene name. Set a/b = the two picture pools listed in credits-a.json / credits-b.json.
"""
import collections, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
P, S = 'PAINTING', 'SMITHSONIAN'
def a(k, c=''): return ('a', k, c)
def b(k, c=''): return ('b', k, c)

PLAN = [
 (0, 18, '3d', 'opening'),
 (19, 22, 'a', [a('tailor-6', 'THE PATRON SAINTS OF TAILORS  ·  THE MET'), a('handsewing-1', 'FRANCESCO GIOLI, THE SEAMSTRESS, 1875'), a('handsewing-8', 'RICHARD REDGRAVE, THE SEMPSTRESS'), a('handsewing-7', "'HET NAAISTERTJE'  ·  RIJKSMUSEUM")]),
 (23, 24, 'a', [a('tailor-14', 'TRADES AND CRAFTS  ·  RIJKSMUSEUM'), b('thimonnier-2', 'BARTHELEMY THIMONNIER  ·  AMPLEPUIS MUSEUM')]),
 (25, 28, '3d', 'chain_build'),
 (29, 32, 'a', [b('newyork-10', 'PARIS, JULY 1830'), b('newyork-11', 'PARIS, JULY 1830'), a('tailor-12', 'A TAILORS\' SHOPFRONT  ·  STATE LIBRARY OF QUEENSLAND'), a('tailor-4', 'UNIFORM WORKSHOP  ·  STATE LIBRARY OF QUEENSLAND'), a('tailor-8', 'TAILORS\' WORKROOM, 1909')]),
 (33, 35, 'a', [b('newyork-7', 'PARIS STREET FIGHTING, 1830'), a('handsewing-6', 'CHRISTIAN KROHG, SEAMSTRESS'), b('thimonnier-14', 'THIMONNIER MUSEUM, AMPLEPUIS')]),
 (36, 40, '3d', 'chain_unravel'),
 (41, 41, 'a', [b('newyork-1', 'A VIEW OF NEW YORK'), b('newyork-3', 'NEW YORK, MERCHANTS\' EXCHANGE')]),
 (42, 43, 'a', [b('hunt-2', 'WALTER HUNT\'S MACHINE, SKETCH')]),
 (44, 54, '3d', 'lockstitch'),
 (55, 60, 'a', [b('hunt-1', 'HUNT\'S PATENT MODEL, 1854'), b('hunt-3', 'WALTER HUNT, PATENT 14,019: A SHIRT COLLAR'), b('hunt-5', 'HUNT\'S PAPER COLLAR'), b('hunt-6', 'RIFLE DRAWINGS, ANOTHER OF HUNT\'S FIELDS'), b('patent-6', 'HOWE MACHINE  ·  INDIANA STATE MUSEUM')]),
 (61, 65, 'a', [a('howe-3', 'ELIAS HOWE (1819-1867)  ·  SCIENCE MUSEUM'), a('howe-4', 'MEN OF PROGRESS, PAINTING BY C. SCHUSSELE, 1862'), a('howe-9', "HOWE'S PATENT MODEL  ·  " + S), b('patent-1', 'HOWE SEWING MACHINE, 1846')]),
 (66, 74, 'a', [b('patent-8', 'US PATENT 4,750: THE SHUTTLE'), b('patent-5', 'HOWE MACHINE DRAWING  ·  US NATIONAL ARCHIVES'), a('howe-10', "HOWE'S PATENT MODEL  ·  " + S), b('patent-8', 'US PATENT 4,750: THE SHUTTLE'), b('patent-3', 'HOWE MACHINE  ·  INDIANA STATE MUSEUM'), b('patent-6', 'HOWE MACHINE  ·  INDIANA STATE MUSEUM')]),
 (75, 81, 'a', [b('patent-7', 'US PATENT 4,750, 10 SEPTEMBER 1846'), a('tailor-2', 'TAILORS AT WORK  ·  THE MET'), a('tailor-5', 'A TAILOR\'S CATALOGUE, PARIS'), a('tailor-7', 'THE TAMING OF THE SHREW: THE TAILOR'), a('tailor-15', 'TRADES AND CRAFTS  ·  RIJKSMUSEUM')]),
 (82, 87, 'a', [b('newyork-15', 'A LONDON STREET, MID 19TH CENTURY'), a('handsewing-2', 'ROBERT HERDMAN, THE YOUNG SEAMSTRESS'), b('boston-10', 'A PACKET SHIP, BOSTON'), a('handsewing-14', 'HARRIET BACKER, BY LAMPLIGHT'), a('handsewing-13', 'FRITZ VON UHDE, AT THE WINDOW, 1890')]),
 (88, 94, 'a', [a('handsewing-9', 'MAGAZINE ENGRAVING, 1890'), b('patent-9', 'JULIUS HATCH\'S SEWING MACHINE  ·  NATIONAL ARCHIVES'), b('patent-10', 'BENJAMIN BEAN\'S SEWING MACHINE'), a('hook-9', 'AN EARLY SEWING MACHINE'), a('howe-13', 'HOWE MACHINE CO. FACTORY  ·  LIBRARY OF CONGRESS'), b('patentwar-7', 'WHEELER AND WILSON TRADE CARD')]),
 (95, 102, 'a', [a('hook-10', 'AN EARLY SEWING MACHINE'), b('patent-14', 'J. L. HINDS\' SEWING MACHINE, DRAWING'), b('patent-13', 'CARLOS STEBBINS\' SEWING MACHINE'), a('hook-1', 'A. B. WILSON\'S ROTARY HOOK, US PATENT 9,041'), a('hook-11', 'AN EARLY SEWING MACHINE')]),
 (103, 112, '3d', 'rotary_hook'),
 (113, 120, '3d', 'tension'),
 (121, 133, '3d', 'timing_needle'),
 (134, 136, 'a', [b('patent-15', 'SEWING GUIDES, PATENT DRAWING'), a('howe-7', 'HOWE MACHINE, 1846: THE CLOTH ON PINS'), a('hook-12', 'AN EARLY SEWING MACHINE')]),
 (137, 139, '3d', 'feed_dogs'),
 (140, 143, 'a', [a('needle-1', 'FEED DOGS, SINGER MODEL 27'), a('handsewing-12', 'JOSEF MANES, THE SEAMSTRESS'), a('handsewing-15', 'HARRIET BACKER, WOMAN SEWING')]),
 (144, 149, '3d', 'feed_order'),
 (150, 154, 'a', [b('patentwar-6', 'EMPIRE SEWING MACHINE CO., LITHOGRAPH'), b('modern-4', 'NEW HOME CO., NEEDLE DEPARTMENT'), a('modern-1', 'FACTORY SEWING MACHINES  ·  LEEDS INDUSTRIAL MUSEUM'), a('modern-2', 'FACTORY SEWING MACHINES  ·  LEEDS INDUSTRIAL MUSEUM')]),
 (155, 159, 'a', [b('boston-8', 'BOSTON, 1850  ·  BIRD\'S EYE VIEW BY J. BACHMANN'), b('boston-7', 'BOSTON, 1850'), a('singer-3', 'ISAAC MERRITT SINGER'), b('boston-4', 'BOSTON, 1850')]),
 (160, 174, 'a', [a('singer-5', "SINGER'S PATENT MODEL, 1854"), a('treadle-1', 'TREADLE MACHINE, 1953'), a('treadle-2', 'TREADLE MACHINE, 1953'), a('singer-2', 'ISAAC SINGER, BY E. H. MAY, 1869  ·  NATIONAL PORTRAIT GALLERY'), a('treadle-3', 'TREADLE MACHINE, 1953'), a('treadle-9', 'TREADLE MACHINE, 1953'), a('modern-3', 'MACHINISTS  ·  STATE LIBRARY OF QUEENSLAND'), b('modern-13', 'NEW HOME SEWING MACHINE CARD'), a('treadle-4', 'SINGER 66K TREADLE MACHINE')]),
 (175, 188, 'a', [b('patentwar-1', 'CROWN SEWING MACHINES, TRADE CARD'), a('singer-5', "SINGER'S PATENT MODEL, 1854"), b('hunt-2', "HUNT'S MACHINE, THE EARLIER LOCKSTITCH"), b('patent-2', "HOWE'S PATENT MODEL  ·  " + S), b('boston-14', 'LITHOGRAPH PORTRAIT, 1847'), b('patentwar-2', "'MAMA'S NEW MACHINE', AMERICAN SEWING MACHINE CO."), b('patentwar-3', 'CROWN SEWING MACHINES, TRADE CARD'), b('patentwar-4', 'CROWN SEWING MACHINES, TRADE CARD'), b('modern-7', 'NEW HOME, TRADE CARD'), b('patent-3', 'HOWE MACHINE  ·  INDIANA STATE MUSEUM')]),
 (189, 194, 'a', [b('patentwar-6', 'EMPIRE SEWING MACHINE CO.'), b('patentwar-7', 'WHEELER AND WILSON'), b('modern-5', 'NEW HOME, TRADE CARD'), a('howe-4', 'MEN OF PROGRESS, 1862'), b('modern-2', 'NEW HOME SEWING MACHINE CO. OFFICE')]),
 (195, 203, 'a', [b('patentwar-8', "J. & P. COATS' THREAD, TRADE CARD"), b('modern-9', 'NEW HOME, TRADE CARD'), b('modern-10', 'NEW HOME ADVERTISEMENT, 1882'), b('patentwar-10', "J. & P. COATS' THREAD"), b('modern-11', 'NEW HOME, TRADE CARD'), b('patentwar-12', "J. & P. COATS' THREAD"), b('modern-6', 'NEW HOME, TRADE CARD'), b('modern-12', 'NEW HOME, TRADE CARD')]),
 (204, 207, 'a', [a('bobbin-10', 'BOBBIN, MODERN MACHINE'), a('bobbin-5', 'BOBBINS'), a('shuttle-1', 'LOCKSTITCH  ·  DIAGRAM BY A. ATKIELSKI')]),
 (208, 209, 'a', [a('modern-4', 'A SEWING MACHINE AT WORK TODAY'), a('modern-7', 'A SEWING FLOOR TODAY')]),
 (210, 217, '3d', 'ending'),
]


def main():
    tl = json.load(open(os.path.join(HERE, '..', 'out', '116', 'timeline.json')))
    sent, end = tl['sentences'], tl['duration']
    start = lambda i: 0.0 if i == 0 else round(sent[i]['start'] - .2, 3)
    # the scene that follows a sound break begins when the break does
    plan, uses, nxt = [], collections.Counter(), 0
    bites = tl.get('bites', [])
    for first, last, kind, shots in PLAN:
        assert first == nxt, (first, nxt); nxt = last + 1
        t0, t1 = start(first), start(last + 1) if last + 1 < len(sent) else round(end, 3)
        brk = next((n for n, x in enumerate(bites) if last + 1 < len(sent) and x['section'] == sent[last + 1]['section'] and x['section'] != sent[last]['section']), None)
        if brk is not None:
            nxt_t, t1 = t1, bites[brk]['start']
            after = {'start': t1, 'end': nxt_t, 'scene': 'bite%d' % (brk + 1)}
        if kind == '3d':
            plan.append({'start': t0, 'end': t1, 'scene': shots})
            if brk is not None: plan.append(after)
            continue
        step = (t1 - t0) / len(shots)
        for n, (pool, key, cap) in enumerate(shots):
            uses[(pool, key)] += 1
            plan.append({'start': round(t0 + n * step, 3), 'end': round(t0 + (n + 1) * step, 3), 'pool': pool, 'img': key, 'caption': cap})
        if brk is not None: plan.append(after)
    assert nxt == len(sent), (nxt, len(sent))
    json.dump(plan, open(os.path.join(HERE, 'plan-full.json'), 'w'), indent=1)
    arc = [p['end'] - p['start'] for p in plan if 'img' in p]
    d3 = sum(p['end'] - p['start'] for p in plan if 'scene' in p)
    print(f"{len(arc)} stills, avg {sum(arc)/len(arc):.1f}s, max {max(arc):.1f}s; 3D {d3:.0f}s of {end:.0f}s")
    print('long clips:', [(p['img'], round(p['end'] - p['start'], 1)) for p in plan if 'img' in p and p['end'] - p['start'] > 6])
    print('used 3+:', [k for k, v in uses.items() if v > 2])


if __name__ == '__main__':
    main()
