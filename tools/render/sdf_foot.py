# Procedural anatomical foot (right foot), units: cm. Toes +x, big toe +y, ground z=0.
import numpy as np, sys, os
from skimage.measure import marching_cubes

def length(v): return np.sqrt(np.sum(v*v, axis=-1))

def ellipsoid(p, c, r):
    q = (p - np.array(c)) 
    k0 = length(q/np.array(r)); k1 = length(q/(np.array(r)**2))
    return k0*(k0-1.0)/np.maximum(k1, 1e-9)

def round_cone(p, a, b, r1, r2, zs=1.0):
    a = np.array(a, float); b = np.array(b, float)
    p = p.copy()
    # flatten cross-section around segment height
    if zs != 1.0:
        t = np.clip(np.sum((p-a)*(b-a),-1)/np.dot(b-a,b-a),0,1)
        zc = a[2] + t*(b[2]-a[2])
        p[...,2] = zc + (p[...,2]-zc)/zs
    ba = b - a; l2 = np.dot(ba, ba); rr = r1 - r2; a2 = l2 - rr*rr; il2 = 1.0/l2
    pa = p - a
    y = np.sum(pa*ba, -1)
    z = y - l2
    xv = pa*l2 - y[...,None]*ba
    x2 = np.sum(xv*xv, -1)
    y2 = y*y*l2; z2 = z*z*l2
    k = np.sign(rr)*rr*rr*x2
    d = np.where(np.sign(z)*a2*z2 > k, np.sqrt(x2+z2)*il2 - r2,
        np.where(np.sign(y)*a2*y2 < k, np.sqrt(x2+y2)*il2 - r1,
                 (np.sqrt(x2*a2*il2)+y*rr)*il2 - r1))
    return d

def smin(a, b, k):
    h = np.clip(0.5 + 0.5*(b-a)/k, 0, 1)
    return b*(1-h) + a*h - k*h*(1-h)

def smax(a, b, k): return -smin(-a, -b, k)

TOES = [  # P0, P1, P2, r0, r1, r2, zflatten, nail (len, halfwidth)
    ((18.0, 3.1, 2.0), (21.6, 3.35, 1.65), (24.35, 3.25, 1.12), 1.62, 1.52, 1.34, 0.72, (2.25, 1.0)),
    ((18.7, 1.15, 1.75), (21.0, 1.02, 1.98), (22.95, 0.85, 0.88), 1.02, 0.97, 0.86, 0.8, (0.95, 0.57)),
    ((18.3, -0.75, 1.65), (20.4, -0.87, 1.86), (22.15, -1.05, 0.82), 0.99, 0.94, 0.84, 0.8, (0.85, 0.54)),
    ((17.7, -2.45, 1.55), (19.6, -2.65, 1.7), (21.2, -2.9, 0.78), 0.94, 0.89, 0.8, 0.8, (0.75, 0.5)),
    ((17.0, -3.95, 1.45), (18.6, -4.2, 1.5), (19.9, -4.45, 0.74), 0.9, 0.82, 0.74, 0.8, (0.6, 0.43)),
]

def toe_sdf(p, t):
    P0,P1,P2,r0,r1,r2,zs,_ = t
    d1 = round_cone(p, P0, P1, r0, r1, zs)
    d2 = round_cone(p, P1, P2, r1, r2, zs)
    return smin(d1, d2, 0.25)

def foot_body(p):
    d = ellipsoid(p, (3.4, 0.0, 3.25), (3.5, 3.0, 3.6))                        # heel
    d = smin(d, round_cone(p, (4.7,0.1,4.0), (5.3,0.35,12.0), 3.25, 2.85), 1.6)  # ankle/leg
    d = smin(d, ellipsoid(p, (5.25, 2.75, 7.4), (1.25, 0.85, 1.3)), 0.8)        # medial malleolus
    d = smin(d, ellipsoid(p, (4.35, -2.75, 6.7), (1.3, 0.85, 1.35)), 0.8)       # lateral malleolus
    d = smin(d, ellipsoid(p, (9.6, 0.25, 3.45), (6.1, 3.85, 3.0)), 1.8)         # midfoot
    d = smin(d, round_cone(p, (6.8,0.7,5.6), (15.6,0.9,2.75), 2.1, 1.55), 1.5)  # instep line
    d = smin(d, ellipsoid(p, (16.0, -0.2, 2.2), (3.9, 4.6, 2.3)), 1.6)          # forefoot
    d = smin(d, ellipsoid(p, (18.2, 2.95, 1.95), (2.3, 1.95, 1.9)), 0.9)        # 1st MTP
    d = smin(d, round_cone(p, (5.0,-2.5,1.65), (16.5,-4.0,1.45), 1.65, 1.35), 1.4) # lateral border
    d = smin(d, ellipsoid(p, (16.9, -4.0, 1.5), (1.8, 1.45, 1.45)), 0.8)        # 5th MTP
    toes = None
    for t in TOES:
        dt = toe_sdf(p, t)
        toes = dt if toes is None else np.minimum(toes, dt)
    d = smin(d, toes, 0.9)
    # dobras ao redor das unhas (paroníquio): almofada logo fora da borda da unha
    for t in TOES:
        fp, top = nail_footprint(p, t)
        amp = 0.075 if t[7][1] > 0.7 else 0.04
        bump = amp*np.exp(-((fp - 0.075)/0.055)**2) * top
        d = d - bump
    # arch
    d = smax(d, -ellipsoid(p, (10.2, 3.7, -0.8), (5.6, 2.5, 2.2)), 0.9)
    # leg cut (sculpture cap) and ground contact
    d = smax(d, p[...,2] - 9.2, 0.35)
    d = np.maximum(d, -p[...,2])
    return d

def nail_footprint(p, t):
    P0,P1,P2,r0,r1,r2,zs,(L,hw) = t
    P1 = np.array(P1); P2 = np.array(P2)
    dirv = P2 - P1; dirv[2] = 0; dirv /= np.linalg.norm(dirv)
    side = np.array([-dirv[1], dirv[0], 0.0])
    tipu = r2 * 0.84
    q = p - P2
    u = np.sum(q*dirv, -1); v = np.sum(q*side, -1)
    cu = tipu - L*0.42; a = L*0.62; b = hw; n = 2.6
    sq = (np.abs((u-cu)/a)**n + np.abs(v/b)**n)**(1.0/n)
    fp = (sq - 1.0)*min(a, b)
    fp_side = fp.copy()
    fp = np.maximum(fp, u - tipu)
    # só no dorso do dedo e não na ponta (borda livre fica solta)
    top = np.clip((p[...,2] - (P2[2] + 0.1))/0.35, 0, 1) * np.clip((tipu - 0.05 - u)/0.2, 0, 1)
    return fp, top

def nail_sdf(p, t):
    P0,P1,P2,r0,r1,r2,zs,(L,hw) = t
    P1 = np.array(P1); P2 = np.array(P2)
    dirv = P2 - P1; dirv[2] = 0; dirv /= np.linalg.norm(dirv)
    side = np.array([-dirv[1], dirv[0], 0.0])
    tipu = r2 * 0.84
    q = p - P2
    u = np.sum(q*dirv, -1); v = np.sum(q*side, -1)
    # rounded footprint: from tipu-L to tipu, half width hw, distal end rounded
    cu = tipu - L*0.42
    a = L*0.62; b = hw
    n = 2.6
    sq = (np.abs((u-cu)/a)**n + np.abs(v/b)**n)**(1.0/n)
    fp = (sq - 1.0)*min(a, b)
    fp = np.maximum(fp, u - tipu)
    dt = toe_sdf(p, t)
    raise_ = 0.045 if hw > 0.7 else 0.035
    shell = np.maximum(dt - raise_, -(dt + 0.1))
    # keep top side only
    zc = P2[2] + 0.15
    d = np.maximum(shell, fp)
    d = np.maximum(d, zc - p[...,2])
    return smax(d, d, 0.0) if False else d

def mesh_from(fn, lo, hi, h, chunk=40):
    xs = np.arange(lo[0], hi[0], h); ys = np.arange(lo[1], hi[1], h); zs = np.arange(lo[2], hi[2], h)
    vol = np.empty((len(xs), len(ys), len(zs)), np.float32)
    Y, Z = np.meshgrid(ys, zs, indexing='ij')
    for i in range(0, len(xs), chunk):
        X = xs[i:i+chunk]
        P = np.stack(np.broadcast_arrays(X[:,None,None], Y[None], Z[None]), -1)
        vol[i:i+chunk] = fn(P)
    v, f, n, _ = marching_cubes(vol, 0.0, spacing=(h,h,h))
    v += np.array([xs[0], ys[0], zs[0]])
    return v.astype(np.float32), f.astype(np.int32)

if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.06
    # pad below ground so the flat sole closes
    if 'nails' not in sys.argv:
      v, f = mesh_from(foot_body, (-0.6, -6.3, -0.3), (26.8, 5.6, 11.2), h)
      print('foot', v.shape, f.shape)
      red = np.zeros(len(v), np.float32); crease = np.zeros(len(v), np.float32)
      for t in TOES:
          P0_,P1_,P2_ = map(np.array, t[:3]); r2_ = t[5]
          dv_ = P2_-P1_; dv_[2]=0; dv_/=np.linalg.norm(dv_)
          tip = P2_ + dv_*r2_*0.8
          red = np.maximum(red, np.exp(-np.sum((v-tip)**2,1)/(0.9**2)))           # ponta dos dedos
          red = np.maximum(red, 0.7*np.exp(-np.sum((v-(P1_+[0,0,t[4]*0.7]))**2,1)/(0.7**2)))  # junta
          # vincos transversais sobre as juntas (dorso)
          for J, w in ((P1_, 1.0), ((P1_+P2_)/2 + dv_*0.2, 0.7), (P0_ + dv_*0.4, 0.5)):
              u_ = (v - J) @ dv_
              lat = np.abs((v - J) @ np.array([-dv_[1], dv_[0], 0.0]))
              dors = np.clip((v[:,2] - J[2])/0.5, 0, 1)
              env = np.exp(-(u_/0.28)**2) * np.exp(-(lat/(t[4]*0.9))**2) * dors
              crease = np.maximum(crease, w*env*(0.5+0.5*np.cos(u_*2*np.pi/0.13)))
      red = np.maximum(red, 0.5*np.exp(-np.sum((v-[3.0,0,0.6])**2,1)/(2.5**2)))   # calcanhar
      np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foot_attr2.npz'), red=red, crease=crease)
      np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foot_mesh2.npz'), v=v, f=f)
    nails = []
    for i, t in enumerate(TOES):
        P2 = np.array(t[2]); r = t[3] + 1.0
        lo = P2 - np.array([3.6, r, r]); hi = P2 + np.array([2.0, r, r+0.5])
        vn, fn_ = mesh_from(lambda P, t=t: nail_sdf(P, t), lo, hi, h*0.5)
        print('nail', i, vn.shape)
        P1_ = np.array(t[1]); P2_ = np.array(t[2]); dv_ = P2_-P1_; dv_[2]=0; dv_/=np.linalg.norm(dv_)
        uu = (vn - P2_) @ dv_; tipu = t[5]*0.84
        edge = np.clip(1 - (tipu - uu)/0.17, 0, 1); lun = np.clip(1 - (uu - (tipu - t[7][0]))/0.45, 0, 1)
        nails.append((vn, fn_, edge.astype(np.float32), lun.astype(np.float32)))
    np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nails_mesh2.npz'), **{f'v{i}': n[0] for i, n in enumerate(nails)}, **{f'f{i}': n[1] for i, n in enumerate(nails)}, **{f'e{i}': n[2] for i, n in enumerate(nails)}, **{f'l{i}': n[3] for i, n in enumerate(nails)})
