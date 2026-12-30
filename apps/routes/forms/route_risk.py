from django import forms

from ..models import RouteRisk
from ..models import Route


class RouteRiskForm(forms.ModelForm):
    class Meta:
        model = RouteRisk
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "risk_score",
            "hazard_type",
            "mitigation_text",
            "monsoon_prone",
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
                    "placeholder": "Route Risk name",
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
            "risk_score": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Risk score",
                },
            ),
            "hazard_type": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Hazard type",
                },
            ),
            "mitigation_text": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Mitigation text",
                },
            ),
            "monsoon_prone": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Monsoon prone",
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
        self.fields["parent"].queryset = Route.objects.order_by("code")
        self.fields["parent"].empty_label = "No route selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = RouteRisk.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another route risk.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_risk_score(self):
        value = self.cleaned_data.get("risk_score")
        if value is not None and value < 0:
            raise forms.ValidationError("Risk score cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
