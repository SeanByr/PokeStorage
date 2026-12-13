import pytest

from sqlalchemy.exc import IntegrityError

from app.models import User, Card, CollectionItem


@pytest.fixture
def sample_data(db):
    user = User(
        email="test@example.test",
        password_hash="test_hash",
    )

    card = Card(
        id="test-card-1",
        name="Charizard",
        set_name="Base Set",
        card_number="4",
        image_url="https://example.com/card.png",
    )

    db.add_all([user, card])
    db.flush()

    return user, card


def test_add_collection_item(db, sample_data):
    user, card = sample_data

    item = CollectionItem(
        user_id=user.id,
        card_id=card.id,
        quantity=2,
        psa_grade=10,
    )

    db.add(item)
    db.flush()

    assert item.id is not None
    assert item.quantity == 2
    assert item.psa_grade == 10


@pytest.mark.parametrize("quantity", [0, -1])
def test_invalid_quantity(db, sample_data, quantity):
    user, card = sample_data

    item = CollectionItem(user_id=user.id, card_id=card.id, quantity=quantity)

    db.add(item)

    with pytest.raises(IntegrityError):
        db.flush()


@pytest.mark.parametrize("grade", [0, 11])
def test_invalid_grade(db, sample_data, grade):
    user, card = sample_data

    item = CollectionItem(user_id=user.id, card_id=card.id, quantity=1, psa_grade=grade)

    db.add(item)

    with pytest.raises(IntegrityError):
        db.flush()


@pytest.mark.parametrize("grade", [10, None])
def test_duplicate_entry(db, sample_data, grade):
    user, card = sample_data

    for _ in range(2):
        db.add(
            CollectionItem(
                user_id=user.id, card_id=card.id, quantity=1, psa_grade=grade
            )
        )

    with pytest.raises(IntegrityError):
        db.flush()


def test_different_grades(db, sample_data):
    user, card = sample_data

    for grade in [8, 10, None]:
        db.add(
            CollectionItem(
                user_id=user.id, card_id=card.id, quantity=1, psa_grade=grade
            )
        )

    db.flush()

    items = db.query(CollectionItem).filter_by(user_id=user.id).all()

    assert len(items) == 3
