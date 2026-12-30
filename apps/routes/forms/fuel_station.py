from django import forms

from ..models import FuelStation
from ..models import Route


class FuelStationForm(forms.ModelForm):
    class Meta:
        model = FuelStation
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "highway_name",
            "diesel_price_inr",
            "open_all_day",
            "distance_from_route_km",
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
                    "placeholder": "Fuel Station name",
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
            "highway_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Highway name",
                },
            ),
            "diesel_price_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Diesel price (₹)",
                },
            ),
            "open_all_day": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Open all day",
                },
            ),
            "distance_from_route_km": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Distance from route (km)",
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
        clash = FuelStation.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another fuel station.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_diesel_price_inr(self):
        value = self.cleaned_data.get("diesel_price_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Diesel price (₹) cannot be negative.")
        return value

    def clean_distance_from_route_km(self):
        value = self.cleaned_data.get("distance_from_route_km")
        if value is not None and value < 0:
            raise forms.ValidationError("Distance from route (km) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
