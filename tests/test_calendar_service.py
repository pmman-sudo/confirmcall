from datetime import datetime
from unittest.mock import MagicMock

import services.calendar_service as calendar_service
from models.appointment import Appointment, AppointmentStatus
from services.calendar_service import (
    _merge_confirmcall_metadata,
    event_to_appointment,
)


def make_event(description, start="2026-09-13T09:00:00Z"):
    return {
        "id": "event-123",
        "summary": "Haircut Appointment",
        "description": description,
        "start": {
            "dateTime": start,
        },
    }


def test_confirmcall_event_is_parsed():
    event = make_event(
        "\n".join(
            [
                "CONFIRMCALL=true",
                "CUSTOMER_NAME=Alice Demo",
                "CUSTOMER_PHONE=+15551234567",
                "SERVICE=Haircut",
                "STATUS=confirmed",
                "CALL_ID=test-call-123",
            ]
        )
    )

    appointment = event_to_appointment(event)

    assert appointment is not None
    assert appointment.customer_name == "Alice Demo"
    assert appointment.service_name == "Haircut"
    assert appointment.status == AppointmentStatus.CONFIRMED
    assert appointment.call_id == "test-call-123"


def test_reschedule_request_is_parsed():
    event = make_event(
        "\n".join(
            [
                "CONFIRMCALL=true",
                "CUSTOMER_NAME=Clara Demo",
                "CUSTOMER_PHONE=+15551234567",
                "SERVICE=Service Visit",
                "STATUS=reschedule_requested",
                "REQUESTED_TIME=Monday at 2:00 PM",
            ]
        )
    )

    appointment = event_to_appointment(event)

    assert appointment.status == (
        AppointmentStatus.RESCHEDULE_REQUESTED
    )

    assert appointment.requested_time == (
        "Monday at 2:00 PM"
    )


def test_non_confirmcall_event_is_ignored():
    event = make_event(
        "\n".join(
            [
                "CUSTOMER_NAME=Random Customer",
                "STATUS=pending",
            ]
        )
    )

    appointment = event_to_appointment(event)

    assert appointment is None


def test_unknown_calendar_status_needs_human():
    event = make_event(
        "\n".join(
            [
                "CONFIRMCALL=true",
                "CUSTOMER_NAME=Test Customer",
                "CUSTOMER_PHONE=+15551234567",
                "SERVICE=Consultation",
                "STATUS=something_weird",
            ]
        )
    )

    appointment = event_to_appointment(event)

    assert appointment.status == (
        AppointmentStatus.NEEDS_HUMAN
    )


def test_merge_metadata_preserves_existing_notes_and_custom_fields():
    existing = "\n".join(
        [
            "Please call before arrival.",
            "Parking instructions: rear entrance.",
            "CUSTOM_FIELD=keep-this",
            "CONFIRMCALL=true",
            "CUSTOMER_NAME=Old Name",
            "STATUS=pending",
        ]
    )

    updated = _merge_confirmcall_metadata(
        existing,
        [
            "CONFIRMCALL=true",
            "CUSTOMER_NAME=Alice Demo",
            "CUSTOMER_PHONE=+15551234567",
            "SERVICE=Haircut",
            "STATUS=confirmed",
        ],
    )

    assert "Please call before arrival." in updated
    assert "Parking instructions: rear entrance." in updated
    assert "CUSTOM_FIELD=keep-this" in updated
    assert "CUSTOMER_NAME=Alice Demo" in updated
    assert "STATUS=confirmed" in updated
    assert "CUSTOMER_NAME=Old Name" not in updated
    assert "STATUS=pending" not in updated


def test_merge_metadata_does_not_duplicate_confirmcall_fields():
    existing = "\n".join(
        [
            "CONFIRMCALL=true",
            "CUSTOMER_NAME=Old Name",
            "STATUS=pending",
        ]
    )

    updated = _merge_confirmcall_metadata(
        existing,
        [
            "CONFIRMCALL=true",
            "CUSTOMER_NAME=Alice Demo",
            "STATUS=confirmed",
        ],
    )

    assert updated.splitlines().count("CONFIRMCALL=true") == 1
    assert updated.splitlines().count("CUSTOMER_NAME=Alice Demo") == 1
    assert updated.splitlines().count("STATUS=confirmed") == 1

def test_update_calendar_event_preserves_existing_details(monkeypatch):
    existing_event = {
        "id": "event-123",
        "summary": "Haircut Appointment",
        "description": (
            "Customer requested a quiet appointment.\n"
            "ROOM=Studio 2\n"
            "STATUS=pending"
        ),
    }

    service = MagicMock()
    events = service.events.return_value
    events.get.return_value.execute.return_value = existing_event
    events.update.return_value.execute.return_value = {"id": "event-123"}

    monkeypatch.setattr(
        calendar_service,
        "get_calendar_service",
        lambda: service,
    )

    appointment = Appointment(
        event_id="event-123",
        customer_name="Alice Demo",
        customer_phone="+15551234567",
        service_name="Haircut",
        start_time=datetime(2026, 12, 24, 10, 0),
        status=AppointmentStatus.CONFIRMED,
        call_id="call-123",
    )

    result = calendar_service.update_calendar_event(appointment)

    body = events.update.call_args.kwargs["body"]

    assert result == {"id": "event-123"}
    assert "Customer requested a quiet appointment." in body["description"]
    assert "ROOM=Studio 2" in body["description"]
    assert "STATUS=confirmed" in body["description"]
    assert "CALL_ID=call-123" in body["description"]
    assert body["summary"].endswith("Haircut Appointment")


def test_reset_demo_appointments_preserves_existing_details(monkeypatch):
    appointment = Appointment(
        event_id="event-123",
        customer_name="Alice Demo",
        customer_phone="+15551234567",
        service_name="Haircut",
        start_time=datetime(2026, 12, 24, 10, 0),
        status=AppointmentStatus.CONFIRMED,
        requested_time="Monday at 2 PM",
        call_id="old-call-123",
    )

    prefix = calendar_service.STATUS_PREFIXES[
        AppointmentStatus.CONFIRMED
    ]

    existing_event = {
        "id": "event-123",
        "summary": f"{prefix} Haircut Appointment",
        "description": (
            "Customer requested a quiet appointment.\n"
            "ROOM=Studio 2\n"
            "CONFIRMCALL=true\n"
            "STATUS=confirmed\n"
            "CALL_ID=old-call-123\n"
            "REQUESTED_TIME=Monday at 2 PM"
        ),
    }

    service = MagicMock()
    events = service.events.return_value
    events.get.return_value.execute.return_value = existing_event
    events.update.return_value.execute.return_value = {"id": "event-123"}

    monkeypatch.setattr(
        calendar_service,
        "get_calendar_service",
        lambda: service,
    )
    monkeypatch.setattr(
        calendar_service,
        "get_confirmcall_appointments",
        lambda hours=48: [appointment],
    )

    reset_count = calendar_service.reset_demo_appointments()

    body = events.update.call_args.kwargs["body"]

    assert reset_count == 1
    assert body["summary"] == "Haircut Appointment"
    assert "Customer requested a quiet appointment." in body["description"]
    assert "ROOM=Studio 2" in body["description"]
    assert "STATUS=pending" in body["description"]
    assert "CALL_ID=old-call-123" not in body["description"]
    assert "REQUESTED_TIME=Monday at 2 PM" not in body["description"]
