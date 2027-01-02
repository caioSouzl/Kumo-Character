"""Contas da passagem entre as poses da cauda (só mathutils). Cada osso é um vetor de giro (eixo × ângulo), sempre pelo caminho curto."""
import math
from mathutils import Quaternion, Vector
N = 26; PI = math.pi; CURVA = (1, 16, 28, 40, 52, 64)   # quadros das poses principais da Cauda_Curva: enrolada, meia, reta, gancho, meia, enrolada
def vet(q): q = q if q.w >= 0 else -q; a, g = q.to_axis_angle(); return Vector(a) * g
def qua(v): g = v.length; return Quaternion(v / g, g) if g > 1e-9 else Quaternion()
def suave(u): u = max(0., min(1., u)); return .5 - .5 * math.cos(PI * u)
def sem_canto(v, rep, ini=18, lim=math.radians(50)):
    """Espalha pelos vizinhos a dobra que sobra num osso da ponta, sem mudar a soma (a ponta aponta para o mesmo lado).
    rep: dobra de cada osso contra o pai no corpo parado; a dobra total é rep + giro em X."""
    v = [x.copy() for x in v]; t = [rep[i] + v[i].x for i in range(N)]
    for _ in range(60):
        if max(t[ini:]) <= lim: break
        f = [0.] + [.25 * (t[i + 1] - t[i]) for i in range(ini, N - 1)] + [0.]
        for k, i in enumerate(range(ini, N)): t[i] += f[k + 1] - f[k]
    for i in range(ini, N): v[i].x = t[i] - rep[i]
    return v
def caminho(F, s, i):
    """0 enrolada, 1 meia, 2 reta; fora disso passa um pouco. Era a mesma conta, mas agora pelo caminho curto."""
    a, b, u = (F['E'], F['M'], s) if s <= 1 else (F['M'], F['R'], s - 1); q = qua(a[i]); return vet(q @ qua(vet(q.inverted() @ qua(b[i])) * u))
def extensao(F, f):
    s = lambda t: 2.12 * suave(t / 12) if t <= 12 else 2.12 - .12 * suave((t - 12) / 6); return [caminho(F, s(f - 3. * i / N), i) for i in range(N)]
def contracao(F, f):
    s = lambda t: 2 - 2.15 * suave(t / 4) if t <= 4 else -.15 + .15 * suave((t - 4) / 5); return [caminho(F, s(f - 2. * (N - 1 - i) / N), i) for i in range(N)]
def alegre_irritada_base(F, s): return [caminho(F, s, i) for i in range(N)]
def monotona(X, Y, x):
    """Curva que passa pelas poses sem parar no meio do caminho e sem passar do ponto (Fritsch–Carlson)."""
    n = len(X); h = [X[i + 1] - X[i] for i in range(n - 1)]; d = [(Y[i + 1] - Y[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    k = max(0, min(n - 2, next((i for i in range(n - 1) if x <= X[i + 1]), n - 2))); u = (x - X[k]) / h[k]
    return (2*u**3 - 3*u**2 + 1) * Y[k] + (u**3 - 2*u**2 + u) * h[k] * m[k] + (3*u**2 - 2*u**3) * Y[k + 1] + (u**3 - u**2) * h[k] * m[k + 1]
def curva(K, f): return [Vector([monotona(CURVA, [K[q][i][c] for q in CURVA], f) for c in range(3)]) for i in range(N)]
