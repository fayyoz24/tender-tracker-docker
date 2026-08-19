from rest_framework import serializers

from .models import Tender, TenderStatusHistory


class TenderStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TenderStatusHistory
        fields = [
            "id",
            "old_status",
            "new_status",
            "changed_by",
            "reason",
            "changed_at",
        ]
        read_only_fields = fields


class TenderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tender
        fields = [
            "id",
            "title",
            "description",
            "contract_amount",
            "status",
            "created_at",
            "updated_at",
        ]
        # status is changed only through the dedicated /status/ endpoint,
        # never through a plain update. That is the one place we log history.
        read_only_fields = ["status", "created_at", "updated_at"]


class TenderStatusUpdateSerializer(serializers.Serializer):
    """Input for POST /api/tenders/{id}/status/"""

    new_status = serializers.ChoiceField(choices=Tender.Status.choices)
    changed_by = serializers.CharField(max_length=150)
    reason = serializers.CharField(required=False, allow_blank=True, default="")

    def validate_new_status(self, value):
        tender: Tender = self.context["tender"]
        if value == tender.status:
            raise serializers.ValidationError(f"Tender is already in status '{value}'.")
        return value
