from django import forms

from ..models import FreightCharge
from ..models import Invoice


class FreightChargeForm(forms.ModelForm):
    class Meta:
        model = FreightCharge
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "shipment_ref",
            "base_inr",
            "fuel_surcharge_inr",
            "billable_kg",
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
                    "placeholder": "Freight Charge name",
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
            "shipment_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Shipment ref",
                },
            ),
            "base_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Base (₹)",
                },
            ),
            "fuel_surcharge_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Fuel surcharge (₹)",
                },
            ),
            "billable_kg": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Billable (kg)",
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
        clash = FreightCharge.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another freight charge.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_base_inr(self):
        value = self.cleaned_data.get("base_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Base (₹) cannot be negative.")
        return value

    def clean_fuel_surcharge_inr(self):
        value = self.cleaned_data.get("fuel_surcharge_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Fuel surcharge (₹) cannot be negative.")
        return value

    def clean_billable_kg(self):
        value = self.cleaned_data.get("billable_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Billable (kg) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
