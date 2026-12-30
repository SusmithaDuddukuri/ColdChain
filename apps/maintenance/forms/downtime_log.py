from django import forms

from ..models import DowntimeLog
from ..models import ServiceWorkshop


class DowntimeLogForm(forms.ModelForm):
    class Meta:
        model = DowntimeLog
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "asset_ref",
            "lost_hours",
            "cause_text",
            "planned",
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
                    "placeholder": "Downtime Log name",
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
            "asset_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Asset ref",
                },
            ),
            "lost_hours": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Lost hours",
                },
            ),
            "cause_text": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Cause text",
                },
            ),
            "planned": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Planned",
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
        self.fields["parent"].queryset = ServiceWorkshop.objects.order_by("code")
        self.fields["parent"].empty_label = "No service workshop selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = DowntimeLog.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another downtime log.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_lost_hours(self):
        value = self.cleaned_data.get("lost_hours")
        if value is not None and value < 0:
            raise forms.ValidationError("Lost hours cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
