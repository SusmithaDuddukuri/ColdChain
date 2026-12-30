from django import forms

from ..models import DemandForecast
from ..models import KpiDefinition


class DemandForecastForm(forms.ModelForm):
    class Meta:
        model = DemandForecast
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "period_label",
            "forecast_qty",
            "actual_qty",
            "confidence_percent",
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
                    "placeholder": "Demand Forecast name",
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
            "period_label": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Period label",
                },
            ),
            "forecast_qty": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Forecast qty",
                },
            ),
            "actual_qty": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Actual qty",
                },
            ),
            "confidence_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Confidence (%)",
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
        clash = DemandForecast.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another demand forecast.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_forecast_qty(self):
        value = self.cleaned_data.get("forecast_qty")
        if value is not None and value < 0:
            raise forms.ValidationError("Forecast qty cannot be negative.")
        return value

    def clean_actual_qty(self):
        value = self.cleaned_data.get("actual_qty")
        if value is not None and value < 0:
            raise forms.ValidationError("Actual qty cannot be negative.")
        return value

    def clean_confidence_percent(self):
        value = self.cleaned_data.get("confidence_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Confidence (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Confidence (%) cannot be more than 100.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
