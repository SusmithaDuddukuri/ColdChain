from django import forms

from ..models import ShiftRoster
from ..models import Employee


class ShiftRosterForm(forms.ModelForm):
    class Meta:
        model = ShiftRoster
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "shift_date",
            "start_hour",
            "end_hour",
            "site_name",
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
                    "placeholder": "Shift Roster name",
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
            "shift_date": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Shift date",
                },
                format="%Y-%m-%d",
            ),
            "start_hour": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Start hour",
                },
            ),
            "end_hour": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "End hour",
                },
            ),
            "site_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Site name",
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
        self.fields["parent"].queryset = Employee.objects.order_by("code")
        self.fields["parent"].empty_label = "No employee selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = ShiftRoster.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another shift roster.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_start_hour(self):
        value = self.cleaned_data.get("start_hour")
        if value is not None and value < 0:
            raise forms.ValidationError("Start hour cannot be negative.")
        return value

    def clean_end_hour(self):
        value = self.cleaned_data.get("end_hour")
        if value is not None and value < 0:
            raise forms.ValidationError("End hour cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
