# Full-length 071, part D: where archive pictures and films cut into the drawings.
# cut(i, k, frac, key, k2, frac2): the drawing that covers sentence k gives way to the picture, and carries on from (k2, frac2) as if it had kept running.
from full071_a import SHOTS, B, PICKS, still, full


def cut(i, k, frac, key, k2, frac2=0.0):
    if key not in PICKS:
        return
    rows = SHOTS[i]
    pos = k + frac
    old = max((r for r in rows if r[0] <= pos + 1e-6), key=lambda r: r[0])
    later = sorted(r[0] for r in rows if r[0] > old[0])
    after = next((r for r in sorted(rows, key=lambda r: r[0]) if r[0] > old[0]), None)

    def resume(b, im, fn=old[5]):
        t0 = 0.0 if old is first else b.sc.at(old[1], old[2])
        fn(B(b.sc, t0, b.sc.at(after[1], after[2]) if after else b.sc.dur), im)
    first = min(rows, key=lambda r: r[0])
    if abs(old[0] - pos) < 1e-6:
        rows.remove(old)
    rows.append((pos, k, frac, 'archive', key, lambda b, im: still(b, im, key, over=0 if PICKS[key].get('film') else None)))
    if not later or k2 + frac2 < later[0] - 1e-6:
        rows.append((k2 + frac2, k2, frac2, old[3], (old[4] or 'draw') + '+', resume))


cut(1, 3, 0, 'straw', 4)
cut(1, 11, .5, 'piston1938', 13)
cut(1, 13, 0, 'horses', 14, .2)
cut(2, 12, .15, 'dalkey', 13)
cut(3, 3, 0, 'sketch1834', 4, .3)
cut(3, 13, 0, 'coach1835', 13, .5)
cut(4, 0, .4, 'hecuba', 1, .1)
cut(5, 0, 0, 'newcross', 1)
cut(5, 14, 0, 'parisgare', 15, .4)
cut(6, 8, 0, 'dawlish1890', 10)
cut(6, 12, .5, 'starcross28', 13)
cut(8, 7, 0, 'tanpits', 8, .25)
cut(8, 14, .45, 'galls', 15)
cut(10, 7, 0, 'piston', 7, .35)
cut(10, 14, .55, 'aeroduct', 15)
cut(2, 1, .4, 'pipe2', 2)
cut(3, 9, 0, 'seapoint', 9, .5)
cut(9, 1, 0, 'pipe3', 2)
cut(9, 7, 0, 'flatline', 8)
cut(9, 15, .3, 'carriage', 16)
cut(10, 1, 0, 'tomcat', 1, .45)
cut(10, 12, .55, 'jakarta', 13)
cut(11, 1, .5, 'pellerin', 2)
