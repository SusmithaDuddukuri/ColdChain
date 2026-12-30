from django import forms

from ..models import PackagingType
from ..models import Product


class PackagingTypeForm(forms.ModelForm):
    class Meta:
        model = PackagingType
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "material_name",
            "volume_litres",
            "hold_hours",
            "reusable",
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
                    "placeholder": "Packaging Type name",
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
            "material_name": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Material name",
                },
            ),
            "volume_litres": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Volume litres",
                },
            ),
            "hold_hours": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Hold hours",
                },
            ),
            "reusable": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Reusable",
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
        self.fields["parent"].queryset = Product.objects.order_by("code")
        self.fields["parent"].empty_label = "No product selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = PackagingType.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another packaging type.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_volume_litres(self):
        value = self.cleaned_data.get("volume_litres")
        if value is not None and value < 0:
            raise forms.ValidationError("Volume litres cannot be negative.")
        return value

    def clean_hold_hours(self):
        value = self.cleaned_data.get("hold_hours")
        if value is not None and value < 0:
            raise forms.ValidationError("Hold hours cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
