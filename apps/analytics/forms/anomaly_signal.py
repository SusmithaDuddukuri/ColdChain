from django import forms

from ..models import AnomalySignal
from ..models import KpiDefinition


class AnomalySignalForm(forms.ModelForm):
    class Meta:
        model = AnomalySignal
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "signal_source",
            "anomaly_score",
            "false_positive",
            "reviewed_by",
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
                    "placeholder": "Anomaly Signal name",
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
            "signal_source": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Signal source",
                },
            ),
            "anomaly_score": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Anomaly score",
                },
            ),
            "false_positive": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "False positive",
                },
            ),
            "reviewed_by": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Reviewed by",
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
        self.fields["parent"].queryset = KpiDefinition.objects.order_by("code")
        self.fields["parent"].empty_label = "No kpi definition selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = AnomalySignal.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another anomaly signal.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_anomaly_score(self):
        value = self.cleaned_data.get("anomaly_score")
        if value is not None and value < 0:
            raise forms.ValidationError("Anomaly score cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
