import pytest

from app.switchboard import Switchboard
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1

"""Проверяет, что у нового экземпляра Switchboard количество активных звонков равно 0."""
def test_get_active_calls_count_initially_zero() -> None:
    switchboard = Switchboard()
    assert switchboard.get_active_calls_count() == 0

"""Проверяет, что у нового экземпляра Switchboard количество кросс-граничных звонков равно 0."""
def test_get_cross_border_calls_count_initially_zero() -> None:
    switchboard = Switchboard()
    assert switchboard.get_cross_border_calls_count() == 0

"""Проверяет, что метод register_call правильно создает ForeignUser для звонящего с иностранным номером и LocalUser для получателя с номером +7."""
def test_register_call_foreign_to_local() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,John Smith,+15551234567,2,Ivan Ivanov,+79990000000"
    )

    assert isinstance(active_call.caller, ForeignUser)
    assert isinstance(active_call.receiver, LocalUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_multiple_calls_counts() -> None:
    switchboard = Switchboard()

    # local to local
    switchboard.register_call("1,Ivan,+71234567890,2,Petr,+71234567891")
    # foreign to foreign
    switchboard.register_call("3,John,+15551234567,4,Jane,+15551234568")
    # local to foreign
    switchboard.register_call("5,Maria,+71234567892,6,Alex,+15551234569")
    # foreign to local
    switchboard.register_call("7,Bob,+15551234570,8,Anna,+71234567893")

    assert switchboard.get_active_calls_count() == 4
    assert switchboard.get_cross_border_calls_count() == 2
