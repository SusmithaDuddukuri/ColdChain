from django import forms

from ..models import TelematicsDevice
from ..models import Vehicle


class TelematicsDeviceForm(forms.ModelForm):
    class Meta:
        model = TelematicsDevice
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "imei_number",
            "firmware_version",
            "battery_percent",
            "signal_bars",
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
                    "placeholder": "Telematics Device name",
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
            "imei_number": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Imei number",
                },
            ),
            "firmware_version": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Firmware version",
                },
            ),
            "battery_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Battery (%)",
                },
            ),
            "signal_bars": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Signal bars",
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
        self.fields["parent"].queryset = Vehicle.objects.order_by("code")
        self.fields["parent"].empty_label = "No vehicle selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = TelematicsDevice.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another telematics device.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_battery_percent(self):
        value = self.cleaned_data.get("battery_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Battery (%) cannot be negative.")
        if value is not None and value > 100:
            raise forms.ValidationError("Battery (%) cannot be more than 100.")
        return value

    def clean_signal_bars(self):
        value = self.cleaned_data.get("signal_bars")
        if value is not None and value < 0:
            raise forms.ValidationError("Signal bars cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
