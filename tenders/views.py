from django.db import transaction
from rest_framework import viewsets, status as http_status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Tender, TenderStatusHistory
from .serializers import (
    TenderSerializer,
    TenderStatusHistorySerializer,
    TenderStatusUpdateSerializer,
)


class TenderViewSet(viewsets.ModelViewSet):
    """
    Standard CRUD for tenders, plus two extra actions:

    - POST /api/tenders/{id}/status/   change status (and log why)
    - GET  /api/tenders/{id}/history/  see the full audit trail
    """

    queryset = Tender.objects.all()
    serializer_class = TenderSerializer

    @action(detail=True, methods=["post"])
    def status(self, request, pk=None):
        tender = self.get_object()
        serializer = TenderStatusUpdateSerializer(
            data=request.data, context={"tender": tender}
        )
        serializer.is_valid(raise_exception=True)

        old_status = tender.status
        new_status = serializer.validated_data["new_status"]

        # Update the tender and write the audit row in one transaction,
        # so we never end up with a status change that has no history.
        with transaction.atomic():
            tender.status = new_status
            tender.save(update_fields=["status", "updated_at"])
            history_entry = TenderStatusHistory.objects.create(
                tender=tender,
                old_status=old_status,
                new_status=new_status,
                changed_by=serializer.validated_data["changed_by"],
                reason=serializer.validated_data["reason"],
            )

        return Response(
            TenderStatusHistorySerializer(history_entry).data,
            status=http_status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        tender = self.get_object()
        entries = tender.history.all()
        return Response(TenderStatusHistorySerializer(entries, many=True).data)
