from django import forms

from ..models import StockLevel
from ..models import Product


class StockLevelForm(forms.ModelForm):
    class Meta:
        model = StockLevel
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "on_hand_qty",
            "reserved_qty",
            "reorder_qty",
            "bin_code",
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
                    "placeholder": "Stock Level name",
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
            "on_hand_qty": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "On hand qty",
                },
            ),
            "reserved_qty": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Reserved qty",
                },
            ),
            "reorder_qty": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Reorder qty",
                },
            ),
            "bin_code": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Bin code",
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
        clash = StockLevel.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another stock level.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_on_hand_qty(self):
        value = self.cleaned_data.get("on_hand_qty")
        if value is not None and value < 0:
            raise forms.ValidationError("On hand qty cannot be negative.")
        return value

    def clean_reserved_qty(self):
        value = self.cleaned_data.get("reserved_qty")
        if value is not None and value < 0:
            raise forms.ValidationError("Reserved qty cannot be negative.")
        return value

    def clean_reorder_qty(self):
        value = self.cleaned_data.get("reorder_qty")
        if value is not None and value < 0:
            raise forms.ValidationError("Reorder qty cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
