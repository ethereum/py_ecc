import pytest

from py_ecc import (
    bls12_381,
    bn128,
    optimized_bls12_381,
    optimized_bn128,
)
from py_ecc.fields import (
    bls12_381_FQ,
    bls12_381_FQ2,
    bls12_381_FQ12,
    bls12_381_FQP,
    bn128_FQ,
    bn128_FQ2,
    bn128_FQ12,
    bn128_FQP,
    optimized_bls12_381_FQ,
    optimized_bls12_381_FQ2,
    optimized_bls12_381_FQ12,
    optimized_bls12_381_FQP,
    optimized_bn128_FQ,
    optimized_bn128_FQ2,
    optimized_bn128_FQ12,
    optimized_bn128_FQP,
)
from py_ecc.fields.field_properties import (
    field_properties,
)


@pytest.fixture(params=[bn128, optimized_bn128, bls12_381, optimized_bls12_381])
def lib(request):
    return request.param


@pytest.fixture
def FQ(lib):
    if lib == bn128:
        return bn128_FQ
    elif lib == optimized_bn128:
        return optimized_bn128_FQ
    elif lib == bls12_381:
        return bls12_381_FQ
    elif lib == optimized_bls12_381:
        return optimized_bls12_381_FQ
    else:
        raise Exception("Library Not Found")


@pytest.fixture
def FQ2(lib):
    if lib == bn128:
        return bn128_FQ2
    elif lib == optimized_bn128:
        return optimized_bn128_FQ2
    elif lib == bls12_381:
        return bls12_381_FQ2
    elif lib == optimized_bls12_381:
        return optimized_bls12_381_FQ2
    else:
        raise Exception("Library Not Found")


@pytest.fixture
def FQ12(lib):
    if lib == bn128:
        return bn128_FQ12
    elif lib == optimized_bn128:
        return optimized_bn128_FQ12
    elif lib == bls12_381:
        return bls12_381_FQ12
    elif lib == optimized_bls12_381:
        return optimized_bls12_381_FQ12
    else:
        raise Exception("Library Not Found")


@pytest.fixture
def FQP(lib):
    if lib == bn128:
        return bn128_FQP
    elif lib == optimized_bn128:
        return optimized_bn128_FQP
    elif lib == bls12_381:
        return bls12_381_FQP
    elif lib == optimized_bls12_381:
        return optimized_bls12_381_FQP
    else:
        raise Exception("Library Not Found")


@pytest.fixture
def field_modulus(lib):
    if lib == bn128 or lib == optimized_bn128:
        return field_properties["bn128"]["field_modulus"]
    elif lib == bls12_381 or lib == optimized_bls12_381:
        return field_properties["bls12_381"]["field_modulus"]
    else:
        raise Exception("Library Not Found")


@pytest.fixture
def G1(lib):
    return lib.G1


@pytest.fixture
def G2(lib):
    return lib.G2


@pytest.fixture
def G12(lib):
    return lib.G12


@pytest.fixture
def Z1(lib):
    return lib.Z1


@pytest.fixture
def Z2(lib):
    return lib.Z2


@pytest.fixture
def b(lib):
    return lib.b


@pytest.fixture
def b2(lib):
    return lib.b2


@pytest.fixture
def b12(lib):
    return lib.b12


@pytest.fixture
def is_inf(lib):
    return lib.is_inf


@pytest.fixture
def is_on_curve(lib):
    return lib.is_on_curve


@pytest.fixture
def eq(lib):
    return lib.eq


@pytest.fixture
def add(lib):
    return lib.add


@pytest.fixture
def double(lib):
    return lib.double


@pytest.fixture
def curve_order(lib):
    return lib.curve_order


@pytest.fixture
def multiply(lib):
    return lib.multiply


@pytest.fixture
def pairing(lib):
    return lib.pairing


@pytest.fixture
def neg(lib):
    return lib.neg


@pytest.fixture
def twist(lib):
    return lib.twist


def test_FQ_object(FQ, field_modulus):
    assert FQ(2) * FQ(2) == FQ(4)
    assert FQ(2) / FQ(7) + FQ(9) / FQ(7) == FQ(11) / FQ(7)
    assert FQ(2) * FQ(7) + FQ(9) * FQ(7) == FQ(11) * FQ(7)
    assert FQ(9) ** field_modulus == FQ(9)
    assert FQ(-1).n > 0


def test_FQ2_object(FQ2, field_modulus):
    x = FQ2([1, 0])
    f = FQ2([1, 2])
    fpx = FQ2([2, 2])
    one = FQ2.one()
    z1, z2 = FQ2([-1, -1]).coeffs
    assert x + f == fpx
    assert f / f == one
    assert one / f + x / f == (one + x) / f
    assert one * f + x * f == (one + x) * f
    assert x ** (field_modulus**2 - 1) == one
    if isinstance(z1, int):
        assert z1 > 0
        assert z2 > 0
    else:
        assert z1.n > 0
        assert z2.n > 0


def test_FQ12_object(FQ12, field_modulus):
    x = FQ12([1] + [0] * 11)
    f = FQ12([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    fpx = FQ12([2, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    one = FQ12.one()
    zs = FQ12([-1] * 12).coeffs
    assert x + f == fpx
    assert f / f == one
    assert one / f + x / f == (one + x) / f
    assert one * f + x * f == (one + x) * f
    if isinstance(zs[0], int):
        assert all(z > 0 for z in zs)
    else:
        assert all(z.n > 0 for z in zs)
    # This check takes too long
    # assert x ** (field_modulus ** 12 - 1) == one


def test_FQ_pow_large_exponent(FQ, field_modulus):
    # A 5000-bit exponent used to recurse once per bit and overflow the stack
    exponent = 2**5000 - 1
    assert FQ(3) ** exponent == FQ(pow(3, exponent, field_modulus))


def test_FQ_pow_negative_exponent(FQ):
    assert FQ(3) ** -1 == FQ(1) / FQ(3)
    assert FQ(3) ** -2 * FQ(9) == FQ.one()
    with pytest.raises(ZeroDivisionError):
        FQ(0) ** -1


def test_FQP_pow_negative_exponent(FQ2, FQ12):
    for f in (FQ2([1, 2]), FQ12(list(range(1, 13)))):
        assert f**-1 * f == type(f).one()
        assert f**-3 * f**3 == type(f).one()
    with pytest.raises(ZeroDivisionError):
        FQ2.zero() ** -1
    with pytest.raises(ZeroDivisionError):
        FQ12.zero() ** -1


def test_FQ_and_FQP_reject_bools(FQ, FQ2):
    with pytest.raises(TypeError):
        FQ(True)
    with pytest.raises(TypeError):
        FQ(1) + True
    with pytest.raises(TypeError):
        FQ2([True, 2])
    with pytest.raises(TypeError):
        FQ2([1, 2]) * True


def test_FQP_equality_checks_degree_and_modulus(FQP, FQ2, FQ12):
    # different degree, the shorter coeffs are a prefix of the longer ones
    assert FQP([1, 2, 3], (1, 0, 0)) != FQP([1, 2], (1, 0))
    assert FQP([1, 2], (1, 0)) != FQP([1, 2, 3], (1, 0, 0))
    assert not FQP([1, 2, 3], (1, 0, 0)) == FQP([1, 2], (1, 0))
    assert FQ2.one() != FQ12.one()
    assert FQ12.one() != FQ2.one()
    # same degree and coeffs, different modulus
    assert FQP([1, 2], (1, 0)) != FQP([1, 2], (2, 0))
    assert not FQP([1, 2], (1, 0)) == FQP([1, 2], (2, 0))
    # equal elements are still equal
    assert FQP([1, 2], (1, 0)) == FQP([1, 2], (1, 0))
    assert not FQP([1, 2], (1, 0)) != FQP([1, 2], (1, 0))
    assert FQ2([1, 2]) == FQ2([1, 2])
    assert FQ12.one() == FQ12([1] + [0] * 11)
    assert FQ2([1, 2]) != FQ2([1, 3])
    # equality is symmetric between FQP and its subclasses
    fq2_a = FQP([2, 3], FQ2.FQ2_MODULUS_COEFFS)
    fq2_b = FQ2([2, 3])
    assert fq2_a == fq2_b
    assert fq2_b == fq2_a
    assert fq2_b != FQP([2, 3], (2, 0))
    # comparing with a non FQP object still raises
    with pytest.raises(TypeError):
        assert FQ2([1, 2]) == 1


@pytest.mark.parametrize(
    "bn128_FQ2_cls,bls12_381_FQ2_cls",
    (
        (bn128_FQ2, bls12_381_FQ2),
        (optimized_bn128_FQ2, optimized_bls12_381_FQ2),
    ),
)
def test_FQP_equality_checks_field_modulus(bn128_FQ2_cls, bls12_381_FQ2_cls):
    assert bn128_FQ2_cls([1, 2]) != bls12_381_FQ2_cls([1, 2])
    assert bls12_381_FQ2_cls([1, 2]) != bn128_FQ2_cls([1, 2])


def test_G1_object(G1, eq, double, add, multiply, curve_order, is_inf):
    assert eq(add(add(double(G1), G1), G1), double(double(G1)))
    assert not eq(double(G1), G1)
    assert eq(
        add(multiply(G1, 9), multiply(G1, 5)), add(multiply(G1, 12), multiply(G1, 2))
    )
    assert is_inf(multiply(G1, curve_order))


def test_G2_object(
    G2, b2, eq, add, double, multiply, is_inf, curve_order, field_modulus, is_on_curve
):
    assert eq(add(add(double(G2), G2), G2), double(double(G2)))
    assert not eq(double(G2), G2)
    assert eq(
        add(multiply(G2, 9), multiply(G2, 5)), add(multiply(G2, 12), multiply(G2, 2))
    )
    assert is_inf(multiply(G2, curve_order))
    assert not is_inf(multiply(G2, 2 * field_modulus - curve_order))
    assert is_on_curve(multiply(G2, 9), b2)


def test_G12_object(
    G12, b12, eq, add, double, multiply, is_on_curve, is_inf, curve_order
):
    assert eq(add(add(double(G12), G12), G12), double(double(G12)))
    assert not eq(double(G12), G12)
    assert eq(
        add(multiply(G12, 9), multiply(G12, 5)),
        add(multiply(G12, 12), multiply(G12, 2)),
    )
    assert is_on_curve(multiply(G12, 9), b12)
    assert is_inf(multiply(G12, curve_order))


def test_Z1_object(add, eq, double, FQ, G1, is_inf, multiply, neg, twist, Z1):
    assert eq(G1, add(G1, Z1))
    assert eq(Z1, double(Z1))
    assert eq(Z1, multiply(Z1, 0))
    assert eq(Z1, multiply(Z1, 1))
    assert eq(Z1, multiply(Z1, 2))
    assert eq(Z1, multiply(Z1, 3))
    assert is_inf(neg(Z1))


def test_Z2_object(add, eq, double, FQ2, G2, is_inf, multiply, neg, twist, Z2):
    assert eq(G2, add(G2, Z2))
    assert eq(Z2, double(Z2))
    assert eq(Z2, multiply(Z2, 0))
    assert eq(Z2, multiply(Z2, 1))
    assert eq(Z2, multiply(Z2, 2))
    assert eq(Z2, multiply(Z2, 3))
    assert is_inf(neg(Z2))
    assert is_inf(twist(Z2))


def test_double_when_y_is_zero(lib, FQ, FQ2, double, is_inf, Z1, Z2):
    if lib not in [optimized_bn128, optimized_bls12_381]:
        pytest.skip("Only testing optimized libraries")

    # Test G1 point with y=0
    # This simulates a 2-torsion point (which may not exist on the actual curve)
    g1_point_y_zero = (FQ(1), FQ(0), FQ(1))
    result_g1 = double(g1_point_y_zero)
    assert is_inf(result_g1), "Doubling G1 point with y=0 should return infinity"
    assert result_g1 == Z1, "Result should be in standard infinity form"

    # Test G2 point with y=0
    g2_point_y_zero = (FQ2([1, 0]), FQ2([0, 0]), FQ2([1, 0]))
    result_g2 = double(g2_point_y_zero)
    assert is_inf(result_g2), "Doubling G2 point with y=0 should return infinity"
    assert result_g2 == Z2, "Result should be in standard infinity form"


def test_none_point(lib, neg, twist):
    if lib not in [optimized_bn128, optimized_bls12_381]:
        pytest.skip()
    with pytest.raises(
        expected_exception=TypeError, match="cannot unpack non-iterable NoneType object"
    ):
        neg(None)
    with pytest.raises(
        expected_exception=TypeError, match="cannot unpack non-iterable NoneType object"
    ):
        twist(None)


def test_pairing_negative_G1(pairing, G1, G2, FQ12, curve_order, multiply, neg):
    p1 = pairing(G2, G1)
    pn1 = pairing(G2, neg(G1))

    assert p1 * pn1 == FQ12.one()


def test_pairing_negative_G2(pairing, G1, G2, FQ12, curve_order, multiply, neg):
    p1 = pairing(G2, G1)
    pn1 = pairing(G2, neg(G1))
    np1 = pairing(neg(G2), G1)

    assert p1 * np1 == FQ12.one()
    assert pn1 == np1


def test_pairing_output_order(G1, G2, FQ12, pairing, curve_order):
    p1 = pairing(G2, G1)

    assert p1**curve_order == FQ12.one()


def test_pairing_bilinearity_on_G1(G1, G2, neg, multiply, pairing):
    p1 = pairing(G2, G1)
    p2 = pairing(G2, multiply(G1, 2))
    pairing(neg(G2), G1)

    assert p1 * p1 == p2


def test_pairing_is_non_degenerate(G1, G2, neg, pairing, multiply):
    p1 = pairing(G2, G1)
    p2 = pairing(G2, multiply(G1, 2))
    np1 = pairing(neg(G2), G1)

    assert p1 != p2 and p1 != np1 and p2 != np1


def test_pairing_bilinearity_on_G2(G1, G2, pairing, multiply):
    p1 = pairing(G2, G1)
    po2 = pairing(multiply(G2, 2), G1)

    assert p1 * p1 == po2


def test_pairing_composit_check(G1, G2, multiply, pairing):
    p3 = pairing(multiply(G2, 27), multiply(G1, 37))
    po3 = pairing(G2, multiply(G1, 999))
    assert p3 == po3


r"""
for lib in (bn128, optimized_bn128):
    FQ, FQ2, FQ12, field_modulus = lib.FQ, lib.FQ2, lib.FQ12, lib.field_modulus
    assert FQ(2) * FQ(2) == FQ(4)
    assert FQ(2) / FQ(7) + FQ(9) / FQ(7) == FQ(11) / FQ(7)
    assert FQ(2) * FQ(7) + FQ(9) * FQ(7) == FQ(11) * FQ(7)
    assert FQ(9) ** field_modulus == FQ(9)
    print('FQ works fine')

    x = FQ2([1, 0])
    f = FQ2([1, 2])
    fpx = FQ2([2, 2])
    one = FQ2.one()
    assert x + f == fpx
    assert f / f == one
    assert one / f + x / f == (one + x) / f
    assert one * f + x * f == (one + x) * f
    assert x ** (field_modulus ** 2 - 1) == one
    print('FQ2 works fine')

    x = FQ12([1] + [0] * 11)
    f = FQ12([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    fpx = FQ12([2, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    one = FQ12.one()
    assert x + f == fpx
    assert f / f == one
    assert one / f + x / f == (one + x) / f
    assert one * f + x * f == (one + x) * f
    # This check takes too long
    # assert x ** (field_modulus ** 12 - 1) == one
    print('FQ12 works fine')

    G1, G2, G12, b, b2, b12, is_inf, is_on_curve, eq, add, double, curve_order, multiply = \  # noqa: E501
      lib.G1, lib.G2, lib.G12, lib.b, lib.b2, lib.b12, lib.is_inf, lib.is_on_curve, lib.eq, lib.add, lib.double, lib.curve_order, lib.multiply  # noqa: E501

    assert eq(add(add(double(G1), G1), G1), double(double(G1)))
    assert not eq(double(G1), G1)
    assert eq(add(multiply(G1, 9), multiply(G1, 5)), add(multiply(G1, 12), multiply(G1, 2)))  # noqa: E501
    assert is_inf(multiply(G1, curve_order))
    print('G1 works fine')

    assert eq(add(add(double(G2), G2), G2), double(double(G2)))
    assert not eq(double(G2), G2)
    assert eq(add(multiply(G2, 9), multiply(G2, 5)), add(multiply(G2, 12), multiply(G2, 2)))  # noqa: E501
    assert is_inf(multiply(G2, curve_order))
    assert not is_inf(multiply(G2, 2 * field_modulus - curve_order))
    assert is_on_curve(multiply(G2, 9), b2)
    print('G2 works fine')

    assert eq(add(add(double(G12), G12), G12), double(double(G12)))
    assert not eq(double(G12), G12)
    assert eq(add(multiply(G12, 9), multiply(G12, 5)), add(multiply(G12, 12), multiply(G12, 2)))  # noqa: E501
    assert is_on_curve(multiply(G12, 9), b12)
    assert is_inf(multiply(G12, curve_order))
    print('G12 works fine')

    pairing, neg = lib.pairing, lib.neg

    print('Starting pairing tests')
    a = time.time()
    p1 = pairing(G2, G1)
    pn1 = pairing(G2, neg(G1))
    assert p1 * pn1 == FQ12.one()
    print('Pairing check against negative in G1 passed')
    np1 = pairing(neg(G2), G1)
    assert p1 * np1 == FQ12.one()
    assert pn1 == np1
    print('Pairing check against negative in G2 passed')
    assert p1 ** curve_order == FQ12.one()
    print('Pairing output has correct order')
    p2 = pairing(G2, multiply(G1, 2))
    assert p1 * p1 == p2
    print('Pairing bilinearity in G1 passed')
    assert p1 != p2 and p1 != np1 and p2 != np1
    print('Pairing is non-degenerate')
    po2 = pairing(multiply(G2, 2), G1)
    assert p1 * p1 == po2
    print('Pairing bilinearity in G2 passed')
    p3 = pairing(multiply(G2, 27), multiply(G1, 37))
    po3 = pairing(G2, multiply(G1, 999))
    assert p3 == po3
    print('Composite check passed')
    print('Total time for pairings: %.3f' % (time.time() - a))
"""
