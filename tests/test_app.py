from datetime import datetime
from unittest.mock import Mock
from zoneinfo import ZoneInfo

import app as app_module

from models.appointment import Appointment, AppointmentStatus
from services.decision_service import CallResult


def make_appointment():
    return Appointment(
        event_id="test-event",
        customer_name="Demo Customer",
        customer_phone="+15551234567",
        service_name="Haircut",
        start_time=datetime(
            2026,
            9,
            13,
            10,
            0,
            tzinfo=ZoneInfo("Africa/Lagos"),
        ),
    )


def test_dry_run_success_skips_calendar_writeback(monkeypatch):
    monkeypatch.setattr(app_module, "DRY_RUN", True)

    monkeypatch.setattr(
        app_module,
        "get_demo_result",
        lambda appointment: CallResult(
            outcome="confirmed",
            call_id="demo-call-001",
        ),
    )

    calendar_update = Mock()
    monkeypatch.setattr(
        app_module,
        "update_calendar_event",
        calendar_update,
    )

    result = app_module.process_appointment(
        make_appointment()
    )

    assert result["success"] is True
    assert result["status"] == "confirmed"
    calendar_update.assert_not_called()


def test_dry_run_failure_skips_calendar_writeback(monkeypatch):
    monkeypatch.setattr(app_module, "DRY_RUN", True)

    def raise_error(appointment):
        raise RuntimeError("Simulated processing failure")

    monkeypatch.setattr(
        app_module,
        "get_demo_result",
        raise_error,
    )

    calendar_update = Mock()
    monkeypatch.setattr(
        app_module,
        "update_calendar_event",
        calendar_update,
    )

    result = app_module.process_appointment(
        make_appointment()
    )

    assert result["success"] is False
    assert result["status"] == "needs_human"
    calendar_update.assert_not_called()


def test_live_success_updates_calendar(monkeypatch):
    monkeypatch.setattr(app_module, "DRY_RUN", False)

    monkeypatch.setattr(
        app_module,
        "make_confirmation_call",
        lambda appointment: CallResult(
            outcome="confirmed",
            call_id="live-call-001",
        ),
    )

    calendar_update = Mock()
    monkeypatch.setattr(
        app_module,
        "update_calendar_event",
        calendar_update,
    )

    result = app_module.process_appointment(
        make_appointment()
    )

    assert result["success"] is True
    assert result["status"] == "confirmed"

    calendar_update.assert_called_once()

    updated_appointment = calendar_update.call_args.args[0]
    assert updated_appointment.status == AppointmentStatus.CONFIRMED


def test_live_failure_marks_appointment_for_human_review(
    monkeypatch,
):
    monkeypatch.setattr(app_module, "DRY_RUN", False)

    def raise_error(appointment):
        raise RuntimeError("Simulated CALL-E failure")

    monkeypatch.setattr(
        app_module,
        "make_confirmation_call",
        raise_error,
    )

    calendar_update = Mock()
    monkeypatch.setattr(
        app_module,
        "update_calendar_event",
        calendar_update,
    )

    appointment = make_appointment()

    result = app_module.process_appointment(
        appointment
    )

    assert result["success"] is False
    assert result["status"] == "needs_human"

    calendar_update.assert_called_once_with(appointment)
    assert appointment.status == AppointmentStatus.NEEDS_HUMAN