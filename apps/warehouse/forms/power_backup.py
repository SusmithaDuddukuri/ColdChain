from django import forms

from ..models import PowerBackup
from ..models import Warehouse


class PowerBackupForm(forms.ModelForm):
    class Meta:
        model = PowerBackup
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "rating_kva",
            "fuel_hours",
            "auto_start",
            "last_load_percent",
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
                    "placeholder": "Power Backup name",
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
            "rating_kva": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Rating kva",
                },
            ),
            "fuel_hours": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Fuel hours",
                },
            ),
            "auto_start": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Auto start",
                },
            ),
            "last_load_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Last load (%)",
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
        self.fields["parent"].queryset = Warehouse.objects.order_by("code")
        self.fields["parent"].empty_label = "No warehouse selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = PowerBackup.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another power backup.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_rating_kva(self):
        value = self.cleaned_data.get("rating_kva")
        if value is not None and value < 0:
            raise forms.ValidationError("Rating kva cannot be negative.")
        return value

    def clean_fuel_hours(self):
        value = self.cleaned_data.get("fuel_hours")
        if value is not None and value < 0:
            raise forms.ValidationError("Fuel hours cannot be negative.")
        return value

    def clean_last_load_percent(self):
        value = self.cleaned_data.get("last_load_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Last load (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Last load (%) cannot be more than 100.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
