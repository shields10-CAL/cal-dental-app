import base64
import csv
import io
import secrets
from functools import wraps
from pathlib import Path
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.db.models import Max, Q
from django.http import FileResponse, Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_POST
from .forms import (ClassForm, ClinicForm, CodeForm, HistoryForm, LoginForm, PatientForm,
                    RadiographForm, RadiographMetadataForm, StudentForm, TreatmentForm, VisitForm)
from .models import Account, ClassPeriod, ClinicSettings, Patient, ProcedureCode, Radiograph, Treatment, Visit
from .services import changes, lock_account, publish, record_change, reset_office, restore_patient

class SignIn(LoginView):
    authentication_form = LoginForm
    redirect_authenticated_user = True

@login_required
def password_change(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.must_change_password = False
        user.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Password updated.")
        return redirect("patients")
    return render(request, "registration/password_change.html", {"form": form})

def teacher_only(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise Http404
        return view(request, *args, **kwargs)
    return wrapped

def owned_patient(request, pk):
    return get_object_or_404(Patient, owner=request.user, pk=pk)

def patient_url(patient, section="overview"):
    return reverse("patient", args=[patient.pk, section])

SECTIONS = [
    ("overview", "Overview"), ("demographics", "Demographics"), ("history", "Medical history"),
    ("imaging", "Imaging"), ("odontogram", "Dental chart"), ("periodontal", "Periodontal"),
    ("visits", "Visits & notes"), ("treatment", "Treatment plan"), ("activity", "Change history"),
]

@login_required
def patients(request):
    term = request.GET.get("q", "").strip()
    source = request.user.patients.annotate(last_visit=Max("visits__date"))
    if term:
        filters = Q()
        for word in term.split():
            filters &= Q(first_name__icontains=word) | Q(last_name__icontains=word)
        if term.upper().startswith("PT-"):
            prefix = term[3:].lower()
            source = [p for p in source if p.id.hex.startswith(prefix)]
        else:
            source = source.filter(filters)
    return render(request, "office/patients.html", {"patients": source, "q": term,
        "total": request.user.patients.count(), "nav": "patients"})

@login_required
@transaction.atomic
def patient_new(request):
    form = PatientForm(request.POST or None)
    duplicate = False
    if request.method == "POST" and form.is_valid():
        lock_account(request.user)
        duplicate = request.user.patients.filter(
            first_name__iexact=form.cleaned_data["first_name"],
            last_name__iexact=form.cleaned_data["last_name"],
            date_of_birth=form.cleaned_data["date_of_birth"]).exists()
        if not duplicate or request.POST.get("confirm_duplicate") == "yes":
            obj = form.save(commit=False)
            obj.owner = request.user
            obj.save()
            record_change(obj, request.user, "Created patient record")
            messages.success(request, "Patient created.")
            return redirect(patient_url(obj))
    return render(request, "office/new_patient.html", {"form": form, "duplicate": duplicate, "nav": "patients"})

def check_revision(request, patient):
    return request.POST.get("revision") == str(patient.revision)

@login_required
@transaction.atomic
def patient(request, pk, section):
    if section not in dict(SECTIONS):
        raise Http404
    if request.method == "POST":
        lock_account(request.user)
    obj = owned_patient(request, pk)
    form = None
    selected = None
    ctx = {"patient": obj, "section": section, "tabs": SECTIONS, "nav": "patients"}
    if section in ("demographics", "history"):
        form_class = PatientForm if section == "demographics" else HistoryForm
        form = form_class(request.POST or None, instance=obj)
        if request.method == "POST" and form.is_valid():
            if not check_revision(request, obj):
                form.add_error(None, "This record changed since you opened it. Reload and reapply your changes.")
            else:
                form.save()
                record_change(obj, request.user, "Updated demographics" if section == "demographics" else "Updated medical history")
                messages.success(request, "Patient record saved.")
                return redirect(patient_url(obj, section))
    elif section in ("visits", "imaging", "treatment"):
        related, form_class = {"visits": ("visits", VisitForm), "imaging": ("images", RadiographForm),
                               "treatment": ("treatments", TreatmentForm)}[section]
        child_id = request.POST.get("item") if request.method == "POST" else request.GET.get("edit")
        if child_id:
            try:
                selected = get_object_or_404(getattr(obj, related), pk=child_id)
            except ValidationError:
                raise Http404
        if section == "imaging" and selected:
            form_class = RadiographMetadataForm
        if request.method == "POST":
            if not check_revision(request, obj):
                messages.error(request, "The record changed. Reload and reapply your changes.")
                return redirect(patient_url(obj, section))
            if request.POST.get("action") == "remove":
                if not selected:
                    return HttpResponseBadRequest("No item selected.")
                selected.delete()
                record_change(obj, request.user, "Removed " + {"visits": "visit", "imaging": "radiograph", "treatment": "procedure"}[section])
                messages.success(request, "Record removed.")
                return redirect(patient_url(obj, section))
        form = form_class(request.POST or None, request.FILES or None, instance=selected)
        if request.method == "POST" and form.is_valid():
            item = form.save(commit=False)
            item.patient = obj
            item.save()
            record_change(obj, request.user, ("Updated " if selected else "Added ") + {
                "visits": "visit: " + getattr(item, "reason", ""),
                "imaging": "radiograph: " + getattr(item, "title", ""),
                "treatment": "procedure: " + getattr(item, "description", ""),
            }[section])
            messages.success(request, "Record saved.")
            return redirect(patient_url(obj, section) + ("?image=" + str(item.pk) if section == "imaging" else ""))
        ctx["show_form"] = bool(selected or request.GET.get("new") or request.method == "POST")
        if section == "imaging":
            image_id = request.GET.get("image")
            try:
                ctx["viewing"] = (get_object_or_404(obj.images, pk=image_id) if image_id else obj.images.first())
            except ValidationError:
                raise Http404
    ctx.update(form=form, selected=selected)
    if section == "activity":
        ctx["changes"] = changes(obj)
    if section == "overview":
        ctx["latest_visit"] = obj.visits.first()
        ctx["counts"] = {"visits": obj.visits.count(), "images": obj.images.count(),
                         "treatment": obj.treatments.count()}
    return render(request, "office/patient.html", ctx)

@login_required
def image_file(request, pk, image_id):
    obj = owned_patient(request, pk)
    image = get_object_or_404(obj.images, pk=image_id)
    try:
        stream = image.file.open("rb")
    except FileNotFoundError:
        raise Http404
    mime = "image/png" if Path(image.file.name).suffix == ".png" else "image/jpeg"
    return FileResponse(stream, content_type=mime)

@login_required
def report(request, pk):
    obj = owned_patient(request, pk)
    ctx = {"patient": obj, "changes": changes(obj), "generated": timezone.now(),
           "student": request.user.display_name}
    if request.GET.get("format") != "pdf":
        return render(request, "office/report_preview.html", ctx)
    # Only authorized file contents embedded as data URIs; no arbitrary URL fetching.
    from weasyprint import HTML
    from weasyprint.urls import URLFetcher, FatalURLFetchingError
    class DataOnlyFetcher(URLFetcher):
        def fetch(self, url, headers=None):
            if not url.startswith("data:"):
                raise FatalURLFetchingError("External report resources are disabled.")
            return super().fetch(url, headers)
    images = []
    for image in obj.images.all():
        with image.file.open("rb") as f:
            data = base64.b64encode(f.read()).decode("ascii")
        mime = "image/png" if Path(image.file.name).suffix == ".png" else "image/jpeg"
        images.append({"record": image, "uri": f"data:{mime};base64,{data}"})
    ctx["report_images"] = images
    html = render_to_string("office/report_pdf.html", ctx, request=request)
    pdf = HTML(string=html, url_fetcher=DataOnlyFetcher()).write_pdf()
    name = slugify(request.user.display_name) + "-" + slugify(obj.full_name) + "-draft.pdf"
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{name}"'
    return response

@teacher_only
def instructor(request):
    period_id = request.GET.get("period", "")
    students = Account.objects.filter(is_staff=False).select_related("class_period")
    if period_id.isdigit():
        students = students.filter(class_period_id=int(period_id))
    return render(request, "office/instructor.html", {"nav": "instructor",
        "students": students.order_by("last_name", "first_name"), "periods": ClassPeriod.objects.all(),
        "period_id": period_id, "master_count": request.user.patients.count(),
        "class_form": ClassForm(), "roster_errors": []})

@teacher_only
@require_POST
def class_new(request):
    form = ClassForm(request.POST)
    if form.is_valid():
        period = form.save()
        messages.success(request, "Class period created.")
        return redirect(reverse("instructor") + f"?period={period.pk}")
    messages.error(request, " ".join(e for es in form.errors.values() for e in es))
    return redirect("instructor")

def credentials_csv(rows):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="temporary-credentials.csv"'
    writer = csv.writer(response)
    writer.writerow(["first_name", "last_name", "email", "temporary_password"])
    def spreadsheet_safe(value):
        value = str(value)
        return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r", "\n")) else value
    for row in rows:
        writer.writerow([spreadsheet_safe(val) for val in row])
    return response

@teacher_only
@require_POST
def roster_import(request):
    period = get_object_or_404(ClassPeriod, pk=request.POST.get("period"))
    file = request.FILES.get("roster")
    errors, results = [], []
    if not file or file.size > 200_000:
        errors.append("Upload a CSV smaller than 200 KB.")
    else:
        try:
            raw = file.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(raw))
            if not {"first_name", "last_name", "email"}.issubset(reader.fieldnames or []):
                raise ValueError("CSV headers must include first_name, last_name, email.")
            seen = set()
            for line, row in enumerate(reader, 2):
                first, last, email = [(row.get(k) or "").strip() for k in ("first_name","last_name","email")]
                email = email.lower()
                if not first or not last or len(first) > 150 or len(last) > 150 or len(email) > 254:
                    errors.append(f"Row {line}: invalid name or email.")
                    continue
                try:
                    validate_email(email)
                except ValidationError:
                    errors.append(f"Row {line}: invalid email.")
                    continue
                if email in seen or Account.objects.filter(email=email).exists():
                    errors.append(f"Row {line}: email already exists or is duplicated.")
                seen.add(email)
                results.append((first, last, email))
            if not results:
                errors.append("No student rows found.")
            if len(results) > 100:
                errors.append("Import at most 100 students at once.")
        except (UnicodeError, csv.Error, ValueError) as exc:
            errors.append(str(exc))
    if errors:
        for error in errors[:10]:
            messages.error(request, error)
        return redirect(reverse("instructor") + f"?period={period.pk}")
    rows = []
    try:
        with transaction.atomic():
            lock_account(request.user)
            for first, last, email in results:
                password = secrets.token_urlsafe(16)
                student = Account.objects.create_user(email, password, first_name=first, last_name=last,
                              class_period=period, must_change_password=True)
                publish(request.user, student)
                rows.append((first, last, email, password))
    except IntegrityError:
        messages.error(request, "An email was added concurrently. No students were imported.")
        return redirect("instructor")
    return credentials_csv(rows)

@teacher_only
@transaction.atomic
def student_edit(request, pk):
    student = get_object_or_404(Account, pk=pk, is_staff=False)
    if request.method == "POST":
        lock_account(student)
        student.refresh_from_db()
        if request.POST.get("action") == "password":
            password = secrets.token_urlsafe(16)
            student.set_password(password)
            student.must_change_password = True
            student.save(update_fields=["password", "must_change_password"])
            return credentials_csv([(student.first_name, student.last_name, student.email, password)])
    form = StudentForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Student updated.")
        return redirect("instructor")
    return render(request, "office/student.html", {"nav": "instructor", "student": student, "form": form,
                    "master_patients": request.user.patients.all()})

@teacher_only
@require_POST
def office_action(request):
    action = request.POST.get("action")
    ids = request.POST.getlist("students")
    if action not in ("publish", "reset", "restore") or not ids or any(not i.isdigit() for i in ids):
        messages.error(request, "Select at least one student and an action.")
        return redirect("instructor")
    students = list(Account.objects.filter(is_staff=False, is_active=True, pk__in=ids).order_by("pk"))
    if not students or len(students) != len(set(ids)):
        messages.error(request, "Selection no longer valid. Disabled accounts cannot be changed in bulk.")
        return redirect("instructor")
    master = None
    if action == "restore":
        if len(students) != 1:
            return HttpResponseBadRequest("Select one student for patient restore.")
        master = get_object_or_404(request.user.patients, pk=request.POST.get("master"))
    if request.POST.get("confirmed") != "yes":
        return render(request, "office/confirm.html", {"students": students, "action": action,
                                                        "master": master, "nav": "instructor"})
    with transaction.atomic():
        lock_account(request.user)
        for student in students:
            if action == "publish":
                publish(request.user, student)
            elif action == "reset":
                reset_office(request.user, student)
            else:
                restore_patient(request.user, student, master)
    messages.success(request, {"publish": "New master patients published.", "reset": "Selected offices reset and archived.",
                               "restore": "Patient restored; prior record archived."}[action])
    return redirect("instructor")

@teacher_only
def catalog(request):
    term = request.GET.get("q", "").strip()
    entries = ProcedureCode.objects.filter(Q(code__icontains=term) | Q(description__icontains=term))
    return render(request, "office/catalog.html", {"entries": entries, "q": term, "nav": "catalog"})

@teacher_only
def code_edit(request, pk=None):
    entry = get_object_or_404(ProcedureCode, pk=pk) if pk else None
    form = CodeForm(request.POST or None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Procedure catalog saved.")
        return redirect("catalog")
    return render(request, "office/form_page.html", {"form": form, "heading": "Edit procedure" if entry else "New procedure",
                                                        "back": reverse("catalog"), "nav": "catalog"})

@teacher_only
def branding(request):
    setting, _ = ClinicSettings.objects.get_or_create(pk=1)
    form = ClinicForm(request.POST or None, instance=setting)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Clinic name saved.")
        return redirect("instructor")
    return render(request, "office/form_page.html", {"form": form, "heading": "Clinic branding",
                                                        "back": reverse("instructor"), "nav": "instructor"})
