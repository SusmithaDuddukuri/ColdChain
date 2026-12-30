from django import forms

from ..models import RateCard
from ..models import Customer


class RateCardForm(forms.ModelForm):
    class Meta:
        model = RateCard
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "lane_name",
            "rate_per_kg_inr",
            "minimum_inr",
            "valid_until",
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
                    "placeholder": "Rate Card name",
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
            "lane_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Lane name",
                },
            ),
            "rate_per_kg_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Rate per kg (₹)",
                },
            ),
            "minimum_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Minimum (₹)",
                },
            ),
            "valid_until": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Valid until",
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
        self.fields["parent"].queryset = Customer.objects.order_by("code")
        self.fields["parent"].empty_label = "No customer selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = RateCard.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another rate card.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_rate_per_kg_inr(self):
        value = self.cleaned_data.get("rate_per_kg_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Rate per kg (₹) cannot be negative.")
        return value

    def clean_minimum_inr(self):
        value = self.cleaned_data.get("minimum_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Minimum (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
