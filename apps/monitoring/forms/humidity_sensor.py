from django import forms

from ..models import HumiditySensor
from ..models import TemperatureSensor


class HumiditySensorForm(forms.ModelForm):
    class Meta:
        model = HumiditySensor
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "serial_number",
            "accuracy_percent",
            "battery_percent",
            "sample_seconds",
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
                    "placeholder": "Humidity Sensor name",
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
            "serial_number": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Serial number",
                },
            ),
            "accuracy_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Accuracy (%)",
                },
            ),
            "battery_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Battery (%)",
                },
            ),
            "sample_seconds": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Sample seconds",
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
        self.fields["parent"].queryset = TemperatureSensor.objects.order_by("code")
        self.fields["parent"].empty_label = "No temperature sensor selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = HumiditySensor.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another humidity sensor.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_accuracy_percent(self):
        value = self.cleaned_data.get("accuracy_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Accuracy (%) cannot be negative.")
        return value

    def clean_battery_percent(self):
        value = self.cleaned_data.get("battery_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Battery (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Battery (%) cannot be more than 100.")
        return value

    def clean_sample_seconds(self):
        value = self.cleaned_data.get("sample_seconds")
        if value is not None and value < 0:
            raise forms.ValidationError("Sample seconds cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
