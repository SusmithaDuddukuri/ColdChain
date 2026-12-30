from django import forms

from ..models import SustainabilityGoal
from ..models import EnergyMeter


class SustainabilityGoalForm(forms.ModelForm):
    class Meta:
        model = SustainabilityGoal
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "target_percent",
            "achieved_percent",
            "target_date",
            "sponsor_name",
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
                    "placeholder": "Sustainability Goal name",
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
            "target_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Target (%)",
                },
            ),
            "achieved_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Achieved (%)",
                },
            ),
            "target_date": forms.DateInput(
                attrs={
                    "class": "input",
                    "type": "date",
                    "aria-label": "Target date",
                },
                format="%Y-%m-%d",
            ),
            "sponsor_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Sponsor name",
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
        self.fields["parent"].queryset = EnergyMeter.objects.order_by("code")
        self.fields["parent"].empty_label = "No energy meter selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = SustainabilityGoal.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another sustainability goal.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_target_percent(self):
        value = self.cleaned_data.get("target_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Target (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Target (%) cannot be more than 100.")
        return value

    def clean_achieved_percent(self):
        value = self.cleaned_data.get("achieved_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Achieved (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Achieved (%) cannot be more than 100.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
