from django.db import models
from django.urls import reverse

from .temperature_sensor import TemperatureSensor


class AlertRule(models.Model):
    """Alert Rule record in the Temperature Monitoring module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        EXPIRED = "EXPIRED", "Expired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(TemperatureSensor, verbose_name="Temperature Sensor",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="alert_rule_items")
    threshold_c = models.DecimalField("Threshold (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    delay_minutes = models.IntegerField("Delay (minutes)", null=True, blank=True)
    notify_email = models.CharField("Notify email", max_length=200, blank=True)
    escalate = models.BooleanField("Escalate", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "alert rule"
        verbose_name_plural = "alert rules"
        indexes = [models.Index(fields=["status"], name="alert_rule_68_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("monitoring:alert_rule_detail", args=[self.pk])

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
            "threshold_c": None if self.threshold_c is None else str(self.threshold_c),
            "delay_minutes": self.delay_minutes,
            "notify_email": self.notify_email,
            "escalate": self.escalate,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
