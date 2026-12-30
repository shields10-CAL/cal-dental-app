from .models import ClinicSettings

def clinic(request):
    name = ClinicSettings.objects.values_list("name", flat=True).first()
    return {"clinic_name": name or "CAL Dental Charting"}
