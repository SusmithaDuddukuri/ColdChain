from django import forms

from ..models import RipeningChamber
from ..models import FoodProducer


class RipeningChamberForm(forms.ModelForm):
    class Meta:
        model = RipeningChamber
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "ethylene_ppm",
            "humidity_percent",
            "target_temp_c",
            "crate_capacity",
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
                    "placeholder": "Ripening Chamber name",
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
            "ethylene_ppm": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Ethylene ppm",
                },
            ),
            "humidity_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Humidity (%)",
                },
            ),
            "target_temp_c": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Target temp (°C)",
                },
            ),
            "crate_capacity": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Crate capacity",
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
        clash = RipeningChamber.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another ripening chamber.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_ethylene_ppm(self):
        value = self.cleaned_data.get("ethylene_ppm")
        if value is not None and value < 0:
            raise forms.ValidationError("Ethylene ppm cannot be negative.")
        return value

    def clean_humidity_percent(self):
        value = self.cleaned_data.get("humidity_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Humidity (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Humidity (%) cannot be more than 100.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
