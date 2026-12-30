from django import forms

from ..models import WastageRecord
from ..models import VaccineLot


class WastageRecordForm(forms.ModelForm):
    class Meta:
        model = WastageRecord
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "wasted_doses",
            "wastage_reason",
            "session_ref",
            "preventable",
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
                    "placeholder": "Wastage Record name",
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
            "wasted_doses": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Wasted doses",
                },
            ),
            "wastage_reason": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Wastage reason",
                },
            ),
            "session_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Session ref",
                },
            ),
            "preventable": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Preventable",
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
        self.fields["parent"].queryset = VaccineLot.objects.order_by("code")
        self.fields["parent"].empty_label = "No vaccine lot selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = WastageRecord.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another wastage record.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_wasted_doses(self):
        value = self.cleaned_data.get("wasted_doses")
        if value is not None and value < 0:
            raise forms.ValidationError("Wasted doses cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
