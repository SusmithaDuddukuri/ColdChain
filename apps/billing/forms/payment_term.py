from django import forms

from ..models import PaymentTerm
from ..models import Invoice


class PaymentTermForm(forms.ModelForm):
    class Meta:
        model = PaymentTerm
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "due_days",
            "discount_percent",
            "grace_days",
            "late_fee_inr",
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
                    "placeholder": "Payment Term name",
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
            "due_days": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Due days",
                },
            ),
            "discount_percent": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Discount (%)",
                },
            ),
            "grace_days": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Grace days",
                },
            ),
            "late_fee_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Late fee (₹)",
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
        self.fields["parent"].queryset = Invoice.objects.order_by("code")
        self.fields["parent"].empty_label = "No invoice selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = PaymentTerm.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another payment term.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_due_days(self):
        value = self.cleaned_data.get("due_days")
        if value is not None and value < 0:
            raise forms.ValidationError("Due days cannot be negative.")
        return value

    def clean_discount_percent(self):
        value = self.cleaned_data.get("discount_percent")
        if value is not None and value < 0:
            raise forms.ValidationError("Discount (%) cannot be negative.")
        return value

    def clean_grace_days(self):
        value = self.cleaned_data.get("grace_days")
        if value is not None and value < 0:
            raise forms.ValidationError("Grace days cannot be negative.")
        return value

    def clean_late_fee_inr(self):
        value = self.cleaned_data.get("late_fee_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Late fee (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
