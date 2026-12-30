from django import forms

from ..models import CoolantStock
from ..models import Supplier


class CoolantStockForm(forms.ModelForm):
    class Meta:
        model = CoolantStock
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "gel_pack_count",
            "phase_temp_c",
            "pack_weight_g",
            "reusable",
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
                    "placeholder": "Coolant Stock name",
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
            "gel_pack_count": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Gel pack count",
                },
            ),
            "phase_temp_c": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Phase temp (°C)",
                },
            ),
            "pack_weight_g": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Pack weight g",
                },
            ),
            "reusable": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Reusable",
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
        clash = CoolantStock.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another coolant stock.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_pack_weight_g(self):
        value = self.cleaned_data.get("pack_weight_g")
        if value is not None and value < 0:
            raise forms.ValidationError("Pack weight g cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
