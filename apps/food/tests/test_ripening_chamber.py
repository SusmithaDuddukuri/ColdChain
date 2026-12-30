from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from ..models import RipeningChamber


class RipeningChamberTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("tester", password="Str0ng-pass-123")
        cls.record = RipeningChamber.objects.create(
            code="REC-1",
            name="First record",
            ethylene_ppm=5,
            humidity_percent=5,
            target_temp_c='5.25',
            crate_capacity=5,
            owner_name='Owner name 1',
            priority_rank=5,
            review_on='2027-02-02',
            reference_url='https://example.com/item/1',
            notes='Sample notes for record 1.',
        )

    def setUp(self):
        self.client.force_login(self.user)

    def payload(self, **changes):
        data = {
            "code": "NEW-1",
            "name": "New record",
            "status": "OPERATIONAL",
            "ethylene_ppm": '7',
            "humidity_percent": '7',
            "target_temp_c": '6.50',
            "crate_capacity": '7',
            "owner_name": 'Owner name 2',
            "priority_rank": '7',
            "review_on": '2027-03-03',
            "reference_url": 'https://example.com/item/2',
            "notes": 'Sample notes for record 2.',
        }
        data.update(changes)
        return data

    def url(self, action, *args):
        return reverse(f"food:ripening_chamber_{action}", args=args)

    def test_pages_require_sign_in(self):
        self.client.logout()
        for url in (self.url("list"), self.url("create"), self.url("detail", self.record.pk)):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/", response.url)

    def test_record_sheet(self):
        self.assertContains(self.client.get(self.url("sheet", self.record.pk)), "REC-1")

    def test_every_page_opens(self):
        for url in (self.url("list"), self.url("create"), self.url("print")):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        for action in ("detail", "update", "delete"):
            self.assertContains(self.client.get(self.url(action, self.record.pk)), "REC-1")

    def test_create(self):
        response = self.client.post(self.url("create"), self.payload())
        record = RipeningChamber.objects.get(code="NEW-1")
        self.assertRedirects(response, record.get_absolute_url())
        self.assertEqual(str(record.ethylene_ppm), '7')
        self.assertEqual(str(record.humidity_percent), '7')
        self.assertEqual(str(record.target_temp_c), '6.50')
        self.assertEqual(str(record.crate_capacity), '7')
        self.assertEqual(str(record.owner_name), 'Owner name 2')
        self.assertEqual(str(record.priority_rank), '7')
        self.assertEqual(str(record.review_on), '2027-03-03')
        self.assertEqual(str(record.reference_url), 'https://example.com/item/2')
        self.assertEqual(str(record.notes), 'Sample notes for record 2.')

    def test_code_and_name_are_required(self):
        response = self.client.post(self.url("create"), self.payload(code="", name=""))
        self.assertContains(response, "This field is required", count=2)
        self.assertEqual(RipeningChamber.objects.count(), 1)

    def test_duplicate_code_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(code="rec-1"))
        self.assertContains(response, "already used")

    def test_invalid_ethylene_ppm_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(ethylene_ppm="abc"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("ethylene_ppm", response.context["form"].errors)

    def test_invalid_humidity_percent_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(humidity_percent="abc"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("humidity_percent", response.context["form"].errors)

    def test_invalid_target_temp_c_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(target_temp_c="abc"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("target_temp_c", response.context["form"].errors)

    def test_invalid_crate_capacity_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(crate_capacity="abc"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("crate_capacity", response.context["form"].errors)

    def test_invalid_priority_rank_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(priority_rank="abc"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("priority_rank", response.context["form"].errors)

    def test_invalid_review_on_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(review_on="not-a-date"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("review_on", response.context["form"].errors)

    def test_update(self):
        response = self.client.post(self.url("update", self.record.pk), self.payload(code="REC-1", name="Renamed"))
        self.assertRedirects(response, self.record.get_absolute_url())
        self.record.refresh_from_db()
        self.assertEqual(self.record.name, "Renamed")

    def test_delete_needs_post(self):
        self.client.get(self.url("delete", self.record.pk))
        self.assertEqual(RipeningChamber.objects.count(), 1)
        response = self.client.post(self.url("delete", self.record.pk))
        self.assertRedirects(response, self.url("list"))
        self.assertEqual(RipeningChamber.objects.count(), 0)

    def test_advance_status(self):
        self.client.post(self.url("advance", self.record.pk))
        self.record.refresh_from_db()
        self.assertEqual(self.record.status, "LIMITED")

    def test_search_filter_and_sort(self):
        self.assertEqual(self.client.get(self.url("list"), {"q": "First"}).context["total"], 1)
        self.assertEqual(self.client.get(self.url("list"), {"q": "zzz-none"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"status": "LIMITED"}).context["total"], 0)
        for key in ("code", "-name", "status"):
            self.assertEqual(self.client.get(self.url("list"), {"sort": key}).status_code, 200)

    def test_csv_and_json(self):
        self.assertIn("REC-1", self.client.get(self.url("export")).content.decode())
        self.assertEqual(self.client.get(self.url("api")).json()["count"], 1)


    def test_report(self):
        response = self.client.get(self.url("report"))
        self.assertEqual(response.context["total"], 1)
        self.assertEqual(response.context["by_status"][0]["count"], 1)
        self.assertEqual(response.context["ethylene_ppm_stats"]["filled"], 1)
        self.assertAlmostEqual(float(response.context["ethylene_ppm_stats"]["total"]), 5.0)
        self.assertEqual(response.context["humidity_percent_stats"]["filled"], 1)
        self.assertAlmostEqual(float(response.context["humidity_percent_stats"]["total"]), 5.0)
        self.assertEqual(response.context["target_temp_c_stats"]["filled"], 1)
        self.assertAlmostEqual(float(response.context["target_temp_c_stats"]["total"]), 5.25)
        self.assertEqual(response.context["crate_capacity_stats"]["filled"], 1)
        self.assertAlmostEqual(float(response.context["crate_capacity_stats"]["total"]), 5.0)
        self.assertEqual(response.context["priority_rank_stats"]["filled"], 1)
        self.assertAlmostEqual(float(response.context["priority_rank_stats"]["total"]), 5.0)

    def test_ethylene_ppm_range_filter(self):
        self.assertEqual(self.client.get(self.url("list"), {"ethylene_ppm_from": "-100000"}).context["total"], 1)
        self.assertEqual(self.client.get(self.url("list"), {"ethylene_ppm_from": "10000000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"ethylene_ppm_to": "-100000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"ethylene_ppm_from": "junk"}).context["total"], 1)

    def test_humidity_percent_range_filter(self):
        self.assertEqual(self.client.get(self.url("list"), {"humidity_percent_from": "-100000"}).context["total"], 1)
        self.assertEqual(self.client.get(self.url("list"), {"humidity_percent_from": "10000000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"humidity_percent_to": "-100000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"humidity_percent_from": "junk"}).context["total"], 1)

    def test_target_temp_c_range_filter(self):
        self.assertEqual(self.client.get(self.url("list"), {"target_temp_c_from": "-100000"}).context["total"], 1)
        self.assertEqual(self.client.get(self.url("list"), {"target_temp_c_from": "10000000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"target_temp_c_to": "-100000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"target_temp_c_from": "junk"}).context["total"], 1)

    def test_crate_capacity_range_filter(self):
        self.assertEqual(self.client.get(self.url("list"), {"crate_capacity_from": "-100000"}).context["total"], 1)
        self.assertEqual(self.client.get(self.url("list"), {"crate_capacity_from": "10000000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"crate_capacity_to": "-100000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"crate_capacity_from": "junk"}).context["total"], 1)

    def test_priority_rank_range_filter(self):
        self.assertEqual(self.client.get(self.url("list"), {"priority_rank_from": "-100000"}).context["total"], 1)
        self.assertEqual(self.client.get(self.url("list"), {"priority_rank_from": "10000000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"priority_rank_to": "-100000"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"priority_rank_from": "junk"}).context["total"], 1)

    def test_review_on_range_filter(self):
        self.assertEqual(self.client.get(self.url("list"), {"review_on_from": "1900-01-01"}).context["total"], 1)
        self.assertEqual(self.client.get(self.url("list"), {"review_on_from": "2999-01-01"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"review_on_to": "1900-01-01"}).context["total"], 0)
        self.assertEqual(self.client.get(self.url("list"), {"review_on_from": "junk"}).context["total"], 1)

    def test_clone(self):
        self.client.post(self.url("clone", self.record.pk))
        self.assertTrue(RipeningChamber.objects.filter(code="REC-1-COPY").exists())

    def test_bulk_advance_and_delete(self):
        ids = [str(self.record.pk)]
        self.client.post(self.url("bulk"), {"ids": ids, "action": "advance"})
        self.record.refresh_from_db()
        self.assertEqual(self.record.status, "LIMITED")
        response = self.client.post(self.url("bulk"), {"ids": ids, "action": "delete"})
        self.assertContains(response, "REC-1")
        self.assertEqual(RipeningChamber.objects.count(), 1)
        self.client.post(self.url("bulk"), {"ids": ids, "action": "delete", "confirmed": "yes"})
        self.assertEqual(RipeningChamber.objects.count(), 0)

    def test_exported_file_can_be_imported_again(self):
        content = self.client.get(self.url("export")).content
        RipeningChamber.objects.all().delete()
        upload = SimpleUploadedFile("data.csv", content, content_type="text/csv")
        response = self.client.post(self.url("import"), {"file": upload})
        self.assertRedirects(response, self.url("list"))
        record = RipeningChamber.objects.get(code="REC-1")
        self.assertEqual(str(record.ethylene_ppm), '5')
        self.assertEqual(str(record.humidity_percent), '5')
        self.assertEqual(str(record.target_temp_c), '5.25')
        self.assertEqual(str(record.crate_capacity), '5')
        self.assertEqual(str(record.owner_name), 'Owner name 1')
        self.assertEqual(str(record.priority_rank), '5')
        self.assertEqual(str(record.review_on), '2027-02-02')
        self.assertEqual(str(record.reference_url), 'https://example.com/item/1')
        self.assertEqual(str(record.notes), 'Sample notes for record 1.')

    def test_bad_import_saves_nothing(self):
        upload = SimpleUploadedFile("bad.csv", b"Code,Name,Status\nOK-1,Good name,\n,,\nOK-2,x,\n")
        response = self.client.post(self.url("import"), {"file": upload})
        self.assertContains(response, "Line 3")
        self.assertEqual(RipeningChamber.objects.count(), 1)


    def test_history_records_who_changed_what(self):
        self.client.post(self.url("update", self.record.pk), self.payload(code="REC-1", name="Renamed"))
        response = self.client.get(self.url("history", self.record.pk))
        self.assertContains(response, "tester")
        self.assertContains(response, "First record")
        self.assertContains(response, "Renamed")

    def test_compare_two_records(self):
        other = RipeningChamber.objects.create(code="REC-2", name="Second record")
        response = self.client.get(self.url("compare"), {"ids": f"{self.record.pk},{other.pk}"})
        self.assertContains(response, "REC-2")
        self.assertContains(response, "differs")
        self.assertRedirects(self.client.get(self.url("compare"), {"ids": "1"}), self.url("list"))

    def test_negative_ethylene_ppm_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(ethylene_ppm="-1"))
        self.assertIn("ethylene_ppm", response.context["form"].errors)

    def test_negative_humidity_percent_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(humidity_percent="-1"))
        self.assertIn("humidity_percent", response.context["form"].errors)

    def test_negative_priority_rank_is_rejected(self):
        response = self.client.post(self.url("create"), self.payload(priority_rank="-1"))
        self.assertIn("priority_rank", response.context["form"].errors)


    def test_board(self):
        self.assertContains(self.client.get(self.url("board")), "REC-1")

    def test_api_create_read_update_delete(self):
        body = {key: value for key, value in self.payload().items() if value != ""}
        created = self.client.post(self.url("api_create"), body, content_type="application/json")
        self.assertEqual(created.status_code, 201, created.content)
        url = self.url("api_record", created.json()["id"])
        self.assertEqual(self.client.get(url).json()["code"], "NEW-1")
        changed = self.client.patch(url, {"name": "Changed by API"}, content_type="application/json")
        self.assertEqual(changed.json()["name"], "Changed by API", changed.content)
        self.assertEqual(changed.json()["ethylene_ppm"], 7)
        self.assertEqual(changed.json()["humidity_percent"], 7)
        self.assertEqual(changed.json()["target_temp_c"], '6.50')
        self.assertEqual(changed.json()["crate_capacity"], 7)
        self.assertEqual(changed.json()["owner_name"], 'Owner name 2')
        self.assertEqual(changed.json()["priority_rank"], 7)
        self.assertEqual(changed.json()["review_on"], '2027-03-03')
        self.assertEqual(changed.json()["reference_url"], 'https://example.com/item/2')
        self.assertEqual(changed.json()["notes"], 'Sample notes for record 2.')
        self.assertEqual(self.client.delete(url).status_code, 200)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_api_rejects_bad_input(self):
        response = self.client.post(self.url("api_create"), "not json", content_type="application/json")
        self.assertEqual(response.status_code, 400)
        response = self.client.post(self.url("api_create"), {"code": "X 1"}, content_type="application/json")
        self.assertIn("code", response.json()["errors"])

    def test_parent_with_children_cannot_be_deleted(self):
        from ..models import FoodProducer
        parent = FoodProducer.objects.create(code="PAR-1", name="Parent record")
        self.record.parent = parent
        self.record.save()
        response = self.client.post(reverse("food:food_producer_delete", args=[parent.pk]), follow=True)
        self.assertContains(response, "still has linked records")
        self.assertTrue(FoodProducer.objects.filter(pk=parent.pk).exists())
