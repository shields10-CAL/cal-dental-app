from datetime import date, timedelta
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from office.models import Account, Patient, ProcedureCode, Visit, Treatment

class Command(BaseCommand):
    help = "Add fictional preview patients and generic TRAIN codes to an instructor's master library."
    def add_arguments(self, parser):
        parser.add_argument("--instructor", required=True)
    @transaction.atomic
    def handle(self, *args, **opts):
        owner = Account.objects.filter(email=opts["instructor"].lower(), is_staff=True).first()
        if not owner:
            raise CommandError("Create the instructor account first.")
        for code, desc in [
            ("TRAIN-01", "Comprehensive examination (practice identifier)"),
            ("TRAIN-02", "Radiograph review (practice identifier)"),
            ("TRAIN-03", "Restorative procedure (practice identifier)"),
            ("TRAIN-04", "Preventive cleaning (practice identifier)"),
        ]:
            ProcedureCode.objects.get_or_create(code=code, defaults={"description": desc})
        fixtures = [
            ("Morgan", "Rivera", date(2008, 2, 15), "Transition from previous pediatric dental office."),
            ("Avery", "Chen", date(1996, 9, 12), "Routine exam and update of existing dental records."),
            ("Casey", "Bennett", date(1984, 4, 8), "Clinical encounter documentation practice."),
            ("Jordan", "Ellis", date(2004, 1, 21), ""),
        ]
        for index, (first, last, dob, complaint) in enumerate(fixtures):
            patient, created = Patient.objects.get_or_create(owner=owner, first_name=first, last_name=last,
                defaults={"date_of_birth": dob, "chief_complaint": complaint,
                          "phone": f"503-555-01{10+index}", "email": f"{first.lower()}.{last.lower()}@example.invalid",
                          "prior_office": "Example Family Dental (fictional)" if index < 3 else "",
                          "allergies": "No allergies reported." if index < 3 else "",
                          "medications": "None reported." if index == 1 else ""})
            if created and index in (1, 2):
                Visit.objects.create(patient=patient, date=timezone.localdate() - timedelta(days=30),
                                     reason="Previous examination", provider="Example dentist",
                                     clinical_note="Prior educational record. Findings supplied by instructor.")
            if created and index == 2:
                visit = Visit.objects.create(patient=patient, reason="Follow-up examination",
                                             provider="Example dentist", blood_pressure="118/76", pulse=72)
                Treatment.objects.create(patient=patient, code="TRAIN-01",
                    description="Comprehensive examination (practice identifier)", status="completed")
        self.stdout.write(self.style.SUCCESS("Fictional patient library and TRAIN procedure codes ready."))
