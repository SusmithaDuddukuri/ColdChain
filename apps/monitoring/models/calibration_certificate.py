from django.db import models
from django.urls import reverse

from .temperature_sensor import TemperatureSensor


class CalibrationCertificate(models.Model):
    """Calibration Certificate record in the Temperature Monitoring module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(TemperatureSensor, verbose_name="Temperature Sensor",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="calibration_certificate_items")
    lab_name = models.CharField("Lab name", max_length=200, blank=True)
    deviation_c = models.DecimalField("Deviation (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    expiry_date = models.DateField("Expiry date", null=True, blank=True)
    passed = models.BooleanField("Passed", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "calibration certificate"
        verbose_name_plural = "calibration certificates"
        indexes = [models.Index(fields=["status"], name="calibration_certif_67_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("monitoring:calibration_certificate_detail", args=[self.pk])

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
            "lab_name": self.lab_name,
            "deviation_c": None if self.deviation_c is None else str(self.deviation_c),
            "expiry_date": None if self.expiry_date is None else str(self.expiry_date),
            "passed": self.passed,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
