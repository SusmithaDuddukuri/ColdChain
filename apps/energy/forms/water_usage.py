from django import forms

from ..models import WaterUsage
from ..models import EnergyMeter


class WaterUsageForm(forms.ModelForm):
    class Meta:
        model = WaterUsage
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "litres_used",
            "meter_ref",
            "recycled_litres",
            "leak_suspected",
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
                    "placeholder": "Water Usage name",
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
            "litres_used": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Litres used",
                },
            ),
            "meter_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Meter ref",
                },
            ),
            "recycled_litres": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Recycled litres",
                },
            ),
            "leak_suspected": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Leak suspected",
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
        clash = WaterUsage.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another water usage.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_litres_used(self):
        value = self.cleaned_data.get("litres_used")
        if value is not None and value < 0:
            raise forms.ValidationError("Litres used cannot be negative.")
        return value

    def clean_recycled_litres(self):
        value = self.cleaned_data.get("recycled_litres")
        if value is not None and value < 0:
            raise forms.ValidationError("Recycled litres cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
