from django import forms

from ..models import SupplierScorecard
from ..models import Supplier


class SupplierScorecardForm(forms.ModelForm):
    class Meta:
        model = SupplierScorecard
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "delivery_percent",
            "quality_percent",
            "price_percent",
            "period_label",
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
                    "placeholder": "Supplier Scorecard name",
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
            "delivery_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Delivery (%)",
                },
            ),
            "quality_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Quality (%)",
                },
            ),
            "price_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Price (%)",
                },
            ),
            "period_label": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Period label",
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
        self.fields["parent"].queryset = Supplier.objects.order_by("code")
        self.fields["parent"].empty_label = "No supplier selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = SupplierScorecard.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another supplier scorecard.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_delivery_percent(self):
        value = self.cleaned_data.get("delivery_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Delivery (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Delivery (%) cannot be more than 100.")
        return value

    def clean_quality_percent(self):
        value = self.cleaned_data.get("quality_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Quality (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Quality (%) cannot be more than 100.")
        return value

    def clean_price_percent(self):
        value = self.cleaned_data.get("price_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Price (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Price (%) cannot be more than 100.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
