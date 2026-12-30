from django.db import models
from django.urls import reverse

from .customer import Customer


class CustomerContact(models.Model):
    """Customer Contact record in the Customers module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PROBATION = "PROBATION", "Probation"
        INACTIVE = "INACTIVE", "Inactive"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Customer, verbose_name="Customer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="customer_contact_items")
    designation = models.CharField("Designation", max_length=200, blank=True)
    contact_email = models.CharField("Contact email", max_length=200, blank=True)
    phone_number = models.CharField("Phone number", max_length=200, blank=True)
    primary_contact = models.BooleanField("Primary contact", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "customer contact"
        verbose_name_plural = "customer contacts"
        indexes = [models.Index(fields=["status"], name="customer_contact_97_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("customers:customer_contact_detail", args=[self.pk])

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
            "designation": self.designation,
            "contact_email": self.contact_email,
            "phone_number": self.phone_number,
            "primary_contact": self.primary_contact,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
