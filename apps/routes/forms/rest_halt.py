from django import forms

from ..models import RestHalt
from ..models import Route


class RestHaltForm(forms.ModelForm):
    class Meta:
        model = RestHalt
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "halt_city",
            "parking_slots",
            "plug_in_points",
            "guarded",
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
                    "placeholder": "Rest Halt name",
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
            "halt_city": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Halt city",
                },
            ),
            "parking_slots": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Parking slots",
                },
            ),
            "plug_in_points": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Plug in points",
                },
            ),
            "guarded": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Guarded",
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
        self.fields["parent"].queryset = Route.objects.order_by("code")
        self.fields["parent"].empty_label = "No route selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = RestHalt.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another rest halt.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_parking_slots(self):
        value = self.cleaned_data.get("parking_slots")
        if value is not None and value < 0:
            raise forms.ValidationError("Parking slots cannot be negative.")
        return value

    def clean_plug_in_points(self):
        value = self.cleaned_data.get("plug_in_points")
        if value is not None and value < 0:
            raise forms.ValidationError("Plug in points cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
