from django import forms

from ..models import DryIceOrder
from ..models import Supplier


class DryIceOrderForm(forms.ModelForm):
    class Meta:
        model = DryIceOrder
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "quantity_kg",
            "pellet_size_mm",
            "delivery_date",
            "price_inr",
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
                    "placeholder": "Dry Ice Order name",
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
            "quantity_kg": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Quantity (kg)",
                },
            ),
            "pellet_size_mm": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Pellet size mm",
                },
            ),
            "delivery_date": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Delivery date",
                },
                format="%Y-%m-%d",
            ),
            "price_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Price (₹)",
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
        clash = DryIceOrder.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another dry ice order.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_quantity_kg(self):
        value = self.cleaned_data.get("quantity_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Quantity (kg) cannot be negative.")
        return value

    def clean_pellet_size_mm(self):
        value = self.cleaned_data.get("pellet_size_mm")
        if value is not None and value < 0:
            raise forms.ValidationError("Pellet size mm cannot be negative.")
        return value

    def clean_price_inr(self):
        value = self.cleaned_data.get("price_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Price (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
