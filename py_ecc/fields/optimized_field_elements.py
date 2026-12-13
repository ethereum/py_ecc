from collections.abc import (
    Sequence,
)
from functools import (
    cached_property,
    total_ordering,
)
from typing import (
    TYPE_CHECKING,
    Any,
    TypeVar,
    Union,
    cast,
)

from py_ecc.utils import (
    deg,
    is_integer,
    prime_field_inv,
)

if TYPE_CHECKING:
    from py_ecc.typing import (
        FQ2_modulus_coeffs_type,
        FQ12_modulus_coeffs_type,
    )


# These new TypeVars are needed because these classes are kind of base classes and
# we need the output type to correspond to the type of the inherited class
T_FQ = TypeVar("T_FQ", bound="FQ")
T_FQP = TypeVar("T_FQP", bound="FQP")
T_FQ2 = TypeVar("T_FQ2", bound="FQ2")
T_FQ12 = TypeVar("T_FQ12", bound="FQ12")
IntOrFQ = Union[int, "FQ"]


def mod_int(x: IntOrFQ, n: int) -> int:
    if is_integer(x):
        return x % n
    elif isinstance(x, FQ):
        return x.n % n
    else:
        raise TypeError(f"Only int and T_FQ types are accepted: got {type(x)}")


@total_ordering
class FQ:
    """
    A class for field elements in FQ. Wrap a number in this class,
    and it becomes a field element.
    """

    n: int
    field_modulus: int

    def __init__(self: T_FQ, val: IntOrFQ) -> None:
        if not hasattr(self, "field_modulus"):
            raise AttributeError("Field Modulus hasn't been specified")

        if isinstance(val, FQ):
            self.n = val.n
        elif is_integer(val):
            self.n = val % self.field_modulus
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(val)}"
            )

    def __add__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        if isinstance(other, FQ):
            on = other.n
        elif is_integer(other):
            on = other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )

        return type(self)((self.n + on) % self.field_modulus)

    def __mul__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        if isinstance(other, FQ):
            on = other.n
        elif is_integer(other):
            on = other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )

        return type(self)((self.n * on) % self.field_modulus)

    def __rmul__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        return self * other

    def __radd__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        return self + other

    def __rsub__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        if isinstance(other, FQ):
            on = other.n
        elif is_integer(other):
            on = other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )

        return type(self)((on - self.n) % self.field_modulus)

    def __sub__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        if isinstance(other, FQ):
            on = other.n
        elif is_integer(other):
            on = other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )

        return type(self)((self.n - on) % self.field_modulus)

    def __mod__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        raise NotImplementedError("Modulo Operation not yet supported by fields")

    def __div__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        if isinstance(other, FQ):
            on = other.n
        elif is_integer(other):
            on = other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )

        return type(self)(
            self.n * prime_field_inv(on, self.field_modulus) % self.field_modulus
        )

    def __truediv__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        return self.__div__(other)

    def __rdiv__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        if isinstance(other, FQ):
            on = other.n
        elif is_integer(other):
            on = other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )

        return type(self)(
            prime_field_inv(self.n, self.field_modulus) * on % self.field_modulus
        )

    def __rtruediv__(self: T_FQ, other: IntOrFQ) -> T_FQ:
        return self.__rdiv__(other)

    def __pow__(self: T_FQ, other: int) -> T_FQ:
        if other < 0 and self.n == 0:
            raise ZeroDivisionError("Cannot raise zero to a negative power")
        return type(self)(pow(self.n, other, self.field_modulus))

    def __eq__(self: T_FQ, other: Any) -> bool:
        if isinstance(other, FQ):
            return self.n == other.n
        elif is_integer(other):
            return self.n == other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )

    def __ne__(self: T_FQ, other: Any) -> bool:
        return not self == other

    def __neg__(self: T_FQ) -> T_FQ:
        return type(self)(-self.n)

    def __repr__(self: T_FQ) -> str:
        return repr(self.n)

    def __int__(self: T_FQ) -> int:
        return self.n

    def __lt__(self: T_FQ, other: IntOrFQ) -> bool:
        if isinstance(other, FQ):
            on = other.n
        elif is_integer(other):
            on = other
        else:
            raise TypeError(
                f"Expected an int or FQ object, but got object of type {type(other)}"
            )
        return self.n < on

    @cached_property
    def sgn0(self: T_FQ) -> int:
        """
        Calculates the sign of a value.
        sgn0(x) = 1 when x is 'negative'; otherwise, sg0(x) = 0

        Note this is an optimized variant for m = 1

        Defined here:
        https://tools.ietf.org/html/draft-irtf-cfrg-hash-to-curve-09#section-4.1
        """
        return self.n % 2

    @classmethod
    def one(cls: type[T_FQ]) -> T_FQ:
        return cls(1)

    @classmethod
    def zero(cls: type[T_FQ]) -> T_FQ:
        return cls(0)


def _poly_mul_3(
    a0: int, a1: int, a2: int, b0: int, b1: int, b2: int
) -> tuple[int, int, int, int, int]:
    """Multiply two degree-2 polynomials using 6 integer multiplications (Karatsuba)."""
    m0 = a0 * b0
    m1 = a1 * b1
    m2 = a2 * b2
    return (
        m0,
        (a0 + a1) * (b0 + b1) - m0 - m1,
        (a0 + a2) * (b0 + b2) - m0 - m2 + m1,
        (a1 + a2) * (b1 + b2) - m1 - m2,
        m2,
    )


def _poly_mul_6(
    a0: int,
    a1: int,
    a2: int,
    a3: int,
    a4: int,
    a5: int,
    b0: int,
    b1: int,
    b2: int,
    b3: int,
    b4: int,
    b5: int,
) -> tuple[int, int, int, int, int, int, int, int, int, int, int]:
    """
    Multiply two degree-5 polynomials using 18 integer multiplications (Karatsuba).
    """
    u0, u1, u2, u3, u4 = _poly_mul_3(a0, a1, a2, b0, b1, b2)
    v0, v1, v2, v3, v4 = _poly_mul_3(a3, a4, a5, b3, b4, b5)
    w0, w1, w2, w3, w4 = _poly_mul_3(
        a0 + a3, a1 + a4, a2 + a5, b0 + b3, b1 + b4, b2 + b5
    )
    return (
        u0,
        u1,
        u2,
        u3 + w0 - u0 - v0,
        u4 + w1 - u1 - v1,
        w2 - u2 - v2,
        v0 + w3 - u3 - v3,
        v1 + w4 - u4 - v4,
        v2,
        v3,
        v4,
    )


def _fq12_mul_trinomial(
    a: tuple[int, ...],
    b: tuple[int, ...],
    p: int,
    alpha: int,
    beta: int,
) -> tuple[int, ...]:
    """
    Multiply two degree-11 polynomials modulo w^12 - alpha*w^6 - beta using
    Karatsuba splitting at w^6 (54 integer multiplications).
    """
    a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11 = a
    b0, b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11 = b
    p0, p1, p2, p3, p4, p5, p6, p7, p8, p9, p10 = _poly_mul_6(
        a0, a1, a2, a3, a4, a5, b0, b1, b2, b3, b4, b5
    )
    q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10 = _poly_mul_6(
        a6, a7, a8, a9, a10, a11, b6, b7, b8, b9, b10, b11
    )
    s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10 = _poly_mul_6(
        a0 + a6,
        a1 + a7,
        a2 + a8,
        a3 + a9,
        a4 + a10,
        a5 + a11,
        b0 + b6,
        b1 + b7,
        b2 + b8,
        b3 + b9,
        b4 + b10,
        b5 + b11,
    )
    am1 = alpha - 1
    h6 = s6 - p6 + am1 * q6
    h7 = s7 - p7 + am1 * q7
    h8 = s8 - p8 + am1 * q8
    h9 = s9 - p9 + am1 * q9
    h10 = s10 - p10 + am1 * q10
    return (
        (p0 + beta * (q0 + h6)) % p,
        (p1 + beta * (q1 + h7)) % p,
        (p2 + beta * (q2 + h8)) % p,
        (p3 + beta * (q3 + h9)) % p,
        (p4 + beta * (q4 + h10)) % p,
        (p5 + beta * q5) % p,
        (p6 + beta * q6 + s0 - p0 + am1 * q0 + alpha * h6) % p,
        (p7 + beta * q7 + s1 - p1 + am1 * q1 + alpha * h7) % p,
        (p8 + beta * q8 + s2 - p2 + am1 * q2 + alpha * h8) % p,
        (p9 + beta * q9 + s3 - p3 + am1 * q3 + alpha * h9) % p,
        (p10 + beta * q10 + s4 - p4 + am1 * q4 + alpha * h10) % p,
        (s5 - p5 + am1 * q5) % p,
    )


def _fq12_sqr_complex(
    a: tuple[int, ...],
    p: int,
    k: int,
    beta: int,
) -> tuple[int, ...]:
    """
    Square a degree-11 polynomial modulo (w^6 - k)^2 + 1 = 0 using u = w^6 - k
    (u^2 = -1), requiring only 2 degree-5 products (36 integer multiplications).
    """
    a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11 = a
    x0 = a0 + k * a6
    x1 = a1 + k * a7
    x2 = a2 + k * a8
    x3 = a3 + k * a9
    x4 = a4 + k * a10
    x5 = a5 + k * a11
    d0, d1, d2, d3, d4, d5, d6, d7, d8, d9, d10 = _poly_mul_6(
        x0 + a6,
        x1 + a7,
        x2 + a8,
        x3 + a9,
        x4 + a10,
        x5 + a11,
        x0 - a6,
        x1 - a7,
        x2 - a8,
        x3 - a9,
        x4 - a10,
        x5 - a11,
    )
    m0, m1, m2, m3, m4, m5, m6, m7, m8, m9, m10 = _poly_mul_6(
        x0, x1, x2, x3, x4, x5, a6, a7, a8, a9, a10, a11
    )
    e0 = m0 << 1
    e1 = m1 << 1
    e2 = m2 << 1
    e3 = m3 << 1
    e4 = m4 << 1
    e5 = m5 << 1
    e6 = m6 << 1
    e7 = m7 << 1
    e8 = m8 << 1
    e9 = m9 << 1
    e10 = m10 << 1
    return (
        (d0 - k * e0 + beta * e6) % p,
        (d1 - k * e1 + beta * e7) % p,
        (d2 - k * e2 + beta * e8) % p,
        (d3 - k * e3 + beta * e9) % p,
        (d4 - k * e4 + beta * e10) % p,
        (d5 - k * e5) % p,
        (d6 + k * e6 + e0) % p,
        (d7 + k * e7 + e1) % p,
        (d8 + k * e8 + e2) % p,
        (d9 + k * e9 + e3) % p,
        (d10 + k * e10 + e4) % p,
        e5 % p,
    )


class FQP:
    """
    A class for elements in polynomial extension fields
    """

    degree: int = 0
    field_modulus: int
    modulus_coeffs: tuple[IntOrFQ, ...]
    mc_tuples: list[tuple[int, int]]

    def __init__(
        self, coeffs: Sequence[IntOrFQ], modulus_coeffs: Sequence[IntOrFQ] = ()
    ) -> None:
        if not hasattr(self, "field_modulus"):
            raise AttributeError("Field Modulus hasn't been specified")

        if len(coeffs) != len(modulus_coeffs):
            raise Exception("coeffs and modulus_coeffs aren't of the same length")

        # Not converting coeffs to FQ or explicitly making them integers
        # for performance reasons
        if is_integer(coeffs[0]):
            self.coeffs: tuple[IntOrFQ, ...] = tuple(
                coeff % self.field_modulus for coeff in coeffs
            )
        elif isinstance(coeffs[0], bool):
            raise TypeError(
                "Expected an int or FQ object, "
                f"but got object of type {type(coeffs[0])}"
            )
        else:
            self.coeffs = tuple(coeffs)
        # The coefficients of the modulus, without the leading [1]
        self.modulus_coeffs: tuple[IntOrFQ, ...] = tuple(modulus_coeffs)
        # The degree of the extension field
        self.degree = len(self.modulus_coeffs)

    def __add__(self: T_FQP, other: T_FQP) -> T_FQP:
        if not isinstance(other, type(self)):
            raise TypeError(
                f"Expected an FQP object, but got object of type {type(other)}"
            )

        return type(self)(
            [int(x + y) % self.field_modulus for x, y in zip(self.coeffs, other.coeffs)]
        )

    def __sub__(self: T_FQP, other: T_FQP) -> T_FQP:
        if not isinstance(other, type(self)):
            raise TypeError(
                f"Expected an FQP object, but got object of type {type(other)}"
            )

        return type(self)(
            [int(x - y) % self.field_modulus for x, y in zip(self.coeffs, other.coeffs)]
        )

    def __mod__(self: T_FQP, other: int | T_FQP) -> T_FQP:
        raise NotImplementedError("Modulo Operation not yet supported by fields")

    def __mul__(self: T_FQP, other: int | T_FQP) -> T_FQP:
        if is_integer(other):
            return type(self)(
                [int(c) * other % self.field_modulus for c in self.coeffs]
            )
        elif isinstance(other, FQP):
            b = [0] * (self.degree * 2 - 1)
            inner_enumerate = list(enumerate(other.coeffs))
            for i, eli in enumerate(self.coeffs):
                for j, elj in inner_enumerate:
                    b[i + j] += int(eli * elj)
            # MID = len(self.coeffs) // 2
            for exp in range(self.degree - 2, -1, -1):
                top = b.pop()
                for i, c in self.mc_tuples:
                    b[exp + i] -= top * c
            return type(self)([x % self.field_modulus for x in b])
        else:
            raise TypeError(
                f"Expected an int or FQP object, but got object of type {type(other)}"
            )

    def __rmul__(self: T_FQP, other: int | T_FQP) -> T_FQP:
        return self * other

    def __div__(self: T_FQP, other: int | T_FQP) -> T_FQP:
        if is_integer(other):
            return type(self)(
                [
                    int(c)
                    * prime_field_inv(other, self.field_modulus)
                    % self.field_modulus
                    for c in self.coeffs
                ]
            )
        elif isinstance(other, type(self)):
            return self * other.inv()
        else:
            raise TypeError(
                f"Expected an int or FQP object, but got object of type {type(other)}"
            )

    def __truediv__(self: T_FQP, other: int | T_FQP) -> T_FQP:
        return self.__div__(other)

    def __pow__(self: T_FQP, other: int) -> T_FQP:
        if other < 0:
            if self == type(self).zero():
                raise ZeroDivisionError("Cannot raise zero to a negative power")
            return self.inv() ** -other
        if other == 0:
            return type(self)([1] + [0] * (self.degree - 1))
        o: T_FQP | None = None
        t = self
        while other > 0:
            if other & 1:
                o = t if o is None else o * t
            other >>= 1
            if other:
                t = t * t
        return self if o is None else o

    def optimized_poly_rounded_div(
        self, a: Sequence[IntOrFQ], b: Sequence[IntOrFQ]
    ) -> Sequence[IntOrFQ]:
        dega = deg(a)
        degb = deg(b)
        temp = [x for x in a]
        o = [0 for x in a]
        for i in range(dega - degb, -1, -1):
            o[i] = int(
                o[i]
                + temp[degb + i] * prime_field_inv(int(b[degb]), self.field_modulus)
            )
            for c in range(degb + 1):
                temp[c + i] = temp[c + i] - o[c]
        return [x % self.field_modulus for x in o[: deg(o) + 1]]

    # Extended euclidean algorithm used to find the modular inverse
    def inv(self: T_FQP) -> T_FQP:
        lm, hm = [1] + [0] * self.degree, [0] * (self.degree + 1)
        low, high = (
            cast(list[IntOrFQ], list(self.coeffs + (0,))),
            cast(list[IntOrFQ], list(self.modulus_coeffs + (1,))),
        )
        while deg(low):
            r = cast(list[IntOrFQ], list(self.optimized_poly_rounded_div(high, low)))
            r += [0] * (self.degree + 1 - len(r))
            nm = [x for x in hm]
            new = [x for x in high]
            # assert len(lm) == len(hm) == len(low) == len(high) == len(nm) == len(new) == self.degree + 1  # noqa: E501
            for i in range(self.degree + 1):
                for j in range(self.degree + 1 - i):
                    nm[i + j] -= lm[i] * int(r[j])
                    new[i + j] -= low[i] * r[j]
            nm = [x % self.field_modulus for x in nm]
            new = [int(x) % self.field_modulus for x in new]
            lm, low, hm, high = nm, new, lm, low
        return type(self)(lm[: self.degree]) / int(low[0])

    def __repr__(self) -> str:
        return repr(self.coeffs)

    def __eq__(self: T_FQP, other: Any) -> bool:
        if not isinstance(other, type(self)):
            raise TypeError(
                f"Expected an FQP object, but got object of type {type(other)}"
            )

        return self.coeffs == other.coeffs

    def __ne__(self: T_FQP, other: Any) -> bool:
        return not self == other

    def __neg__(self: T_FQP) -> T_FQP:
        return type(self)([-c for c in self.coeffs])

    @cached_property
    def sgn0(self: T_FQP) -> int:
        """
        Calculates the sign of a value.
        sgn0(x) = 1 when x is 'negative'; otherwise, sg0(x) = 0

        Defined here:
        https://tools.ietf.org/html/draft-irtf-cfrg-hash-to-curve-09#section-4.1
        """
        sign = 0
        zero = 1
        for x_i in self.coeffs:
            sign_i = mod_int(x_i, 2)
            zero_i = x_i == 0
            sign = sign or (zero and sign_i)
            zero = zero and zero_i
        return sign

    @classmethod
    def one(cls: type[T_FQP]) -> T_FQP:
        return cls([1] + [0] * (cls.degree - 1))

    @classmethod
    def zero(cls: type[T_FQP]) -> T_FQP:
        return cls([0] * cls.degree)


class FQ2(FQP):
    """
    The quadratic extension field
    """

    degree: int = 2
    FQ2_MODULUS_COEFFS: "FQ2_modulus_coeffs_type"
    _fast_fq2: bool = False
    _fq2_c0: int = 0

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if hasattr(cls, "FQ2_MODULUS_COEFFS") and hasattr(cls, "field_modulus"):
            mc = cls.FQ2_MODULUS_COEFFS
            cls.modulus_coeffs = mc if isinstance(mc, tuple) else tuple(mc)
            cls.mc_tuples = [(i, c) for i, c in enumerate(mc) if c]
            cls._fast_fq2 = len(mc) == 2 and mc[1] == 0
            cls._fq2_c0 = mc[0] if cls._fast_fq2 else 0

    def __init__(self, coeffs: Sequence[IntOrFQ]) -> None:
        if not hasattr(self, "FQ2_MODULUS_COEFFS"):
            raise AttributeError("FQ2 Modulus Coeffs haven't been specified")
        if not hasattr(self, "field_modulus"):
            raise AttributeError("Field Modulus hasn't been specified")
        if len(coeffs) != 2:
            raise Exception("coeffs and modulus_coeffs aren't of the same length")

        cls = type(self)
        c0, c1 = coeffs
        if (
            type(c0) is int
            and type(c1) is int
            and self.FQ2_MODULUS_COEFFS is getattr(cls, "modulus_coeffs", None)
        ):
            p = cls.field_modulus
            self.coeffs = (c0 % p, c1 % p)
            return

        self.mc_tuples = [(i, c) for i, c in enumerate(self.FQ2_MODULUS_COEFFS) if c]
        super().__init__(coeffs, self.FQ2_MODULUS_COEFFS)

    @classmethod
    def one(cls: type[T_FQ2]) -> T_FQ2:
        if cls._fast_fq2 and cls.FQ2_MODULUS_COEFFS is cls.modulus_coeffs:
            obj = object.__new__(cls)
            obj.coeffs = (1, 0)
            return obj
        return cls((1, 0))

    @classmethod
    def zero(cls: type[T_FQ2]) -> T_FQ2:
        if cls._fast_fq2 and cls.FQ2_MODULUS_COEFFS is cls.modulus_coeffs:
            obj = object.__new__(cls)
            obj.coeffs = (0, 0)
            return obj
        return cls((0, 0))

    def __add__(self: T_FQ2, other: T_FQ2) -> T_FQ2:
        cls = type(self)
        if (
            type(other) is cls
            and cls._fast_fq2
            and self.modulus_coeffs is self.FQ2_MODULUS_COEFFS
        ):
            a0, a1 = self.coeffs
            b0, b1 = other.coeffs
            if (
                type(a0) is int
                and type(a1) is int
                and type(b0) is int
                and type(b1) is int
            ):
                p = cls.field_modulus
                obj = object.__new__(cls)
                obj.coeffs = ((a0 + b0) % p, (a1 + b1) % p)
                return obj
        return super().__add__(other)

    def __sub__(self: T_FQ2, other: T_FQ2) -> T_FQ2:
        cls = type(self)
        if (
            type(other) is cls
            and cls._fast_fq2
            and self.modulus_coeffs is self.FQ2_MODULUS_COEFFS
        ):
            a0, a1 = self.coeffs
            b0, b1 = other.coeffs
            if (
                type(a0) is int
                and type(a1) is int
                and type(b0) is int
                and type(b1) is int
            ):
                p = cls.field_modulus
                obj = object.__new__(cls)
                obj.coeffs = ((a0 - b0) % p, (a1 - b1) % p)
                return obj
        return super().__sub__(other)

    def __neg__(self: T_FQ2) -> T_FQ2:
        cls = type(self)
        if cls._fast_fq2 and self.modulus_coeffs is self.FQ2_MODULUS_COEFFS:
            a0, a1 = self.coeffs
            if type(a0) is int and type(a1) is int:
                p = cls.field_modulus
                obj = object.__new__(cls)
                obj.coeffs = ((-a0) % p, (-a1) % p)
                return obj
        return super().__neg__()

    def __mul__(self: T_FQ2, other: int | T_FQ2) -> T_FQ2:
        cls = type(self)
        if cls._fast_fq2 and self.modulus_coeffs is self.FQ2_MODULUS_COEFFS:
            a0, a1 = self.coeffs
            if type(a0) is int and type(a1) is int:
                p = cls.field_modulus
                if type(other) is cls:
                    b0, b1 = other.coeffs
                    if type(b0) is int and type(b1) is int:
                        c0 = cls._fq2_c0
                        obj = object.__new__(cls)
                        if c0 == 1:
                            if self is other:
                                obj.coeffs = (
                                    ((a0 + a1) * (a0 - a1)) % p,
                                    ((a0 * a1) << 1) % p,
                                )
                                return obj
                            v0 = a0 * b0
                            v1 = a1 * b1
                            obj.coeffs = (
                                (v0 - v1) % p,
                                ((a0 + a1) * (b0 + b1) - v0 - v1) % p,
                            )
                            return obj
                        v0 = a0 * b0
                        v1 = a1 * b1
                        obj.coeffs = (
                            (v0 - c0 * v1) % p,
                            ((a0 + a1) * (b0 + b1) - v0 - v1) % p,
                        )
                        return obj
                elif type(other) is int:
                    obj = object.__new__(cls)
                    obj.coeffs = ((a0 * other) % p, (a1 * other) % p)
                    return obj
        return super().__mul__(other)

    @cached_property
    def sgn0(self: T_FQP) -> int:
        """
        Calculates the sign of a value.
        sgn0(x) = 1 when x is 'negative'; otherwise, sg0(x) = 0

        Note this is an optimized variant for m = 2

        Defined here:
        https://tools.ietf.org/html/draft-irtf-cfrg-hash-to-curve-09#section-4.1
        """
        x_0, x_1 = self.coeffs
        sign_0 = mod_int(x_0, 2)
        zero_0 = x_0 == 0
        sign_1 = mod_int(x_1, 2)
        return sign_0 or (zero_0 and sign_1)


class FQ12(FQP):
    """
    The 12th-degree extension field
    """

    degree: int = 12
    FQ12_MODULUS_COEFFS: "FQ12_modulus_coeffs_type"
    _fast_fq12: bool = False
    _fq12_alpha: int = 0
    _fq12_beta: int = 0
    _fq12_sqr_k: int | None = None

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if hasattr(cls, "FQ12_MODULUS_COEFFS") and hasattr(cls, "field_modulus"):
            mc = cls.FQ12_MODULUS_COEFFS
            cls.modulus_coeffs = mc if isinstance(mc, tuple) else tuple(mc)
            cls.mc_tuples = [(i, c) for i, c in enumerate(mc) if c]
            is_trinomial = len(mc) == 12 and all(
                c == 0 for i, c in enumerate(mc) if i not in (0, 6)
            )
            cls._fast_fq12 = is_trinomial
            if is_trinomial:
                c0, c6 = mc[0], mc[6]
                cls._fq12_alpha = -c6
                cls._fq12_beta = -c0
                if c6 % 2 == 0:
                    k = -c6 // 2
                    cls._fq12_sqr_k = k if k * k - c0 == -1 else None
                else:
                    cls._fq12_sqr_k = None
            else:
                cls._fq12_alpha = 0
                cls._fq12_beta = 0
                cls._fq12_sqr_k = None

    @classmethod
    def _from_coeffs(cls: type[T_FQ12], coeffs: tuple[int, ...]) -> T_FQ12:
        obj = object.__new__(cls)
        obj.coeffs = coeffs
        return obj

    def __init__(self, coeffs: Sequence[IntOrFQ]) -> None:
        if not hasattr(self, "FQ12_MODULUS_COEFFS"):
            raise AttributeError("FQ12 Modulus Coeffs haven't been specified")
        if not hasattr(self, "field_modulus"):
            raise AttributeError("Field Modulus hasn't been specified")
        if len(coeffs) != 12:
            raise Exception("coeffs and modulus_coeffs aren't of the same length")

        cls = type(self)
        if self.FQ12_MODULUS_COEFFS is getattr(cls, "modulus_coeffs", None) and all(
            type(c) is int for c in coeffs
        ):
            p = cls.field_modulus
            int_coeffs: Any = coeffs
            self.coeffs = tuple(c % p for c in int_coeffs)
            return

        self.mc_tuples = [(i, c) for i, c in enumerate(self.FQ12_MODULUS_COEFFS) if c]
        super().__init__(coeffs, self.FQ12_MODULUS_COEFFS)

    @classmethod
    def one(cls: type[T_FQ12]) -> T_FQ12:
        if cls._fast_fq12 and cls.FQ12_MODULUS_COEFFS is cls.modulus_coeffs:
            return cls._from_coeffs((1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
        return cls((1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))

    @classmethod
    def zero(cls: type[T_FQ12]) -> T_FQ12:
        if cls._fast_fq12 and cls.FQ12_MODULUS_COEFFS is cls.modulus_coeffs:
            return cls._from_coeffs((0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
        return cls((0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))

    def __add__(self: T_FQ12, other: T_FQ12) -> T_FQ12:
        cls = type(self)
        if (
            type(other) is cls
            and cls._fast_fq12
            and self.modulus_coeffs is self.FQ12_MODULUS_COEFFS
        ):
            a: Any = self.coeffs
            b: Any = other.coeffs
            if type(a[0]) is int and type(b[0]) is int:
                p = cls.field_modulus
                return cls._from_coeffs(tuple((x + y) % p for x, y in zip(a, b)))
        return super().__add__(other)

    def __sub__(self: T_FQ12, other: T_FQ12) -> T_FQ12:
        cls = type(self)
        if (
            type(other) is cls
            and cls._fast_fq12
            and self.modulus_coeffs is self.FQ12_MODULUS_COEFFS
        ):
            a: Any = self.coeffs
            b: Any = other.coeffs
            if type(a[0]) is int and type(b[0]) is int:
                p = cls.field_modulus
                return cls._from_coeffs(tuple((x - y) % p for x, y in zip(a, b)))
        return super().__sub__(other)

    def __neg__(self: T_FQ12) -> T_FQ12:
        cls = type(self)
        if cls._fast_fq12 and self.modulus_coeffs is self.FQ12_MODULUS_COEFFS:
            a: Any = self.coeffs
            if type(a[0]) is int:
                p = cls.field_modulus
                return cls._from_coeffs(tuple((-x) % p for x in a))
        return super().__neg__()

    def __mul__(self: T_FQ12, other: int | T_FQ12) -> T_FQ12:
        cls = type(self)
        if cls._fast_fq12 and self.modulus_coeffs is self.FQ12_MODULUS_COEFFS:
            a: Any = self.coeffs
            if type(a[0]) is int:
                p = cls.field_modulus
                if type(other) is cls:
                    b: Any = other.coeffs
                    if type(b[0]) is int:
                        if self is other and cls._fq12_sqr_k is not None:
                            return cls._from_coeffs(
                                _fq12_sqr_complex(a, p, cls._fq12_sqr_k, cls._fq12_beta)
                            )
                        return cls._from_coeffs(
                            _fq12_mul_trinomial(
                                a, b, p, cls._fq12_alpha, cls._fq12_beta
                            )
                        )
                elif type(other) is int:
                    return cls._from_coeffs(tuple((x * other) % p for x in a))
        return super().__mul__(other)
