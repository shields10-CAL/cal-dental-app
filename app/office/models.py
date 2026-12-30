import uuid
from pathlib import Path
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone

class ClassPeriod(models.Model):
    name = models.CharField(max_length=80, unique=True)
    class Meta:
        ordering = ["name"]
    def __str__(self):
        return self.name

class AccountManager(BaseUserManager):
    use_in_migrations = True
    def create_user(self, email, password=None, **fields):
        if not email:
            raise ValueError("An email address is required.")
        user = self.model(email=self.normalize_email(email).lower(), **fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    def create_superuser(self, email, password=None, **fields):
        fields.update(is_staff=True, is_superuser=True)
        return self.create_user(email, password, **fields)

class Account(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    class_period = models.ForeignKey(ClassPeriod, null=True, blank=True, on_delete=models.PROTECT)
    must_change_password = models.BooleanField(default=False)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = AccountManager()
    @property
    def display_name(self):
        return self.get_full_name() or self.email

class ClinicSettings(models.Model):
    name = models.CharField(max_length=100, default="CAL Dental Charting")

HISTORY_CHOICES = [("", "Not supplied"), ("yes", "Yes"), ("no", "No"), ("unknown", "Unknown")]

class Patient(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(Account, related_name="patients", on_delete=models.PROTECT)
    master_id = models.UUIDField(null=True, blank=True, editable=False)
    baseline = models.JSONField(null=True, blank=True, editable=False)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    date_of_birth = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=80, blank=True)
    state = models.CharField(max_length=50, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    emergency_contact = models.CharField(max_length=120, blank=True)
    emergency_phone = models.CharField(max_length=40, blank=True)
    prior_office = models.CharField(max_length=120, blank=True)
    insurance = models.CharField(max_length=120, blank=True)
    insurance_member_id = models.CharField(max_length=80, blank=True)
    chief_complaint = models.TextField(blank=True)
    allergies = models.TextField(blank=True)
    medications = models.TextField(blank=True)
    cardiac_history = models.CharField(max_length=7, choices=HISTORY_CHOICES, blank=True)
    diabetes_history = models.CharField(max_length=7, choices=HISTORY_CHOICES, blank=True)
    bleeding_history = models.CharField(max_length=7, choices=HISTORY_CHOICES, blank=True)
    respiratory_history = models.CharField(max_length=7, choices=HISTORY_CHOICES, blank=True)
    history_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    revision = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ["last_name", "first_name"]
        constraints = [models.UniqueConstraint(fields=["owner", "master_id"], name="unique_master_copy")]
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    @property
    def initials(self):
        return (self.first_name[:1] + self.last_name[:1]).upper()
    @property
    def record_number(self):
        return "PT-" + self.id.hex[:8].upper()
    @property
    def age(self):
        if self.date_of_birth:
            today = timezone.localdate()
            return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        return None
    def __str__(self):
        return self.full_name

class Visit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, related_name="visits", on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate)
    reason = models.CharField(max_length=140)
    provider = models.CharField(max_length=100, blank=True)
    blood_pressure = models.CharField(max_length=30, blank=True)
    pulse = models.PositiveSmallIntegerField(null=True, blank=True)
    temperature = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    respiration = models.PositiveSmallIntegerField(null=True, blank=True)
    subjective = models.TextField(blank=True)
    objective = models.TextField(blank=True)
    assessment = models.TextField(blank=True)
    plan = models.TextField(blank=True)
    clinical_note = models.TextField(blank=True)
    class Meta:
        ordering = ["-date", "id"]

def private_image_path(instance, filename):
    return f"radiographs/{uuid.uuid4().hex}{Path(filename).suffix.lower()}"

class Radiograph(models.Model):
    TYPE = [("bitewing", "Bitewing"), ("periapical", "Periapical"), ("panoramic", "Panoramic"),
            ("occlusal", "Occlusal"), ("other", "Other / unspecified")]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, related_name="images", on_delete=models.CASCADE)
    file = models.ImageField(upload_to=private_image_path)
    title = models.CharField(max_length=100)
    image_type = models.CharField(max_length=15, choices=TYPE)
    acquired_on = models.DateField(null=True, blank=True)
    source = models.CharField(max_length=120, blank=True)
    region = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    imported_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-imported_at"]

class ProcedureCode(models.Model):
    code = models.CharField(max_length=30, unique=True)
    description = models.CharField(max_length=180)
    active = models.BooleanField(default=True)
    class Meta:
        ordering = ["code"]
    def __str__(self):
        return f"{self.code} — {self.description}"

class Treatment(models.Model):
    STATUS = [("recommended", "Recommended"), ("scheduled", "Scheduled"), ("completed", "Completed")]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, related_name="treatments", on_delete=models.CASCADE)
    code = models.CharField(max_length=30)
    description = models.CharField(max_length=180)
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=15, choices=STATUS, default="recommended")
    tooth = models.PositiveSmallIntegerField(null=True, blank=True,
                   validators=[MinValueValidator(1), MaxValueValidator(32)])
    surfaces = models.CharField(max_length=40, blank=True)
    notes = models.TextField(blank=True)
    class Meta:
        ordering = ["-date", "code"]

class AuditEvent(models.Model):
    patient = models.ForeignKey(Patient, related_name="events", on_delete=models.CASCADE)
    actor = models.ForeignKey(Account, on_delete=models.PROTECT)
    action = models.CharField(max_length=200)
    occurred_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-occurred_at"]

class OfficeArchive(models.Model):
    student = models.ForeignKey(Account, related_name="archives", on_delete=models.PROTECT)
    actor = models.ForeignKey(Account, related_name="+", on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    reason = models.CharField(max_length=200)
    patients = models.JSONField()
    class Meta:
        ordering = ["-created_at"]
