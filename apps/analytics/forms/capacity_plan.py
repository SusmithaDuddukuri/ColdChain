from django import forms

from ..models import CapacityPlan
from ..models import KpiDefinition


class CapacityPlanForm(forms.ModelForm):
    class Meta:
        model = CapacityPlan
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "site_name",
            "required_pallets",
            "available_pallets",
            "plan_month",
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
                    "placeholder": "Capacity Plan name",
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
            "site_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Site name",
                },
            ),
            "required_pallets": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Required pallets",
                },
            ),
            "available_pallets": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Available pallets",
                },
            ),
            "plan_month": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Plan month",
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
        clash = CapacityPlan.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another capacity plan.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_required_pallets(self):
        value = self.cleaned_data.get("required_pallets")
        if value is not None and value < 0:
            raise forms.ValidationError("Required pallets cannot be negative.")
        return value

    def clean_available_pallets(self):
        value = self.cleaned_data.get("available_pallets")
        if value is not None and value < 0:
            raise forms.ValidationError("Available pallets cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
