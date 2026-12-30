from django.db import models
from django.urls import reverse

from .vaccine_lot import VaccineLot


class ImmunisationCentre(models.Model):
    """Immunisation Centre record in the Pharma & Vaccines module."""

    class Status(models.TextChoices):
        OPERATIONAL = "OPERATIONAL", "Operational"
        LIMITED = "LIMITED", "Limited"
        MAINTENANCE = "MAINTENANCE", "Maintenance"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPERATIONAL)
    parent = models.ForeignKey(VaccineLot, verbose_name="Vaccine Lot",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="immunisation_centre_items")
    district_name = models.CharField("District name", max_length=200, blank=True)
    ilr_capacity_litres = models.IntegerField("Ilr capacity litres", null=True, blank=True)
    daily_footfall = models.IntegerField("Daily footfall", null=True, blank=True)
    solar_powered = models.BooleanField("Solar powered", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "immunisation centre"
        verbose_name_plural = "immunisation centres"
        indexes = [models.Index(fields=["status"], name="immunisation_centr_146_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("pharma:immunisation_centre_detail", args=[self.pk])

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
            "district_name": self.district_name,
            "ilr_capacity_litres": self.ilr_capacity_litres,
            "daily_footfall": self.daily_footfall,
            "solar_powered": self.solar_powered,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
