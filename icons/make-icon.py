# Draws icons/icon.svg: a Kenworth-style long-nose prime mover and four side tippers,
# laid out to real measurements in metres and projected through a camera.
# Usage: python3 icons/make-icon.py [camera angle, deg] [output svg]
import math, sys
# ---- camera / perspective -------------------------------------------------
CX, HY, FL = 262, 348, 560
CAMH = 1.6                           # eye height, metres
TH = math.radians(float(sys.argv[1]) if len(sys.argv) > 1 else 62)
XF, ZF = 1.0, 10.5
u = (-math.cos(TH), math.sin(TH))    # along the train, rearwards (x, z)
w = (math.sin(TH), math.cos(TH))     # across the train, away from camera
def P(X, Y, L=0.0):
    x = XF + X * u[0] + L * w[0]; z = ZF + X * u[1] + L * w[1]
    return (CX + FL * x / z, HY - FL * (Y - CAMH) / z)
def path(pts, close=True):
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + (' Z' if close else '')
out = []
def poly(pts3, fill, stroke=None, sw=0, extra=''):
    pts = [P(*p) for p in pts3]
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
    out.append(f'<path d="{path(pts)}" fill="{fill}"{s}{extra}/>')
def side(xy, fill, L=0.0, **k): poly([(x, y, L) for x, y in xy], fill, **k)
def front(X, ly, fill, **k): poly([(X, y, l) for l, y in ly], fill, **k)
def rectS(x0, x1, y0, y1, fill, L=0.0, **k): side([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, L, **k)
def rectF(X, l0, l1, y0, y1, fill, **k): front(X, [(l0, y0), (l1, y0), (l1, y1), (l0, y1)], fill, **k)
def circS(cx, cy, r, fill, L=0.0, n=40, **k): side([(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)], fill, L, **k)
def circF(X, cl, cy, r, fill, n=32, **k): front(X, [(cl + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)], fill, **k)
def wheel(x, r=0.52):
    circS(x, r, r, '#0c0c0c', L=0.42)                 # inner dual
    for i in range(6):                                # tread between the duals
        circS(x, r, r, '#141414', L=0.07 * i)
    circS(x, r, r, '#161616', stroke='#2e2e2e', sw=0.8)
    circS(x, r, r * .62, 'url(#rim)', stroke='#6b7076', sw=0.6)
    for k in range(8):
        a = 2 * math.pi * k / 8; circS(x + r * .4 * math.cos(a), r + r * .4 * math.sin(a), r * .05, '#5c6168', n=8)
    circS(x, r, r * .18, '#8a9097', n=16)
def shade_ground(x0, x1):
    poly([(x0, 0.01, -0.3), (x1, 0.01, -0.3), (x1, 0.01, 2.8), (x0, 0.01, 2.8)], 'rgba(0,0,0,.35)')

# ---- side tipper: X0 = front of tub, length 10.6 m --------------------------
TL = 10.6
def tipper(X0, dolly):
    Xr = X0 + TL
    shade_ground(X0 - (2.4 if dolly else 0), Xr + 0.2)
    # tub front face (visible end), ore peak behind the rim
    rectF(X0, 0.05, 2.45, 1.55, 3.3, '#a83d72')
    side([(X0 + .3, 3.2), (X0 + 1.6, 3.75), (Xr - 1.6, 3.75), (Xr - .3, 3.2)], '#b5582a', L=1.25)
    side([(X0 + 1.2, 3.55), (X0 + 2.4, 3.8), (Xr - 2.4, 3.8), (Xr - 1.2, 3.55)], '#d0662f', L=1.25)
    # running gear
    rectS(X0 + .3, Xr - .1, 1.15, 1.45, '#262626')
    rear = 4 if dolly else 3                       # lead trailer: tri-axle; trailers 2-4: quad-axle
    for i in range(rear): wheel(Xr - 1.25 - 1.35 * i, .5)   # rearmost (farthest) first
    rectS(Xr - 1.9 - 1.35 * (rear - 1), Xr - .6, 1.0, 1.12, '#333')
    rectS(Xr - .05, Xr + .1, .25, 1.15, '#151515')                       # mud flap
    if dolly:
        rectS(X0 - 2.2, X0 + .8, 1.0, 1.08, '#e8b100')                      # drawbar
        rectS(X0 + .2, X0 + 3.95, 1.08, 1.2, '#2e2e2e')            # tri-axle dolly
        for a in (X0 + 3.45, X0 + 2.1, X0 + .75): wheel(a, .5)
    # tub side: flat panel, rounded belly, ribs, top rail, hinge rail, ram
    belly = [(X0 + .05, 3.3), (Xr - .05, 3.3), (Xr - .05, 1.95), (Xr - .4, 1.6), (X0 + .4, 1.6), (X0 + .05, 1.95)]
    side(belly, 'url(#pink)', stroke='#8d2f5d', sw=1.2)
    rectS(X0 + .05, Xr - .05, 3.12, 3.3, '#ffd0e6')
    for k in range(1, 8):
        x = X0 + k * TL / 8; rectS(x - .07, x + .07, 1.62, 3.12, '#c94f8c')
    rectS(X0 + .2, Xr - .2, 1.45, 1.6, '#e8b100')
    rectS(X0 + TL / 2 - .15, X0 + TL / 2 + .15, 1.3, 2.0, 'url(#chrome)')
    rectS(Xr - .25, Xr - .1, 1.95, 2.15, '#ff3030')

# ---- Kenworth-style long-nose prime mover, X = 0 at the roo bar -------------
def truck():
    shade_ground(-.1, 10.2)
    # front faces, farthest first
    rectF(4.6, 0.05, 2.45, 3.4, 3.62, '#c2508a')                           # sleeper roof cap
    rectF(2.7, 0.05, 2.45, 2.45, 3.42, '#c2508a')                          # cab front
    rectF(2.66, 0.2, 2.3, 2.62, 3.25, '#22303e'); rectF(2.66, 0.25, 1.1, 2.68, 3.2, 'rgba(255,255,255,.18)')
    rectF(2.62, 0.0, 2.5, 3.28, 3.44, '#1a1a1a')                           # sun visor
    rectF(0.34, 0.0, 2.5, 0.95, 2.42, '#c2508a', stroke='#8d2f5d', sw=.8)   # full-width bonnet front
    rectF(0.32, 0.0, 0.62, 0.95, 1.5, '#c2508a'); rectF(0.32, 1.88, 2.5, 0.95, 1.5, '#c2508a')   # guards
    rectF(0.3, 0.62, 1.88, 0.95, 2.32, 'url(#chromeV)', stroke='#5d6268', sw=.8)                  # grille
    for k in range(1, 9): rectF(0.29, 0.7, 1.8, 0.95 + k * .15, 0.98 + k * .15, '#4a4f55')
    rectF(0.31, 0.6, 1.9, 2.3, 2.42, '#f062a4')
    for cl in (0.3, 2.2): circF(0.3, cl, 1.25, .16, '#fff4c0', stroke='#333', sw=.6)
    rectF(0.12, 0.0, 2.5, 0.45, 0.9, '#2b2e33')                             # bumper
    # chassis + drives under the first trailer
    rectS(.3, 10.1, .85, 1.15, '#262626')
    for a in (9.9, 8.55, 7.2): wheel(a, .53)
    rectS(6.6, 10.4, .95, 1.06, '#333'); rectS(10.1, 10.25, .25, 1.1, '#151515')
    rectS(7.4, 8.6, 1.15, 1.32, '#555')                                    # turntable
    wheel(1.2, .55)
    # bonnet side with wheel arch
    arch = [(1.2 + .75 * math.cos(a), .55 + .75 * math.sin(a)) for a in [math.pi * i / 16 for i in range(0, 17)]]
    side([(.3, 2.32), (2.72, 2.5), (2.72, 1.0), (1.95, 1.0)] + arch[::1][1:] + [(.45, 1.0), (.3, 1.2)], 'url(#pink)', stroke='#8d2f5d', sw=1.2)
    side([(.4, 2.24), (2.6, 2.4), (2.6, 2.32), (.4, 2.16)], '#ffd0e6')
    # cab + sleeper
    side([(2.7, 1.15), (4.62, 1.15), (4.62, 3.42), (2.95, 3.42), (2.7, 2.5)], 'url(#pink)', stroke='#8d2f5d', sw=1.2)
    side([(3.05, 2.62), (3.95, 2.62), (3.95, 3.28), (3.12, 3.28)], '#22303e'); side([(3.2, 2.7), (3.45, 2.7), (3.3, 3.2), (3.18, 3.2)], 'rgba(255,255,255,.25)')
    rectS(2.75, 4.5, 2.5, 2.54, '#8d2f5d'); rectS(4.0, 4.5, 1.25, 2.5, 'rgba(0,0,0,.05)')
    side([(4.62, 1.15), (6.25, 1.15), (6.25, 3.5), (6.1, 3.62), (4.62, 3.62)], 'url(#pink)', stroke='#8d2f5d', sw=1.2)
    rectS(4.8, 6.05, 3.3, 3.38, '#ffd0e6')
    rectS(2.6, 3.0, 1.9, 3.0, 'url(#chrome)')                              # air cleaner
    side([(3.1, .55), (4.5, .55), (4.5, 1.2), (3.1, 1.2)], 'url(#chromeV)', stroke='#6b7076', sw=.6)   # tank
    rectS(4.62, 4.78, 1.3, 4.35, 'url(#chrome)')                            # stack
    rectS(2.62, 2.98, 3.42, 3.5, '#1a1a1a')                                  # visor edge
    # roo bar, nearest of all
    for cl in (0.15, 0.85, 1.65, 2.35): rectF(0.0, cl - .05, cl + .05, .45, 1.95, '#2b2e33')
    for y in (1.3, 1.9): rectF(0.0, 0.1, 2.4, y - .04, y + .04, '#2b2e33')
    circF(0.0, 0.5, 2.05, .13, '#fff4c0', stroke='#222', sw=.6); circF(0.0, 2.0, 2.05, .13, '#fff4c0', stroke='#222', sw=.6)

# ---- scene ---------------------------------------------------------------
GAP = 2.3
T1 = 6.45
fronts = [T1 + k * (TL + GAP) for k in range(4)]
VPx = CX - FL / math.tan(TH)
# road on the ground, converging to the vanishing point
def gpoly(pts, fill): poly([(x, 0, l) for x, l in pts], fill)
gpoly([(-5, -4.8), (400, -4.8), (400, 3.6), (-5, 3.6)], '#3a3330')
gpoly([(-5, -4.6), (400, -4.6), (400, -4.45), (-5, -4.45)], '#f2f2f2')
gpoly([(-5, 3.3), (400, 3.3), (400, 3.42), (-5, 3.42)], '#f2f2f2')
for k in range(-3, 60):
    gpoly([(k * 7, -.68), (k * 7 + 3.5, -.68), (k * 7 + 3.5, -.56), (k * 7, -.56)], '#f2f2f2')
for k, X0 in reversed(list(enumerate(fronts))): tipper(X0, k > 0)
truck()
body = '\n  '.join(out)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b5e9c"/><stop offset=".6" stop-color="#f29a4a"/><stop offset="1" stop-color="#ffd27a"/></linearGradient>
    <linearGradient id="dirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b04a24"/><stop offset="1" stop-color="#d0662f"/></linearGradient>
    <linearGradient id="pink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8cc4"/><stop offset=".5" stop-color="#f062a4"/><stop offset="1" stop-color="#bd477f"/></linearGradient>
    <linearGradient id="chrome" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8d939a"/><stop offset=".35" stop-color="#f4f6f8"/><stop offset=".7" stop-color="#b9bfc6"/><stop offset="1" stop-color="#7c828a"/></linearGradient>
    <linearGradient id="chromeV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f6f8"/><stop offset=".5" stop-color="#b9bfc6"/><stop offset="1" stop-color="#7c828a"/></linearGradient>
    <radialGradient id="rim" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#c3c8ce"/><stop offset="1" stop-color="#7f858c"/></radialGradient>
  </defs>
  <rect width="512" height="{HY}" fill="url(#sky)"/>
  <circle cx="{VPx + 70:.0f}" cy="{HY - 22}" r="34" fill="#fff1b8" opacity=".9"/>
  <path d="M0 {HY - 8} Q90 {HY - 30} 180 {HY - 12} T380 {HY - 16} T512 {HY - 6} V{HY + 1} H0 Z" fill="#9c4a2a" opacity=".7"/>
  <rect y="{HY}" width="512" height="{512 - HY}" fill="url(#dirt)"/>
  {body}
  <g font-family="Arial Black,Arial,sans-serif" font-weight="900" font-size="74" stroke="#7a2e14" stroke-width="10" paint-order="stroke" letter-spacing="-1">
    <text x="22" y="92" fill="#fff">LET'S</text>
    <text x="22" y="166" fill="#ff7ab8">HAUL</text>
  </g>
</svg>'''
open(sys.argv[2] if len(sys.argv) > 2 else 'icons/icon.svg', 'w').write(svg)
print('VP x', round(VPx), 'front x', [round(P(0, 0)[0]), round(P(0, 0, 2.5)[0])], 'tail', [round(v) for v in P(fronts[-1] + TL, 0)])
