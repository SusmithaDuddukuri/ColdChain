from django import forms

from ..models import PackagingOrder
from ..models import Supplier


class PackagingOrderForm(forms.ModelForm):
    class Meta:
        model = PackagingOrder
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "box_type",
            "quantity",
            "unit_price_inr",
            "delivery_date",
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
                    "placeholder": "Packaging Order name",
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
            "box_type": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Box type",
                },
            ),
            "quantity": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Quantity",
                },
            ),
            "unit_price_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Unit price (₹)",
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
        clash = PackagingOrder.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another packaging order.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_quantity(self):
        value = self.cleaned_data.get("quantity")
        if value is not None and value < 0:
            raise forms.ValidationError("Quantity cannot be negative.")
        return value

    def clean_unit_price_inr(self):
        value = self.cleaned_data.get("unit_price_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Unit price (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
