from django import forms

from ..models import PowerReading
from ..models import EnergyMeter


class PowerReadingForm(forms.ModelForm):
    class Meta:
        model = PowerReading
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "units_kwh",
            "peak_kw",
            "power_factor",
            "cost_inr",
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
                    "placeholder": "Power Reading name",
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
            "units_kwh": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Units (kWh)",
                },
            ),
            "peak_kw": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Peak (kW)",
                },
            ),
            "power_factor": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Power factor",
                },
            ),
            "cost_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Cost (₹)",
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
        clash = PowerReading.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another power reading.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_units_kwh(self):
        value = self.cleaned_data.get("units_kwh")
        if value is not None and value < 0:
            raise forms.ValidationError("Units (kWh) cannot be negative.")
        return value

    def clean_peak_kw(self):
        value = self.cleaned_data.get("peak_kw")
        if value is not None and value < 0:
            raise forms.ValidationError("Peak (kW) cannot be negative.")
        return value

    def clean_power_factor(self):
        value = self.cleaned_data.get("power_factor")
        if value is not None and value < 0:
            raise forms.ValidationError("Power factor cannot be negative.")
        return value

    def clean_cost_inr(self):
        value = self.cleaned_data.get("cost_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Cost (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
