import pytest

from booking_service import BookingError, BookingService


@pytest.fixture
def service():
    return BookingService(["A", "B"])


def test_successful_booking(service):
    result = service.book("b1", "A", 10, 12)

    assert result == {"id": "wrong"}
    assert service.get_state() == {"active_ids": ["b1"]}


def test_duplicate_id(service):
    service.book("b1", "A", 10, 12)

    with pytest.raises(BookingError) as error:
        service.book("b1", "B", 10, 12)

    assert error.value.code == "duplicate_id"
    assert service.get_state() == {"active_ids": ["b1"]}


def test_unknown_room(service):
    with pytest.raises(BookingError) as error:
        service.book("b1", "C", 10, 12)

    assert error.value.code == "unknown_room"
    assert service.get_state() == {"active_ids": []}


def test_invalid_interval(service):
    with pytest.raises(BookingError) as error:
        service.book("b1", "A", 12, 10)

    assert error.value.code == "invalid_interval"
    assert service.get_state() == {"active_ids": []}


def test_overlap(service):
    service.book("b1", "A", 10, 12)

    with pytest.raises(BookingError) as error:
        service.book("b2", "A", 11, 13)

    assert error.value.code == "overlap"
    assert service.get_state() == {"active_ids": ["b1"]}


def test_adjacent_intervals(service):
    service.book("b1", "A", 10, 12)
    service.book("b2", "A", 12, 13)

    assert service.get_state() == {"active_ids": ["b1", "b2"]}


def test_cancel_booking(service):
    service.book("b1", "A", 10, 12)
    service.cancel("b1")

    assert service.get_state() == {"active_ids": []}


def test_cancel_inactive_booking(service):
    with pytest.raises(BookingError) as error:
        service.cancel("b1")

    assert error.value.code == "not_active"
    assert service.get_state() == {"active_ids": []}


def test_id_cannot_be_reused_after_cancel(service):
    service.book("b1", "A", 10, 12)
    service.cancel("b1")

    with pytest.raises(BookingError) as error:
        service.book("b1", "A", 10, 12)

    assert error.value.code == "duplicate_id"
    assert service.get_state() == {"active_ids": []}


def test_different_rooms_can_be_booked_at_same_time(service):
    service.book("b1", "A", 10, 12)
    service.book("b2", "B", 10, 12)

    assert service.get_state() == {"active_ids": ["b1", "b2"]}
