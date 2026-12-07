import gc, json, os, struct, urllib.request as ur
INF = 9 ** 9
BC = int.bit_count
BL = int.bit_length
BIT = [0] + [1 << i for i in range(36)]
NW="WWVWTSTSTTSRTSTSSSRSSTTSUSRSVWVUVVTUTUSTSSTTSSSSSSSSSTSSSSSQLMOTTRSSTSTUSTRRURSSQTTRQRRUTQRQSRTSTSSSTSSTTSTSSSTUSTSUSTUSSRRSQRSSRSSSPRTURRSTPQVSSQSTQRQQRQQRRRRRRRRTRQSSRRTVQSUUQTVVUUTSRUTTURSRUTRSWURSWVTRYTSROPPRUSTSTTSTTUTTUTTSUTUTTTTSTTSTQRRSRTTTRSSSRRVTRSTVPVUURSTTRRSSRSTSQSSSRSTTQTTUSUTURSTTRSUVUSSSSSTSTTTSTSTSSSTOVTRSWRLVSSVTUSTSTTSSTSSSSVRRURPSTSRSTSRSTUTSSTRTTTTSSUT[ORPOSSTURSSRSTTTTTTTTSTSTUSSSTUQSUSURSTURRURRRRSTSTSSSUTRSQYOSWRPSRUPSTPUTRRSSSTSTTSSTUUSRTWRRSSTSSSSSSTTVVTRRRSSRRRRRSTTOQSQQSXUUUTTUTSTTTSSTTSSTSSSRTSSSTSRSSSSSTRRSSTSSTSSSTRRTTTRRRRQOQSSOVRVVUSRSRRRQSRRRSSRRSSRSSSSRSTSSSSTVUTSRSTSSSRSRTRTTSSTSRSTSSSSTVVSTSURTSSSSSSRTSSTRTRTTRSTRRSMMNQUQRSSQTWURSTSSTUUSSTRSRSTSPRUPRTURRSTRSVSRTTRSVVRSTSRVVSPUSRQQRSSROSRQVTSRTSPUTSQQQRRSRQSRSRRTRSRRSTRRSSRRRSRPRSRQRSQQRURRQSUTVTVWVSUXSTSTSSPSPSQQRSTSUSRTTSTSSTTTSSUSSUTTTTTTSSTTUSSTSUSSSTSTUVRUWTSVVPQUUUSSRSSTSSTSTTSTTUVTSSTTTTSUUTSWTSSRSTSSRSUUTSSSQRTONSTQPRSQRUVVVSRRRRSQQSQPSTRPQSRQTUTTTUSTTTSTUVQTSURRSSRSUUSSSTSTTTSSSSTVVUTTTSRTTSSURTRSSSSSTSSSSSSRTSLOOTRRSRSSTWSSSTRTUVSSSTQTTTQQQPRTRSTSSRTRRSUQSRQSURQSTTRTSTUWRKXSSUUSTTSSTQSSSSTTRRSTTSTTSSTTSSUTSSUTRSTTSRUSRSTSSSTRRSORUYNRURQUSTRSUTSTSSSRSTRTTTRSUSRTTTQTSSRTSTQTUSRTSTRTTSSSTSSTQTTSURRRSTSRTTTSSTTUSUSTSSRSSTSRTSRRRTSSSSTSTTSSTTTSSTUTTVQRQSSQSQQQRTVOSTQRUWUSUTTVUSSUTRUTSRSUTRSTSSTSSSRTSSSSSSRTSSUQSTSTSSTRUSRSSRSQRSQRTURTTSSRTSRSSTTSSTSSSTSTSTSSSSSRTSRSTQSTUSSTTTSRRSQRRTPQTVPNQTMTTWWYYUQTTTSSSSRSSSSRRSRTRSRRSSSRTSqhfeNPPPRQPTRSTTTPRPOQSYQWVUwihiSVTSRUSRRUSQRSSQQTSOORRTPQSM6HHIQXVSURQNPSSTSWRQQPRULOPUXSXSLRRTROQRQPUSRRRUQSRURTTURSTX"
MAXPLIES = 400
TT = {}
H = [[0] * 2341, [0] * 2341]
KL = [[0, 0] for _ in range(128)]
ME = DR = NODES = LIMIT = GP = 0

def PARSE(text):
    f = text.split()
    b = w = k = 0
    for p, ch in zip(P, f[0]):
        bit = 1 << p
        b |= bit if ch in "bB" else 0
        w |= bit if ch in "wW" else 0
        k |= bit if ch in "BW" else 0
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
SQ = {1 << P[i]: "abcdefgh"[2 * (i % 4) + i // 4 % 2] + str(i // 4 + 1) for i in range(32)}
VALID = 0xF7FBFDFEF
PROMO = (15 << 32, 15)
def _init():
    it = iter(NW)
    rows = []
    for j in range(13):
        row = [0] * 128
        for f in range(128):
            if 27 < f < 32 or 63 < f < 68:
                continue
            row[f] = ((row[f - 4] if f > 3 else 0) + (row[f - 1] if f else 0)) >> 1
            row[f] += ord(next(it)) - 83
        rows.append(row)
    W, Pq = rows[:12], rows[12]
    B1q = [-2, 5, -4, -18, 28, 8, 7, 20, 4, -2, 9, 15]
    W2q = [117, -67, 120, 137, -45, 812, -73, 56, 551, -102, 67, -70, -107, 64, -111, -143, 49, -856, 64, -57, -524, 108, -78, 67]
    COL = [sum(W[j][f] << (8 * j) for j in range(12)) for f in range(128)]
    BASE = sum((128 + B1q[j]) << (8 * j) for j in range(12))
    ACC0 = BASE + (BASE << 96) + (2048 << 192) + (2048 << 208)
    DX = [[0] * 37 for _ in range(4)]
    for i, p in enumerate(P):
        for pt in range(4):
            DX[pt][p + 1] = COL[pt * 32 + i] + (COL[(pt ^ 2) * 32 + (31 - i)] << 96) + (Pq[pt * 32 + i] << 192) + (Pq[(pt ^ 2) * 32 + (31 - i)] << 208) + (1 << 224)
    CL = [0] * 128 + [*range(24)] + [24] * 104
    DOT = tuple(eval("lambda t,L=L:(" + "+".join(f"L[{j}][t[{j}]]" for j in range(24) if w[j]) + f")//24+4*t[{24 + sd}]-8189", {"L": [[c * x for c in CL] for x in w]}) for sd, w in enumerate((W2q, W2q[12:] + W2q[:12])))
    return ACC0, DX, DOT
UNP = struct.Struct("<24B2HBx").unpack
ACC0, DX, DOT = _init()
def mkacc(b, w, k):
    u = ACC0
    for pt, bb in ((0, b & ~k), (1, b & k), (2, w & ~k), (3, w & k)):
        dx = DX[pt]
        while bb:
            q = bb & -bb; bb ^= q; u += dx[BL(q)]
    return u
def EVAL(side, c, dr, gp_ply, acc):
    r = DOT[side](UNP(acc.to_bytes(30, "little")))
    rem = min(40 - c, MAXPLIES - gp_ply)
    return dr + (r - dr) * rem // 20 if rem < 20 else r
def ORD(moves, k, side, ttm, kk0=0, kk1=0):
    pr = PROMO[side]
    hs = H[side]
    moves.sort(key=lambda m: ((BC(m >> 12) + BC((m >> 12) & k)) << 40) + (bool(not (BIT[m & 63] & k) and (BIT[(m >> 6) & 63] & pr)) << 39) + ((m == ttm) << 45) + ((m == kk0) << 13) + ((m == kk1) << 12) + (hs[m] if m < 4096 else 0), reverse=True)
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
    if d <= 0:
        if not src:
            if not ((((me << 4) | (me << 5) | (kk >> 4) | (kk >> 5)) if side == 0 else ((me >> 4) | (me >> 5) | (kk << 4) | (kk << 5))) & E):
                return -30000 + ply
            if gpp >= MAXPLIES:
                return dr
            return EVAL(side, c, dr, gpp, acc)
    usett = d > 0 and gpp < 360
    ttm = 0
    if usett:
        key = me | (op << 36) | (k << 72) | (side << 108) | ((c if c > 19 or (acc >> 224) <= 5 else 0) << 109)
        e = TT.get(key)
        if e:
            ed, ef, ev, ttm = e
            ev += -ply if ev >= 7000 else ply if ev <= -7000 else 0
            if ed >= d and (ef == 0 or (ef == 1 and ev >= beta)
                            or (ef == 2 and ev <= alpha)):
                return ev
    static = None
    if 0 < d <= 2 and beta == alpha + 1 and abs(beta) < 7500 and not src and ((((me << 4) | (me << 5) | (kk >> 4) | (kk >> 5)) if side == 0 else ((me >> 4) | (me >> 5) | (kk << 4) | (kk << 5))) & E):
        static = EVAL(side, c, dr, gpp, acc)
        if static - 90 * d >= beta:
            return static - 90 * d
    moves = GEN(me, op, k, side, src)
    if not moves:
        return -30000 + ply
    if gpp >= MAXPLIES:
        return dr
    nm = len(moves)
    kk0, kk1 = KL[ply]
    if nm > 1:
        ORD(moves, k, side, ttm, kk0, kk1)
    if usett and not ttm and d >= 4 and nm > 1:
        d -= 1
    nd = max(0, d - (nm > 1))
    np_ = ply + 1
    best = -INF
    bm = moves[0]
    a0 = alpha
    tried = []
    for i, m in enumerate(moves):
        qc = m < 4096 and (BIT[m & 63] & k or (m >> 6 < 33 if side == 0 else m >> 6 > 4))
        iskil = m == kk0 or m == kk1
        if i > 0 and static is not None and qc and not iskil and static + 85 * d <= alpha:
            continue
        ch = MK(me, op, k, side, c, acc, m)
        if i == 0:
            v = -S(*ch, nd, -beta, -alpha, np_)
        else:
            red = (1 + (d >= 5 and i >= 6)) if (d >= 3 and i >= 3 and qc) else 0
            v = -S(*ch, nd - red, -alpha - 1, -alpha, np_)
            if v > alpha and (red or beta > alpha + 1):
                v = -S(*ch, nd, -beta, -alpha, np_)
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
                    kp = KL[ply]
                    if kp[0] != m:
                        kp[1] = kp[0]; kp[0] = m
                break
        tried.append(m)
    if usett:
        sv = best + (ply if best >= 7000 else -ply if best <= -7000 else 0)
        flag = 2 if best <= a0 else (1 if best >= beta else 0)
        if not e or d > e[0] or (d == e[0] and (flag == 0 or e[1] != 0)):
            TT[key] = (d, flag, sv, bm)
    return best
def MK(me, op, k, side, c, acc, im):
    fs = im & 63; ts = (im >> 6) & 63
    f = BIT[fs]; t = BIT[ts]; cap = im >> 12
    ik = f & k > 0
    nk = ik or t & PROMO[side] > 0
    na = acc + DX[side * 2 + nk][ts] - DX[side * 2 + ik][fs]
    y = cap
    while y:
        q = y & -y; y ^= q
        na -= DX[(1 - side) * 2 + (1 if q & k else 0)][BL(q)]
    return (op & ~cap, me ^ f ^ t, (k ^ f * ik | t * nk) & ~cap, 1 - side, 0 if cap else c + 1, na)
def THINK(pos, gp, budget):
    global NODES, LIMIT, GP
    NODES = 0
    LIMIT = budget
    GP = gp
    if len(TT) > 1 << 20:
        TT.clear()
    for x in KL: x[:] = 0, 0
    b, w, k, side, c = pos
    acc = mkacc(b, w, k)
    me, op = (b, w) if side == 0 else (w, b)
    moves = GEN(me, op, k, side)
    mp = {BL(m[0]) | (BL(m[1]) << 6) | (m[2] << 12): m for m in moves}
    moves = list(mp)
    key = me | (op << 36) | (k << 72) | (side << 108) | ((c if c > 19 or (acc >> 224) <= 5 else 0) << 109)
    e = TT.get(key)
    ttm = e[3] if e and e[3] in mp else 0
    ORD(moves, k, side, ttm)
    best, score = moves[0], 0
    prev_best = prev_score = 0
    for D in range(1, 41):
        lo, hi = (-INF, INF) if D < 4 else (score - 30, score + 30)
        cur = fh = 0
        try:
            while True:
                alpha = lo
                cur = 0
                for i, im in enumerate(moves):
                    ch = MK(me, op, k, side, c, acc, im)
                    if i == 0:
                        v = -S(*ch, D - 1, -hi, -alpha, 1)
                    else:
                        v = -S(*ch, D - 1, -alpha - 1, -alpha, 1)
                        if alpha < v < hi:
                            v = -S(*ch, D - 1, -hi, -alpha, 1)
                    if v > alpha:
                        alpha = v
                        cur = im
                        if alpha >= hi:
                            break
                if alpha <= lo and lo > -INF:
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
        if NODES >= LIMIT * 48 // 100 and best == prev_best and score >= prev_score - 25:
            break
        prev_best, prev_score = best, score
    return mp[best], NODES, score
def post(route, body):
    return json.load(ur.urlopen(ur.Request(os.getenv("MAKEFUN_ENV_URL", "") + route, json.dumps(body).encode(), {"content-type": "application/json"}), timeout=60))
def main():
    global ME, DR, MAXPLIES
    gc.disable()
    pool = 26000000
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
                budget = max(2000, min(280000, pool - (rem - 1) * 20000, gbank * (4 - (len(L) == 2)) // (4 * max(8, 26 - m))))
                best, used, *_ = THINK(PARSE(g["position"]), g["plies"], budget)
                pool -= used; gbank -= used; m += 1
                mv = "".join(map(SQ.get, best[3]))
            if mv not in L:
                mv = L[0]
            g = post("/move", {"game": g["game"], "move": mv})
        TT.clear()
        H[:] = [[0] * 2341, [0] * 2341]
main()