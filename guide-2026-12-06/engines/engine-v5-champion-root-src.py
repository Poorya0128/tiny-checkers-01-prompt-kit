import gc, json, os, urllib.request as ur
INF = 10 ** 9
BC = int.bit_count
NH=14
Q=32
NW="G+7/8++,**/(6A6.)=0.lF00K0)*=)190,3.j@+-R?+.);,37*,<=,-650<,.:0,)8().*,3@(*)/*+(1))+-)4580.)4,()-(.(SP(-Z(+***(.*5017.**7=3+(*4.,(,0,04+0**(/-+,()(+-;;?+5+,(-+.)-068+(.))24,**)*00,D80/(4*,.-//(++,+-(+(((+*)+((>2.0()+.+(*-)+.,+-+1+.*9)(5(.03),,**,,(*)**.,,,(..*,4*//((*3**+0,+)2(,.***2,(((*(*,+,*+,0(-)))(*((**,,*))+(+/+))+)*1)/08.4(/))(./+(-1(6+/-+/1.,*.)87*00/0(*-+*)*-3.((4*(,./)0-*.K=d,4{SimF5XY6(b(/iK(H>I<H5.C<)Q(B.37)**)-0(*4.286-04+*()*)+-5,7;-00>8(.:)./)<?.=<(7>JS5297H+CX37934120,4*2(),.,.(,.+)*+*()-+554(-(07+*.1.(.,)(,)(<)+*-,,,2)-3,()/5,/+<81(4)MJ.,8+.*4,(++-+.)(+,,*,2)+4+,+)(*.,-,(-*)*?.((-,,*),((,*)(+,+)+)++0,.*(6E2/,430.-,(,**2((**(,*)(((+,((/),,,+),*+*+*))**/-)*/A-01+2,8<60-*+,))()+-(.+)11--)/.,32^4.402))((-,*+</+2,uX-(_/0(*-(),56/.0,/+2),)**1MB((:.+(6(*),(-2+1(),)),(+02(+*(L;*07)++0+)./-.,,(2.,3.*,+.)<;,,T?(673)2.9(0s)((*+***)),*-.,(30*01*00Y6.(~L),H*2)+*)./4*,3.*,,*,87*,))*.0++*.)(((-(0).).*/0*-8))({VA8J*2),),*),)(*())183,.)5,,**(*)9)AA==/11>29,5/;+>2?3,E+::@?,)n+ES033)H57.;1.8--(,3*6.+-2,16024*.,2/*,)+(.0(1(*100<).).+*/+)-6-*0*,0+(*((-0)0).*./8*/)6/)/0.2.5*(++7.+?6*,,3(*10,,*.**20*,*((16+(0A..(>-*(-*(,/*(())*13-.()2+,,4)-?)+*2*,(+,*(*-()470(E.0*/*-,(+2)3,(,(*6,/,*))(2/460:****,,,()(,)()+--(.)4*(,P8@6..,,+(-++,,0/()-*(*(12(()*(/YCA*8-,()(04*0)**(.)(,),+(*(59;;)/)(4)*)+))20(.+/.*5,/0B1>CD375-.5(204*00+,*,(,*(*(***)(3;31+((,(*,(.(..,*).,(,*,**(,*(,0,2((-(*+0*+),*)*:5*)/,((((,(4..*,*()*,+*()+-*)+()+(/+*++*-6.8641*+6)/)//)04(,+)(()*,))),0@<-6(.92))(*),+**)*(*12)++,/-.dSU18/17*9)a27*07-6H6-B/=8*.-1?A015.2+/+.5+(>1*8/)6L9*,+12D4=95lB*6:.)*81,0),*+,(/+,,3/1.`(`00UJ-(:3+0+<))(/0))),*)*,():>44sE*,K))(0+.(*)-.*.,))2)(+30*,,,..-.)(2*),(,,/.()*,,*-.+(-kXPL5))-)5*)52*-*/+)3)*4)0.*uPVR,*)*(**(;2)*0+,(/,*--*-*/-,5lCC;-60*,,+/5**2),*--))*A)-*.-.+5**./))*-(0+)*+>3(*++(,+(*,)"
NB=[2, 20, 18, -1, 36, 18, -10, 37, 27, 30, 8, 3, 29, -8, -64, -71, 105, -70, 63, -90, -47, -52, -308, -66, 83, 117, 375, -70, 66]
MAXPLIES = 400
DM = ((4, 5), (-4, -5))
DB = DM[::-1]
TT = {}
H = {}
ME = 0
DR = 0

def NNEVAL(b, w, k, side):
    own, opp = (b, w) if side == 0 else (w, b)
    T = TAB[side]
    u = BASE
    for x, o in ((own & ~k, 0), (own & k, 4), (opp & ~k, 8), (opp & k, 12)):
        if x:
            u += T[o][x & 511] + T[o + 1][x >> 9 & 511] + T[o + 2][x >> 18 & 511] + T[o + 3][x >> 27]
    z = 0
    for wj in W2q:
        a = (u & 65535) - 32768
        u >>= 16
        if a > 0:
            z += wj * (a if a < Q else Q)
    return z // Q + 4 * ((u & 65535) - 32768) + B2q
def PARSE(text):
    f = text.split()
    e = list(enumerate(f[0]))
    def bs(cs):
        return sum(1 << P[i] for i, ch in e if ch in cs)
    return bs("bB"), bs("wW"), bs("BW"), (0 if f[1] == "b" else 1), int(f[2])
def SH(x, s):
    return x << s if s > 0 else x >> -s
def CAPSRC(me, op, k, side, E):
    kk = me & k
    d = (4, 5) if side == 0 else (-4, -5)
    return (me & (SH(SH(E, -d[0]) & op, -d[0]) | SH(SH(E, -d[1]) & op, -d[1]))
            | kk & (SH(SH(E, d[0]) & op, d[0]) | SH(SH(E, d[1]) & op, d[1])))
def STEPDST(me, k, side, E):
    kk = me & k
    d = (4, 5) if side == 0 else (-4, -5)
    return (SH(me, d[0]) | SH(me, d[1]) | SH(kk, -d[0]) | SH(kk, -d[1])) & E
def JUMPS(p, king, opl, empty, cap, path, side, out):
    more = False
    for s in (DM[side] + DB[side] if king else DM[side]):
        o = SH(p, s)
        if o & opl:
            l = SH(o, s)
            if l & empty:
                more = True
                np = path + (l,)
                if not king and (l & PROMO[side]):
                    out.append((path[0], l, cap | o, np))
                else:
                    JUMPS(l, king, opl & ~o, (empty | p | o) & ~l, cap | o, np, side, out)
    if not more and cap:
        out.append((path[0], p, cap, path))
def GEN(me, op, k, side, src=None, E=None):
    if E is None:
        E = VALID & ~(me | op)
    if src is None:
        src = CAPSRC(me, op, k, side, E)
    out = []
    if src:
        while src:
            p = src & -src
            src ^= p
            JUMPS(p, bool(p & k), op, E | p, 0, (p,), side, out)
        return out
    kk = me & k
    sg = 1 if side == 0 else -1
    for src, s in ((me, 4 * sg), (me, 5 * sg), (kk, -4 * sg), (kk, -5 * sg)):
        dst = SH(src, s) & E if src else 0
        while dst:
            q = dst & -dst
            dst ^= q
            f = SH(q, -s)
            out.append((f, q, 0, (f, q)))
    return out
P = [i for i in range(36) if i % 9 - 4]
SQ = {1 << P[i]: "abcdefgh"[i % 4 * 2 + i // 4 % 2] + str(i // 4 + 1) for i in range(32)}
VALID = 66567790575
PROMO = (15 << 32, 15)
V = [o - 40 - (o > 92) for o in map(ord, NW)]
n = NH + 1
B1q = NB[:NH]
W2q = NB[NH:2 * NH]
B2q = NB[2 * NH]
rows = []
i = 0
for j in range(n):
    row = [0] * 128
    for f in range(128):
        if 27 < f < 32 or 63 < f < 68:
            continue
        p = ((row[f - 4] if f > 3 else 0) + (row[f - 1] if f else 0)) >> 1
        z = V[i]
        i += 1
        r = (z >> 1) if not z & 1 else -(z >> 1) - 1
        row[f] = ((p + r + 43) % 86) - 43
    rows.append(row)
W, Pq = rows[:NH], rows[NH]
COL = [sum(W[j][f] << (16 * j) for j in range(NH)) + (Pq[f] << (16 * NH)) for f in range(128)]
BASE = sum((32768 + (B1q + [0])[j]) << (16 * j) for j in range(n))
sq = {p: i for i, p in enumerate(P)}
TAB = []
for s in range(2):
    tabs = []
    for t in range(4):
        cc = [COL[t * 32 + (i if s == 0 else 31 - i)] if (i := sq.get(p)) is not None else 0 for p in range(36)]
        for c in range(4):
            tab = [0]
            for x in cc[9 * c:9 * c + 9]:
                tab += [y + x for y in tab]
            tabs.append(tab)
    TAB.append(tabs)
def scorer(k, side, kk0, kk1, ttm=None):
    Hg = H.get
    pr = PROMO[side]
    def _s(m):
        f, t, cap, path = m
        kb = (25 << 40) if m == ttm else ((2 << 37) if m == kk0 else ((1 << 37) if m == kk1 else 0))
        return (((BC(cap) + BC(cap & k)) << 40) if cap else 0) + (bool((f & ~k) and (t & pr)) << 39) + kb + Hg(f | (t << 36) | (side << 72), 0)
    return _s
def S(b, w, k, side, c, gp, d, alpha, beta, ply):
    global NODES
    NODES += 1
    if NODES > LIMIT:
        raise StopIteration
    dr = DR if side == ME else -DR
    if c >= 40:
        return dr
    me, op = (b, w) if side == 0 else (w, b)
    E = VALID & ~(b | w)
    src = CAPSRC(me, op, k, side, E)
    if d <= 0 and not src:
        if not STEPDST(me, k, side, E):
            return -30000 + ply
        if gp + ply >= MAXPLIES:
            return dr
        r = NNEVAL(b, w, k, side)
        return r * (40 - c) // 20 if c > 19 else r
    usett = d > 0 and gp < 360
    ttm = None
    if usett:
        key = (b, w, k, side, c if c > 19 or BC(b | w) <= 5 else 0)
        e = TT.get(key)
        if e:
            ed, ef, ev, ttm = e
            ev += -ply if ev >= 7000 else ply if ev <= -7000 else 0
            if ed >= d and (ef == 0 or (ef == 1 and ev >= beta)
                            or (ef == 2 and ev <= alpha)):
                return ev
    static = None
    if 0 < d <= 2 and beta == alpha + 1 and abs(beta) < 7500 and not src and STEPDST(me, k, side, E):
        r = NNEVAL(b, w, k, side)
        static = r * (40 - c) // 20 if c > 19 else r
        if static - 90 * d >= beta:
            return static - 90 * d
        if d == 1 and static + 150 <= alpha:
            return static
    moves = GEN(me, op, k, side, src, E)
    if not moves:
        return -30000 + ply
    if gp + ply >= MAXPLIES:
        return dr
    if len(moves) > 1:
        moves.sort(key=scorer(k, side, *KIL[ply], ttm), reverse=True)
    if usett and ttm is None and d >= 4 and len(moves) > 1:
        d -= 1
    nd = max(0, d - (len(moves) > 1))
    best = -INF
    bm = moves[0]
    a0 = alpha
    tried = []
    for i, m in enumerate(moves):
        quiet = m[2] == 0
        crown = (m[0] & ~k) and (m[1] & PROMO[side])
        iskil = m in KIL[ply]
        if (i > 0 and static is not None and quiet
                and not crown
                and not iskil
                and static + 85 * d <= alpha):
            continue
        f, t, cap, path = m
        me2 = me ^ f ^ t
        op2 = op & ~cap
        k2 = ((k ^ f) | t) if f & k else (k | t if t & PROMO[side] else k)
        k2 &= ~cap
        nc = 0 if cap else c + 1
        nb, nw = (me2, op2) if side == 0 else (op2, me2)
        if i == 0:
            v = -S(nb, nw, k2, 1 - side, nc, gp, nd, -beta, -alpha, ply + 1)
        else:
            red = (1 + (d >= 5 and i >= 6)) if (d >= 3 and i >= 3 and quiet
                        and not crown
                        and not iskil) else 0
            v = -S(nb, nw, k2, 1 - side, nc, gp, nd - red, -alpha - 1, -alpha, ply + 1)
            if v > alpha and (red or beta > alpha + 1):
                v = -S(nb, nw, k2, 1 - side, nc, gp, nd, -beta, -alpha, ply + 1)
        if v > best:
            best, bm = v, m
            alpha = max(alpha, v)
            if alpha >= beta:
                if d > 0 and quiet and not crown:
                    hk = f | (t << 36) | (side << 72)
                    bonus = min(d * d, 400)
                    H[hk] = (h := H.get(hk, 0)) + bonus - h * bonus // 1024
                    mb = d * d // 2
                    for tm in tried:
                        tk = tm[0] | (tm[1] << 36) | (side << 72)
                        H[tk] = (th := H.get(tk, 0)) - mb - th * mb // 1024
                    if KIL[ply][0] != m:
                        KIL[ply] = [m, KIL[ply][0]]
                break
        tried.append(m)
    if usett:
        sv = best + (ply if best >= 7000 else -ply if best <= -7000 else 0)
        flag = 2 if best <= a0 else (1 if best >= beta else 0)
        prev = TT.get(key)
        if prev is None or d > prev[0] or (d == prev[0] and (flag == 0 or prev[1] != 0)):
            TT[key] = (d, flag, sv, bm)
    return best
def MAKE(b, w, k, side, c, m):
    f, t, cap, path = m
    me, op = (b, w) if side == 0 else (w, b)
    me ^= f ^ t
    op &= ~cap
    k = ((k ^ f) | t) if f & k else (k | t if t & PROMO[side] else k)
    k &= ~cap
    nc = 0 if cap else c + 1
    return (me, op, k, 1, nc) if side == 0 else (op, me, k, 0, nc)
def THINK(pos, gp, budget):
    global NODES, LIMIT, KIL
    NODES = 0
    LIMIT = budget
    if len(TT) > 9 ** 6:
        TT.clear()
    KIL = [[None] * 2 for _ in range(512)]
    b, w, k, side, c = pos
    me, op = (b, w) if side == 0 else (w, b)
    moves = GEN(me, op, k, side)
    e = TT.get((b, w, k, side, c if c > 19 or BC(b | w) <= 5 else 0))
    moves.sort(key=scorer(k, side, 0, 0, e and e[3]), reverse=True)
    best, score, pb, ps = moves[0], 0, None, 0
    for D in range(1, 41):
        lo, hi = (score - 30, score + 30) if D > 3 else (-INF, INF)
        while 1:
            a = lo
            cur = None
            try:
                for i, m in enumerate(moves):
                    ch = MAKE(b, w, k, side, c, m)
                    v = -S(*ch, gp, D - 1, -hi if i == 0 else -a - 1, -a, 1)
                    if i and a < v < hi:
                        v = -S(*ch, gp, D - 1, -hi, -a, 1)
                    if v > a:
                        a, cur = v, m
                        if a >= hi:
                            break
            except StopIteration:
                return cur or best, NODES, score
            if a <= lo > -INF:
                lo = -INF
            elif a >= hi < INF:
                best = cur
                moves.remove(cur)
                moves.insert(0, cur)
                hi = INF
            else:
                break
        best, score = cur, a
        moves.remove(cur)
        moves.insert(0, cur)
        if abs(a) >= 29000:
            break
        if NODES >= LIMIT * 48 // 100 and best == pb and score >= ps - 25:
            break
        pb, ps = best, score
    return best, NODES, score
ENV = os.environ["MAKEFUN_ENV_URL"]
def post(route, body):
    return json.load(ur.urlopen(ENV + route, json.dumps(body).encode()))
def main():
    global ME, DR
    gc.disable()
    bank = 0
    while True:
        g = post("/game", {})
        if g["status"] == "done":
            return
        m = 0
        ME = g["colour"] != "black"
        r = g["opponent_rating"]
        DR = 40 if g["handicap"] else -25
        bank += 6200 * (8 if r < 1050 else 28 if r < 1350 else 122)
        while g["status"] == "your_move":
            L = g["legal_moves"]
            mv = L[0]
            if L[1:]:
                best, used, *_ = THINK(PARSE(g["position"]), g["plies"], min(140000, max(415, bank // max(10, 28 - m))))
                bank -= used
                m += 1
                mv = "".join(map(SQ.get, best[3]))
                if mv not in L:
                    mv = L[0]
            g = post("/move", {"game": g["game"], "move": mv})
        TT.clear()
        H.clear()
main()
