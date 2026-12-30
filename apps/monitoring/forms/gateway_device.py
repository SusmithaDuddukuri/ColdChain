from django import forms

from ..models import GatewayDevice
from ..models import TemperatureSensor


class GatewayDeviceForm(forms.ModelForm):
    class Meta:
        model = GatewayDevice
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "ip_address",
            "network_type",
            "connected_sensors",
            "uptime_hours",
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
                    "placeholder": "Gateway Device name",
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
            "ip_address": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Ip address",
                },
            ),
            "network_type": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Network type",
                },
            ),
            "connected_sensors": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Connected sensors",
                },
            ),
            "uptime_hours": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Uptime hours",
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
        clash = GatewayDevice.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another gateway device.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_connected_sensors(self):
        value = self.cleaned_data.get("connected_sensors")
        if value is not None and value < 0:
            raise forms.ValidationError("Connected sensors cannot be negative.")
        return value

    def clean_uptime_hours(self):
        value = self.cleaned_data.get("uptime_hours")
        if value is not None and value < 0:
            raise forms.ValidationError("Uptime hours cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
