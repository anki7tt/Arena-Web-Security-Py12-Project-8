from datetime import date
from django.contrib import admin
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.urls import reverse

from .admin import RegistrationAdmin, RegistrationInline, WorkshopAdmin
from .models import Registration, Workshop


class WorkshopPortalTests(TestCase):
    def setUp(self):
        self.w_py1 = Workshop.objects.create(
            workshop_code="PY101",
            title="Python Foundations",
            description="Intro to Python",
            duration="4 weeks",
            venue="Online",
            scheduled_date=date(2027, 1, 10),
            registration_open=True,
        )
        self.w_py2 = Workshop.objects.create(
            workshop_code="PY201",
            title="Python Web with Django",
            description="Django apps",
            duration="6 weeks",
            venue="Online",
            scheduled_date=date(2027, 1, 15),
            registration_open=True,
        )
        self.w_py3 = Workshop.objects.create(
            workshop_code="PY301",
            title="Python Scraping Lab",
            description="Web scraping",
            duration="2 weeks",
            venue="Online",
            scheduled_date=date(2027, 1, 20),
            registration_open=True,
        )
        self.w_py4 = Workshop.objects.create(
            workshop_code="PY401",
            title="Python Data Science",
            description="Data tools",
            duration="4 weeks",
            venue="Room 204",
            scheduled_date=date(2027, 1, 25),
            registration_open=True,
        )
        self.w_web = Workshop.objects.create(
            workshop_code="WEB110",
            title="HTML & CSS Layout",
            description="Layout workshop",
            duration="12 hours",
            venue="Online",
            scheduled_date=date(2027, 1, 30),
            registration_open=True,
        )
        self.w_sec = Workshop.objects.create(
            workshop_code="SEC210",
            title="Security Essentials",
            description="OWASP basics",
            duration="10 hours",
            venue="Lab B",
            scheduled_date=date(2027, 2, 5),
            registration_open=True,
        )
        self.w_closed = Workshop.objects.create(
            workshop_code="DEV150",
            title="Cloud Deployment",
            description="Closed workshop",
            duration="8 hours",
            venue="Auditorium A",
            scheduled_date=date(2027, 1, 5),
            registration_open=False,
        )

        self.reg_confirmed = Registration.objects.create(
            full_name="Daniel Brooks",
            email="daniel@example.com",
            phone="+1-555-0100",
            workshop=self.w_closed,
            status=Registration.STATUS_CONFIRMED,
        )

    def test_models_id_format_and_protect_deletion(self):
        reg = Registration.objects.create(
            full_name="Maya Lin",
            email="maya@example.com",
            phone="+1-555-0199",
            workshop=self.w_py1,
        )
        self.assertEqual(reg.status, Registration.STATUS_PENDING)
        self.assertRegex(reg.registration_id, r"^REG-[0-9A-F]{8}$")
        self.assertEqual(len(reg.registration_id), 12)

        with self.assertRaises(ProtectedError):
            self.w_py1.delete()

    def test_admin_configuration(self):
        w_admin = admin.site._registry[Workshop]
        r_admin = admin.site._registry[Registration]
        self.assertIsInstance(w_admin, WorkshopAdmin)
        self.assertIsInstance(r_admin, RegistrationAdmin)
        self.assertEqual(
            w_admin.list_display,
            ("workshop_code", "title", "scheduled_date", "registration_open"),
        )
        self.assertIn(RegistrationInline, w_admin.inlines)
        self.assertEqual(
            r_admin.list_display,
            ("registration_id", "full_name", "workshop", "status", "submitted_at"),
        )
        self.assertEqual(r_admin.readonly_fields, ("registration_id", "submitted_at"))
        self.assertEqual(r_admin.list_filter, ("workshop", "status"))

    def test_catalog_pagination_and_search(self):
        resp = self.client.get(reverse("workshops:catalog"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.context["page_obj"].object_list), 3)
        self.assertContains(resp, "Page 1 of 3")

        search_p1 = self.client.get(reverse("workshops:catalog"), {"q": "python"})
        self.assertEqual(search_p1.status_code, 200)
        self.assertEqual(len(search_p1.context["page_obj"].object_list), 3)
        self.assertContains(search_p1, "Page 1 of 2")
        self.assertContains(search_p1, 'value="python"')

        search_p2 = self.client.get(reverse("workshops:catalog"), {"q": "python", "page": 2})
        self.assertEqual(search_p2.status_code, 200)
        self.assertEqual(len(search_p2.context["page_obj"].object_list), 1)
        self.assertContains(search_p2, "Page 2 of 2")
        self.assertContains(search_p2, 'value="python"')

        code_search = self.client.get(reverse("workshops:catalog"), {"q": "web110"})
        self.assertContains(code_search, "HTML &amp; CSS Layout")

        empty_search = self.client.get(reverse("workshops:catalog"), {"q": "nonexistent_xyz"})
        self.assertContains(empty_search, "No workshops found")
        self.assertContains(empty_search, "All workshops")

    def test_workshop_details_open_closed_and_404(self):
        open_resp = self.client.get(reverse("workshops:workshop_detail", args=[self.w_py1.pk]))
        self.assertEqual(open_resp.status_code, 200)
        self.assertContains(open_resp, f"{reverse('workshops:register')}?workshop={self.w_py1.pk}")

        closed_resp = self.client.get(reverse("workshops:workshop_detail", args=[self.w_closed.pk]))
        self.assertEqual(closed_resp.status_code, 200)
        self.assertContains(closed_resp, "currently closed")
        self.assertNotContains(closed_resp, "Apply for this workshop")

        missing_resp = self.client.get(reverse("workshops:workshop_detail", args=[99999]))
        self.assertEqual(missing_resp.status_code, 404)

    def test_registration_form_validation_submission_and_refresh(self):
        pre_resp = self.client.get(reverse("workshops:register"), {"workshop": self.w_py2.pk})
        self.assertEqual(pre_resp.status_code, 200)
        self.assertEqual(pre_resp.context["form"].initial["workshop"], self.w_py2)

        invalid_resp = self.client.post(
            reverse("workshops:register"),
            {
                "full_name": "Alex Rivera",
                "email": "not-an-email",
                "phone": "+1-555-0123",
                "workshop": self.w_py2.pk,
                "message": "Keep my inputs",
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertContains(invalid_resp, "Enter a valid email address.")
        self.assertContains(invalid_resp, 'value="Alex Rivera"')
        self.assertContains(invalid_resp, "Keep my inputs")
        self.assertEqual(invalid_resp.context["form"].data["workshop"], str(self.w_py2.pk))

        closed_post = self.client.post(
            reverse("workshops:register"),
            {
                "full_name": "Alex Rivera",
                "email": "alex@example.com",
                "phone": "+1-555-0123",
                "workshop": self.w_closed.pk,
                "message": "",
            },
        )
        self.assertEqual(closed_post.status_code, 200)
        self.assertContains(closed_post, "currently closed")

        before_count = Registration.objects.count()
        valid_resp = self.client.post(
            reverse("workshops:register"),
            {
                "full_name": "Alex Rivera",
                "email": "alex@example.com",
                "phone": "+1-555-0123",
                "workshop": self.w_py1.pk,
                "message": "Excited to join!",
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        self.assertEqual(Registration.objects.count(), before_count + 1)
        created = Registration.objects.get(email="alex@example.com")
        self.assertContains(valid_resp, created.registration_id)
        self.assertContains(valid_resp, self.w_py1.title)
        self.assertContains(valid_resp, "Pending")

        refresh_resp = self.client.get(
            reverse("workshops:register_success", args=[created.registration_id])
        )
        self.assertEqual(refresh_resp.status_code, 200)
        self.assertEqual(Registration.objects.count(), before_count + 1)

    def test_status_lookup_validation_case_and_admin_update(self):
        empty_resp = self.client.post(reverse("workshops:registration_status"), {"registration_id": ""})
        self.assertContains(empty_resp, "Please enter a registration ID")

        bad_fmt = self.client.post(reverse("workshops:registration_status"), {"registration_id": "BAD-123"})
        self.assertContains(bad_fmt, "Invalid registration ID format")

        unknown = self.client.post(
            reverse("workshops:registration_status"),
            {"registration_id": "REG-00000000"},
        )
        self.assertContains(unknown, "No registration was found")

        lower_ref = self.reg_confirmed.registration_id.lower()
        found_resp = self.client.post(
            reverse("workshops:registration_status"),
            {"registration_id": lower_ref},
        )
        self.assertContains(found_resp, self.reg_confirmed.registration_id)
        self.assertContains(found_resp, self.w_closed.title)
        self.assertContains(found_resp, "Confirmed")

        self.reg_confirmed.status = Registration.STATUS_CANCELLED
        self.reg_confirmed.save()
        updated_resp = self.client.post(
            reverse("workshops:registration_status"),
            {"registration_id": lower_ref},
        )
        self.assertContains(updated_resp, "Cancelled")
