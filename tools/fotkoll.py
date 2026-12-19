"""Fotkoll: stoppar utskrifter med for liten fot (Marc 2026-12-19, staende regel, CK-20261219-fotregel).
python fotkoll.py <fil.gcode>   exit 0 = stadig, 1 = FOR LITEN, 2 = kunde inte matas (raknas som nej).
Krav per kontaktyta pa lager 1 (stod raknas aldrig): modellen minst 5 x 5 mm, och ytan inkl. brim minst 1/5 av hojden.
Flera fotter: hela foten (alla ytor ihop) far uppfylla 1/5-kravet. Flera olika foremal pa samma platta: titta aven for hand."""
import re, sys, math
import numpy as np
from scipy import ndimage
C = 0.5; MINB = 5.0; KVOT = 5.0
def mat(fil):
    L = 0; t = ''; x = y = hojd = 0.0; seg = []
    for s in open(fil, encoding='utf-8', errors='ignore'):
        if s.startswith(';LAYER_CHANGE'): L += 1
        elif s.startswith(';Z:'): hojd = max(hojd, float(s[3:]))
        elif s.startswith(';TYPE:'): t = s[6:].strip()
        elif L < 2 and s[:3] in ('G0 ', 'G1 ', 'G2 ', 'G3 '):
            q = {k: float(v) for k, v in re.findall(r'([XYE])(-?[\d.]+)', s.split(';')[0])}
            nx, ny = q.get('X', x), q.get('Y', y)
            if L == 1 and q.get('E', 0) > 0 and (nx, ny) != (x, y) and t not in ('Custom', 'Skirt') and 'upport' not in t and 'tower' not in t.lower():
                seg.append((x, y, nx, ny, t == 'Brim'))
            x, y = nx, ny
    if not seg or not hojd or not any(not s[4] for s in seg): raise ValueError('ingen modell pa lager 1')
    alla = np.zeros((1200, 1200), bool); mod = np.zeros_like(alla)
    for a, b, c, d, br in seg:
        n = max(2, int(math.dist((a, b), (c, d)) / 0.2)); w = np.linspace(0, 1, n)
        i = ((b + (d - b) * w + 20) / C).astype(int); j = ((a + (c - a) * w + 20) / C).astype(int)
        alla[i, j] = True
        if not br: mod[i, j] = True
    lab, n = ndimage.label(ndimage.binary_dilation(alla, np.ones((3, 3)), 2), np.ones((3, 3)))
    def matt(m):
        i, j = np.nonzero(m); return (np.ptp(j) + 1) * C, (np.ptp(i) + 1) * C
    ytor = [(matt(mod & (lab == k)), matt(alla & (lab == k))) for k in range(1, n + 1) if (mod & (lab == k)).any()]
    return hojd, ytor, matt(alla)
if __name__ == '__main__':
    try: hojd, ytor, hela = mat(sys.argv[1])
    except Exception as e: print('FOTKOLL KUNDE INTE MATA:', e); sys.exit(2)
    krav = hojd / KVOT; ok = True
    for m, b in ytor:
        bra = min(m) >= MINB and (min(b) >= krav or min(hela) >= krav); ok &= bra
        print(f"{'ok ' if bra else 'FEL'} fot {m[0]:.1f} x {m[1]:.1f} mm, med brim {b[0]:.1f} x {b[1]:.1f} mm, hojd {hojd:.1f} mm (krav 5 x 5 mm och {krav:.1f} mm)")
    print('FOTKOLL OK' if ok else 'FOTKOLL: FOR LITEN FOT, starta inte'); sys.exit(0 if ok else 1)
