from django import forms

from ..models import RefrigerantLog
from ..models import EnergyMeter


class RefrigerantLogForm(forms.ModelForm):
    class Meta:
        model = RefrigerantLog
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "gas_name",
            "added_kg",
            "recovered_kg",
            "leak_found",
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
                    "placeholder": "Refrigerant Log name",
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
            "gas_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Gas name",
                },
            ),
            "added_kg": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Added (kg)",
                },
            ),
            "recovered_kg": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Recovered (kg)",
                },
            ),
            "leak_found": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Leak found",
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
        clash = RefrigerantLog.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another refrigerant log.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_added_kg(self):
        value = self.cleaned_data.get("added_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Added (kg) cannot be negative.")
        return value

    def clean_recovered_kg(self):
        value = self.cleaned_data.get("recovered_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Recovered (kg) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
