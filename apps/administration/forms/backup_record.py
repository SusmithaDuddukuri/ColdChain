from django import forms

from ..models import BackupRecord
from ..models import Branch


class BackupRecordForm(forms.ModelForm):
    class Meta:
        model = BackupRecord
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "size_mb",
            "duration_seconds",
            "storage_location",
            "verified",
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
                    "placeholder": "Backup Record name",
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
            "size_mb": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Size mb",
                },
            ),
            "duration_seconds": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Duration seconds",
                },
            ),
            "storage_location": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Storage location",
                },
            ),
            "verified": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Verified",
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
        self.fields["parent"].queryset = Branch.objects.order_by("code")
        self.fields["parent"].empty_label = "No branch selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = BackupRecord.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another backup record.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_size_mb(self):
        value = self.cleaned_data.get("size_mb")
        if value is not None and value < 0:
            raise forms.ValidationError("Size mb cannot be negative.")
        return value

    def clean_duration_seconds(self):
        value = self.cleaned_data.get("duration_seconds")
        if value is not None and value < 0:
            raise forms.ValidationError("Duration seconds cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
