from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from PIL import Image
from .models import Account, ClassPeriod, ClinicSettings, Patient, Visit, Radiograph, ProcedureCode, Treatment

class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email address")
    def clean_username(self):
        return self.cleaned_data["username"].lower()

class FormStyle(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            if isinstance(f, forms.DateField):
                f.widget = forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})
            elif isinstance(f.widget, forms.Textarea):
                f.widget.attrs.setdefault("rows", 3)
                f.widget.attrs["rows"] = 3

DEMOGRAPHIC_FIELDS = ["first_name", "last_name", "date_of_birth", "phone", "email", "address", "city",
                      "state", "postal_code", "emergency_contact", "emergency_phone", "prior_office",
                      "insurance", "insurance_member_id", "chief_complaint"]
HISTORY_FIELDS = ["allergies", "medications", "cardiac_history", "diabetes_history", "bleeding_history",
                  "respiratory_history", "history_notes"]
class PatientForm(FormStyle):
    class Meta:
        model = Patient
        fields = DEMOGRAPHIC_FIELDS
        labels = {"email": "Email address", "insurance": "Insurance carrier / plan",
                  "address": "Street address", "insurance_member_id": "Member ID",
                  "prior_office": "Previous dental office"}
    def clean_date_of_birth(self):
        date = self.cleaned_data.get("date_of_birth")
        if date and date > timezone.localdate():
            raise ValidationError("Date of birth cannot be in the future.")
        return date

class HistoryForm(FormStyle):
    class Meta:
        model = Patient
        fields = HISTORY_FIELDS
        labels = {"history_notes": "Additional medical / dental history"}
        help_texts = {"allergies": "Record reported allergies or explicitly note none; blank means not supplied.",
                      "medications": "List reported medications or explicitly note none."}

class VisitForm(FormStyle):
    class Meta:
        model = Visit
        fields = ["date", "reason", "provider", "blood_pressure", "pulse", "temperature", "respiration",
                  "subjective", "objective", "assessment", "plan", "clinical_note"]
        labels = {"pulse": "Pulse (bpm)", "temperature": "Temperature (°F)", "respiration": "Respirations/min",
                  "subjective": "S — Subjective", "objective": "O — Objective", "assessment": "A — Assessment",
                  "plan": "P — Plan", "clinical_note": "Additional clinical note"}
        widgets = {k: forms.Textarea(attrs={"rows": 3}) for k in ("subjective","objective","assessment","plan","clinical_note")}

class RadiographForm(FormStyle):
    educational = forms.BooleanField(label="I confirm this is fictional or authorized, de-identified educational material.")
    class Meta:
        model = Radiograph
        fields = ["title", "image_type", "acquired_on", "source", "region", "notes", "file"]
        labels = {"file": "JPEG or PNG file", "acquired_on": "Acquisition date", "region": "Tooth / region"}
        widgets = {"file": forms.FileInput(attrs={"accept": "image/jpeg,image/png"})}
    def clean_file(self):
        file = self.cleaned_data["file"]
        if file.size > 12 * 1024 * 1024:
            raise ValidationError("Choose an image smaller than 12 MB.")
        try:
            with Image.open(file) as img:
                fmt = img.format
                if fmt not in ("JPEG", "PNG") or img.width * img.height > 20_000_000:
                    raise ValidationError("Use a JPEG or PNG of at most 20 megapixels.")
                img.load()
            file.seek(0)
            file.name = "image." + ("jpg" if fmt == "JPEG" else "png")
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            raise ValidationError("Could not decode this image.") from exc
        return file

class RadiographMetadataForm(FormStyle):
    class Meta:
        model = Radiograph
        fields = ["title", "image_type", "acquired_on", "source", "region", "notes"]

class TreatmentForm(FormStyle):
    procedure = forms.ModelChoiceField(queryset=ProcedureCode.objects.none(), required=False,
                                      label="Procedure code")
    class Meta:
        model = Treatment
        fields = ["procedure", "date", "status", "tooth", "surfaces", "notes"]
        labels = {"tooth": "Tooth number (1–32)", "surfaces": "Surface(s)"}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["procedure"].queryset = ProcedureCode.objects.filter(active=True)
        if self.instance.pk and self.instance.code:
            self.fields["procedure"].help_text = f"Leave blank to retain {self.instance.code} — {self.instance.description}."
        else:
            self.fields["procedure"].required = True
    def save(self, commit=True):
        obj = super().save(commit=False)
        entry = self.cleaned_data["procedure"]
        if entry:
            obj.code, obj.description = entry.code, entry.description
        if commit:
            obj.save()
        return obj

class ClassForm(FormStyle):
    class Meta:
        model = ClassPeriod
        fields = ["name"]
        labels = {"name": "Class period name"}

class StudentForm(FormStyle):
    class Meta:
        model = Account
        fields = ["first_name", "last_name", "email", "class_period", "is_active"]
        labels = {"is_active": "Account enabled"}
    def clean_email(self):
        return self.cleaned_data["email"].lower()

class CodeForm(FormStyle):
    class Meta:
        model = ProcedureCode
        fields = ["code", "description", "active"]
    def clean_code(self):
        return self.cleaned_data["code"].strip().upper()

class ClinicForm(FormStyle):
    class Meta:
        model = ClinicSettings
        fields = ["name"]
        labels = {"name": "Simulated clinic name"}
