from django import forms

from ..models import CustomsDeclaration
from ..models import Shipment


class CustomsDeclarationForm(forms.ModelForm):
    class Meta:
        model = CustomsDeclaration
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "hs_code",
            "duty_inr",
            "port_name",
            "cleared",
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
                    "placeholder": "Customs Declaration name",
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
            "hs_code": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Hs code",
                },
            ),
            "duty_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Duty (₹)",
                },
            ),
            "port_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Port name",
                },
            ),
            "cleared": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Cleared",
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
        self.fields["parent"].queryset = Shipment.objects.order_by("code")
        self.fields["parent"].empty_label = "No shipment selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = CustomsDeclaration.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another customs declaration.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_duty_inr(self):
        value = self.cleaned_data.get("duty_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Duty (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
