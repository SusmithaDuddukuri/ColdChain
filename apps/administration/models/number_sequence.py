from django.db import models
from django.urls import reverse

from .branch import Branch


class NumberSequence(models.Model):
    """Number Sequence record in the Administration module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        EXPIRED = "EXPIRED", "Expired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Branch, verbose_name="Branch",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="number_sequence_items")
    prefix_text = models.CharField("Prefix text", max_length=200, blank=True)
    next_number = models.IntegerField("Next number", null=True, blank=True)
    padding_digits = models.IntegerField("Padding digits", null=True, blank=True)
    reset_yearly = models.BooleanField("Reset yearly", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "number sequence"
        verbose_name_plural = "number sequences"
        indexes = [models.Index(fields=["status"], name="number_sequence_233_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("administration:number_sequence_detail", args=[self.pk])

    def next_status(self):
        """Return the status that follows the current one, or None at the end."""
        order = list(self.Status.values)
        position = order.index(self.status)
        return order[position + 1] if position + 1 < len(order) else None

    def as_dict(self):
        return {
            "id": self.pk,
            "code": self.code,
            "name": self.name,
            "status": self.status,
            "parent": self.parent_id,
            "prefix_text": self.prefix_text,
            "next_number": self.next_number,
            "padding_digits": self.padding_digits,
            "reset_yearly": self.reset_yearly,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
