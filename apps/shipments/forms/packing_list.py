from django import forms

from ..models import PackingList
from ..models import Shipment


class PackingListForm(forms.ModelForm):
    class Meta:
        model = PackingList
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "box_count",
            "gross_kg",
            "net_kg",
            "dry_ice_kg",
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
                    "placeholder": "Packing List name",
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
            "box_count": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Box count",
                },
            ),
            "gross_kg": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Gross (kg)",
                },
            ),
            "net_kg": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Net (kg)",
                },
            ),
            "dry_ice_kg": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Dry ice (kg)",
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
        clash = PackingList.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another packing list.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_gross_kg(self):
        value = self.cleaned_data.get("gross_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Gross (kg) cannot be negative.")
        return value

    def clean_net_kg(self):
        value = self.cleaned_data.get("net_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Net (kg) cannot be negative.")
        return value

    def clean_dry_ice_kg(self):
        value = self.cleaned_data.get("dry_ice_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Dry ice (kg) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
