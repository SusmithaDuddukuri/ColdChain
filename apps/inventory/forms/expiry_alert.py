from django import forms

from ..models import ExpiryAlert
from ..models import Product


class ExpiryAlertForm(forms.ModelForm):
    class Meta:
        model = ExpiryAlert
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "days_left",
            "affected_qty",
            "action_taken",
            "disposal_needed",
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
                    "placeholder": "Expiry Alert name",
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
            "days_left": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Days left",
                },
            ),
            "affected_qty": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Affected qty",
                },
            ),
            "action_taken": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Action taken",
                },
            ),
            "disposal_needed": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Disposal needed",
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
        self.fields["parent"].queryset = Product.objects.order_by("code")
        self.fields["parent"].empty_label = "No product selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = ExpiryAlert.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another expiry alert.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_days_left(self):
        value = self.cleaned_data.get("days_left")
        if value is not None and value < 0:
            raise forms.ValidationError("Days left cannot be negative.")
        return value

    def clean_affected_qty(self):
        value = self.cleaned_data.get("affected_qty")
        if value is not None and value < 0:
            raise forms.ValidationError("Affected qty cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
