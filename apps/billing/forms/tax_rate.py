from django import forms

from ..models import TaxRate
from ..models import Invoice


class TaxRateForm(forms.ModelForm):
    class Meta:
        model = TaxRate
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "rate_percent",
            "region_name",
            "valid_from",
            "inclusive",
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
                    "placeholder": "Tax Rate name",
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
            "rate_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Rate (%)",
                },
            ),
            "region_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Region name",
                },
            ),
            "valid_from": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Valid from",
                },
                format="%Y-%m-%d",
            ),
            "inclusive": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Inclusive",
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
        self.fields["parent"].queryset = Invoice.objects.order_by("code")
        self.fields["parent"].empty_label = "No invoice selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = TaxRate.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another tax rate.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_rate_percent(self):
        value = self.cleaned_data.get("rate_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Rate (%) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
