from django.test import TestCase

from .models import Tender, TenderStatusHistory


class TenderStatusFlowTests(TestCase):
    def setUp(self):
        self.tender = Tender.objects.create(
            title="Road repair, district 3",
            contract_amount="150000000.00",
        )

    def test_new_tender_starts_as_draft(self):
        self.assertEqual(self.tender.status, Tender.Status.DRAFT)
        self.assertEqual(self.tender.history.count(), 0)

    def test_status_change_endpoint_creates_history_row(self):
        response = self.client.post(
            f"/api/tenders/{self.tender.id}/status/",
            data={
                "new_status": "active",
                "changed_by": "aziz@example.com",
                "reason": "Commission approved the tender.",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)

        self.tender.refresh_from_db()
        self.assertEqual(self.tender.status, "active")

        history = TenderStatusHistory.objects.get(tender=self.tender)
        self.assertEqual(history.old_status, "draft")
        self.assertEqual(history.new_status, "active")
        self.assertEqual(history.changed_by, "aziz@example.com")

    def test_cannot_set_same_status_twice(self):
        response = self.client.post(
            f"/api/tenders/{self.tender.id}/status/",
            data={"new_status": "draft", "changed_by": "aziz@example.com"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_history_endpoint_lists_changes_newest_first(self):
        self.client.post(
            f"/api/tenders/{self.tender.id}/status/",
            data={"new_status": "active", "changed_by": "aziz@example.com"},
            content_type="application/json",
        )
        self.client.post(
            f"/api/tenders/{self.tender.id}/status/",
            data={"new_status": "won", "changed_by": "aziz@example.com"},
            content_type="application/json",
        )
        response = self.client.get(f"/api/tenders/{self.tender.id}/history/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]["new_status"], "won")
