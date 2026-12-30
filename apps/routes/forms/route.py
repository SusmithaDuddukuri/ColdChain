from django import forms

from ..models import Route


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = [
            "code",
            "name",
            "status",
            "start_city",
            "end_city",
            "distance_km",
            "expected_hours",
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
                    "placeholder": "Route name",
                },
            ),
            "status": forms.Select(
                attrs={
                    "class": "input",
                },
            ),
            "start_city": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Start city",
                },
            ),
            "end_city": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "End city",
                },
            ),
            "distance_km": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Distance (km)",
                },
            ),
            "expected_hours": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Expected hours",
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

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = Route.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another route.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_distance_km(self):
        value = self.cleaned_data.get("distance_km")
        if value is not None and value < 0:
            raise forms.ValidationError("Distance (km) cannot be negative.")
        return value

    def clean_expected_hours(self):
        value = self.cleaned_data.get("expected_hours")
        if value is not None and value < 0:
            raise forms.ValidationError("Expected hours cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
