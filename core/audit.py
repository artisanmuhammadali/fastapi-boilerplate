import json
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID

from sqlalchemy import event, inspect
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from core.audit_user import get_current_ip, get_current_user


# Models that should never be audited
EXCLUDED_MODELS = {
    AuditLog,
}

# Fields that should never be stored
EXCLUDED_FIELDS = {
    "password",
    "hashed_password",
    "access_token",
    "refresh_token",
    "updated_at",
}


def serialize(value):
    """
    Convert Python values into JSON serializable values.
    """

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, UUID):
        return str(value)

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, Enum):
        return value.value

    return value


def model_to_dict(instance):
    """
    Convert SQLAlchemy model into dict.
    """

    mapper = inspect(instance).mapper

    data = {}

    for column in mapper.columns:

        if column.key in EXCLUDED_FIELDS:
            continue

        data[column.key] = serialize(
            getattr(instance, column.key)
        )

    return data


def get_changes(instance):
    """
    Return only modified fields.
    """

    old_values = {}
    new_values = {}

    state = inspect(instance)

    for attr in state.attrs:

        if attr.key in EXCLUDED_FIELDS:
            continue

        history = attr.history

        if not history.has_changes():
            continue

        old_values[attr.key] = (
            serialize(history.deleted[0])
            if history.deleted
            else None
        )

        new_values[attr.key] = (
            serialize(history.added[0])
            if history.added
            else None
        )

    return old_values, new_values


def get_primary_key(instance):
    """
    Support both single and composite primary keys.
    """

    mapper = inspect(instance).mapper

    pk = {
        column.key: serialize(
            getattr(instance, column.key)
        )
        for column in mapper.primary_key
    }

    return json.dumps(pk)


@event.listens_for(Session, "before_flush")
def before_flush(session, flush_context, instances):

    audits = session.info.setdefault("audits", [])

    # CREATE
    for obj in session.new:

        if obj.__class__ in EXCLUDED_MODELS:
            continue

        audits.append(
            {
                "instance": obj,
                "action": "CREATE",
                "old_values": None,
                "new_values": model_to_dict(obj),
            }
        )

    # UPDATE
    for obj in session.dirty:

        if obj.__class__ in EXCLUDED_MODELS:
            continue

        if not session.is_modified(
            obj,
            include_collections=False,
        ):
            continue

        old_values, new_values = get_changes(obj)

        if not old_values:
            continue

        audits.append(
            {
                "instance": obj,
                "action": "UPDATE",
                "old_values": old_values,
                "new_values": new_values,
            }
        )

    # DELETE
    for obj in session.deleted:

        if obj.__class__ in EXCLUDED_MODELS:
            continue

        audits.append(
            {
                "instance": obj,
                "action": "DELETE",
                "old_values": model_to_dict(obj),
                "new_values": None,
            }
        )


@event.listens_for(Session, "after_flush")
def after_flush(session, flush_context):

    audits = session.info.get("audits", [])

    for audit in audits:

        obj = audit["instance"]

        session.add(
            AuditLog(
                table_name=obj.__tablename__,
                record_id=get_primary_key(obj),
                action=audit["action"],
                old_values=audit["old_values"],
                new_values=audit["new_values"],
                user_id=get_current_user(),
                ip_address=get_current_ip(),
            )
        )


@event.listens_for(Session, "after_flush_postexec")
def after_flush_postexec(session, flush_context):

    session.info.pop("audits", None)