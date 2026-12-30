from django import forms

from ..models import TripAllowance
from ..models import Vehicle


class TripAllowanceForm(forms.ModelForm):
    class Meta:
        model = TripAllowance
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "amount_inr",
            "trip_days",
            "approved",
            "payment_mode",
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
                    "placeholder": "Trip Allowance name",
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
            "amount_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Amount (₹)",
                },
            ),
            "trip_days": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Trip days",
                },
            ),
            "approved": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Approved",
                },
            ),
            "payment_mode": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Payment mode",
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
        self.fields["parent"].queryset = Vehicle.objects.order_by("code")
        self.fields["parent"].empty_label = "No vehicle selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = TripAllowance.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another trip allowance.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_amount_inr(self):
        value = self.cleaned_data.get("amount_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Amount (₹) cannot be negative.")
        return value

    def clean_trip_days(self):
        value = self.cleaned_data.get("trip_days")
        if value is not None and value < 0:
            raise forms.ValidationError("Trip days cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
