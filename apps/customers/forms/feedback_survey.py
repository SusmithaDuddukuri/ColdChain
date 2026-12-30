from django import forms

from ..models import FeedbackSurvey
from ..models import Customer


class FeedbackSurveyForm(forms.ModelForm):
    class Meta:
        model = FeedbackSurvey
        fields = [
            "code",
            "name",
            "status",
            "parent",
            "rating_stars",
            "recommend_score",
            "comment_text",
            "follow_up",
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
                    "placeholder": "Feedback Survey name",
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
            "rating_stars": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Rating stars",
                },
            ),
            "recommend_score": forms.NumberInput(
                attrs={
                    "class": "input",
                    "step": "1",
                    "aria-label": "Recommend score",
                },
            ),
            "comment_text": forms.TextInput(
                attrs={
                    "class": "input",
                    "aria-label": "Comment text",
                },
            ),
            "follow_up": forms.CheckboxInput(
                attrs={
                    "class": "switch",
                    "aria-label": "Follow up",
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
        self.fields["parent"].queryset = Customer.objects.order_by("code")
        self.fields["parent"].empty_label = "No customer selected"

    def clean_code(self):
        value = self.cleaned_data["code"].strip().upper()
        if " " in value:
            raise forms.ValidationError("Code cannot contain spaces.")
        clash = FeedbackSurvey.objects.filter(code=value).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("This code is already used by another feedback survey.")
        return value

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Name needs at least 2 characters.")
        return value

    def clean_rating_stars(self):
        value = self.cleaned_data.get("rating_stars")
        if value is not None and value < 0:
            raise forms.ValidationError("Rating stars cannot be negative.")
        return value

    def clean_recommend_score(self):
        value = self.cleaned_data.get("recommend_score")
        if value is not None and value < 0:
            raise forms.ValidationError("Recommend score cannot be negative.")
        return value

    def clean_priority_rank(self):
        value = self.cleaned_data.get("priority_rank")
        if value is not None and value < 0:
            raise forms.ValidationError("Priority rank cannot be negative.")
        return value
