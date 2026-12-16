import re
from datetime import date
from unittest import mock

from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from .models import Registration, Workshop

ID_PATTERN = re.compile(r"^REG-[0-9A-F]{8}$")


def make_workshop(code, title, is_open=True, day=1):
    return Workshop.objects.create(
        code=code, title=title, description="Details", duration="4 weeks",
        venue="Online", scheduled_date=date(2027, 1, day), registration_open=is_open)


class CatalogTests(TestCase):
    def setUp(self):
        for i in range(1, 5):
            make_workshop(f"PY{i}01", f"Python Level {i}", day=i)
        make_workshop("UX110", "Design Basics", day=10)
        make_workshop("SQL1", "Databases", is_open=False, day=11)

    def test_first_page_has_three(self):
        r = self.client.get(reverse("workshops:workshop_list"))
        self.assertEqual(len(r.context["page_obj"]), 3)
        self.assertContains(r, "Page 1 of 2")

    def test_search_is_case_insensitive_and_spans_pages(self):
        r = self.client.get(reverse("workshops:workshop_list"), {"q": "PyThOn"})
        self.assertEqual(r.context["paginator"].count, 4)
        self.assertEqual(r.context["paginator"].num_pages, 2)
        self.assertContains(r, 'value="PyThOn"')
        self.assertContains(r, "q=PyThOn&amp;page=2")

    def test_search_by_code(self):
        r = self.client.get(reverse("workshops:workshop_list"), {"q": "ux110"})
        self.assertEqual([w.code for w in r.context["page_obj"]], ["UX110"])

    def test_no_results_message(self):
        r = self.client.get(reverse("workshops:workshop_list"), {"q": "zzzz"})
        self.assertContains(r, "No workshops found")

    def test_bad_page_number_does_not_crash(self):
        r = self.client.get(reverse("workshops:workshop_list"), {"page": "abc"})
        self.assertEqual(r.status_code, 200)


class DetailTests(TestCase):
    def test_unknown_workshop_404(self):
        self.assertEqual(self.client.get("/workshops/999/").status_code, 404)

    def test_open_and_closed(self):
        o = make_workshop("A1", "Open one")
        c = make_workshop("B1", "Closed one", is_open=False)
        r = self.client.get(reverse("workshops:workshop_detail", args=[o.pk]))
        self.assertContains(r, "Apply for this workshop")
        self.assertContains(r, f"?workshop={o.pk}")
        r = self.client.get(reverse("workshops:workshop_detail", args=[c.pk]))
        self.assertNotContains(r, "Apply for this workshop")
        self.assertContains(r, "Registration for this workshop is closed")


class RegistrationTests(TestCase):
    def setUp(self):
        self.open = make_workshop("A1", "Open one")
        self.closed = make_workshop("B1", "Closed one", is_open=False)
        self.url = reverse("workshops:register")

    def data(self, **extra):
        d = {"full_name": "Test User", "email": "t@example.com", "phone": "+8801700000000",
             "workshop": self.open.pk, "message": ""}
        d.update(extra)
        return d

    def test_preselected_workshop(self):
        r = self.client.get(self.url, {"workshop": self.open.pk})
        self.assertContains(r, f'<option value="{self.open.pk}" selected>')

    def test_closed_not_offered(self):
        r = self.client.get(self.url)
        self.assertNotContains(r, "Closed one")

    def test_invalid_email_keeps_values(self):
        r = self.client.post(self.url, self.data(email="nope"))
        self.assertEqual(Registration.objects.count(), 0)
        self.assertContains(r, "valid email address")
        self.assertContains(r, 'value="Test User"')
        self.assertContains(r, f'<option value="{self.open.pk}" selected>')

    def test_required_fields(self):
        r = self.client.post(self.url, {})
        self.assertContains(r, "Please enter your full name.")
        self.assertContains(r, "Please choose a workshop.")

    def test_closed_workshop_rejected(self):
        r = self.client.post(self.url, self.data(workshop=self.closed.pk))
        self.assertEqual(Registration.objects.count(), 0)
        self.assertContains(r, "is closed")

    def test_unknown_workshop_rejected(self):
        r = self.client.post(self.url, self.data(workshop=9999))
        self.assertEqual(Registration.objects.count(), 0)
        self.assertEqual(r.status_code, 200)

    def test_valid_submission_and_refresh(self):
        r = self.client.post(self.url, self.data())
        reg = Registration.objects.get()
        self.assertRegex(reg.registration_id, ID_PATTERN)
        self.assertEqual(reg.status, "PENDING")
        self.assertRedirects(r, reverse("workshops:registration_success", args=[reg.registration_id]))
        for _ in range(2):
            page = self.client.get(r["Location"])
            self.assertContains(page, reg.registration_id)
            self.assertContains(page, "Pending")
        self.assertEqual(Registration.objects.count(), 1)

    def test_staff_fields_cannot_be_posted(self):
        self.client.post(self.url, self.data(status="CONFIRMED", registration_id="REG-00000000"))
        reg = Registration.objects.get()
        self.assertEqual(reg.status, "PENDING")
        self.assertNotEqual(reg.registration_id, "REG-00000000")

    def test_unknown_confirmation_404(self):
        self.assertEqual(self.client.get("/register/success/REG-FFFFFFFF/").status_code, 404)


class IdAndModelTests(TestCase):
    def test_unique_id_regenerated_on_collision(self):
        w = make_workshop("A1", "X")
        first = Registration.objects.create(full_name="A", email="a@e.com", phone="1", workshop=w)
        with mock.patch("workshops.models.secrets.token_hex",
                        side_effect=[first.registration_id[4:].lower(), "abcdef12"]):
            second = Registration.objects.create(full_name="B", email="b@e.com", phone="2", workshop=w)
        self.assertEqual(second.registration_id, "REG-ABCDEF12")

    def test_workshop_protected(self):
        w = make_workshop("A1", "X")
        Registration.objects.create(full_name="A", email="a@e.com", phone="1", workshop=w)
        with self.assertRaises(ProtectedError):
            w.delete()


class StatusTests(TestCase):
    def setUp(self):
        self.w = make_workshop("B1", "Closed one", is_open=False)
        self.reg = Registration.objects.create(full_name="A", email="a@e.com", phone="1", workshop=self.w)
        self.url = reverse("workshops:registration_status")

    def test_lowercase_lookup_works_for_closed_workshop(self):
        r = self.client.post(self.url, {"reference": self.reg.registration_id.lower()})
        self.assertContains(r, "Registration found")
        self.assertContains(r, "Closed one")

    def test_empty_bad_format_unknown(self):
        self.assertContains(self.client.post(self.url, {"reference": ""}), "Please enter your registration ID.")
        self.assertContains(self.client.post(self.url, {"reference": "abc"}), "doesn’t look like")
        self.assertContains(self.client.post(self.url, {"reference": "REG-FFFFFFFF"}), "couldn’t find")

    def test_status_change_is_reflected(self):
        Registration.objects.filter(pk=self.reg.pk).update(status="CONFIRMED")
        r = self.client.post(self.url, {"reference": self.reg.registration_id})
        self.assertContains(r, "Confirmed")
