from django.db import models


class Tender(models.Model):
    """A single government tender we are tracking."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        WON = "won", "Won"
        LOST = "lost", "Lost"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    contract_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Contract amount, in local currency. Optional at creation time.",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.status})"


class TenderStatusHistory(models.Model):
    """
    One row per status change on a Tender.
    This is the audit trail the task asks for: who changed it,
    when, and why. We never edit or delete these rows - only add them.
    """

    tender = models.ForeignKey(
        Tender,
        on_delete=models.CASCADE,
        related_name="history",
    )
    old_status = models.CharField(max_length=10, choices=Tender.Status.choices)
    new_status = models.CharField(max_length=10, choices=Tender.Status.choices)
    changed_by = models.CharField(
        max_length=150,
        help_text="Username or email of whoever made the change.",
    )
    reason = models.TextField(
        blank=True,
        help_text="Why the status changed (optional but recommended).",
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]
        verbose_name_plural = "Tender status histories"

    def __str__(self):
        return f"{self.tender_id}: {self.old_status} -> {self.new_status}"
