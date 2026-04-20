from app.core.security import hash_password, verify_password


def test_password_hash_and_verify() -> None:
    raw = "StrongPass_123"
    hashed = hash_password(raw)
    assert hashed != raw
    assert verify_password(raw, hashed)
