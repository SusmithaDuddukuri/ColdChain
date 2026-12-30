from django.db import models
from django.urls import reverse

from .branch import Branch


class SystemSetting(models.Model):
    """System Setting record in the Administration module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        EXPIRED = "EXPIRED", "Expired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Branch, verbose_name="Branch",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="system_setting_items")
    setting_key = models.CharField("Setting key", max_length=200, blank=True)
    setting_value = models.CharField("Setting value", max_length=200, blank=True)
    editable = models.BooleanField("Editable", default=False)
    restart_needed = models.BooleanField("Restart needed", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "system setting"
        verbose_name_plural = "system settings"
        indexes = [models.Index(fields=["status"], name="system_setting_232_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("administration:system_setting_detail", args=[self.pk])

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
            "setting_key": self.setting_key,
            "setting_value": self.setting_value,
            "editable": self.editable,
            "restart_needed": self.restart_needed,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
