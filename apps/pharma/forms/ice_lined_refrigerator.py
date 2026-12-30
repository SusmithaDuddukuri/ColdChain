from django import forms

from ..models import IceLinedRefrigerator
from ..models import VaccineLot


class IceLinedRefrigeratorForm(forms.ModelForm):
    class Meta:
        model = IceLinedRefrigerator
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "capacity_litres",
            "holdover_hours",
            "current_temp_c",
            "solar_powered",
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
                    "placeholder": "Ice Lined Refrigerator name",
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
            "capacity_litres": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Capacity litres",
                },
            ),
            "holdover_hours": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Holdover hours",
                },
            ),
            "current_temp_c": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Current temp (°C)",
                },
            ),
            "solar_powered": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Solar powered",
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
        self.fields["parent"].queryset = VaccineLot.objects.order_by("code")
        self.fields["parent"].empty_label = "No vaccine lot selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = IceLinedRefrigerator.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another ice lined refrigerator.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_capacity_litres(self):
        value = self.cleaned_data.get("capacity_litres")
        if value is not None and value < 0:
            raise forms.ValidationError("Capacity litres cannot be negative.")
        return value

    def clean_holdover_hours(self):
        value = self.cleaned_data.get("holdover_hours")
        if value is not None and value < 0:
            raise forms.ValidationError("Holdover hours cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
