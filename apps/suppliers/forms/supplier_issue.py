from django import forms

from ..models import SupplierIssue
from ..models import Supplier


class SupplierIssueForm(forms.ModelForm):
    class Meta:
        model = SupplierIssue
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "po_ref",
            "defect_qty",
            "replacement_sent",
            "loss_inr",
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
                    "placeholder": "Supplier Issue name",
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
            "po_ref": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Po ref",
                },
            ),
            "defect_qty": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Defect qty",
                },
            ),
            "replacement_sent": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Replacement sent",
                },
            ),
            "loss_inr": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "0.01",
                    "aria-label": "Loss (₹)",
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
        self.fields["parent"].queryset = Supplier.objects.order_by("code")
        self.fields["parent"].empty_label = "No supplier selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = SupplierIssue.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another supplier issue.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_defect_qty(self):
        value = self.cleaned_data.get("defect_qty")
        if value is not None and value < 0:
            raise forms.ValidationError("Defect qty cannot be negative.")
        return value

    def clean_loss_inr(self):
        value = self.cleaned_data.get("loss_inr")
        if value is not None and value < 0:
            raise forms.ValidationError("Loss (₹) cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
