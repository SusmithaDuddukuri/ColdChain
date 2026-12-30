from django import forms

from ..models import ShipmentException
from ..models import Shipment


class ShipmentExceptionForm(forms.ModelForm):
    class Meta:
        model = ShipmentException
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "delay_hours",
            "root_cause",
            "customer_informed",
            "loss_inr",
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
                    "placeholder": "Shipment Exception name",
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
            "delay_hours": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Delay hours",
                },
            ),
            "root_cause": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Root cause",
                },
            ),
            "customer_informed": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Customer informed",
                },
            ),
            "loss_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Loss (₹)",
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
        clash = ShipmentException.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another shipment exception.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_delay_hours(self):
        value = self.cleaned_data.get("delay_hours")
        if value is not None and value < 0:
            raise forms.ValidationError("Delay hours cannot be negative.")
        return value

    def clean_loss_inr(self):
        value = self.cleaned_data.get("loss_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Loss (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
