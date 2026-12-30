from django import forms

from ..models import ApiClient
from ..models import Branch


class ApiClientForm(forms.ModelForm):
    class Meta:
        model = ApiClient
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "client_identifier",
            "contact_email",
            "rate_limit_per_minute",
            "active_client",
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
                    "placeholder": "Api Client name",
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
            "client_identifier": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Client identifier",
                },
            ),
            "contact_email": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Contact email",
                },
            ),
            "rate_limit_per_minute": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Rate limit per minute",
                },
            ),
            "active_client": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Active client",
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
        self.fields["parent"].queryset = Branch.objects.order_by("code")
        self.fields["parent"].empty_label = "No branch selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = ApiClient.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another api client.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_rate_limit_per_minute(self):
        value = self.cleaned_data.get("rate_limit_per_minute")
        if value is not None and value < 0:
            raise forms.ValidationError("Rate limit per minute cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
