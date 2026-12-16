"""Generates bank.js: CAT-pattern QA questions and DILR sets with computed answers.
Every answer is calculated here; every puzzle is brute-force checked for a unique solution.
Run: python3 tools/gen.py  (deterministic: same seed -> same bank, so question ids stay stable)"""
import json, math, random
from fractions import Fraction as Fr
from itertools import permutations

R = random.Random(2026)
LV = ['e', 'm', 'h']


def num(x):
    """Format a number for display: ints plain, others to 2 dp without trailing zeros."""
    if isinstance(x, Fr):
        x = float(x)
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.2f}".rstrip('0').rstrip('.')


def frs(f):
    f = Fr(f)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def tita(q, a, e, d):
    a = Fr(a)
    assert a.denominator == 1, (q, a)
    return {"type": "tita", "q": q, "a": str(a.numerator), "e": e, "d": d}


def mcq(q, right, wrongs, e, d):
    """right/wrongs are display strings; keeps 3 distinct wrongs and shuffles."""
    opts, seen = [right], {right}
    for w in wrongs:
        if w not in seen and len(opts) < 4:
            opts.append(w); seen.add(w)
    assert len(opts) == 4, (q, opts)
    R.shuffle(opts)
    return {"q": q, "o": opts, "a": opts.index(right), "e": e, "d": d}


def near(x, fmt=num, steps=(1, -1, 2, -2, 3, 5, -3, 4)):
    """Plausible numeric distractors around x."""
    base = float(x)
    unit = 1 if abs(base) >= 10 else 0.5 if abs(base) >= 2 else 0.1
    out = []
    for s in steps:
        v = base + s * unit * (1 if abs(base) < 50 else max(1, round(abs(base) / 20)))
        if v > 0:
            out.append(fmt(v))
    return out


def pct(x):
    return num(round(float(x), 2)) + "%"


# ---------------------------------------------------------------- QA templates
def t_discount(d):
    if d == 'e':
        p = R.choice([5, 10, 15, 20, 25, 30, 40])
        M = R.choice([m for m in range(200, 3001, 50) if m * p % 100 == 0])
        sp = M * (100 - p) // 100
        return tita(f"An article marked at ₹{M} is sold at a discount of {p}%. What is its selling price in rupees?", sp,
                    f"{M} × (1 − {p}/100) = ₹{sp}.", d)
    if d == 'm':
        a, b = R.choice([20, 25, 30, 40, 50, 60]), R.choice([5, 10, 15, 20, 25])
        r = (1 + Fr(a, 100)) * (1 - Fr(b, 100)) - 1
        return mcq(f"A trader marks goods {a}% above cost price and allows a discount of {b}%. What is his profit percentage?",
                   pct(r * 100), [pct(a - b), pct((r * 100) + 2), pct(a * b / 100), pct(r * 100 - 1.5)],
                   f"(1 + {a}/100)(1 − {b}/100) = {num((1 + Fr(a, 100)) * (1 - Fr(b, 100)))}, so profit = {pct(r * 100)}.", d)
    a, b, c = R.choice([30, 40, 50, 60, 80]), R.choice([10, 20, 25]), R.choice([10, 15, 20])
    f = (1 + Fr(a, 100)) * (1 - Fr(b, 100)) * (1 - Fr(c, 100))
    r = (f - 1) * 100
    word = "profit" if r >= 0 else "loss"
    return mcq(f"A shopkeeper marks an item {a}% above cost and then gives two successive discounts of {b}% and {c}%. What is his overall {word} percentage?",
               pct(abs(r)), [pct(abs(a - b - c)), pct(abs(r) + 3), pct(abs(r) + 1.2), pct(abs(a - b - c + b * c / 100))],
               f"Multiplier = {num(1 + Fr(a, 100))} × {num(1 - Fr(b, 100))} × {num(1 - Fr(c, 100))} = {num(round(float(f), 4))}, a {word} of {pct(abs(r))}.", d)


def t_expense(d):
    if d == 'e':
        p = R.choice([10, 20, 25, 50, 60, 100, 40, 30])
        cut = Fr(p, 100 + p) * 100
        return mcq(f"The price of rice rises by {p}%. By what percentage must a family reduce consumption so that its spending stays the same?",
                   pct(cut), [pct(p), pct(cut + 2.5), pct(p / 2), pct(cut - 3)],
                   f"Cut = {p}/(100 + {p}) × 100 = {pct(cut)}.", d)
    if d == 'm':
        p, q = R.choice([10, 20, 25, 30, 40]), R.choice([10, 15, 20, 25])
        r = ((1 + Fr(p, 100)) * (1 - Fr(q, 100)) - 1) * 100
        w = "increase" if r > 0 else "decrease"
        if r == 0:
            return t_expense(d)
        return mcq(f"The price of petrol rises by {p}% and a person cuts consumption by {q}%. What is the percentage {w} in his expenditure?",
                   pct(abs(r)), [pct(abs(p - q)), pct(abs(r) + 2), pct(abs(p - q) + p * q / 100), pct(abs(r) + 0.5)],
                   f"(1 + {p}/100)(1 − {q}/100) = {num((1 + Fr(p, 100)) * (1 - Fr(q, 100)))}, a {w} of {pct(abs(r))}.", d)
    while True:
        P, p, M = R.choice(range(20, 121, 4)), R.choice([10, 20, 25, 40]), R.choice(range(200, 2401, 100))
        k = Fr(M) / (P * (1 - Fr(p, 100))) - Fr(M, P)
        if k.denominator == 1 and 1 <= k <= 20:
            break
    return tita(f"A {p}% fall in the price of sugar lets a buyer get {k} kg more for ₹{M}. What was the original price per kg, in rupees?",
                P, f"Solving {M}/({num(1 - Fr(p, 100))}P) − {M}/P = {k} gives P = ₹{P}.", d)


def t_interest(d):
    if d == 'e':
        P, r, t = R.choice(range(1000, 20001, 500)), R.choice([4, 5, 6, 8, 10, 12]), R.choice([2, 3, 4, 5])
        si = Fr(P * r * t, 100)
        if si.denominator != 1:
            return t_interest(d)
        return tita(f"Find the simple interest, in rupees, on ₹{P} at {r}% per annum for {t} years.", si, f"SI = {P} × {r} × {t}/100 = ₹{si}.", d)
    if d == 'm':
        P, r = R.choice(range(2000, 50001, 1000)), R.choice([5, 10, 20, 4, 8])
        x = Fr(P * r * r, 10000)
        if x.denominator != 1:
            return t_interest(d)
        return tita(f"What is the difference, in rupees, between compound interest (compounded annually) and simple interest on ₹{P} at {r}% per annum for 2 years?",
                    x, f"For 2 years, CI − SI = P(r/100)² = {P} × ({r}/100)² = ₹{x}.", d)
    P, r = R.choice(range(1000, 100001, 1000)), R.choice([5, 10, 20])
    x = Fr(P * r * r, 10000) * (3 + Fr(r, 100))
    if x.denominator != 1:
        return t_interest(d)
    return tita(f"What is the difference, in rupees, between compound interest (compounded annually) and simple interest on ₹{P} at {r}% per annum for 3 years?",
                x, f"For 3 years, CI − SI = P(r/100)²(3 + r/100) = {P} × {num(Fr(r, 100) ** 2)} × {num(3 + Fr(r, 100))} = ₹{x}.", d)


def t_work(d):
    while True:
        a, b = R.sample(range(4, 61), 2)
        t = Fr(a * b, a + b)
        if d == 'e' and t.denominator == 1:
            return tita(f"A can finish a job in {a} days and B in {b} days. How many days will they take working together?",
                        t, f"1/{a} + 1/{b} = {frs(Fr(1, a) + Fr(1, b))}, so {t} days.", d)
        if d == 'm':
            k = R.randint(2, 6)
            left = 1 - k * (Fr(1, a) + Fr(1, b))
            if left <= 0:
                continue
            tot = k + left * b
            if tot.denominator == 1:
                return tita(f"A can do a job in {a} days and B in {b} days. They work together for {k} days, then A leaves. In how many days in total is the job finished?",
                            tot, f"In {k} days they finish {frs(1 - left)}. B does the remaining {frs(left)} in {num(left * b)} days. Total = {tot}.", d)
        if d == 'h':
            c = R.randint(max(a, b) + 1, 90)
            rate = Fr(1, a) + Fr(1, b) - Fr(1, c)
            if rate > 0 and (1 / rate).denominator == 1:
                return tita(f"Pipes A and B fill a tank in {a} and {b} hours. Pipe C empties it in {c} hours. All three are opened on an empty tank. In how many hours is it full?",
                            1 / rate, f"1/{a} + 1/{b} − 1/{c} = {frs(rate)}, so {num(1 / rate)} hours.", d)


def t_train(d):
    while True:
        if d == 'e':
            L, t = R.choice(range(100, 501, 20)), R.choice(range(5, 31))
            v = Fr(L, t) * Fr(18, 5)
            if v.denominator == 1:
                return tita(f"A {L} m long train passes a pole in {t} seconds. What is its speed in km/h?", v,
                            f"{L}/{t} = {num(Fr(L, t))} m/s = {num(Fr(L, t))} × 18/5 = {v} km/h.", d)
        elif d == 'm':
            L, P, v = R.choice(range(100, 401, 20)), R.choice(range(100, 601, 20)), R.choice(range(36, 145, 18))
            t = Fr(L + P) / (Fr(v) * Fr(5, 18))
            if t.denominator == 1:
                return tita(f"A {L} m long train runs at {v} km/h. How many seconds does it take to cross a {P} m long platform?", t,
                            f"Speed = {v} × 5/18 = {num(Fr(v) * Fr(5, 18))} m/s; distance = {L} + {P} = {L + P} m; time = {t} s.", d)
        else:
            L1, L2 = R.choice(range(100, 301, 10)), R.choice(range(100, 301, 10))
            v1, v2 = R.choice(range(36, 109, 6)), R.choice(range(36, 109, 6))
            same = R.random() < .5
            rel = abs(v1 - v2) if same else v1 + v2
            if rel == 0:
                continue
            t = Fr(L1 + L2) / (Fr(rel) * Fr(5, 18))
            if t.denominator == 1 and t <= 120:
                dirn = "in the same direction" if same else "in opposite directions"
                return tita(f"Two trains {L1} m and {L2} m long run {dirn} at {v1} km/h and {v2} km/h on parallel tracks. How many seconds do they take to cross each other completely?",
                            t, f"Relative speed = {rel} km/h = {num(Fr(rel) * Fr(5, 18))} m/s. Distance = {L1 + L2} m. Time = {t} s.", d)


def t_boat(d):
    while True:
        b, s = R.randint(6, 30), R.randint(1, 8)
        if s >= b:
            continue
        if d == 'e':
            return tita(f"A boat goes downstream at {b + s} km/h and upstream at {b - s} km/h. What is the speed of the stream in km/h?", s,
                        f"Stream = (down − up)/2 = ({b + s} − {b - s})/2 = {s}.", d)
        x = R.choice(range(12, 121, 6))
        T = Fr(x, b + s) + Fr(x, b - s)
        if T.denominator != 1:
            continue
        if d == 'm':
            return tita(f"A boat's speed in still water is {b} km/h and the stream flows at {s} km/h. How many hours does it take to go {x} km downstream and return?",
                        T, f"{x}/{b + s} + {x}/{b - s} = {num(Fr(x, b + s))} + {num(Fr(x, b - s))} = {T} h.", d)
        return mcq(f"A boat goes {x} km downstream and comes back in {T} hours in total. The stream flows at {s} km/h. What is the boat's speed in still water (km/h)?",
                   str(b), [str(b + 1), str(b - 1), str(b + 2), str(b + s)],
                   f"Check: {x}/{b + s} + {x}/{b - s} = {num(Fr(x, b + s))} + {num(Fr(x, b - s))} = {T}. So {b} km/h.", d)


def t_mix(d):
    while True:
        if d == 'e':
            a, b = R.randint(2, 7), R.randint(1, 4)
            if math.gcd(a, b) != 1:
                continue
            k = R.randint(2, 10)
            V = (a + b) * k
            c = R.randint(b + 1, b + 5)
            water_new = Fr(a * k * c, a)
            add = water_new - b * k
            if add.denominator == 1 and add > 0 and math.gcd(a, c) == 1:
                return tita(f"A {V}-litre mixture has milk and water in the ratio {a} : {b}. How many litres of water must be added to make the ratio {a} : {c}?",
                            add, f"Milk = {a * k} L, water = {b * k} L. For {a} : {c}, water = {num(water_new)} L, so add {add} L.", d)
        elif d == 'm':
            p, q = sorted(R.sample(range(10, 91, 5), 2))
            c = R.choice([x for x in range(p + 5, q, 5)] or [0])
            if not c:
                continue
            g = math.gcd(q - c, c - p)
            return mcq(f"Solution X is {p}% acid and solution Y is {q}% acid. In what ratio must X and Y be mixed to get a {c}% acid solution?",
                       f"{(q - c) // g} : {(c - p) // g}", [f"{(c - p) // g} : {(q - c) // g}", f"{p} : {q}", f"{(q - c) // g + 1} : {(c - p) // g}", "1 : 1"],
                       f"By alligation, X : Y = ({q} − {c}) : ({c} − {p}) = {(q - c) // g} : {(c - p) // g}.", d)
        else:
            V, x, n = R.choice(range(20, 201, 10)), R.choice(range(2, 41, 2)), R.choice([2, 3])
            if x >= V:
                continue
            milk = V * Fr(V - x, V) ** n
            if milk.denominator == 1:
                return tita(f"A container holds {V} litres of pure milk. {x} litres are taken out and replaced with water. This is done {n} times in all. How many litres of milk are left?",
                            milk, f"Milk left = {V} × (1 − {x}/{V})^{n} = {milk} L.", d)


def t_age(d):
    while True:
        A, B = R.randint(20, 70), R.randint(8, 60)
        n = R.randint(2, 15)
        if A == B or B - n <= 0:
            continue
        g1 = math.gcd(A - n, B - n)
        r1 = ((A - n) // g1, (B - n) // g1)
        if max(r1) > 9:
            continue
        if d == 'e':
            return tita(f"The sum of the present ages of P and Q is {A + B} years. {n} years ago, their ages were in the ratio {r1[0]} : {r1[1]}. What is P's present age?",
                        A, f"{n} years ago the sum was {A + B - 2 * n}; split {r1[0]} : {r1[1]} gives {A - n} and {B - n}. P now = {A}.", d)
        m = R.randint(2, 15)
        g2 = math.gcd(A + m, B + m)
        r2 = ((A + m) // g2, (B + m) // g2)
        if max(r2) > 12 or r1 == r2:
            continue
        if d == 'm':
            g0 = math.gcd(A, B)
            if max(A // g0, B // g0) > 12:
                continue
            return tita(f"The ages of P and Q are in the ratio {A // g0} : {B // g0}. After {m} years, the ratio will be {r2[0]} : {r2[1]}. What is P's present age?",
                        A, f"Let ages be {A // g0}k and {B // g0}k. ({A // g0}k + {m})/({B // g0}k + {m}) = {r2[0]}/{r2[1]} gives k = {g0}, so P = {A}.", d)
        return tita(f"{n} years ago, the ages of P and Q were in the ratio {r1[0]} : {r1[1]}. {m} years from now, the ratio will be {r2[0]} : {r2[1]}. What is the sum of their present ages?",
                    A + B, f"P − {n} = {r1[0]}x, Q − {n} = {r1[1]}x, and (P + {m})/(Q + {m}) = {r2[0]}/{r2[1]}. Solving gives P = {A}, Q = {B}; sum = {A + B}.", d)


def t_avg(d):
    if d == 'e':
        n, odd = R.choice([3, 5, 7, 9]), R.random() < .5
        mid = R.randint(10, 80) * 2 + (1 if odd else 0)
        kind = "odd" if odd else "even"
        top = mid + (n - 1)
        return tita(f"The average of {n} consecutive {kind} numbers is {mid}. What is the largest of them?", top,
                    f"The middle number equals the average, {mid}; the largest is {mid} + 2 × {(n - 1) // 2} = {top}.", d)
    if d == 'm':
        n, a, r = R.randint(10, 40), R.randint(40, 80), R.randint(1, 3)
        new = (n + 1) * (a + r) - n * a
        return tita(f"The average marks of {n} students is {a}. When one more student joins, the average rises by {r}. How many marks did the new student score?",
                    new, f"New total = {n + 1} × {a + r} = {(n + 1) * (a + r)}; old total = {n * a}. Difference = {new}.", d)
    n1, n2 = R.randint(20, 60), R.randint(20, 60)
    a1, a2 = R.randint(40, 80), R.randint(40, 80)
    avg = Fr(n1 * a1 + n2 * a2, n1 + n2)
    return mcq(f"Section A has {n1} students with an average of {a1} marks; section B has {n2} students with an average of {a2}. What is the average of both sections together?",
               num(round(float(avg), 2)), [num((a1 + a2) / 2), num(round(float(avg) + 1.5, 2)), num(round(float(avg) - 0.75, 2)), num(max(a1, a2) - 1)],
               f"({n1} × {a1} + {n2} × {a2})/({n1 + n2}) = {n1 * a1 + n2 * a2}/{n1 + n2} ≈ {num(round(float(avg), 2))}.", d)


def t_alg(d):
    if d == 'e':
        p, n = R.randint(5, 40), R.randint(10, 80)
        a, b, c, e_ = R.randint(2, 7), R.randint(2, 7), R.randint(2, 7), R.randint(2, 7)
        if a * e_ == b * c:
            return t_alg(d)
        return tita(f"{a} pens and {b} notebooks cost ₹{a * p + b * n}; {c} pens and {e_} notebooks cost ₹{c * p + e_ * n}. What is the price of one pen in rupees?",
                    p, f"Solving the two equations gives pen = ₹{p}, notebook = ₹{n}.", d)
    r1, r2 = R.randint(-9, 12), R.randint(-9, 12)
    if r1 == r2:
        return t_alg(d)
    s, pr = r1 + r2, r1 * r2
    if d == 'm':
        return tita(f"The roots of x² − {s}x + k = 0 differ by {abs(r1 - r2)}. Find k." if s >= 0 else f"The roots of x² + {-s}x + k = 0 differ by {abs(r1 - r2)}. Find k.",
                    pr, f"Roots add to {s} and differ by {abs(r1 - r2)}, so they are {max(r1, r2)} and {min(r1, r2)}; k = product = {pr}.", d)
    which = R.choice(['sq', 'cube'])
    eq = f"x² {'−' if s >= 0 else '+'} {abs(s)}x {'+' if pr >= 0 else '−'} {abs(pr)} = 0"
    if which == 'sq':
        return tita(f"If α and β are the roots of {eq}, find α² + β².", s * s - 2 * pr,
                    f"α + β = {s}, αβ = {pr}. α² + β² = (α + β)² − 2αβ = {s * s} − {2 * pr} = {s * s - 2 * pr}.", d)
    return tita(f"If α and β are the roots of {eq}, find α³ + β³.", s ** 3 - 3 * s * pr,
                f"α³ + β³ = (α + β)³ − 3αβ(α + β) = {s ** 3} − {3 * s * pr} = {s ** 3 - 3 * s * pr}.", d)


def t_log(d):
    if d == 'e':
        b, k = R.choice([2, 3, 5, 7, 4]), R.randint(2, 5)
        return tita(f"Find the value of log{sub(b)}({b ** k}).", k, f"{b}^{k} = {b ** k}, so the log is {k}.", d)
    if d == 'm':
        a = R.choice([2, 3])
        k = R.choice([3, 6, 9]) if a == 3 else R.choice([3, 6, 9, 12])
        x = a ** (2 * k // 3)
        return tita(f"If log{sub(a)}x + log{sub(a * a)}x = {k}, find x.", x,
                    f"log{sub(a * a)}x = ½ log{sub(a)}x, so 1.5 log{sub(a)}x = {k} → log{sub(a)}x = {2 * k // 3} → x = {x}.", d)
    while True:
        k, c = R.randint(3, 8), R.randint(1, 30)
        t = 2 ** k
        disc = c * c + 4 * t
        rt = math.isqrt(disc)
        if rt * rt == disc and (c + rt) % 2 == 0:
            x = (c + rt) // 2
            if x - c > 0:
                return tita(f"Solve for x: log₂x + log₂(x − {c}) = {k}.", x,
                            f"x(x − {c}) = 2^{k} = {t}. The positive root that keeps x − {c} > 0 is x = {x}.", d)


def sub(n):
    return str(n).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))


def t_seq(d):
    a, dd = R.randint(-10, 20), R.randint(2, 9)
    if d == 'e':
        n = R.randint(10, 40)
        return tita(f"Find the {ordn(n)} term of the arithmetic progression {a}, {a + dd}, {a + 2 * dd}, …", a + (n - 1) * dd,
                    f"a + (n − 1)d = {a} + {n - 1} × {dd} = {a + (n - 1) * dd}.", d)
    if d == 'm':
        p, q, n = R.randint(2, 6), R.randint(7, 12), R.randint(15, 40)
        S = n * (2 * a + (n - 1) * dd) // 2
        return tita(f"In an arithmetic progression, the {ordn(p)} term is {a + (p - 1) * dd} and the {ordn(q)} term is {a + (q - 1) * dd}. Find the sum of the first {n} terms.",
                    S, f"d = ({a + (q - 1) * dd} − {a + (p - 1) * dd})/{q - p} = {dd}, first term = {a}. S = {n}/2 × (2 × {a} + {n - 1} × {dd}) = {S}.", d)
    k = R.randint(3, 13)
    lo, hi = -(-10 // k) * k, (99 // k) * k
    cnt = (hi - lo) // k + 1
    S = cnt * (lo + hi) // 2
    return tita(f"What is the sum of all two-digit numbers divisible by {k}?", S,
                f"They run from {lo} to {hi}: {cnt} terms, sum = {cnt} × ({lo} + {hi})/2 = {S}.", d)


def t_mod_ineq(d):
    if d in 'em':
        a, b = R.randint(1, 9), R.randint(1, 9)
        c = a + b + R.randint(0, 12)
        cnt = sum(1 for x in range(-100, 101) if abs(x - a) + abs(x + b) <= c)
        return tita(f"How many integers x satisfy |x − {a}| + |x + {b}| ≤ {c}?", cnt,
                    f"Between −{b} and {a} the sum is {a + b}. Outside, it grows by 2 per step. Solving gives x from {min(x for x in range(-100, 101) if abs(x - a) + abs(x + b) <= c)} to {max(x for x in range(-100, 101) if abs(x - a) + abs(x + b) <= c)}: {cnt} integers.", d)
    n = R.randint(3, 15)
    return tita(f"How many ordered pairs of integers (x, y) satisfy |x| + |y| ≤ {n}?", 2 * n * n + 2 * n + 1,
                f"For |x| = k there are 2(n − k) + 1 values of y (doubled for ±x when k > 0). Total = 2n² + 2n + 1 = {2 * n * n + 2 * n + 1}.", d)


def factor(n):
    f, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1; n //= p
        p += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def fstr(f):
    return " × ".join(f"{p}{''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(c)] for c in str(e)) if e > 1 else ''}" for p, e in sorted(f.items()))


def t_div(d):
    while True:
        N = R.choice([2, 4, 8, 16, 3, 9, 27, 6, 12, 18, 36, 72]) * R.choice([1, 5, 25, 7, 35, 11, 49]) * R.choice([1, 3, 2, 13])
        if N < 60 or N > 20000:
            continue
        f = factor(N)
        tot = math.prod(e + 1 for e in f.values())
        if d == 'e':
            return tita(f"How many positive divisors does {N} have?", tot, f"{N} = {fstr(f)}. Divisors = {' × '.join(str(e + 1) for e in f.values())} = {tot}.", d)
        if d == 'm':
            if 2 not in f:
                continue
            ev = f[2] * math.prod(e + 1 for p, e in f.items() if p != 2)
            return tita(f"How many even divisors does {N} have?", ev,
                        f"{N} = {fstr(f)}. An even divisor needs at least one 2: {f[2]} choices for the power of 2, times the rest = {ev}.", d)
        sq = math.prod(e // 2 + 1 for e in f.values())
        if sq < 3:
            continue
        return tita(f"How many divisors of {N} are perfect squares?", sq,
                    f"{N} = {fstr(f)}. Each prime's power must be even: {' × '.join(str(e // 2 + 1) for e in f.values())} = {sq}.", d)


def t_rem(d):
    if d == 'e':
        a, b = R.randint(2, 99), R.randint(20, 999)
        u = pow(a, b, 10)
        return tita(f"What is the unit digit of {a}^{b}?", u, f"Unit digits of powers of {a % 10} repeat in a short cycle; {a}^{b} ends in {u}.", d)
    if d == 'm':
        a, p, b = R.randint(2, 30), R.choice([7, 11, 13, 17]), R.randint(50, 500)
        if a % p == 0:
            return t_rem(d)
        r = pow(a, b, p)
        return tita(f"Find the remainder when {a}^{b} is divided by {p}.", r,
                    f"By Fermat's little theorem, {a}^{p - 1} ≡ 1 (mod {p}). {b} mod {p - 1} = {b % (p - 1)}, so the remainder = {a}^{b % (p - 1)} mod {p} = {r}.", d)
    n, k = R.randint(10, 60), R.choice([7, 9, 11, 12, 13, 15, 24])
    r = sum(math.factorial(i) for i in range(1, n + 1)) % k
    stop = next(i for i in range(1, 30) if math.factorial(i) % k == 0)
    return tita(f"Find the remainder when 1! + 2! + 3! + … + {n}! is divided by {k}.", r,
                f"From {stop}! onwards every term is divisible by {k}, so only 1! to {stop - 1}! matter: their sum leaves remainder {r}.", d)


def t_fact(d):
    n = R.randint(30, 600)
    if d in 'em':
        z, p, t = 0, 5, []
        while p <= n:
            z += n // p; t.append(str(n // p)); p *= 5
        return tita(f"How many zeros are there at the end of {n}! ?", z, f"Count factors of 5: {' + '.join(t)} = {z}.", d)
    q = R.choice([3, 7, 11])
    z, p, t = 0, q, []
    while p <= n:
        z += n // p; t.append(str(n // p)); p *= q
    return tita(f"What is the highest power of {q} that divides {n}! ?", z, f"⌊{n}/{q}⌋ + ⌊{n}/{q}²⌋ + … = {' + '.join(t)} = {z}.", d)


def t_hcf(d):
    if d == 'e':
        h = R.randint(2, 25)
        a, b = R.sample([x for x in range(2, 15)], 2)
        if math.gcd(a, b) != 1:
            return t_hcf(d)
        l = h * a * b
        return mcq(f"The HCF of two numbers is {h} and their LCM is {l}. If one number is {h * a}, what is the other?",
                   str(h * b), [str(h * b + h), str(l // h), str(h * (b - 1)), str(h * a * 2)], f"Product = HCF × LCM = {h * l}; {h * l}/{h * a} = {h * b}.", d)
    if d == 'm':
        ns = sorted(R.sample([4, 5, 6, 8, 9, 10, 12, 15, 16, 18, 20, 24], 3))
        r = R.randint(1, min(ns) - 1)
        L = math.lcm(*ns)
        return tita(f"What is the smallest number greater than {r} that leaves remainder {r} when divided by each of {ns[0]}, {ns[1]} and {ns[2]}?",
                    L + r, f"LCM({ns[0]}, {ns[1]}, {ns[2]}) = {L}; the number is {L} + {r} = {L + r}.", d)
    while True:
        g, r = R.randint(7, 60), R.randint(1, 6)
        ks = sorted(R.sample(range(3, 40), 3))
        xs = [g * k + r for k in ks]
        if r < g and math.gcd(math.gcd(xs[1] - xs[0], xs[2] - xs[1]), xs[2] - xs[0]) == g:
            return tita(f"What is the largest number that divides {xs[0]}, {xs[1]} and {xs[2]} leaving the same remainder in each case?",
                        g, f"It must divide the differences {xs[1] - xs[0]}, {xs[2] - xs[1]} and {xs[2] - xs[0]}; their HCF is {g}.", d)


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]


def t_tri(d):
    a, b, c = R.choice(TRIPLES)
    k = R.randint(1, 5)
    a, b, c = a * k, b * k, c * k
    if d == 'e':
        return tita(f"A right-angled triangle has legs {a} cm and {b} cm. What is the length of its hypotenuse in cm?", c,
                    f"√({a}² + {b}²) = √{a * a + b * b} = {c}.", d)
    if d == 'm':
        return tita(f"A right-angled triangle has legs {a} cm and {b} cm. What is the radius of its inscribed circle in cm?", Fr(a + b - c, 2),
                    f"Hypotenuse = {c}. For a right triangle, r = (a + b − c)/2 = ({a} + {b} − {c})/2 = {num(Fr(a + b - c, 2))}.", d) \
            if (a + b - c) % 2 == 0 else t_tri(d)
    h = Fr(a * b, c)
    return mcq(f"In a right-angled triangle with legs {a} cm and {b} cm, what is the length of the altitude drawn to the hypotenuse?",
               num(h) + " cm", [num(h + 1) + " cm", num(Fr(c, 2)) + " cm", num(h - Fr(1, 2)) + " cm", num(Fr(a + b, 2)) + " cm"],
               f"Area = ½ × {a} × {b} = {a * b // 2 if a * b % 2 == 0 else num(Fr(a * b, 2))}. Hypotenuse = {c}. Altitude = 2 × area/hypotenuse = {a * b}/{c} = {num(h)} cm.", d)


HERON = [(13, 14, 15), (5, 5, 6), (5, 5, 8), (10, 13, 13), (9, 10, 17), (11, 13, 20), (13, 20, 21), (7, 15, 20)]


def t_heron(d):
    a, b, c = R.choice(HERON)
    k = R.randint(1, 4)
    a, b, c = a * k, b * k, c * k
    s = Fr(a + b + c, 2)
    K = math.isqrt(int(s * (s - a) * (s - b) * (s - c)))
    assert K * K == s * (s - a) * (s - b) * (s - c)
    if d in 'em':
        return tita(f"Find the area, in cm², of a triangle with sides {a} cm, {b} cm and {c} cm.", K,
                    f"s = {num(s)}. Area = √(s(s − a)(s − b)(s − c)) = √({num(s)} × {num(s - a)} × {num(s - b)} × {num(s - c)}) = {K}.", d)
    Rr = Fr(a * b * c, 4 * K)
    return mcq(f"A triangle has sides {a} cm, {b} cm and {c} cm. What is the radius of its circumcircle?",
               num(round(float(Rr), 2)) + " cm", [num(round(float(Rr) + 1.25, 2)) + " cm", num(Fr(max(a, b, c), 2)) + " cm", num(round(float(Rr) - 0.75, 2)) + " cm", num(round(float(Rr) * 1.5, 2)) + " cm"],
               f"Area = {K} (Heron). R = abc/(4 × area) = {a * b * c}/{4 * K} ≈ {num(round(float(Rr), 2))} cm.", d)


def t_chord(d):
    a, b, c = R.choice(TRIPLES)
    k = R.randint(1, 4)
    a, b, c = a * k, b * k, c * k
    if d == 'e':
        return tita(f"A circle has radius {c} cm. A chord is {a} cm from the centre. What is the length of the chord in cm?", 2 * b,
                    f"Half-chord = √({c}² − {a}²) = {b}, so the chord = {2 * b}.", d)
    return tita(f"A chord of length {2 * b} cm is drawn in a circle of radius {c} cm. How far, in cm, is the chord from the centre?", a,
                f"Distance = √({c}² − {b}²) = √{c * c - b * b} = {a}.", d)


def t_coord(d):
    if d == 'e':
        a, b, c = R.choice(TRIPLES[:4])
        x, y = R.randint(-8, 8), R.randint(-8, 8)
        sx, sy = R.choice([1, -1]), R.choice([1, -1])
        return tita(f"What is the distance between the points ({x}, {y}) and ({x + sx * a}, {y + sy * b})?", c,
                    f"√({a}² + {b}²) = {c}.", d)
    if d == 'm':
        m, n = R.randint(1, 4), R.randint(1, 4)
        x1, x2 = R.randint(-10, 10), R.randint(-10, 10)
        y1, y2 = R.randint(-10, 10), R.randint(-10, 10)
        px, py = Fr(m * x2 + n * x1, m + n), Fr(m * y2 + n * y1, m + n)
        if px.denominator != 1 or py.denominator != 1 or (x1, y1) == (x2, y2):
            return t_coord(d)
        return tita(f"Point P divides the segment joining A({x1}, {y1}) and B({x2}, {y2}) internally in the ratio {m} : {n}. What is the sum of P's coordinates?",
                    px + py, f"P = (({m}×{x2} + {n}×{x1})/{m + n}, ({m}×{y2} + {n}×{y1})/{m + n}) = ({px}, {py}); sum = {px + py}.", d)
    pts = [(R.randint(-8, 8), R.randint(-8, 8)) for _ in range(3)]
    A2 = abs(pts[0][0] * (pts[1][1] - pts[2][1]) + pts[1][0] * (pts[2][1] - pts[0][1]) + pts[2][0] * (pts[0][1] - pts[1][1]))
    if A2 == 0 or A2 % 2:
        return t_coord(d)
    return tita(f"Find the area of the triangle with vertices ({pts[0][0]}, {pts[0][1]}), ({pts[1][0]}, {pts[1][1]}) and ({pts[2][0]}, {pts[2][1]}).",
                A2 // 2, f"Using the shoelace formula, area = ½ |x₁(y₂ − y₃) + x₂(y₃ − y₁) + x₃(y₁ − y₂)| = ½ × {A2} = {A2 // 2}.", d)


WORDS = ["LEVEL", "BANANA", "APPLE", "LETTER", "SUCCESS", "BALLOON", "PEPPER", "CANADA", "KOLKATA", "MARKET", "TRADER", "EQUITY",
         "CAPITAL", "FINANCE", "ORANGE", "GARDEN", "MANAGER", "STRATEGY", "INDIA", "MUMBAI", "DELHI", "PUNE", "NAGPUR", "BHOPAL",
         "ANALYST", "BALANCE", "DIVIDEND", "BUDGET", "PROFIT", "RUPEE", "SAVINGS", "CORNER", "WINDOW", "PENCIL", "MONSOON", "TEACHER"]


def arr(word):
    c = {}
    for ch in word:
        c[ch] = c.get(ch, 0) + 1
    return math.factorial(len(word)) // math.prod(math.factorial(v) for v in c.values()), c


def t_perm(d):
    w = R.choice(WORDS)
    n, c = arr(w)
    reps = {k: v for k, v in c.items() if v > 1}
    if d == 'e' and not reps and len(w) <= 6:
        return tita(f"In how many ways can the letters of the word {w} be arranged?", n, f"All {len(w)} letters are different: {len(w)}! = {n}.", d)
    if d == 'e':
        return t_perm(d)
    if d == 'm':
        if not reps:
            return t_perm(d)
        den = " × ".join(f"{v}!" for v in reps.values())
        return mcq(f"In how many distinct ways can the letters of the word {w} be arranged?", str(n),
                   [str(math.factorial(len(w))), str(n * 2), str(n // 2) if n % 2 == 0 else str(n + 10), str(n * len(reps) + 1)],
                   f"{len(w)}!/({den}) = {math.factorial(len(w))}/{math.prod(math.factorial(v) for v in reps.values())} = {n}.", d)
    vow = ''.join(ch for ch in w if ch in 'AEIOU')
    con = ''.join(ch for ch in w if ch not in 'AEIOU')
    if len(vow) < 2 or not con:
        return t_perm(d)
    nb, _ = arr(con + '#')
    nv, _ = arr(vow)
    return tita(f"In how many arrangements of the letters of {w} do all the vowels come together?", nb * nv,
                f"Treat the vowels {'/'.join(vow)} as one block: arrange {len(con)} consonants + 1 block = {nb} ways (allowing for repeats). The vowels inside the block: {nv} ways. Total = {nb * nv}.", d)


def t_prob(d):
    if d == 'e':
        s = R.randint(3, 11)
        k = sum(1 for i in range(1, 7) for j in range(1, 7) if i + j == s)
        f = Fr(k, 36)
        return mcq(f"Two fair dice are thrown. What is the probability that the sum is {s}?", frs(f),
                   [frs(Fr(k + 1, 36)), frs(Fr(max(1, k - 1), 36)) if k > 1 else "1/18", frs(Fr(1, 6)) if f != Fr(1, 6) else "1/9", frs(Fr(k, 12)) if Fr(k, 12) != f else "2/9"],
                   f"{k} of the 36 equally likely outcomes give {s}: probability = {frs(f)}.", d)
    if d == 'm':
        r, b = R.randint(3, 9), R.randint(2, 9)
        f = Fr(r * (r - 1), (r + b) * (r + b - 1))
        return mcq(f"A bag has {r} red and {b} blue balls. Two balls are drawn at random without replacement. What is the probability that both are red?",
                   frs(f), [frs(Fr(r * r, (r + b) ** 2)), frs(Fr(r, r + b)), frs(Fr(r - 1, r + b)), frs(f + Fr(1, 10))],
                   f"({r}/{r + b}) × ({r - 1}/{r + b - 1}) = {frs(f)}.", d)
    n = R.randint(2, 4)
    f = 1 - Fr(5, 6) ** n
    return mcq(f"A fair die is thrown {n} times. What is the probability of getting at least one six?", frs(f),
               [frs(Fr(n, 6)), frs(Fr(5, 6) ** n), frs(Fr(1, 6) ** n), frs(f - Fr(1, 36))],
               f"P(no six) = (5/6)^{n} = {frs(Fr(5, 6) ** n)}, so P(at least one) = {frs(f)}.", d)


def t_comb(d):
    if d == 'e':
        n = R.randint(6, 40)
        return tita(f"At a meeting, each of {n} people shakes hands once with every other person. How many handshakes are there?",
                    n * (n - 1) // 2, f"C({n}, 2) = {n} × {n - 1}/2 = {n * (n - 1) // 2}.", d)
    m, w = R.randint(4, 9), R.randint(3, 7)
    k = R.randint(3, 5)
    if d == 'm':
        j = R.randint(1, min(k - 1, w))
        v = math.comb(w, j) * math.comb(m, k - j)
        return tita(f"A committee of {k} is chosen from {m} men and {w} women. In how many ways can it have exactly {j} women?",
                    v, f"C({w}, {j}) × C({m}, {k - j}) = {math.comb(w, j)} × {math.comb(m, k - j)} = {v}.", d)
    v = math.comb(m + w, k) - math.comb(m, k)
    return tita(f"A committee of {k} is chosen from {m} men and {w} women. In how many ways can it include at least one woman?",
                v, f"All committees C({m + w}, {k}) = {math.comb(m + w, k)} minus all-men C({m}, {k}) = {math.comb(m, k)} gives {v}.", d)


def t_tsd(d):
    while True:
        if d == 'e':
            a, b = R.sample(range(10, 91, 5), 2)
            v = Fr(2 * a * b, a + b)
            if v.denominator == 1:
                return tita(f"A car goes from P to Q at {a} km/h and returns at {b} km/h. What is its average speed for the round trip, in km/h?",
                            v, f"Equal distances: average = 2ab/(a + b) = 2 × {a} × {b}/{a + b} = {v}.", d)
        elif d == 'm':
            a, b, c = R.sample(range(10, 91, 5), 3)
            v = Fr(3, Fr(1, a) + Fr(1, b) + Fr(1, c))
            if v.denominator == 1:
                return tita(f"A cyclist covers three equal stretches of road at {a}, {b} and {c} km/h. What is the average speed for the whole journey, in km/h?",
                            v, f"Average = 3/(1/{a} + 1/{b} + 1/{c}) = {v}.", d)
        else:
            v1 = R.randint(3, 10); v2 = v1 + R.randint(1, 4)
            t1, t2 = R.choice(range(5, 31, 5)), R.choice(range(5, 31, 5))
            D = Fr(t1 + t2, 60) * v1 * v2 / (v2 - v1)
            if D.denominator == 1 and D <= 60:
                return tita(f"Walking at {v1} km/h, a man reaches the station {t1} minutes late. Walking at {v2} km/h, he is {t2} minutes early. How far is the station, in km?",
                            D, f"D/{v1} − D/{v2} = ({t1} + {t2})/60 h. So D = {num(Fr(t1 + t2, 60))} × {v1} × {v2}/{v2 - v1} = {D} km.", d)


def t_pl(d):
    if d == 'e':
        cp = R.choice(range(100, 2001, 20))
        p = R.choice([5, 10, 12, 15, 20, 25, 30, 40])
        sp = Fr(cp * (100 + p), 100)
        if sp.denominator != 1:
            return t_pl(d)
        return mcq(f"An item bought for ₹{cp} is sold for ₹{sp}. What is the profit percentage?", f"{p}%",
                   [f"{p + 5}%", f"{p - 2}%", pct(Fr(sp - cp, sp) * 100), f"{p * 2}%"], f"Profit = {sp - cp}; {sp - cp}/{cp} × 100 = {p}%.", d)
    if d == 'm':
        x = R.choice([5, 10, 12, 15, 20, 25, 30])
        return mcq(f"Two items are sold at the same price. One is sold at a {x}% profit and the other at a {x}% loss. What is the overall result?",
                   f"Loss of {pct(Fr(x * x, 100))}", ["No profit, no loss", f"Profit of {pct(Fr(x * x, 100))}", f"Loss of {x}%", f"Loss of {pct(Fr(x, 2))}"],
                   f"Same selling price, equal % gain and loss always gives a loss of x²/100 = {pct(Fr(x * x, 100))}.", d)
    g = R.choice([800, 850, 875, 900, 920, 950, 960, 750])
    r = Fr(1000 - g, g) * 100
    return mcq(f"A dishonest dealer claims to sell at cost price but uses a weight of {g} g instead of 1 kg. What is his profit percentage?",
               pct(r), [pct(Fr(1000 - g, 10)), pct(r + 2), pct(Fr(1000 - g, 1000) * 100 + 1), pct(r - 1.5)],
               f"He gives {g} g for the price of 1000 g. Profit = {1000 - g}/{g} × 100 = {pct(r)}.", d)


def t_part(d):
    while True:
        a, b = R.choice(range(10, 101, 5)) * 1000, R.choice(range(10, 101, 5)) * 1000
        m = R.randint(3, 12) if d != 'e' else 12
        P = R.choice(range(10, 201, 2)) * 1000
        share = Fr(P * a * 12, a * 12 + b * m)
        if share.denominator == 1:
            tail = f" and B joins after {12 - m} months" if m < 12 else ""
            return tita(f"A invests ₹{a} and B invests ₹{b} in a business{tail}. At the end of the year, the profit is ₹{P}. What is A's share in rupees?",
                        share, f"Profit is split in the ratio {a} × 12 : {b} × {m} = {a * 12 // math.gcd(a * 12, b * m)} : {b * m // math.gcd(a * 12, b * m)}. A gets ₹{share}.", d)


def t_clock(d):
    h, m = R.randint(1, 12), R.choice(range(0, 60, 5 if d == 'e' else 1))
    ang = abs(30 * (h % 12) - Fr(11, 2) * m)
    if ang > 180:
        ang = 360 - ang
    return mcq(f"What is the smaller angle between the hour and minute hands of a clock at {h}:{m:02d}?", f"{num(ang)}°",
               [f"{num(ang + 5)}°", f"{num(abs(30 * h - 6 * m) % 360 if abs(30 * h - 6 * m) % 360 != ang else ang + 10)}°", f"{num(abs(ang - 2.5))}°", f"{num(ang + 7.5)}°"],
               f"Angle = |30H − 5.5M| = |{30 * (h % 12)} − {num(Fr(11, 2) * m)}| = {num(abs(30 * (h % 12) - Fr(11, 2) * m))}°, smaller angle {num(ang)}°.", d)


QA_T = [t_discount, t_expense, t_interest, t_work, t_train, t_boat, t_mix, t_age, t_avg, t_alg, t_log, t_seq, t_mod_ineq, t_div,
        t_rem, t_fact, t_hcf, t_tri, t_heron, t_chord, t_coord, t_perm, t_prob, t_comb, t_tsd, t_pl, t_part, t_clock]


def gen_qa(per=7):
    out, seen = [], set()
    for t in QA_T:
        for d in LV:
            made, tries = 0, 0
            while made < per and tries < 200:
                tries += 1
                q = t(d)
                if q['q'] in seen:
                    continue
                seen.add(q['q']); out.append(q); made += 1
    return out


# ---------------------------------------------------------------- DILR generators
NAMES = list("ABCDEFGHJKLMNPQRSTUVW")


def seating(d, ranking=False):
    n = {'e': 5, 'm': 6, 'h': 7}[d]
    while True:
        ppl = sorted(R.sample(NAMES, n))
        sol = ppl[:]; R.shuffle(sol)
        pos = {p: i + 1 for i, p in enumerate(sol)}
        allp = list(permutations(ppl))

        def mk():
            x, y = R.sample(ppl, 2)
            px, py = pos[x], pos[y]
            kinds = ['end', 'notend', 'imm', 'between', 'left', 'notadj'] + (['seat'] if d == 'e' else [])
            k = R.choice(kinds)
            if k == 'end' and px in (1, n):
                return (lambda P, x=x: P[x] in (1, n)), (f"{x} is ranked either first or last." if ranking else f"{x} sits at one of the ends.")
            if k == 'notend' and px not in (1, n):
                return (lambda P, x=x: P[x] not in (1, n)), (f"{x} is ranked neither first nor last." if ranking else f"{x} does not sit at either end.")
            if k == 'imm' and px == py + 1:
                return (lambda P, x=x, y=y: P[x] == P[y] + 1), (f"{x} is ranked immediately below {y}." if ranking else f"{x} sits immediately to the right of {y}.")
            if k == 'between' and abs(px - py) > 1:
                g = abs(px - py) - 1
                return (lambda P, x=x, y=y, g=g: abs(P[x] - P[y]) - 1 == g), (f"Exactly {g} student{'s are' if g > 1 else ' is'} ranked between {x} and {y}." if ranking else f"Exactly {g} {'people sit' if g > 1 else 'person sits'} between {x} and {y}.")
            if k == 'between' and abs(px - py) == 1:
                return (lambda P, x=x, y=y: abs(P[x] - P[y]) == 1), (f"{x} and {y} have consecutive ranks." if ranking else f"{x} and {y} sit next to each other.")
            if k == 'left' and px < py:
                return (lambda P, x=x, y=y: P[x] < P[y]), (f"{x} is ranked higher than {y}." if ranking else f"{x} sits somewhere to the left of {y}.")
            if k == 'notadj' and abs(px - py) > 1:
                return (lambda P, x=x, y=y: abs(P[x] - P[y]) > 1), (f"{x} and {y} do not have consecutive ranks." if ranking else f"{x} does not sit next to {y}.")
            if k == 'seat':
                return (lambda P, x=x, v=px: P[x] == v), (f"{x} is ranked {ordn(px)}." if ranking else f"{x} sits in seat {px}.")
            return None

        clues, cand = [], [dict(zip(p, range(1, n + 1))) for p in allp]
        cand = [{v: k for v, k in c.items()} for c in cand]
        # cand maps person -> seat; build from permutations of seats
        cand = []
        for p in allp:
            cand.append({name: i + 1 for i, name in enumerate(p)})
        tries = 0
        while len(cand) > 1 and tries < 400:
            tries += 1
            c = mk()
            if not c:
                continue
            f, txt = c
            nc = [P for P in cand if f(P)]
            if len(nc) < len(cand) and txt not in [t for _, t in clues]:
                cand = nc; clues.append((f, txt))
        if len(cand) != 1 or len(clues) > n + 3:
            continue
        # prune redundant clues (harder puzzles, fewer words)
        for i in range(len(clues) - 1, -1, -1):
            rest = clues[:i] + clues[i + 1:]
            left = [p for p in allp if all(f({nm: j + 1 for j, nm in enumerate(p)}) for f, _ in rest)]
            if len(left) == 1:
                clues = rest
        if d != 'e' and len(clues) < n - 1:
            pass
        if not (n - 2 <= len(clues) <= n + 2):
            continue
        R.shuffle(clues)
        break
    order = sorted(ppl, key=lambda p: pos[p])
    noun = "students" if ranking else "people"
    head = (f"{n} students — {', '.join(ppl)} — got different ranks from 1 (best) to {n} in a test. No two share a rank.\n" if ranking else
            f"{n} people — {', '.join(ppl)} — sit in a row in seats 1 to {n} (left to right), all facing north.\n")
    ctx = head + "\n".join(f"{i + 1}. {t}" for i, (_, t) in enumerate(clues))
    final = ", ".join(f"{p}{'' if ranking else ''}({pos[p]})" for p in order)
    sol_txt = f"Unique arrangement — {'rank' if ranking else 'seat'} order 1 to {n}: {' '.join(order)}."
    qs = []
    k = R.randint(2, n - 1)
    who = order[k - 1]
    qs.append(mcq(f"Who {'is ranked ' + ordn(k) if ranking else 'sits in seat ' + str(k)}?", who, [p for p in R.sample(ppl, n) if p != who], sol_txt, d))
    x, y = R.sample(ppl, 2)
    qs.append(tita(f"How many {noun} {'are ranked' if ranking else 'sit'} between {x} and {y}?", abs(pos[x] - pos[y]) - 1, sol_txt, d))
    x = R.choice([p for p in ppl if pos[p] < n])
    nxt = order[pos[x]]
    qs.append(mcq(f"Who is {'ranked immediately below' if ranking else 'immediately to the right of'} {x}?", nxt, [p for p in R.sample(ppl, n) if p not in (nxt, x)], sol_txt, d))
    ends = f"{order[0]} and {order[-1]}"
    others = [f"{a} and {b}" for a, b in [R.sample(ppl, 2) for _ in range(12)] if {a, b} != {order[0], order[-1]}]
    qs.append(mcq(f"Which two {noun} {'have the first and last ranks' if ranking else 'sit at the two ends'}?", ends, others, sol_txt, d))
    if d != 'e':
        x = R.choice(ppl)
        qs.append(tita(f"What is {x}'s {'rank' if ranking else 'seat number'}?", pos[x], sol_txt, d))
    return {"ctx": ctx, "d": d, "qs": qs}


def ordn(k):
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


THEMES = [
    ("phone", "bought a phone at a different price", "paid", "₹{}000", [10, 15, 20, 25, 30, 35], "lives in a different city", ["Delhi", "Mumbai", "Pune", "Jaipur", "Kolkata", "Chennai"], "from"),
    ("score", "scored a different number of marks out of 100 in a mock test", "scored", "{}", [55, 60, 65, 70, 75, 80], "prepares at a different institute", ["Alpha", "Beta", "Gamma", "Delta", "Sigma", "Omega"], "from"),
    ("salary", "earns a different monthly salary", "earns", "₹{}000", [40, 45, 50, 55, 60, 65], "works in a different department", ["Finance", "Sales", "HR", "Legal", "Tech", "Ops"], "in"),
]


def matching(d):
    n = 4 if d == 'e' else 5
    th = R.choice(THEMES)
    _, verb_long, verb, fmt, vals, cat_long, cats_all, prep = th
    while True:
        ppl = sorted(R.sample(list("PQRSTUVWXY"), n))
        vals_n = sorted(R.sample(vals, n)) if d == 'e' else vals[:n]
        cats = R.sample(cats_all, n)
        v = dict(zip(ppl, R.sample(vals_n, n)))
        c = dict(zip(ppl, R.sample(cats, n)))
        byc = {c[p]: p for p in ppl}
        step = vals_n[1] - vals_n[0]
        V = lambda x: fmt.format(x)
        cand = [(dict(zip(ppl, pv)), dict(zip(ppl, pc))) for pv in permutations(vals_n) for pc in permutations(cats)]

        def mk():
            k = R.choice(['catmax', 'catmin', 'pmin', 'pmax', 'diff', 'gt', 'notcat', 'catgt'] + (['iscat'] if d == 'e' else []))
            x, y = R.sample(ppl, 2)
            A, B = R.sample(cats, 2)
            hi = max(vals_n); lo = min(vals_n)
            if k == 'catmax' and v[byc[A]] == hi:
                return (lambda P, C, A=A: P[[p for p in ppl if C[p] == A][0]] == hi), f"The person {prep} {A} {verb} the most."
            if k == 'catmin' and v[byc[A]] == lo:
                return (lambda P, C, A=A: P[[p for p in ppl if C[p] == A][0]] == lo), f"The person {prep} {A} {verb} the least."
            if k == 'pmin' and v[x] == lo:
                return (lambda P, C, x=x: P[x] == lo), f"{x} {verb} less than everyone else."
            if k == 'pmax' and v[x] == hi:
                return (lambda P, C, x=x: P[x] == hi), f"{x} {verb} more than everyone else."
            if k == 'diff' and v[byc[A]] > v[byc[B]]:
                g = v[byc[A]] - v[byc[B]]
                gs = fmt.format(g)
                return (lambda P, C, A=A, B=B, g=g: P[[p for p in ppl if C[p] == A][0]] - P[[p for p in ppl if C[p] == B][0]] == g), \
                    f"The person {prep} {A} {verb} {gs} more than the person {prep} {B}."
            if k == 'gt' and v[x] > v[y]:
                return (lambda P, C, x=x, y=y: P[x] > P[y]), f"{x} {verb} more than {y}."
            if k == 'notcat' and c[x] != A:
                return (lambda P, C, x=x, A=A: C[x] != A), f"{x} is not {prep} {A}."
            if k == 'catgt' and v[byc[A]] > v[byc[B]]:
                return (lambda P, C, A=A, B=B: P[[p for p in ppl if C[p] == A][0]] > P[[p for p in ppl if C[p] == B][0]]), \
                    f"The person {prep} {A} {verb} more than the person {prep} {B}."
            if k == 'iscat':
                return (lambda P, C, x=x, a=c[x]: C[x] == a), f"{x} is {prep} {c[x]}."
            return None

        clues, tries = [], 0
        while len(cand) > 1 and tries < 600:
            tries += 1
            m = mk()
            if not m:
                continue
            f, t = m
            nc = [pc for pc in cand if f(*pc)]
            if len(nc) < len(cand) and t not in [tt for _, tt in clues]:
                cand = nc; clues.append((f, t))
        if len(cand) != 1:
            continue
        full = [(dict(zip(ppl, pv)), dict(zip(ppl, pc))) for pv in permutations(vals_n) for pc in permutations(cats)]
        for i in range(len(clues) - 1, -1, -1):
            rest = clues[:i] + clues[i + 1:]
            if sum(1 for pc in full if all(f(*pc) for f, _ in rest)) == 1:
                clues = rest
        if len(clues) <= 2 * n + 1:
            break
    R.shuffle(clues)
    amounts = ", ".join(V(x) for x in vals_n)
    ctx = (f"{n} friends — {', '.join(ppl)} — each {verb_long} ({amounts}), and each {cat_long} ({', '.join(cats)}).\n" +
           "\n".join(f"{i + 1}. {t}" for i, (_, t) in enumerate(clues)))
    order = sorted(ppl, key=lambda p: v[p])
    sol = "Unique solution: " + "; ".join(f"{p} — {V(v[p])}, {c[p]}" for p in order) + "."
    num_only = lambda x: x  # values are in the unit shown in the question
    unit = " (in thousand rupees)" if "₹" in fmt else ""
    qs = []
    A = R.choice(cats)
    qs.append(mcq(f"Who is {prep} {A}?", byc[A], [p for p in R.sample(ppl, n) if p != byc[A]], sol, d))
    x = R.choice(ppl)
    qs.append(tita(f"How much did {x} {'pay' if verb == 'paid' else 'score' if verb == 'scored' else 'earn'}{unit}?", v[x], sol, d))
    y = R.choice([p for p in ppl if p != byc[A]])
    qs.append(mcq(f"{y} is {prep} which {'city' if prep == 'from' and th[0] == 'phone' else 'institute' if th[0] == 'score' else 'department'}?", c[y], [k for k in R.sample(cats, n) if k != c[y]], sol, d))
    hi, lo = byc[c[order[-1]]], byc[c[order[0]]]
    qs.append(tita(f"What is the difference between the highest and lowest amounts{unit}?", v[hi] - v[lo], sol, d))
    if d != 'e':
        a, b = R.sample(ppl, 2)
        qs.append(tita(f"What is the total for {a} and {b} together{unit}?", v[a] + v[b], sol, d))
    return {"ctx": ctx, "d": d, "qs": qs}


SPORTS = [("cricket", "football", "hockey"), ("Hindi", "English", "Tamil"), ("Economic Times", "Mint", "Business Standard"), ("Python", "Excel", "SQL"), ("Netflix", "Prime Video", "Hotstar")]


def venn(d):
    a, b, c = R.choice(SPORTS)
    verbs = {"cricket": "play", "Hindi": "speak", "Economic Times": "read", "Python": "know", "Netflix": "subscribe to"}
    vb = verbs[a]
    while True:
        r = {k: R.randint(3, 40) for k in ['a', 'b', 'c', 'ab', 'bc', 'ac']}
        r['abc'] = R.randint(2, 15)
        none = R.randint(0, 20)
        A = r['a'] + r['ab'] + r['ac'] + r['abc']
        B = r['b'] + r['ab'] + r['bc'] + r['abc']
        C = r['c'] + r['bc'] + r['ac'] + r['abc']
        U = sum(r.values())
        N = U + none
        AB, BC, AC = r['ab'] + r['abc'], r['bc'] + r['abc'], r['ac'] + r['abc']
        E1, E2 = r['a'] + r['b'] + r['c'], r['ab'] + r['bc'] + r['ac']
        break
    if d == 'h':
        ctx = (f"In a group of {N} people:\n• {A} {vb} {a}, {B} {vb} {b}, {C} {vb} {c}\n• {U} {vb} at least one of the three\n• {r['abc']} {vb} all three")
        sol = f"Total of the three counts = {A + B + C} = (exactly one) + 2 × (exactly two) + 3 × (all three). With {U} in at least one: exactly two = {A + B + C} − {U} − 2 × {r['abc']} = {E2}; exactly one = {U} − {E2} − {r['abc']} = {E1}."
        qs = [tita("How many people belong to exactly two of the three groups?", E2, sol, d),
              tita("How many people belong to exactly one of the three groups?", E1, sol, d),
              tita(f"How many people {vb} none of the three?", none, f"{N} − {U} = {none}.", d),
              mcq(f"Which of these can be found from the given data alone?", f"The number who {vb} exactly two", [f"The number who {vb} only {a}", f"The number who {vb} {a} and {b} but not {c}", f"The number who {vb} only {c}", f"The number who {vb} {b} and {c}"],
                  "The data fixes only the totals of 'exactly one' and 'exactly two', not how they split among the three.", d)]
        return {"ctx": ctx, "d": d, "qs": qs}
    ctx = (f"In a group of {N} people:\n• {A} {vb} {a}, {B} {vb} {b}, {C} {vb} {c}\n• {AB} {vb} both {a} and {b}\n• {BC} {vb} both {b} and {c}\n• {AC} {vb} both {a} and {c}\n• {r['abc']} {vb} all three")
    sol = f"At least one = {A} + {B} + {C} − {AB} − {BC} − {AC} + {r['abc']} = {U}. Only {a} = {r['a']}, only {b} = {r['b']}, only {c} = {r['c']}; exactly two = {E2}."
    qs = [tita(f"How many people {vb} none of the three?", none, sol + f" None = {N} − {U} = {none}.", d),
          tita(f"How many people {vb} only {a}?", r['a'], f"{A} − {AB} − {AC} + {r['abc']} = {r['a']}.", d),
          mcq("How many people belong to exactly two of the three groups?", str(E2), near(E2) + [str(E2 + r['abc'])], f"({AB} − {r['abc']}) + ({BC} − {r['abc']}) + ({AC} − {r['abc']}) = {E2}.", d),
          tita(f"How many people {vb} {b} but not {a}?", B - AB, f"{B} − {AB} = {B - AB}.", d)]
    if d == 'm':
        qs.append(mcq("How many people belong to exactly one group?", str(E1), near(E1) + [str(U - r['abc'])], sol + f" Exactly one = {E1}.", d))
    return {"ctx": ctx, "d": d, "qs": qs}


ITEMS = [("Product", ["Alpha", "Beta", "Gamma", "Delta", "Omega"], "units sold"), ("Store", ["Noida", "Gurugram", "Saket", "Dwarka", "Rohini"], "sales (₹ lakh)"),
         ("Plant", ["P1", "P2", "P3", "P4", "P5"], "output (tonnes)")]


def table(d):
    rows_n, cols_n = {'e': (3, 3), 'm': (4, 3), 'h': (5, 4)}[d]
    kind, names, unit = R.choice(ITEMS)
    names = names[:rows_n]
    per = ["Q1", "Q2", "Q3", "Q4"][:cols_n] if R.random() < .5 else ["2023", "2024", "2025", "2026"][:cols_n]
    while True:
        data = {}
        for n in names:
            row = [R.randint(8, 40) * 5]
            for _ in per[1:]:
                row.append(max(10, round(row[-1] * R.uniform(0.75, 1.4) / 5) * 5))
            data[n] = row
        gr = {n: Fr(data[n][-1] - data[n][0], data[n][0]) for n in names}
        best = max(gr.values())
        if list(gr.values()).count(best) == 1 and sorted(gr.values())[-2] < best - Fr(1, 20):
            break
    w = max(len(x) for x in names) + 2
    ctx = f"{unit.capitalize()} by {kind.lower()}:\n\n" + f"{kind:<{w}}" + "".join(f"{p:>7}" for p in per) + "\n" + \
          "\n".join(f"{n:<{w}}" + "".join(f"{x:>7}" for x in data[n]) for n in names)
    qs = []
    top = max(names, key=lambda n: gr[n])
    qs.append(mcq(f"Which {kind.lower()} had the highest percentage growth from {per[0]} to {per[-1]}?", top, [n for n in names if n != top] + ["None of these"],
                  "Growth: " + ", ".join(f"{n} {pct(gr[n] * 100)}" for n in names) + ".", d))
    j = R.randrange(cols_n)
    tot = sum(data[n][j] for n in names)
    qs.append(tita(f"What is the total for {per[j]}?", tot, " + ".join(str(data[n][j]) for n in names) + f" = {tot}.", d))
    inc = [n for n in names if all(data[n][i] < data[n][i + 1] for i in range(cols_n - 1))]
    qs.append(tita(f"For how many {kind.lower()}s did the figure rise in every period?", len(inc), f"Rising every period: {', '.join(inc) if inc else 'none'}.", d))
    i = R.choice(names)
    last = sum(data[n][-1] for n in names)
    sh = Fr(data[i][-1], last) * 100
    qs.append(mcq(f"{i}'s share of the {per[-1]} total is closest to:", pct(round(float(sh), 1)),
                  [pct(round(float(sh) + 3.1, 1)), pct(round(float(sh) - 2.6, 1)), pct(round(float(sh) + 6.4, 1)), pct(round(float(sh) * 1.4, 1))],
                  f"{per[-1]} total = {last}. {data[i][-1]}/{last} ≈ {pct(round(float(sh), 1))}.", d))
    if d == 'h':
        t0 = sum(data[n][0] for n in names)
        f = Fr(last, t0)
        qs.append(mcq(f"What is the ratio of the {per[-1]} total to the {per[0]} total?", f"{f.numerator} : {f.denominator}",
                      [f"{f.denominator} : {f.numerator}", f"{f.numerator + 1} : {f.denominator}", f"{f.numerator} : {f.denominator + 1}", "1 : 1"],
                      f"{last} : {t0} = {f.numerator} : {f.denominator}.", d))
    elif d == 'm':
        j = R.randrange(cols_n)
        col = [data[n][j] for n in names]
        qs.append(tita(f"In {per[j]}, what is the difference between the highest and lowest figures?", max(col) - min(col), f"{max(col)} − {min(col)} = {max(col) - min(col)}.", d))
    return {"ctx": ctx, "d": d, "qs": qs}


def gen_dilr():
    sets = []
    plan = [(seating, False, {'e': 8, 'm': 9, 'h': 9}), (seating, True, {'e': 5, 'm': 5, 'h': 5}), (matching, None, {'e': 6, 'm': 6, 'h': 6}),
            (venn, None, {'e': 6, 'm': 6, 'h': 5}), (table, None, {'e': 6, 'm': 6, 'h': 6})]
    seen = set()
    for fn, flag, counts in plan:
        for d, k in counts.items():
            made = 0
            while made < k:
                s = fn(d, flag) if flag is not None else fn(d)
                if s['ctx'] in seen:
                    continue
                seen.add(s['ctx']); sets.append(s); made += 1
    return sets


# ---------------------------------------------------------------- self-checks
def check(qs):
    for q in qs:
        assert q['q'] and q['e'] and q['d'] in LV
        if q.get('type') == 'tita':
            assert q['a'].lstrip('-').isdigit(), q
        else:
            assert len(q['o']) == 4 and len(set(q['o'])) == 4 and 0 <= q['a'] < 4, q


if __name__ == "__main__":
    qa = gen_qa(7)
    dl = gen_dilr()
    check(qa)
    for s in dl:
        check(s['qs'])
    nd = sum(len(s['qs']) for s in dl)
    print(f"QA {len(qa)}  DILR sets {len(dl)} / questions {nd}  total {len(qa) + nd}")
    for lv in LV:
        print(lv, sum(q['d'] == lv for q in qa), sum(len(s['qs']) for s in dl if s['d'] == lv))
    with open("bank.js", "w") as f:
        f.write("// Generated by tools/gen.py — do not edit by hand.\nconst GEN = " + json.dumps({"QA": qa, "DILR": dl}, ensure_ascii=False, separators=(',', ':')) + ";\n")
