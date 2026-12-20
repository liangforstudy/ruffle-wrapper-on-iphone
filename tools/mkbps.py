"""Make a BPS patch between two SWFs, on their decompressed bytes (what patcher.html expects).
Usage: python3 mkbps.py source.swf target.swf out.bps"""
import sys, zlib


def raw(path):
    d = open(path, 'rb').read()
    sig = d[:3]
    if sig == b'FWS':
        return d
    if sig == b'CWS':
        return d[:8] + zlib.decompress(d[8:])
    raise SystemExit('unsupported SWF type ' + str(sig))


def enc(n):
    out = bytearray()
    while True:
        x = n & 0x7f
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return out
        out.append(x)
        n -= 1


def match_len(a, ai, b, bi, limit):
    """Length of the common run a[ai:] / b[bi:], up to limit, using chunked compares."""
    n = 0
    step = 4096
    while n < limit:
        k = min(step, limit - n)
        if a[ai + n:ai + n + k] == b[bi + n:bi + n + k]:
            n += k
            step = min(step * 2, 1 << 20)
        elif k <= 16:
            while n < limit and a[ai + n] == b[bi + n]:
                n += 1
            return n
        else:
            step = max(k // 4, 16)
    return n


def make(src, tgt):
    K, STRIDE, MIN = 8, 8, 24
    idx = {}
    for s in range(0, len(src) - K, STRIDE):
        key = src[s:s + K]
        if key not in idx:
            idx[key] = s
    out = bytearray(b'BPS1')
    out += enc(len(src)) + enc(len(tgt)) + enc(0)
    t = 0
    lit_start = 0
    src_rel = 0
    delta = 0
    nt = len(tgt)

    def flush(end):
        nonlocal lit_start
        if end > lit_start:
            ln = end - lit_start
            out.extend(enc(((ln - 1) << 2) | 1))
            out.extend(tgt[lit_start:end])
        lit_start = end
    while t < nt:
        best_s, best_l, best_b = -1, 0, 0
        # 1) keep the previous alignment going (most of a SWF is unchanged or shifted)
        s = t + delta
        if 0 <= s and s + K <= len(src) and src[s:s + K] == tgt[t:t + K]:
            best_s, best_l = s, match_len(src, s, tgt, t, min(len(src) - s, nt - t))
        # 2) hash lookup on stride-aligned source keys (try the few alignments near t)
        if best_l < MIN:
            for back in range(STRIDE):
                tt = t + back
                if tt + K > nt:
                    break
                c = idx.get(tgt[tt:tt + K])
                if c is None:
                    continue
                s0 = c - back
                if s0 < 0:
                    continue
                l = match_len(src, s0, tgt, t, min(len(src) - s0, nt - t))
                if l > best_l:
                    best_s, best_l = s0, l
                break
        if best_l >= MIN:
            flush(t)
            s = best_s
            if s == t:
                out.extend(enc(((best_l - 1) << 2) | 0))
            else:
                off = s - src_rel
                out.extend(enc(((best_l - 1) << 2) | 2))
                out.extend(enc((abs(off) << 1) | (1 if off < 0 else 0)))
                src_rel = s + best_l
            delta = s - t
            t += best_l
            lit_start = t
        else:
            t += 1
    flush(nt)
    out += zlib.crc32(src).to_bytes(4, 'little') + zlib.crc32(tgt).to_bytes(4, 'little')
    out += zlib.crc32(bytes(out)).to_bytes(4, 'little')
    return bytes(out)


if __name__ == '__main__':
    a, b = raw(sys.argv[1]), raw(sys.argv[2])
    p = make(a, b)
    open(sys.argv[3], 'wb').write(p)
    print('source raw %d crc %08x' % (len(a), zlib.crc32(a)))
    print('target raw %d crc %08x' % (len(b), zlib.crc32(b)))
    print('patch %d bytes' % len(p))
