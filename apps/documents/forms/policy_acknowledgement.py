from django import forms

from ..models import PolicyAcknowledgement
from ..models import DocumentFolder


class PolicyAcknowledgementForm(forms.ModelForm):
    class Meta:
        model = PolicyAcknowledgement
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "employee_ref",
            "policy_ref",
            "acknowledged_date",
            "confirmed",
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
                    "placeholder": "Policy Acknowledgement name",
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
            "employee_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Employee ref",
                },
            ),
            "policy_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Policy ref",
                },
            ),
            "acknowledged_date": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Acknowledged date",
                },
                format="%Y-%m-%d",
            ),
            "confirmed": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Confirmed",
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
        self.fields["parent"].queryset = DocumentFolder.objects.order_by("code")
        self.fields["parent"].empty_label = "No document folder selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = PolicyAcknowledgement.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another policy acknowledgement.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
