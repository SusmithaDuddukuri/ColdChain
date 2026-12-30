from django import forms

from ..models import ThermalStorage
from ..models import EnergyMeter


class ThermalStorageForm(forms.ModelForm):
    class Meta:
        model = ThermalStorage
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "storage_kwh",
            "medium_name",
            "charge_percent",
            "phase_temp_c",
            "owner_name",
            "priority_rank",
            "review_on",
            "reference_url",
            "notes",
        ]
        widgets = {
            "code": forms.TextInput(
                attrs={
                    "class": "input",
                    "placeholder": "Unique code",
                    "autocomplete": "off",
                },
            ),
            "name": forms.TextInput(
                attrs={
                    "class": "input",
                    "placeholder": "Thermal Storage name",
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": "input",
                },
            ),
            "parent": forms.Select(
                attrs={
                    "class": "input",
                },
            ),
            "storage_kwh": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Storage (kWh)",
                },
            ),
            "medium_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Medium name",
                },
            ),
            "charge_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Charge (%)",
                },
            ),
            "phase_temp_c": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Phase temp (°C)",
                },
            ),
            "owner_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Owner name",
                },
            ),
            "priority_rank": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Priority rank",
                },
            ),
            "review_on": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Review on",
                },
                format="%Y-%m-%d",
            ),
            "reference_url": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Reference url",
                },
            ),
            "notes": forms.Textarea(
                attrs={
                    "class": "input",
                    "rows": "4",
                    "aria-label": "Notes",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["parent"].queryset = EnergyMeter.objects.order_by("code")
        self.fields["parent"].empty_label = "No energy meter selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = ThermalStorage.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another thermal storage.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_storage_kwh(self):
        value = self.cleaned_data.get("storage_kwh")
        if value is not None and value < 0:
            raise forms.ValidationError("Storage (kWh) cannot be negative.")
        return value

    def clean_charge_percent(self):
        value = self.cleaned_data.get("charge_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Charge (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Charge (%) cannot be more than 100.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
