from django import forms

from ..models import FoodRecallDrill
from ..models import FoodProducer


class FoodRecallDrillForm(forms.ModelForm):
    class Meta:
        model = FoodRecallDrill
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "duration_minutes",
            "traced_percent",
            "coordinator_name",
            "successful",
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
                    "placeholder": "Food Recall Drill name",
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
            "duration_minutes": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Duration (minutes)",
                },
            ),
            "traced_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Traced (%)",
                },
            ),
            "coordinator_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Coordinator name",
                },
            ),
            "successful": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Successful",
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
        self.fields["parent"].queryset = FoodProducer.objects.order_by("code")
        self.fields["parent"].empty_label = "No food producer selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = FoodRecallDrill.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another food recall drill.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_duration_minutes(self):
        value = self.cleaned_data.get("duration_minutes")
        if value is not None and value < 0:
            raise forms.ValidationError("Duration (minutes) cannot be negative.")
        return value

    def clean_traced_percent(self):
        value = self.cleaned_data.get("traced_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Traced (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Traced (%) cannot be more than 100.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
