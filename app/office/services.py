"""Ownership, snapshot and copy operations. Call mutations inside a transaction."""
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.db import transaction
from .forms import DEMOGRAPHIC_FIELDS, HISTORY_FIELDS
from .models import Account, AuditEvent, OfficeArchive, Patient, Radiograph, Treatment, Visit

PATIENT_FIELDS = DEMOGRAPHIC_FIELDS + HISTORY_FIELDS
CHILDREN = (
    ("visits", Visit, ["date", "reason", "provider", "blood_pressure", "pulse", "temperature",
                      "respiration", "subjective", "objective", "assessment", "plan", "clinical_note"]),
    ("images", Radiograph, ["file", "title", "image_type", "acquired_on", "source", "region", "notes"]),
    ("treatments", Treatment, ["date", "code", "description", "status", "tooth", "surfaces", "notes"]),
)

def values(obj, fields):
    data = {name: getattr(obj, name) for name in fields}
    if "file" in data:
        data["file"] = data["file"].name
    return data

def snapshot(patient):
    data = {"details": values(patient, PATIENT_FIELDS)}
    for related, _, fields in CHILDREN:
        data[related] = [{"id": str(child.pk), **values(child, fields)}
                         for child in getattr(patient, related).all().order_by("pk")]
    return json.loads(json.dumps(data, cls=DjangoJSONEncoder))

def copy_patient(master, student):
    record = Patient.objects.create(owner=student, master_id=master.id, **values(master, PATIENT_FIELDS))
    for related, model, fields in CHILDREN:
        for child in getattr(master, related).all():
            model.objects.create(patient=record, **values(child, fields))
    record.baseline = snapshot(record)
    record.save(update_fields=["baseline"])
    return record

def lock_account(user):
    return Account.objects.select_for_update().get(pk=user.pk)

def publish(instructor, student):
    """Add only missing master identities. No student edits are overwritten."""
    lock_account(student)
    existing = set(student.patients.exclude(master_id=None).values_list("master_id", flat=True))
    count = 0
    for master in instructor.patients.all():
        if master.id not in existing:
            copy_patient(master, student)
            count += 1
    return count

def archive(instructor, student, patients, reason):
    rows = []
    for patient in patients:
        rows.append({"id": str(patient.id), "master_id": str(patient.master_id) if patient.master_id else None,
                     "baseline": patient.baseline, "data": snapshot(patient),
                     "events": list(patient.events.values("actor_id", "action", "occurred_at"))})
    return OfficeArchive.objects.create(student=student, actor=instructor, reason=reason,
        patients=json.loads(json.dumps(rows, cls=DjangoJSONEncoder)))

def reset_office(instructor, student):
    lock_account(student)
    archive(instructor, student, student.patients.all(), "Office reset")
    student.patients.all().delete()
    return publish(instructor, student)

def restore_patient(instructor, student, master):
    lock_account(student)
    current = student.patients.filter(master_id=master.id)
    if current.exists():
        archive(instructor, student, current, "Patient restore: " + master.full_name)
        current.delete()
    return copy_patient(master, student)

def record_change(patient, actor, action):
    patient.revision += 1
    patient.save(update_fields=["revision", "updated_at"])
    AuditEvent.objects.create(patient=patient, actor=actor, action=action)

def changes(patient):
    """Human-readable baseline differences. Student-created records are identified separately."""
    if patient.baseline is None:
        return ["Patient created in this office; no inherited baseline."]
    before, after = patient.baseline, snapshot(patient)
    output = []
    for key, val in after["details"].items():
        if before["details"].get(key) != val:
            output.append(f"Updated {Patient._meta.get_field(key).verbose_name}.")
    for related, _, _ in CHILDREN:
        original = {x["id"]: x for x in before[related]}
        current = {x["id"]: x for x in after[related]}
        label = {"visits": "visit", "images": "radiograph", "treatments": "procedure"}[related]
        title = lambda x: x.get("title") or x.get("reason") or x.get("description") or label
        for k, x in current.items():
            if k not in original:
                output.append(f"Added {label}: {title(x)}.")
            elif original[k] != x:
                output.append(f"Updated {label}: {title(x)}.")
        for k, x in original.items():
            if k not in current:
                output.append(f"Removed {label}: {title(x)}.")
    return output or ["No changes from the inherited patient baseline."]
