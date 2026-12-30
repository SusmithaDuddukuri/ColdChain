from django.db import models
from django.urls import reverse

from .vehicle import Vehicle


class TollPass(models.Model):
    """Toll Pass record in the Fleet module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Vehicle, verbose_name="Vehicle",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="toll_pass_items")
    toll_network = models.CharField("Toll network", max_length=200, blank=True)
    balance_units = models.IntegerField("Balance units", null=True, blank=True)
    expiry_date = models.DateField("Expiry date", null=True, blank=True)
    auto_recharge = models.BooleanField("Auto recharge", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "toll pass"
        verbose_name_plural = "toll passes"
        indexes = [models.Index(fields=["status"], name="toll_pass_10_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("fleet:toll_pass_detail", args=[self.pk])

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
            "toll_network": self.toll_network,
            "balance_units": self.balance_units,
            "expiry_date": None if self.expiry_date is None else str(self.expiry_date),
            "auto_recharge": self.auto_recharge,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
