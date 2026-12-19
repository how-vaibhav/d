from django.test import TestCase
from django.contrib.auth.models import User

from schemesapp.models import Notification, Scheme, UserDetails


class SchemeNotificationSignalTests(TestCase):
    def test_new_scheme_creates_one_notification_per_user(self):
        user = User.objects.create_user(username="citizen")
        UserDetails.objects.create(
            user=user,
            name="Citizen",
            email="citizen@example.com",
            gender="M",
            maritial_status="NOT MARRIED",
            location="urban",
            caste="G",
            disability=False,
            minority=False,
            below_poverty_line=False,
            income=0,
        )

        scheme = Scheme.objects.create(
            name="Test scheme",
            objective="Test objective",
            benefits="Test benefit",
            agency="Test agency",
        )

        self.assertEqual(
            Notification.objects.filter(user=user, scheme=scheme).count(),
            1,
        )
