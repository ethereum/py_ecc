from py_ecc.fields import (
    optimized_bn128_FQ as FQ,
    optimized_bn128_FQ2 as FQ2,
    optimized_bn128_FQ12 as FQ12,
)
from py_ecc.fields.field_properties import (
    field_properties,
)
from py_ecc.typing import (
    Optimized_Field,
    Optimized_Point2D,
    Optimized_Point3D,
)

from .optimized_curve import (
    G1,
    add,
    b,
    b2,
    curve_order,
    double,
    is_on_curve,
    multiply,
    neg,
    normalize,
    twist,
)

field_modulus = field_properties["bn128"]["field_modulus"]

ate_loop_count = 29793968203157093288
log_ate_loop_count = 63
pseudo_binary_encoding = [
    0,
    0,
    0,
    1,
    0,
    1,
    0,
    -1,
    0,
    0,
    1,
    -1,
    0,
    0,
    1,
    0,
    0,
    1,
    1,
    0,
    -1,
    0,
    0,
    1,
    0,
    -1,
    0,
    0,
    0,
    0,
    1,
    1,
    1,
    0,
    0,
    -1,
    0,
    0,
    1,
    0,
    0,
    0,
    0,
    0,
    -1,
    0,
    0,
    1,
    1,
    0,
    0,
    -1,
    0,
    0,
    0,
    1,
    1,
    0,
    -1,
    0,
    0,
    1,
    0,
    1,
    1,
]


if not (
    sum([e * 2**i for i, e in enumerate(pseudo_binary_encoding)]) == ate_loop_count
):
    raise ValueError("Pseudo binary encoding is incorrect")


def normalize1(
    p: Optimized_Point3D[Optimized_Field],
) -> Optimized_Point3D[Optimized_Field]:
    x, y = normalize(p)

    return x, y, x.one()


# Create a function representing the line between P1 and P2,
# and evaluate it at T. Returns a numerator and a denominator
# to avoid unneeded divisions
def linefunc(
    P1: Optimized_Point3D[Optimized_Field],
    P2: Optimized_Point3D[Optimized_Field],
    T: Optimized_Point3D[Optimized_Field],
) -> Optimized_Point2D[Optimized_Field]:
    zero = P1[0].zero()
    x1, y1, z1 = P1
    x2, y2, z2 = P2
    xt, yt, zt = T
    # points in projective coords: (x / z, y / z)
    # hence, m = (y2/z2 - y1/z1) / (x2/z2 - x1/z1)
    # multiply numerator and denominator by z1z2 to get values below
    m_numerator = y2 * z1 - y1 * z2
    m_denominator = x2 * z1 - x1 * z2
    if m_denominator != zero:
        # m * ((xt/zt) - (x1/z1)) - ((yt/zt) - (y1/z1))
        return (
            m_numerator * (xt * z1 - x1 * zt) - m_denominator * (yt * z1 - y1 * zt),
            m_denominator * zt * z1,
        )
    elif m_numerator == zero:
        # m = 3(x/z)^2 / 2(y/z), multiply num and den by z**2
        m_numerator = 3 * x1 * x1
        m_denominator = 2 * y1 * z1
        return (
            m_numerator * (xt * z1 - x1 * zt) - m_denominator * (yt * z1 - y1 * zt),
            m_denominator * zt * z1,
        )
    else:
        return xt * z1 - x1 * zt, z1 * zt


def cast_point_to_fq12(pt: Optimized_Point3D[FQ]) -> Optimized_Point3D[FQ12]:
    if pt is None:
        return None
    x, y, z = pt
    return (FQ12([x.n] + [0] * 11), FQ12([y.n] + [0] * 11), FQ12([z.n] + [0] * 11))


# Check consistency of the "line function"
one, two, three = G1, double(G1), multiply(G1, 3)
negone, negtwo, negthree = (
    multiply(G1, curve_order - 1),
    multiply(G1, curve_order - 2),
    multiply(G1, curve_order - 3),
)

conditions = [
    linefunc(one, two, one)[0] == FQ(0),
    linefunc(one, two, two)[0] == FQ(0),
    linefunc(one, two, three)[0] != FQ(0),
    linefunc(one, two, negthree)[0] == FQ(0),
    linefunc(one, negone, one)[0] == FQ(0),
    linefunc(one, negone, negone)[0] == FQ(0),
    linefunc(one, negone, two)[0] != FQ(0),
    linefunc(one, one, one)[0] == FQ(0),
    linefunc(one, one, two)[0] != FQ(0),
    linefunc(one, one, negtwo)[0] == FQ(0),
]

if not all(conditions):
    raise ValueError("Line function is inconsistent")


# Main miller loop
def miller_loop(
    Q: Optimized_Point3D[FQ12],
    P: Optimized_Point3D[FQ12],
    final_exponentiate: bool = True,
) -> FQ12:
    if Q is None or P is None:
        return FQ12.one()
    R: Optimized_Point3D[FQ12] = Q
    f_num, f_den = FQ12.one(), FQ12.one()
    # for i in range(log_ate_loop_count, -1, -1):
    for v in pseudo_binary_encoding[63::-1]:
        _n, _d = linefunc(R, R, P)
        f_num = f_num * f_num * _n
        f_den = f_den * f_den * _d
        R = double(R)
        # if ate_loop_count & (2**i):
        if v == 1:
            _n, _d = linefunc(R, Q, P)
            f_num = f_num * _n
            f_den = f_den * _d
            R = add(R, Q)
        elif v == -1:
            nQ = neg(Q)
            _n, _d = linefunc(R, nQ, P)
            f_num = f_num * _n
            f_den = f_den * _d
            R = add(R, nQ)
    # assert R == multiply(Q, ate_loop_count)
    Q1 = (exp_by_p(Q[0]), exp_by_p(Q[1]), exp_by_p(Q[2]))
    # assert is_on_curve(Q1, b12)
    nQ2 = (_exp_by_p2(Q[0]), -_exp_by_p2(Q[1]), _exp_by_p2(Q[2]))
    # assert is_on_curve(nQ2, b12)
    _n1, _d1 = linefunc(R, Q1, P)
    R = add(R, Q1)
    _n2, _d2 = linefunc(R, nQ2, P)
    f = f_num * _n1 * _n2 / (f_den * _d1 * _d2)
    # R = add(R, nQ2) This line is in many specifications but technically does nothing
    if final_exponentiate:
        return _final_exponentiate_fq12(f)
    else:
        return f


# Pairing computation
def pairing(
    Q: Optimized_Point3D[FQ2], P: Optimized_Point3D[FQ], final_exponentiate: bool = True
) -> FQ12:
    if not is_on_curve(Q, b2):
        raise ValueError("Invalid input - point Q is not on the correct curve")
    if not is_on_curve(P, b):
        raise ValueError("Invalid input - point P is not on the correct curves")
    if P[-1] == (P[-1].zero()) or Q[-1] == (Q[-1].zero()):
        return FQ12.one()
    return miller_loop(
        twist(Q), cast_point_to_fq12(P), final_exponentiate=final_exponentiate
    )


_w_p = FQ12([0, 1] + [0] * 10) ** field_modulus
exptable: list[FQ12] = [FQ12.one()]
for _ in range(11):
    exptable.append(exptable[-1] * _w_p)

_exp_p_pairs = tuple(
    (
        int(exptable[i].coeffs[i]),
        int(exptable[i + 6].coeffs[i]),
        int(exptable[i].coeffs[i + 6]),
        int(exptable[i + 6].coeffs[i + 6]),
    )
    for i in range(6)
)


def exp_by_p(x: FQ12) -> FQ12:
    c = x.coeffs
    out = [0] * 12
    for i, (t00, t10, t01, t11) in enumerate(_exp_p_pairs):
        a0 = int(c[i])
        a1 = int(c[i + 6])
        out[i] = (a0 * t00 + a1 * t10) % field_modulus
        out[i + 6] = (a0 * t01 + a1 * t11) % field_modulus
    return FQ12._from_coeffs(tuple(out))


_gamma_p2 = int(exp_by_p(_w_p).coeffs[1])
_p2_table = tuple(pow(_gamma_p2, i, field_modulus) for i in range(12))


def _exp_by_p2(x: FQ12) -> FQ12:
    return FQ12._from_coeffs(
        tuple((int(c) * g) % field_modulus for c, g in zip(x.coeffs, _p2_table))
    )


def _conj(x: FQ12) -> FQ12:
    c = x.coeffs
    p = field_modulus
    return FQ12._from_coeffs(
        (
            int(c[0]),
            (-int(c[1])) % p,
            int(c[2]),
            (-int(c[3])) % p,
            int(c[4]),
            (-int(c[5])) % p,
            int(c[6]),
            (-int(c[7])) % p,
            int(c[8]),
            (-int(c[9])) % p,
            int(c[10]),
            (-int(c[11])) % p,
        )
    )


_bn_x = (ate_loop_count - 2) // 6


def _final_exponentiate_fq12(p: FQ12) -> FQ12:
    if p == FQ12.zero():
        return p
    # Easy part: p^((p^6 - 1)(p^2 + 1))
    p2 = _exp_by_p2(p) * p
    f = _conj(p2) / p2

    # Hard part: f^((p^4 - p^2 + 1) // curve_order)
    # Using x = (ate_loop_count - 2) // 6:
    # (p^4 - p^2 + 1) // curve_order =
    #   p^3 + (6x^2 + 1)*p^2 + (-36x^3 - 18x^2 - 12x + 1)*p
    #   + (-36x^3 - 30x^2 - 18x - 2)
    f1 = f**_bn_x
    f2 = f1**_bn_x
    f3 = f2**_bn_x
    f1_sq = f1 * f1
    f2_sq = f2 * f2
    f2_cu = f2_sq * f2
    f2_6 = f2_cu * f2_cu
    f3_6 = f3**6
    y = (f3_6 * f2_cu * f1_sq) ** 6

    t3 = exp_by_p(_exp_by_p2(f))
    t2 = _exp_by_p2(f2_6 * f)
    t1 = exp_by_p(f * _conj(y))
    t0 = _conj(y * (f2_sq * f1) ** 6 * (f * f))
    return t3 * t2 * t1 * t0


def final_exponentiate(p: Optimized_Field) -> Optimized_Field:
    if type(p) is FQ12:
        return _final_exponentiate_fq12(p)  # type: ignore[return-value]
    return p ** ((field_modulus**12 - 1) // curve_order)
