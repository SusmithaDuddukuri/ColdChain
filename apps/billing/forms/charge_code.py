from django import forms

from ..models import ChargeCode
from ..models import Invoice


class ChargeCodeForm(forms.ModelForm):
    class Meta:
        model = ChargeCode
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "unit_rate_inr",
            "tax_percent",
            "unit_basis",
            "surcharge",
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
                    "placeholder": "Charge Code name",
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
            "unit_rate_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Unit rate (₹)",
                },
            ),
            "tax_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Tax (%)",
                },
            ),
            "unit_basis": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Unit basis",
                },
            ),
            "surcharge": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Surcharge",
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
        clash = ChargeCode.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another charge code.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_unit_rate_inr(self):
        value = self.cleaned_data.get("unit_rate_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Unit rate (₹) cannot be negative.")
        return value

    def clean_tax_percent(self):
        value = self.cleaned_data.get("tax_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Tax (%) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
