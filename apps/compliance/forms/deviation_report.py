from django import forms

from ..models import DeviationReport
from ..models import RegulatoryStandard


class DeviationReportForm(forms.ModelForm):
    class Meta:
        model = DeviationReport
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "deviation_type",
            "batch_ref",
            "impact_score",
            "reportable",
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
                    "placeholder": "Deviation Report name",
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
            "deviation_type": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Deviation type",
                },
            ),
            "batch_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Batch ref",
                },
            ),
            "impact_score": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Impact score",
                },
            ),
            "reportable": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Reportable",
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
        self.fields["parent"].queryset = RegulatoryStandard.objects.order_by("code")
        self.fields["parent"].empty_label = "No regulatory standard selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = DeviationReport.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another deviation report.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_impact_score(self):
        value = self.cleaned_data.get("impact_score")
        if value is not None and value < 0:
            raise forms.ValidationError("Impact score cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
