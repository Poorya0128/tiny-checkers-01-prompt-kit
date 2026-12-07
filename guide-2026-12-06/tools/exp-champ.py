import gc, json, os, sys, time
import urllib.request as ur, urllib.error as ue
G, HI, LO, INF, WIN = 620000, 140000, 415, 10 ** 9, 30000
GS=float(os.environ.get('GS','1'));G=int(G*GS);HI=int(HI*GS)
NH=14
Q=32
NW="CYPUXOOVVSLU]D]TTB_X1lYY/dY[`STSHWQNXVKV3rPR[ETXVDXPQTW[AXRbCX[VcUQSWZRPP_POTWTJbPSLTWRQMVTRNT[J[SVL[SRNSVWO;tQMaPOQXTQTTLYNNXVRKLTXSQWUSPUWSTVOWRTQPRTVQQSSXSSSOJOOYMSUUNQXSNWZXIRYTOVYRPSTUUTRXRTTaTOIY^QNTSQOVRRTQQTRTRSQURQST_RPSURPWQSSQSRWSOPTQSVSHVWNRWXIRUTSRUTRSRUSUSTSRVURSXRMPXURISQULWUQUTPRYRSSTSSWSQRTURSTQUSQUWQNPRSRSRSTTRRTTTSSQSRTQPSTSPSUNSP[XQSQQTSSUNRURNU]NLQXQMWWSRP^HVVYOYRSMTVSROOZSQVSRTVMSXPSUAP>)QVPVXyR3tcD0wbLLSVv.Sei/]gPIBmS:SmVdRRSNNWWRNQ[RQVVVVULXYOPSUTPQROXKLU^TWSPU]NSMW_BWIiKI]i3MaVFbOFmMNOT^JWTWTQVRRTVSTQUUPQURTRRTUSTNRNP^RMQ[KRTZJVRYQPRXQR]OOSTVSSVUSQTRPOYSQMPZPP]YHQ]T<kUTNRXTVPRQTQRWQRPXTRRXPPYQTNUTUSSOWSPSSUFVQRPXTROWSSSTQSQWPRQUQRWTTQSTSSQ[@_O[QLWXORSWRRWRRSURTSRSSSQVRSNTSVRQUTTOSVTOTRVPRTUNQTWMFW_MLYXYTTSOURVPRSTQPUWOQOSSRRPXTKY8hV[WVNQUUOUTQ]KQXWv*QWVLWSUMUSWNSSQM^MWSVKSZRROWTM@mSPQXQRYQRPXROXQQSSQPUSVORVTOWWQNUUf>TXROQTYNQVQPWUSPXUSIZUUKXR`AXUo6S[UHR^WCT]|RSSTPUTTPRVTNVUSJZUWGWYX2f[VPSQU~{TVMUXQNUTWKZRVHZTVOTU[EVVVMTWWMSRRRRUVPRSUOTWQTPXRNWUOZORR)*EaNWRSSRUSQURSSSRRO_JVSUIYVTOSUSIVFLRRSOPbTDURVGVbU=PaJP[_W;YYtQUS/cNIWRPRfEIYRPU]LNTZKTZVKO]VJXWXmTRTXQTRYLUTTOTWVOLWWMVV^JTQ[MTMVSQYNTVTRUPTTSRPYQVNXRVK_QNP`MPMWTURKWURNM]RF]VUNMWWMVTVPUSTUQTRYTQSTSRN^ORTH[WRXLUSRSSUNUSTPSUNVQTRNSYSOWQVRYNPH[TURSTSPVTRRPUSYGZRGYZSHVTXNPYSKVUVOSZSKUWSOSZMYWRWPTSUSTSRRTUQRRSQQUWPWQSTESUSgQVOWTTRPTQSQWTUKUTRSSTRNZRROWSOEUQU9QSbUHRXUPUXRTOVTSTQSURTPTTSKMPQWOSS[NRQURRXUPTQQWTJWQZ[G]BlMNQVXITZXRNWXORTWQSSTSRTTSQSUQTRNLSTTRRUSSTRVQVTTQRWTQSTURSRVSRTUQUTUSVOSPVTPVSQQWTPS^HTRTTRRSTUQXSTQUSSQUUPSSSQQVRQSSRSOSVQPUQ[VYUSJWS]KNTUPRXXNRQVSRQUUQQSQQSSVV]VHYTXD]RUNVRVNUTSRSTNZPQPYNQVLSTS4LNdYFIS`IQpP?QdNKXhQD_RJZUVJPKP_NJW^NJS^KPSdGRYRPYe@RVYJXaTHOS8pSYKWQWXJUXSQRRWRNRXUJPSgRTSV5a>kO=fTTRLTZPZLSSRWPRRWSPSVSP]`SSU^SSs4TTOSSUVNVRUPQWTTRQSYPQPQZSRRVUTMWRTVRPUTURNXSRRVTRNXQTNuZSQIXUQONYSKYUPQPUSMTVZLUUUPSSSaTVSSRRUSSSSI^RTRQVSNVUPOVRUMRWMsSSSJVTXK[TSPVQPMYUWLUTROTTUDXTXPNWSLUVWJSTXMSWRPTR`GSTVOSURRTUQ"
NB=[2, 20, 18, -1, 36, 18, -10, 37, 27, 30, 8, 3, 29, -8, -64, -71, 105, -70, 63, -90, -47, -52, -308, -66, 83, 117, 375, -70, 66]
MAXPLIES = 400
DM = ((4, 5), (-4, -5))
DB = DM[::-1]
TT = {}
H = {}
KIL = [[None, None] for _ in range(512)]
ME = 0
DR = 0
class Abort(Exception):
    pass

def buildnet():
    global TAB, BASE, W2q, B2q
    V = [o - 83 - (o > 91) for o in map(ord, NW)]
    n = NH + 1
    B1q = NB[:NH]
    W2q = NB[NH:2 * NH]
    B2q = NB[2 * NH]
    W = []
    i = 0
    for j in range(NH):
        prev = 0
        col = []
        for f in range(128):
            prev = ((prev + V[i] + 43) % 86) - 43
            i += 1
            col.append(prev)
        W.append(col)
    prev = 0
    Pq = []
    for f in range(128):
        prev = ((prev + V[i] + 43) % 86) - 43
        i += 1
        Pq.append(prev)
    COL = [sum(W[j][f] << (16 * j) for j in range(NH)) + (Pq[f] << (16 * NH)) for f in range(128)]
    BASE = sum((32768 + (B1q + [0])[j]) << (16 * j) for j in range(n))
    sq = {P[i]: i for i in range(32)}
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
def NNEVAL(b, w, k, side):
    own, opp = (b, w) if side == 0 else (w, b)
    T = TAB[side]
    u = BASE
    x = own & ~k
    u += T[0][x & 511] + T[1][x >> 9 & 511] + T[2][x >> 18 & 511] + T[3][x >> 27]
    x = own & k
    if x:
        u += T[4][x & 511] + T[5][x >> 9 & 511] + T[6][x >> 18 & 511] + T[7][x >> 27]
    x = opp & ~k
    u += T[8][x & 511] + T[9][x >> 9 & 511] + T[10][x >> 18 & 511] + T[11][x >> 27]
    x = opp & k
    if x:
        u += T[12][x & 511] + T[13][x >> 9 & 511] + T[14][x >> 18 & 511] + T[15][x >> 27]
    z = 0
    for wj in W2q:
        a = (u & 65535) - 32768
        u >>= 16
        if a > 0:
            z += wj * (a if a < Q else Q)
    return z // Q + 4 * ((u & 65535) - 32768) + B2q
def build():
    global P, SQ, VALID, PROMO, TB, TBI
    P = [i + (i // 4 + 1) // 2 for i in range(32)]
    SQ = {1 << P[i]: "abcdefgh"[2 * (i % 4) + (i // 4) % 2] + str(i // 4 + 1) for i in range(32)}
    def msk(idxs):
        return sum(1 << P[i] for i in idxs)
    VALID = msk(range(32))
    PROMO = (msk(range(28, 32)), msk(range(4)))
    buildnet()
    buildtb()
def buildtb():
    global TB, TBI
    MASKS = [1 << P[i] for i in range(32)] + [(1 << P[i]) | (1 << P[j]) for i in range(32) for j in range(i + 1, 32)]
    TBI = {m: i for i, m in enumerate(MASKS)}
    NM = 528
    NST = NM * NM * 2
    state = bytearray(NST)
    dtc = [0] * NST
    typ = bytearray(NST)
    outdeg = [0] * NST
    preds = [None] * NST
    queue = []
    def kmoves(own, opp):
        return [(own ^ f ^ t, opp & ~cap) for f, t, cap, path in GEN(own, opp, own | opp, 0)]
    for bi in range(NM):
        bm = MASKS[bi]
        bc = bm.bit_count()
        for wi in range(NM):
            wm = MASKS[wi]
            if bm & wm or bc + wm.bit_count() > 3:
                continue
            for side in (0, 1):
                idx = (bi * NM + wi) * 2 + side
                own, opp = (bm, wm) if side == 0 else (wm, bm)
                moves = kmoves(own, opp)
                if not moves:
                    state[idx] = 2; typ[idx] = 1; queue.append(idx); continue
                deg = 0
                for no, np_ in moves:
                    if np_ == 0:
                        state[idx] = 1; dtc[idx] = 1; queue.append(idx); deg = -1; break
                    nb, nw = (no, np_) if side == 0 else (np_, no)
                    nidx = (TBI[nb] * NM + TBI[nw]) * 2 + (1 - side)
                    deg += 1
                    if preds[nidx] is None:
                        preds[nidx] = []
                    preds[nidx].append(idx)
                outdeg[idx] = deg
    maxsucc = [0] * NST
    maxtyp = bytearray(NST)
    qi = 0
    while qi < len(queue):
        idx = queue[qi]; qi += 1
        st, d, tp = state[idx], dtc[idx], typ[idx]
        ps = preds[idx]
        if not ps:
            continue
        for p in ps:
            if state[p]:
                continue
            if st == 2:
                state[p] = 1; dtc[p] = d + 1; typ[p] = tp; queue.append(p)
            else:
                if d + 1 > maxsucc[p]:
                    maxsucc[p] = d + 1; maxtyp[p] = tp
                outdeg[p] -= 1
                if outdeg[p] == 0:
                    state[p] = 2; dtc[p] = maxsucc[p]; typ[p] = maxtyp[p]; queue.append(p)
    TB = [0] * NST
    for i in range(NST):
        if state[i] == 1:
            TB[i] = dtc[i] + (64 if typ[i] else 0)
        elif state[i] == 2:
            TB[i] = -(dtc[i] + (64 if typ[i] else 0))
def tbprobe(b, w, k, side, c, ply=0):
    if (b | w) != k or b == 0 or w == 0 or b.bit_count() + w.bit_count() > 3:
        return None
    v = TB[(TBI[b] * 528 + TBI[w]) * 2 + side]
    if v == 0:
        return DR if side == ME else -DR
    a = -v if v < 0 else v
    if a >= 64:
        d = a - 64
        ok = c + d < 40
    else:
        d = a
        ok = c + d <= 40
    if not ok:
        return DR if side == ME else -DR
    return (8000 - d * 8 - ply) if v > 0 else -(8000 - d * 8 - ply)
def PARSE(text):
    f = text.split()
    b = w = k = 0
    for i, ch in enumerate(f[0]):
        bit = 1 << P[i]
        b |= bit if ch in "bB" else 0
        w |= bit if ch in "wW" else 0
        k |= bit if ch in "BW" else 0
    return b, w, k, (0 if f[1] == "b" else 1), int(f[2])
def NAME(m):
    return "".join(map(SQ.get, m[3]))
def bits(t):
    while t:
        q = t & -t
        t ^= q
        yield q
def CAPSRC(me, op, k, side, E):
    kk = me & k
    if side == 0:
        return (me & (((E >> 4) & op) >> 4) | me & (((E >> 5) & op) >> 5)
                | kk & (((E << 4) & op) << 4) | kk & (((E << 5) & op) << 5))
    return (me & (((E << 4) & op) << 4) | me & (((E << 5) & op) << 5)
            | kk & (((E >> 4) & op) >> 4) | kk & (((E >> 5) & op) >> 5))
def STEPDST(me, k, side, E):
    kk = me & k
    if side == 0:
        return ((me << 4) | (me << 5) | (kk >> 4) | (kk >> 5)) & E
    return ((me >> 4) | (me >> 5) | (kk << 4) | (kk << 5)) & E
def JUMPS(p, king, opl, empty, cap, path, side, out):
    more = False
    dirs = DM[side] + DB[side] if king else DM[side]
    for s in dirs:
        o = (p << s) if s > 0 else (p >> -s)
        if o & opl:
            l = (o << s) if s > 0 else (o >> -s)
            if l & empty:
                more = True
                np = path + (l,)
                if not king and (l & PROMO[side]):
                    out.append((path[0], l, cap | o, np))
                else:
                    JUMPS(l, king, opl & ~o, (empty | p | o) & ~l, cap | o, np, side, out)
    if not more and cap:
        out.append((path[0], p, cap, path))
def GEN(me, op, k, side, src=None):
    E = VALID & ~(me | op)
    if src is None:
        src = CAPSRC(me, op, k, side, E)
    out = []
    if src:
        for p in bits(src):
            JUMPS(p, bool(p & k), op, E | p, 0, (p,), side, out)
        return out
    kk = me & k
    if side == 0:
        pairs = ((me, 4), (me, 5), (kk, -4), (kk, -5))
    else:
        pairs = ((me, -4), (me, -5), (kk, 4), (kk, 5))
    for src, s in pairs:
        if not src:
            continue
        dst = ((src << s) if s > 0 else (src >> -s)) & E
        while dst:
            q = dst & -dst
            dst ^= q
            f = (q >> s) if s > 0 else (q << -s)
            out.append((f, q, 0, (f, q)))
    return out
build()
def MAKE(b, w, k, side, c, m):
    f, t, cap, path = m
    me, op = (b, w) if side == 0 else (w, b)
    me ^= f ^ t
    op &= ~cap
    if f & k:
        k = (k ^ f) | t
    elif t & PROMO[side]:
        k |= t
    k &= ~cap
    nc = 0 if cap else c + 1
    return (me, op, k, 1, nc) if side == 0 else (op, me, k, 0, nc)
def EVAL(b, w, k, side, c):
    r = NNEVAL(b, w, k, side)
    return r * (40 - c) // 20 if c > 19 else r
def S(b, w, k, side, c, gp, d, alpha, beta, ply):
    global NODES
    NODES += 1
    if NODES > LIMIT:
        raise Abort
    if c >= 40:
        return DR if side == ME else -DR
    if (b | w) == k:
        tb = tbprobe(b, w, k, side, c, ply)
        if tb is not None:
            return tb
    me, op = (b, w) if side == 0 else (w, b)
    E = VALID & ~(b | w)
    if d <= 0:
        if not CAPSRC(me, op, k, side, E):
            if not STEPDST(me, k, side, E):
                return -WIN + ply
            if gp >= MAXPLIES:
                return DR if side == ME else -DR
            return EVAL(b, w, k, side, c)
    usett = d > 0 and gp < 360
    ttm = None
    if usett:
        key = b | (w << 36) | (k << 72) | (side << 108) | ((c if (c > 19 or (b | w).bit_count() <= 5) else 0) << 109)
        e = TT.get(key)
        if e:
            ed, ef, ev, ttm = e
            if ev >= 7000:
                ev -= ply
            elif ev <= -7000:
                ev += ply
            if ed >= d and (ef == 0 or (ef == 1 and ev >= beta)
                            or (ef == 2 and ev <= alpha)):
                return ev
    src = CAPSRC(me, op, k, side, E)
    static = None
    if 0 < d <= 2 and beta == alpha + 1 and abs(beta) < 7500 and not src and STEPDST(me, k, side, E):
        static = EVAL(b, w, k, side, c)
        if static - 90 * d >= beta:
            return static - 90 * d
        if d == 1 and static + 150 <= alpha:
            return static
    moves = GEN(me, op, k, side, src)
    if not moves:
        return -WIN + ply
    if gp >= MAXPLIES:
        return DR if side == ME else -DR
    if len(moves) > 1:
        Hg = H.get
        pr = PROMO[side]
        kk0 = KIL[ply][0] if ply < 512 else None
        kk1 = KIL[ply][1] if ply < 512 else None
        def _sc(m):
            f, t, cap, path = m
            kb = (2 << 37) if m == kk0 else ((1 << 37) if m == kk1 else 0)
            if cap:
                return ((cap.bit_count() + (cap & k).bit_count()) << 40) + (bool((f & ~k) and (t & pr)) << 39) + kb + Hg(f | (t << 36) | (side << 72), 0)
            return (bool((f & ~k) and (t & pr)) << 39) + kb + Hg(f | (t << 36) | (side << 72), 0)
        moves.sort(key=_sc, reverse=True)
        if ttm is not None and ttm in moves:
            moves.remove(ttm)
            moves.insert(0, ttm)
    if usett and ttm is None and d >= 4 and len(moves) > 1:
        d -= 1
    nd = 0 if d <= 0 else (d if len(moves) == 1 else d - 1)
    best = -INF
    bm = moves[0]
    a0 = alpha
    tried = []
    for i, m in enumerate(moves):
        quiet = m[2] == 0
        if (i > 0 and static is not None and quiet
                and not ((m[0] & ~k) and (m[1] & PROMO[side]))
                and (ply >= 512 or (m != KIL[ply][0] and m != KIL[ply][1]))
                and static + 85 * d <= alpha):
            continue
        f, t, cap, path = m
        me2 = me ^ f ^ t
        op2 = op & ~cap
        k2 = k
        if f & k:
            k2 = (k ^ f) | t
        elif t & PROMO[side]:
            k2 |= t
        k2 &= ~cap
        nc = 0 if cap else c + 1
        if side == 0:
            nb, nw = me2, op2
        else:
            nb, nw = op2, me2
        if i == 0:
            v = -S(nb, nw, k2, 1 - side, nc, gp + 1, nd, -beta, -alpha, ply + 1)
        else:
            red = (1 + (1 if (d >= 5 and i >= 6) else 0)) if (d >= 3 and i >= 3 and quiet
                        and not ((m[0] & ~k) and (m[1] & PROMO[side]))
                        and (ply >= 512 or (m != KIL[ply][0] and m != KIL[ply][1]))) else 0
            v = -S(nb, nw, k2, 1 - side, nc, gp + 1, nd - red, -alpha - 1, -alpha, ply + 1)
            if v > alpha and (red or beta > alpha + 1):
                v = -S(nb, nw, k2, 1 - side, nc, gp + 1, nd, -beta, -alpha, ply + 1)
        if v > best:
            best = v
            bm = m
            if v > alpha:
                alpha = v
            if alpha >= beta:
                if d > 0 and quiet and not ((m[0] & ~k) and (m[1] & PROMO[side])):
                    hk = m[0] | (m[1] << 36) | (side << 72)
                    bonus = min(d * d, 400)
                    h = H.get(hk, 0)
                    H[hk] = h + bonus - h * bonus // 1024
                    for tm in tried:
                        if tm[2] == 0:
                            tk = tm[0] | (tm[1] << 36) | (side << 72)
                            th = H.get(tk, 0)
                            mb = d * d // 2
                            H[tk] = th - mb - th * mb // 1024
                    if ply < 512 and KIL[ply][0] != m:
                        KIL[ply][1] = KIL[ply][0]
                        KIL[ply][0] = m
                break
        tried.append(m)
    if usett:
        sv = best
        if sv >= 7000:
            sv += ply
        elif sv <= -7000:
            sv -= ply
        flag = 2 if best <= a0 else (1 if best >= beta else 0)
        prev = TT.get(key)
        if prev is None or d > prev[0] or (d == prev[0] and (flag == 0 or prev[1] != 0)):
            TT[key] = (d, flag, sv, bm)
    return best
def THINK(pos, gp, budget):
    global NODES, LIMIT
    NODES = 0
    LIMIT = budget
    if len(TT) > 1000000:
        TT.clear()
    for i in range(512):
        KIL[i][0] = KIL[i][1] = None
    b, w, k, side, c = pos
    me, op = (b, w) if side == 0 else (w, b)
    moves = GEN(me, op, k, side)
    Hg = H.get
    pr = PROMO[side]
    def _sc0(m):
        f, t, cap, path = m
        if cap:
            return ((cap.bit_count() + (cap & k).bit_count()) << 40) + (bool((f & ~k) and (t & pr)) << 39) + Hg(f | (t << 36) | (side << 72), 0)
        return (bool((f & ~k) and (t & pr)) << 39) + Hg(f | (t << 36) | (side << 72), 0)
    moves.sort(key=_sc0, reverse=True)
    key = b | (w << 36) | (k << 72) | (side << 108) | ((c if (c > 19 or (b | w).bit_count() <= 5) else 0) << 109)
    e = TT.get(key)
    if e and e[3] in moves:
        moves.remove(e[3])
        moves.insert(0, e[3])
    best, depth, score = moves[0], 0, 0
    prev_best, prev_score = None, 0
    for D in range(1, 41):
        lo, hi = (-INF, INF) if D < 4 else (score - 30, score + 30)
        cur = None
        fh = None
        aborted = False
        while True:
            alpha = lo
            cur = None
            try:
                for i, m in enumerate(moves):
                    if i == 0:
                        v = -S(*MAKE(b, w, k, side, c, m), gp + 1, D - 1, -hi, -alpha, 1)
                    else:
                        v = -S(*MAKE(b, w, k, side, c, m), gp + 1, D - 1, -alpha - 1, -alpha, 1)
                        if v > alpha and v < hi:
                            v = -S(*MAKE(b, w, k, side, c, m), gp + 1, D - 1, -hi, -alpha, 1)
                    if v > alpha:
                        alpha = v
                        cur = m
                        if alpha >= hi:
                            break
            except Abort:
                aborted = True
                break
            if alpha <= lo and lo > -INF:
                lo = -INF
                continue
            if alpha >= hi and hi < INF:
                if cur is not None:
                    fh = cur
                    moves.remove(cur)
                    moves.insert(0, cur)
                hi = INF
                continue
            break
        if aborted:
            if cur is not None:
                best = cur
            elif fh is not None:
                best = fh
            break
        best = cur
        depth = D
        score = alpha
        moves.remove(best)
        moves.insert(0, best)
        if abs(alpha) >= WIN - 1000 or (D >= 4 and abs(alpha) >= 7500):
            break
        if NODES >= LIMIT * 48 // 100 and best == prev_best and score >= prev_score - 25:
            break
        prev_best, prev_score = best, score
    return best, NODES, depth, score
ENV = os.environ.get("MAKEFUN_ENV_URL", "")
def post(route, body):
    with ur.urlopen(ur.Request(ENV + route, json.dumps(body).encode(), {"content-type": "application/json"}), timeout=60) as r:
        return json.load(r)
def main():
    global ME, DR, MAXPLIES
    gc.disable()
    bank = m = 0
    last = None
    while True:
        for _ in range(30):
            try:
                g = post("/game", {})
                break
            except (ue.URLError, OSError):
                time.sleep(1)
        else:
            sys.exit(1)
        if g["status"] == "done":
            return
        if g["game"] != last:
            last = g["game"]
            m = 0
            ME = 0 if g["colour"] == "black" else 1
            r = g["opponent_rating"]
            DR = int(os.environ.get("DRH","20")) if g["handicap"] else (0 if r >= 1560 else int(os.environ.get("DRE","-25")))
            MAXPLIES = g["max_plies"]
            bank += G * 8 // 100 if r < 1050 else (G * 28 // 100 if r < 1350 else G * 122 // 100)
        while g["status"] == "your_move":
            L = g["legal_moves"]
            if len(L) == 1:
                mv = L[0]
            else:
                pos = PARSE(g["position"])
                gp = g["plies"]
                me, op = (pos[0], pos[1]) if pos[3] == 0 else (pos[1], pos[0])
                mine = GEN(me, op, pos[2], pos[3])
                if sorted(NAME(x) for x in mine) != sorted(L):
                    mv = max(L, key=len)
                else:
                    budget = min(HI, max(LO, bank // max(10, 28 - m)))
                    best, used, depth, score = THINK(pos, gp, budget)
                    bank -= used
                    m += 1
                    mv = NAME(best)
            if mv not in L:
                mv = max(L, key=len)
            try:
                g = post("/move", {"game": g["game"], "move": mv})
            except ue.HTTPError:
                g = post("/move", {"game": g["game"], "move": L[0]})
            except (ue.URLError, OSError):
                time.sleep(1)
                g = post("/game", {})
        TT.clear()
        H.clear()
        for i in range(512):
            KIL[i][0] = KIL[i][1] = None
main()
