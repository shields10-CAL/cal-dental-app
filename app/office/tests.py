import csv
import io
import tempfile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image
from .models import Account, ClassPeriod, Patient, ProcedureCode, OfficeArchive, Radiograph, Treatment, Visit
from .services import publish

class WorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.teacher = Account.objects.create_superuser("teacher@example.invalid", "Teacher-test-password-91")
        cls.student = Account.objects.create_user("student@example.invalid", "Student-test-password-91",
                                                  first_name="Example", last_name="Student")
        cls.other = Account.objects.create_user("other@example.invalid", "Other-test-password-91")
        cls.master = Patient.objects.create(owner=cls.teacher, first_name="Morgan", last_name="Rivera")
        ProcedureCode.objects.create(code="TRAIN-01", description="Practice examination")
        publish(cls.teacher, cls.student)
        publish(cls.teacher, cls.other)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.override = override_settings(MEDIA_ROOT=self.tmp.name)
        self.override.enable()
        self.addCleanup(self.override.disable)
        self.client.force_login(self.student)
        self.patient = Patient.objects.get(owner=self.student)
        self.other_patient = Patient.objects.get(owner=self.other)

    def section(self, section, patient=None):
        return reverse("patient", args=[(patient or self.patient).pk, section])

    def test_directory_and_each_section(self):
        response = self.client.get(reverse("patients"))
        self.assertContains(response, "Morgan Rivera")
        self.assertNotContains(response, str(self.other_patient.pk))
        for section in ("overview", "demographics", "history", "imaging", "odontogram", "periodontal",
                        "visits", "treatment", "activity"):
            self.assertEqual(self.client.get(self.section(section)).status_code, 200, section)
        self.assertContains(self.client.get(self.section("odontogram")), "Odontogram goes here")
        self.assertEqual(self.client.get(reverse("instructor")).status_code, 404)

    def test_scope_direct_urls_and_mutations(self):
        self.assertEqual(self.client.get(self.section("overview", self.other_patient)).status_code, 404)
        self.assertEqual(self.client.post(self.section("demographics", self.other_patient), {
            "first_name": "Intrusion", "last_name": "Example"}).status_code, 404)
        self.assertEqual(self.client.get(reverse("report", args=[self.other_patient.pk])).status_code, 404)

    def test_create_patient_and_history(self):
        response = self.client.post(reverse("patient_new"), {"first_name":"Casey", "last_name":"Example"})
        self.assertEqual(response.status_code, 302)
        patient = Patient.objects.get(owner=self.student, first_name="Casey")
        self.client.post(self.section("history", patient), {"revision":patient.revision, "allergies":"None reported"})
        patient.refresh_from_db()
        self.assertEqual(patient.allergies, "None reported")
        self.assertEqual(patient.events.count(), 2)

    def test_visits_and_stale_revision(self):
        response = self.client.post(self.section("visits"), {"revision":0, "date":"2026-12-30",
            "reason":"Exam", "subjective":"Fictional note", "pulse":"74"})
        self.assertEqual(response.status_code, 302)
        visit = self.patient.visits.get()
        self.assertEqual(visit.pulse, 74)
        response = self.client.post(self.section("visits"), {"revision":0, "date":"2026-12-30",
            "reason":"Stale duplicate"})
        self.assertEqual(self.patient.visits.count(), 1)
        self.assertContains(self.client.get(self.section("activity")), "Added visit: Exam")

    def test_treatment_and_catalog_snapshot(self):
        code = ProcedureCode.objects.get()
        response = self.client.post(self.section("treatment"), {"revision":0, "procedure":code.pk,
            "date":"2026-12-30", "status":"recommended", "tooth":"19", "surfaces":"O"})
        self.assertEqual(response.status_code, 302)
        record = self.patient.treatments.get()
        code.active = False
        code.save()
        self.assertEqual(record.code, "TRAIN-01")
        self.assertContains(self.client.get(self.section("treatment")), "Practice examination")

    def test_image_validation_and_authorization(self):
        buf = io.BytesIO()
        Image.new("L", (30, 30), 115).save(buf, "PNG")
        response = self.client.post(self.section("imaging"), {"revision":0, "title":"Synthetic test image",
            "image_type":"other", "educational":"on", "file":SimpleUploadedFile("capture.png",buf.getvalue(),"image/png")})
        self.assertEqual(response.status_code, 302)
        image = self.patient.images.get()
        url = reverse("image_file", args=[self.patient.pk, image.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        response.close()
        self.assertContains(self.client.get(self.section("imaging")), "Synthetic test image")
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get(reverse("image_file", args=[self.other_patient.pk,image.pk])).status_code, 404)

    def test_draft_report_pdf(self):
        Visit.objects.create(patient=self.patient, date="2026-12-30", reason="Exam", clinical_note="Fictional notes")
        buf = io.BytesIO()
        Image.new("L", (150, 100), 115).save(buf, "PNG")
        image = Radiograph(patient=self.patient, title="Synthetic test image", image_type="other")
        image.file.save("example.png", SimpleUploadedFile("example.png", buf.getvalue()), save=True)
        response = self.client.get(reverse("report", args=[self.patient.pk])+"?format=pdf")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.content.startswith(b"%PDF"))
        self.assertIn("draft.pdf",response["Content-Disposition"])

    def test_publish_and_reset(self):
        self.patient.chief_complaint = "My independent change"
        self.patient.save()
        Patient.objects.create(owner=self.student, first_name="New", last_name="Patient")
        Patient.objects.create(owner=self.teacher, first_name="Jordan", last_name="Example")
        self.client.force_login(self.teacher)
        url = reverse("office_action")
        data = {"action":"publish", "students":[self.student.pk], "confirmed":"yes"}
        self.assertEqual(self.client.post(url,data).status_code,302)
        self.client.post(url,data)
        self.assertEqual(self.student.patients.count(), 3)
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.chief_complaint, "My independent change")
        self.assertEqual(self.client.post(url, {"action":"reset","students":[self.student.pk]}).status_code,200)
        self.assertEqual(self.student.patients.count(),3)
        self.client.post(url, {"action":"reset","students":[self.student.pk],"confirmed":"yes"})
        self.assertEqual(self.student.patients.count(),2)
        archive = OfficeArchive.objects.get(student=self.student)
        self.assertEqual(len(archive.patients),3)
        self.assertEqual(self.other.patients.count(),1)

    def test_roster_and_password_change(self):
        self.client.force_login(self.teacher)
        period = ClassPeriod.objects.create(name="Period 3")
        roster = SimpleUploadedFile("roster.csv", b"first_name,last_name,email\nNew,Student,new@example.invalid\n")
        response = self.client.post(reverse("roster_import"), {"period":period.pk, "roster":roster})
        self.assertEqual(response.status_code,200)
        row = list(csv.DictReader(io.StringIO(response.content.decode())))[0]
        new = Account.objects.get(email="new@example.invalid")
        self.assertTrue(new.must_change_password)
        self.assertEqual(new.patients.count(),1)
        password = row["temporary_password"]
        self.client.logout()
        self.assertTrue(self.client.login(email=new.email, password=password))
        self.assertRedirects(self.client.get(reverse("patients")),reverse("password_change"))
        response = self.client.post(reverse("password_change"), {"old_password":password,
            "new_password1":"Another-long-password94", "new_password2":"Another-long-password94"})
        self.assertRedirects(response,reverse("patients"))
        new.refresh_from_db()
        self.assertFalse(new.must_change_password)

    def test_duplicate_roster_atomic(self):
        self.client.force_login(self.teacher)
        period = ClassPeriod.objects.create(name="Period 4")
        roster = SimpleUploadedFile("roster.csv", b"first_name,last_name,email\nA,B,student@example.invalid\nC,D,good@example.invalid\n")
        self.client.post(reverse("roster_import"), {"period":period.pk, "roster":roster})
        self.assertFalse(Account.objects.filter(email="good@example.invalid").exists())

    def test_teacher_pages(self):
        self.client.force_login(self.teacher)
        for url in (reverse("instructor"), reverse("student_edit",args=[self.student.pk]), reverse("catalog"),
                    reverse("code_new"), reverse("branding")):
            self.assertEqual(self.client.get(url).status_code,200,url)
