from django import forms

from ..models import CompressorService
from ..models import ServiceWorkshop


class CompressorServiceForm(forms.ModelForm):
    class Meta:
        model = CompressorService
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "oil_level_percent",
            "pressure_bar",
            "leak_found",
            "next_due_date",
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
                    "placeholder": "Compressor Service name",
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
            "oil_level_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Oil level (%)",
                },
            ),
            "pressure_bar": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Pressure bar",
                },
            ),
            "leak_found": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Leak found",
                },
            ),
            "next_due_date": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Next due date",
                },
                format="%Y-%m-%d",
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
        self.fields["parent"].queryset = ServiceWorkshop.objects.order_by("code")
        self.fields["parent"].empty_label = "No service workshop selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = CompressorService.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another compressor service.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_oil_level_percent(self):
        value = self.cleaned_data.get("oil_level_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Oil level (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Oil level (%) cannot be more than 100.")
        return value

    def clean_pressure_bar(self):
        value = self.cleaned_data.get("pressure_bar")
        if value is not None and value < 0:
            raise forms.ValidationError("Pressure bar cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
