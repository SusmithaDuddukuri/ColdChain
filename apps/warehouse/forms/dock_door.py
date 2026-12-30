from django import forms

from ..models import DockDoor
from ..models import Warehouse


class DockDoorForm(forms.ModelForm):
    class Meta:
        model = DockDoor
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "door_number",
            "sealed",
            "leveler_type",
            "bay_length_m",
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
                    "placeholder": "Dock Door name",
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
            "door_number": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Door number",
                },
            ),
            "sealed": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Sealed",
                },
            ),
            "leveler_type": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Leveler type",
                },
            ),
            "bay_length_m": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Bay length m",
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
        self.fields["parent"].queryset = Warehouse.objects.order_by("code")
        self.fields["parent"].empty_label = "No warehouse selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = DockDoor.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another dock door.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_door_number(self):
        value = self.cleaned_data.get("door_number")
        if value is not None and value < 0:
            raise forms.ValidationError("Door number cannot be negative.")
        return value

    def clean_bay_length_m(self):
        value = self.cleaned_data.get("bay_length_m")
        if value is not None and value < 0:
            raise forms.ValidationError("Bay length m cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
