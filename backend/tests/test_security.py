from app.security import hash_password, verify_password


def test_password_is_hashed():
    password = "MySecurePassword123"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")


def test_correct_password():
    password = "MySecurePassword123"

    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_incorrect_password():
    hashed = hash_password("MySecurePassword123")

    assert not verify_password("WrongPassword", hashed)


def test_identical_passwords_produce_different_hashes():
    password = "MySecurePassword123"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash
