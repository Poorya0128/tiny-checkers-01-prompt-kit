import gc, json, os, struct, urllib.request as ur
INF = 9 ** 9
BC = int.bit_count
BL = int.bit_length
BIT = [0, *(1 << i for i in range(36))]
NW="8:7825424423344534434455444476853645353545554342444454453434,/046353645755456366544554542/023454534425462454455634555463424534524454634253565544534333343345443444555444554454545445456525443714374366255445267544444554545445443443544446344344466643434444444544444444444545545454445444544454444444434444435445444443444444543544324466554444435444454445444544454554564252445544543544545644654445655555365445534553554255345343435425344533445553632566353554553454444542544435443654555445333355445455444445555444444443444444434444444444444455554444444555544444554445445454554544444444444444444444444444444444354443444444554453444444444434444444344444444434454445544544555545554544444454444554334555544444444444444444444444444444477533344453454544444444555545544544555445444544454434433444444444434544344445543454333556544445444443453344445445444444/040133564431336634314474554.00/4324535344276255345624543635755544434355533334567554315256554445444554445544454263455547365652434535636558637544334345455543455455334444445545345445433324256463677447336764962310025244644455555365245443444554119:-7611454365346434345332222335354327415732535555654354361632095447224443666374453642673455454543552553355356424644645576543354344454445444444455444445555455445444544444434534444444444544444434544444354234555554554434534444444444444444444345736637553535443154344555553854635744345444443644354435354-11233354549663565562645335415114445634553446444544735453462333356455454544544444345344443444444434544454445444545545555455545444544544443454545566344344444444455445454544544444444192241246443532745434455332136533523534333344345345443435554455701433655855477546344152623455355544353446454645644434566422445445545444445445455443443444354344444444444544455454454444444444445445455445544654444445444544544444444444444444444576543344444444444354344555545555444455445444545445344443444444444444434454444443544334554544544444443544445444544454554566544444344454444444345455445545445445445444545445344444444444444444344544444443544434454454554434544445444444444444444433455432526446336544545544333343344334444455544534555355355354535335344734443575435665424545544555445444533543455444434355633522454653353554443634634334544444444354445445435355454666634542643243556323563343575644444444436445554543444444544,.01346561224254345544572454.1/033246434334535434547443542877555444445555433433146538/8386453445554535545345356454365555NFCC113343434746322335545866YDGF585225635651555444352444245/555455545444543543445434443355554445544444443444532543652308"
MAXPLIES = 400
TT = {}
H = [[0] * 2341, [0] * 2341]
ME = DR = NODES = LIMIT = GP = 0

def PARSE(text):
    f = text.split()
    b = w = k = 0
    for p, ch in zip(P, f[0]):
        b |= (ch in "bB") << p; w |= (ch in "wW") << p; k |= (ch in "BW") << p
    return b, w, k, f[1] != "b", int(f[2])
def CAPSRC(me, op, k, side, E):
    kk = me & k
    f = ((E >> 4) & op) >> 4 | ((E >> 5) & op) >> 5
    b = ((E << 4) & op) << 4 | ((E << 5) & op) << 5
    return (me & b | kk & f) if side else (me & f | kk & b)
def JUMPS(ps, p, king, opl, empty, cap, f0, path, side, out):
    more = 0
    for s in ((4, 5, -4, -5) if side == 0 else (-4, -5, 4, 5))[:4 if king else 2]:
        o = p << s if s > 0 else p >> -s
        if not o & opl:
            continue
        l = o << s if s > 0 else o >> -s
        ls = ps + 2 * s
        if l & empty:
            more = 1
            np = path + (l,) if path else None
            if not king and (l & PROMO[side]):
                out.append((path[0], l, cap | o, np) if path else f0 | (ls << 6) | ((cap | o) << 12))
            else:
                JUMPS(ls, l, king, opl & ~o, (empty | p | o) & ~l, cap | o, f0, np, side, out)
    if not more and cap:
        out.append((path[0], p, cap, path) if path else f0 | (ps << 6) | (cap << 12))
def GEN(me, op, k, side, src=None):
    E = VALID & ~(me | op)
    root = src is None
    if root:
        src = CAPSRC(me, op, k, side, E)
    out = []
    if src:
        while src:
            p = src & -src
            src ^= p
            JUMPS(BL(p), p, p & k, op, E | p, 0, BL(p), (p,) if root else None, side, out)
        return out
    kk = me & k
    sg = 1 - 2 * side
    for srcb, s in ((me, 4 * sg), (me, 5 * sg), (kk, -4 * sg), (kk, -5 * sg)):
        dst = ((srcb << s) if s > 0 else (srcb >> -s)) & E if srcb else 0
        while dst:
            q = dst & -dst; dst ^= q
            out.append(65 * BL(q) - s)
    if root:
        return [(BIT[m & 63], BIT[m >> 6], 0, (BIT[m & 63], BIT[m >> 6])) for m in out]
    return out
P = [i for i in range(36) if i % 9 - 4]
SQ = {1 << p: chr(97 + 2 * (i % 4) + i // 4 % 2) + str(i // 4 + 1) for i, p in enumerate(P)}
VALID = 0xF7FBFDFEF
PROMO = (15 << 32, 15)
def _init():
    it = iter(NW)
    rows = []
    for j in range(21):
        row = [0] * 132
        for f in range(128):
            if 27 < f < 32 or 63 < f < 68:
                continue
            row[f] = (-row[f ^ 95] if j == 20 and f >= 64 else (row[f - 4] + row[f - 1]) >> 1) + ord(next(it)) - 52
        rows.append(row)
    W, Pq = rows[:20], rows[20]
    B1q = [10, 3, 13, 3, 5, 3, 14, 14, 7, 4, 12, 11, 6, 6, 10, 9, 8, 4, 1, 15]
    w = [192, 49, 22, -67, -6, 13, 32, -273, 106, -104, 19, 215, -14, -115, -12, 15, 10, 47, 34, -260]; W2q = w + [-x for x in w]
    COL = [sum(W[j][f] << (8 * j) for j in range(20)) for f in range(128)]
    BASE = sum((128 + B1q[j]) << (8 * j) for j in range(20))
    ACC0 = BASE + (BASE << 160) + (0x8000800 << 320)
    DX = [[0] * 37 for _ in range(4)]
    for i, p in enumerate(P):
        for pt in range(4):
            f = pt * 32 + i
            DX[pt][p + 1] = COL[f] + (COL[f ^ 95] << 160) + (Pq[f] << 320) + (Pq[f ^ 95] << 336) + (1 << 352)
    CL = [0] * 128 + [*range(24)] + [24] * 104
    DOT = tuple(eval("lambda t,L=L:(" + "+".join(f"L[{j}][t[{j}]]" for j in range(40)) + f")//24+4*t[{40 + sd}]-8191", {"L": [[c * x for c in CL] for x in w]}) for sd, w in enumerate((W2q, W2q[20:] + W2q[:20])))
    return ACC0, DX, DOT
UNP = struct.Struct("<40B2HB").unpack
ACC0, DX, DOT = _init()
def mkacc(b, w, k):
    u = ACC0
    for pt, bb in enumerate((b & ~k, b & k, w & ~k, w & k)):
        dx = DX[pt]
        while bb:
            q = bb & -bb; bb ^= q; u += dx[BL(q)]
    return u
def EVAL(side, c, dr, gp_ply, acc):
    r = DOT[side](UNP(acc.to_bytes(45, "little")))
    rem = min(40 - c, MAXPLIES - gp_ply)
    return dr + (r - dr) * rem // 20 if rem < 20 else r
def ORD(moves, k, side, ttm):
    pr = PROMO[side]
    hs = H[side]
    moves.sort(key=lambda m: ((BC(m >> 12) + BC((m >> 12) & k)) << 15) + ((not (BIT[m & 63] & k) and (BIT[(m >> 6) & 63] & pr) > 0) << 14) + ((m == ttm) << 20) + (hs[m] if m < 4096 else 0), reverse=True)
def S(me, op, k, side, c, acc, d, alpha, beta, ply):
    global NODES
    NODES += 1
    if NODES > LIMIT:
        raise StopIteration
    dr = DR if side == ME else -DR
    if c >= 40:
        return dr
    gpp = GP + ply
    E = VALID & ~(me | op)
    kk = me & k
    src = CAPSRC(me, op, k, side, E)
    if d <= 0 and not src:
        if not (((me >> 4 | me >> 5 | kk << 4 | kk << 5) if side else (me << 4 | me << 5 | kk >> 4 | kk >> 5)) & E):
            return -30000 + ply
        return dr if gpp >= MAXPLIES else EVAL(side, c, dr, gpp, acc)
    usett = d > 0 and gpp < 360
    ttm = 0
    if usett:
        key = me | (op << 36) | (k << 72) | (side << 108) | ((c * (c > 19 or acc >> 352 <= 5)) << 109)
        e = TT.get(key)
        if e:
            ed, ef, ev, ttm = e
            ev += -ply if ev >= 7000 else ply if ev <= -7000 else 0
            if ed >= d and (ef == 0 or (ef == 1 and ev >= beta)
                            or (ef == 2 and ev <= alpha)):
                return ev
    static = None
    if 0 < d <= 2 and beta == alpha + 1 and abs(beta) < 7500 and not src and (((me >> 4 | me >> 5 | kk << 4 | kk << 5) if side else (me << 4 | me << 5 | kk >> 4 | kk >> 5)) & E):
        static = EVAL(side, c, dr, gpp, acc)
        if static - 90 * d >= beta:
            return static - 90 * d
        if d == 1 and static + 150 <= alpha:
            return static
    moves = GEN(me, op, k, side, src)
    if not moves:
        return -30000 + ply
    if gpp >= MAXPLIES:
        return dr
    nm = len(moves)
    if nm > 1:
        ORD(moves, k, side, ttm)
    if usett and not ttm and d >= 4 and nm > 1:
        d -= 1
    nd = max(0, d - (nm > 1))
    best = -INF
    bm = moves[0]
    a0 = alpha
    tried = []
    for i, m in enumerate(moves):
        qc = m < 4096 and (BIT[m & 63] & k or (m >> 6 > 4 if side else m >> 6 < 33))
        if i > 0 and static is not None and qc and static + 90 * d <= alpha:
            continue
        ch = MK(me, op, k, side, c, acc, m)
        if i == 0:
            v = -S(*ch, nd, -beta, -alpha, ply + 1)
        else:
            red = qc and d >= 3 and i >= 3
            v = -S(*ch, nd - red, -alpha - 1, -alpha, ply + 1)
            if v > alpha and (red or beta > alpha + 1):
                v = -S(*ch, nd, -beta, -alpha, ply + 1)
        if v > best:
            best, bm = v, m
            if v > alpha:
                alpha = v
            if alpha >= beta:
                if d > 0 and qc:
                    dd = d * d
                    bonus = min(dd, 400)
                    hs = H[side]
                    hs[m] += bonus - hs[m] * bonus // 1024
                    mb = dd >> 1
                    for tm in tried:
                        hs[tm] -= mb + hs[tm] * mb // 1024
                break
        tried.append(m)
    if usett:
        sv = best + (ply if best >= 7000 else -ply if best <= -7000 else 0)
        flag = 2 if best <= a0 else (1 if best >= beta else 0)
        TT[key] = (d, flag, sv, bm)
    return best
def MK(me, op, k, side, c, acc, im):
    f = BIT[fs := im & 63]; t = BIT[ts := (im >> 6) & 63]
    ik = f & k > 0
    nk = ik or t & PROMO[side] > 0
    cap = im >> 12; y = cap
    na = acc + DX[side * 2 + nk][ts] - DX[side * 2 + ik][fs]
    while y:
        q = y & -y; y ^= q
        na -= DX[(1 - side) * 2 + (q & k > 0)][BL(q)]
    return (op & ~cap, me ^ f ^ t, (k ^ f * ik | t * nk) & ~cap, 1 - side, 0 if cap else c + 1, na)
def THINK(pos, gp, budget):
    global NODES, LIMIT, GP
    NODES = 0
    LIMIT = budget
    GP = gp
    b, w, k, side, c = pos
    acc = mkacc(b, w, k)
    me, op = (w, b) if side else (b, w)
    mp = {BL(m[0]) | (BL(m[1]) << 6) | (m[2] << 12): m for m in GEN(me, op, k, side)}
    moves = list(mp)
    key = me | (op << 36) | (k << 72) | (side << 108) | ((c * (c > 19 or acc >> 352 <= 5)) << 109)
    e = TT.get(key)
    ttm = e[3] if e and e[3] in mp else 0
    ORD(moves, k, side, ttm)
    best = moves[0]; score = prev_best = prev_score = 0
    for D in range(1, 41):
        lo, hi = (-INF, INF) if D < 4 else (score - 22, score + 22)
        cur = fh = 0
        try:
            while True:
                alpha = lo
                cur = 0
                for i, m in enumerate(moves):
                    ch = MK(me, op, k, side, c, acc, m)
                    if i == 0:
                        v = -S(*ch, D - 1, -hi, -alpha, 1)
                    else:
                        v = -S(*ch, D - 1, -alpha - 1, -alpha, 1)
                        if alpha < v < hi:
                            v = -S(*ch, D - 1, -hi, -alpha, 1)
                    if v > alpha:
                        alpha = v
                        cur = m
                        if alpha >= hi:
                            break
                if alpha <= lo and lo > -INF:
                    if D >= 5:
                        LIMIT = budget * 3 // 2
                    lo = -INF
                    continue
                if alpha >= hi and hi < INF:
                    if cur:
                        fh = cur
                        moves.remove(cur)
                        moves.insert(0, cur)
                    hi = INF
                    continue
                break
        except StopIteration:
            best = cur or fh or best
            break
        best = cur
        score = alpha
        moves.remove(best)
        moves.insert(0, best)
        if abs(alpha) >= 29000 or (D >= 4 and abs(alpha) >= 7500):
            break
        st = best == prev_best and score >= prev_score - 25
        if D >= 5:
            LIMIT = budget if st else budget * 3 // 2
        if NODES >= LIMIT * 48 // 100 and st:
            break
        prev_best, prev_score = best, score
    return mp[best], NODES
def post(route, body):
    return json.load(ur.urlopen(ur.Request(os.getenv("MAKEFUN_ENV_URL", "") + route, json.dumps(body).encode(), {"content-type": "application/json"}), timeout=60))
def main():
    global ME, DR, MAXPLIES
    gc.disable()
    pool = 23500000
    last = None
    while True:
        g = post("/game", {})
        if g["status"] == "done":
            return
        if g["game"] != last:
            last = g["game"]
            m = 0
            ME = g["colour"] != "black"
            DR = 20 if g["handicap"] else -25
            MAXPLIES = g["max_plies"]
            rem = max(1, g["games"] - g["game"] + 1)
            gbank = pool // rem
        while g["status"] == "your_move":
            L = g["legal_moves"]
            if len(L) == 1:
                mv = L[0]
            else:
                budget = max(2000, min(200000, pool - (rem - 1) * 30000, max(4000, gbank * (4 - (len(L) == 2)) // (4 * max(8, 26 - m)))))
                best, used = THINK(PARSE(g["position"]), g["plies"], budget)
                pool -= used; gbank -= used; m += 1
                mv = "".join(map(SQ.get, best[3]))
            if mv not in L:
                mv = L[0]
            g = post("/move", {"game": g["game"], "move": mv})
        TT.clear()
        H[:] = [[0] * 2341, [0] * 2341]
main()