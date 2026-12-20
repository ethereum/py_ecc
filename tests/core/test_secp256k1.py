import pytest
import binascii

from py_ecc.secp256k1 import (
    ecdsa_raw_recover,
    ecdsa_raw_sign,
    privtopub,
    secp256k1,
)
from py_ecc.secp256k1.secp256k1 import (
    G,
    N,
    P,
    bytes_to_int,
    inv,
    multiply,
)

priv = binascii.unhexlify(
    "792eca682b890b31356247f2b04662bff448b6bb19ea1c8ab48da222c894ef9b"
)
pub = (
    20033694065814990006010338153307081985267967222430278129327181081381512401190,
    72089573118161052907088366229362685603474623289048716349537937839432544970413,
)


def test_privtopub():
    assert privtopub(priv) == pub


def test_ecdsa_raw_sign():
    v, r, s = ecdsa_raw_sign(b"\x35" * 32, priv)
    assert ecdsa_raw_recover(b"\x35" * 32, (v, r, s)) == pub


def test_issue_4_bug():
    unsigned_message = (
        "6a74f15f29c3227c5d1d2e27894da58d417a484ef53bc7aa57ee323b42ded656"
    )
    v = 28
    r = int("5897c2c7c7412b0a555fb6f053ddb6047c59666bbebc6f5573134e074992d841", 16)
    s = int("1c71d1c62b74caff8695a186e2a24dd701070ba9946748318135e3ac0950b1d4", 16)
    ecdsa_raw_recover(unsigned_message, (v, r, s))


def _signature_recovering_to_infinity(msghash, k):
    # With R = k * G and s = z / k, s * R == z * G, so the recovered key
    # r**-1 * (s * R - z * G) is the point at infinity.
    z = bytes_to_int(msghash)
    R = multiply(G, k)
    return 27 + R[1] % 2, R[0], z * inv(k, N) % N


@pytest.mark.parametrize(
    "msghash,k",
    (
        (b"\x35" * 32, 2),
        (b"\x35" * 32, 3),
        (b"\x11" * 32, 0x1234567),
        (b"\xff" * 32, N - 2),
    ),
    ids=("k=2", "k=3", "k=0x1234567", "k=N-2"),
)
def test_ecdsa_raw_recover_rejects_point_at_infinity(msghash, k):
    v, r, s = _signature_recovering_to_infinity(msghash, k)
    assert 0 < r < N and 0 < s < N

    with pytest.raises(ValueError, match="point at infinity"):
        ecdsa_raw_recover(msghash, (v, r, s))


def test_ecdsa_raw_recover_still_recovers_with_same_r():
    # Same R as a signature that would recover to infinity, but a different s,
    # so the check must only reject the infinity case itself.
    msghash = b"\x11" * 32
    v, r, s = _signature_recovering_to_infinity(msghash, 0x1234567)
    recovered = ecdsa_raw_recover(msghash, (v, r, (s + 1) % N))
    assert recovered != (0, 0)
    assert recovered[1] ** 2 % P == (recovered[0] ** 3 + 7) % P


def test_recover_identity_skips_final_multiplication(monkeypatch):
    digest = bytes.fromhex("42" * 32)
    signature = ecdsa_raw_sign(digest, (1).to_bytes(32, "big"))

    def unexpected_inverse(*_args):
        pytest.fail("recovery must reject the identity before the final inverse")

    # Simulate only the internal addition result, not a crafted signature.
    monkeypatch.setattr(secp256k1, "jacobian_add", lambda *_args: (0, 0, 1))
    monkeypatch.setattr(secp256k1, "inv", unexpected_inverse)

    with pytest.raises(
        ValueError, match="recovered public key is the point at infinity"
    ):
        ecdsa_raw_recover(digest, signature)
