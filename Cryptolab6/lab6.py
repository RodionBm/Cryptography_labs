import hashlib
import os
import secrets
import struct
from math import gcd

K_STUD = 8
M = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m_lab2.txt"),
         encoding="utf-8").read()

HEX_EXTERN_RSA = ""
HEX_EXTERN_ELGAMAL = ""

LISTA_RSA = ["MD4", "MD5", "MD2", "MD6-128", "MD6-256", "MD6-512",
             "SHA-1", "SHA-224", "SHA-256", "SHA-384", "SHA-512",
             "SHA3-224", "SHA3-256", "SHA3-384", "SHA3-512",
             "RipeMD-128", "RipeMD-160", "RipeMD-256", "RipeMD-320",
             "Whirlpool", "NTLM", "Haval192,3", "Haval224,4", "Haval256,4"]

LISTA_ELGAMAL = ["NTLM", "MD4", "MD5", "MD2", "MD6-128", "MD6-256",
                 "MD6-512", "SHA-1", "SHA-224", "SHA-256", "SHA-384", "SHA-512",
                 "SHA3-224", "SHA3-256", "SHA3-384", "SHA3-512",
                 "RipeMD-128", "RipeMD-160", "RipeMD-256", "RipeMD-320",
                 "Whirlpool", "Haval192,3", "Haval224,4", "Haval256,4"]

P_ELGAMAL = int(
    "3231700607131100730015351347782516336248805713348907517458843413926980683413621"
    "0002792056362640164685458556357935330816928829023080573472625273554742461245741"
    "0262025279165729728627063003252634282131457669314142236542209411113486299916574"
    "7826803423055308634905063555771221918789033272956969612974385624174123623722519"
    "7346402691855797767976823014625397933058015226858730761197532436467475855460715"
    "0438968449403661304976978128542959586595975670512838521327844685229255045682728"
    "7911372009893187395914337417583782600027803497319855206060753323412260325468408"
    "8120031105907484281003994966956119696956248629032338072839127039")
G_ELGAMAL = 2

def md2(data: bytes) -> str:
    S = [41, 46, 67, 201, 162, 216, 124, 1, 61, 54, 84, 161, 236, 240, 6, 19,
         98, 167, 5, 243, 192, 199, 115, 140, 152, 147, 43, 217, 188, 76, 130, 202,
         30, 155, 87, 60, 253, 212, 224, 22, 103, 66, 111, 24, 138, 23, 229, 18,
         190, 78, 196, 214, 218, 158, 222, 73, 160, 251, 245, 142, 187, 47, 238, 122,
         169, 104, 121, 145, 21, 178, 7, 63, 148, 194, 16, 137, 11, 34, 95, 33,
         128, 127, 93, 154, 90, 144, 50, 39, 53, 62, 204, 231, 191, 247, 151, 3,
         255, 25, 48, 179, 72, 165, 181, 209, 215, 94, 146, 42, 172, 86, 170, 198,
         79, 184, 56, 210, 150, 164, 125, 182, 118, 252, 107, 226, 156, 116, 4, 241,
         69, 157, 112, 89, 100, 113, 135, 32, 134, 91, 207, 101, 230, 45, 168, 2,
         27, 96, 37, 173, 174, 176, 185, 246, 28, 70, 97, 105, 52, 64, 126, 15,
         85, 71, 163, 35, 221, 81, 175, 58, 195, 92, 249, 206, 186, 197, 234, 38,
         44, 83, 13, 110, 133, 40, 132, 9, 211, 223, 205, 244, 65, 129, 77, 82,
         106, 220, 55, 200, 108, 193, 171, 250, 36, 225, 123, 8, 12, 189, 177, 74,
         120, 136, 149, 139, 227, 99, 232, 109, 233, 203, 213, 254, 59, 0, 29, 57,
         242, 239, 183, 14, 102, 88, 208, 228, 166, 119, 114, 248, 235, 117, 75, 10,
         49, 68, 80, 180, 143, 237, 31, 26, 219, 153, 141, 51, 159, 17, 131, 20]
    pad = 16 - len(data) % 16
    data = data + bytes([pad] * pad)
    C, L = [0] * 16, 0
    for i in range(0, len(data), 16):
        for j in range(16):
            C[j] ^= S[data[i + j] ^ L]
            L = C[j]
    data += bytes(C)
    X = [0] * 48
    for i in range(0, len(data), 16):
        for j in range(16):
            X[16 + j] = data[i + j]
            X[32 + j] = X[16 + j] ^ X[j]
        t = 0
        for j in range(18):
            for k in range(48):
                X[k] ^= S[t]
                t = X[k]
            t = (t + j) & 0xFF
    return bytes(X[:16]).hex()

def md4(data: bytes) -> str:
    def rol(x, n):
        x &= 0xFFFFFFFF
        return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF
    msg = data + b"\x80" + b"\x00" * ((55 - len(data)) % 64) + struct.pack("<Q", len(data) * 8)
    h = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476]
    for off in range(0, len(msg), 64):
        X = list(struct.unpack("<16I", msg[off:off + 64]))
        a, b, c, d = h
        F = lambda x, y, z: (x & y) | (~x & z)
        G = lambda x, y, z: (x & y) | (x & z) | (y & z)
        H = lambda x, y, z: x ^ y ^ z
        for i in range(16):
            s = [3, 7, 11, 19][i % 4]
            a, b, c, d = d, rol(a + F(b, c, d) + X[i], s), b, c
        for i in range(16):
            k = [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15][i]
            s = [3, 5, 9, 13][i % 4]
            a, b, c, d = d, rol(a + G(b, c, d) + X[k] + 0x5A827999, s), b, c
        for i in range(16):
            k = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15][i]
            s = [3, 9, 11, 15][i % 4]
            a, b, c, d = d, rol(a + H(b, c, d) + X[k] + 0x6ED9EBA1, s), b, c
        h = [(v + w) & 0xFFFFFFFF for v, w in zip(h, [a, b, c, d])]
    return struct.pack("<4I", *h).hex()

def hashlib_hex(name: str, data: bytes) -> str:
    return hashlib.new(name, data).hexdigest()

HASHURI = {
    "MD2": md2,
    "MD4": md4,
    "MD5": lambda d: hashlib_hex("md5", d),
    "SHA-1": lambda d: hashlib_hex("sha1", d),
    "SHA-224": lambda d: hashlib_hex("sha224", d),
    "SHA-256": lambda d: hashlib_hex("sha256", d),
    "SHA-384": lambda d: hashlib_hex("sha384", d),
    "SHA-512": lambda d: hashlib_hex("sha512", d),
    "SHA3-224": lambda d: hashlib_hex("sha3_224", d),
    "SHA3-256": lambda d: hashlib_hex("sha3_256", d),
    "SHA3-384": lambda d: hashlib_hex("sha3_384", d),
    "SHA3-512": lambda d: hashlib_hex("sha3_512", d),
    "RipeMD-160": lambda d: hashlib_hex("ripemd160", d),
    "Whirlpool": lambda d: hashlib_hex("whirlpool", d),   
    "NTLM": lambda d: md4(d.decode("utf-8").encode("utf-16-le")),
}

def calc_hash(msg: str, alg: str, hex_extern: str) -> str:
    if hex_extern:
        return hex_extern.strip().lower()
    if alg not in HASHURI:
        raise SystemExit(f"Functia {alg} nu este implementata: completati HEX_EXTERN_* "
                         f"cu valoarea calculata extern.")
    try:
        return HASHURI[alg](msg.encode("utf-8"))
    except ValueError:
        raise SystemExit(f"Python/OpenSSL nu suporta {alg}: completati HEX_EXTERN_*.")

def is_probable_prime(n: int, rounds: int = 40) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def random_prime(bits: int) -> int:
    while True:
        cand = secrets.randbits(bits) | (0b11 << (bits - 2)) | 1
        if is_probable_prime(cand):
            return cand

def rand_range(lo: int, hi: int) -> int:
    return lo + secrets.randbelow(hi - lo + 1)

def sarcina2(i: int):
    alg = LISTA_RSA[i - 1]
    print("=" * 70)
    print("SARCINA 2: SEMNATURA RSA")
    print("=" * 70)
    h_hex = calc_hash(M, alg, HEX_EXTERN_RSA)
    h = int(h_hex, 16)
    print(f"Functia hash: {alg}")
    print(f"h(m) hex     = {h_hex}")
    print(f"h(m) zecimal = {h}\n")
    p = random_prime(1536)
    q = random_prime(1536)
    while q == p:
        q = random_prime(1536)
    n = p * q
    print(f"p = {p}\n")
    print(f"q = {q}\n")
    print(f"n = p*q = {n}")
    print(f"Lungimea lui n: {n.bit_length()} biti\n")
    phi = (p - 1) * (q - 1)
    print(f"phi(n) = (p-1)(q-1) = {phi}\n")
    e = 65537
    while gcd(e, phi) != 1:
        e = rand_range(3, phi - 1)
    print(f"e = {e},  gcd(e, phi(n)) = {gcd(e, phi)}")
    d = pow(e, -1, phi)
    print(f"d = e^(-1) mod phi(n) = {d}")
    print(f"Verificare: e*d mod phi(n) = {e * d % phi}")
    print("Cheia publica: (e, n);  cheia privata: (d, n)\n")
    s = pow(h, d, n)
    print(f"Semnatura s = h(m)^d mod n = {s}\n")
    h_verif = pow(s, e, n)
    print(f"h' = s^e mod n = {h_verif}")
    print(f"h' == h(m)  =>  Semnatura RSA este valida: {h_verif == h}\n")

def sarcina3(i: int):
    alg = LISTA_ELGAMAL[i - 1]
    p, g = P_ELGAMAL, G_ELGAMAL
    print("=" * 70)
    print("SARCINA 3: SEMNATURA ElGamal")
    print("=" * 70)
    print(f"p = {p}")
    print(f"Lungimea lui p: {p.bit_length()} biti,  p prim: {is_probable_prime(p)}")
    print(f"g = {g}\n")
    h_hex = calc_hash(M, alg, HEX_EXTERN_ELGAMAL)
    h = int(h_hex, 16)
    print(f"Functia hash: {alg}")
    print(f"h(m) hex     = {h_hex}")
    print(f"h(m) zecimal = {h}\n")
    x = rand_range(2, p - 2)
    y = pow(g, x, p)
    print(f"Cheia privata x = {x}\n")
    print(f"Cheia publica y = g^x mod p = {y}\n")
    k = rand_range(2, p - 2)
    while gcd(k, p - 1) != 1:
        k = rand_range(2, p - 2)
    print(f"k = {k},  gcd(k, p-1) = {gcd(k, p - 1)}\n")
    r = pow(g, k, p)
    print(f"r = g^k mod p = {r}\n")
    k_inv = pow(k, -1, p - 1)
    print(f"k^(-1) mod (p-1) = {k_inv}\n")
    s = ((h - x * r) * k_inv) % (p - 1)
    print(f"s = (h(m) - x*r) * k^(-1) mod (p-1) = {s}\n")
    print("Semnatura este perechea (r, s).\n")
    cond = 0 < r < p and 0 < s < p - 1
    print(f"0 < r < p si 0 < s < p-1: {cond}")
    v1 = (pow(y, r, p) * pow(r, s, p)) % p
    v2 = pow(g, h, p)
    print(f"v1 = y^r * r^s mod p = {v1}\n")
    print(f"v2 = g^h(m) mod p    = {v2}\n")
    print(f"v1 == v2  =>  Semnatura ElGamal este valida: {cond and v1 == v2}\n")

if __name__ == "__main__":
    i = K_STUD % 24 + 1
    print(f"k = {K_STUD}  =>  i = (k mod 24) + 1 = {i}")
    print(f"Hash RSA: {LISTA_RSA[i - 1]},  Hash ElGamal: {LISTA_ELGAMAL[i - 1]}\n")
    sarcina2(i)
    sarcina3(i)
