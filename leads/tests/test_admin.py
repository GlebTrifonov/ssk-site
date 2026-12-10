import pytest
from django.urls import reverse

from leads.models import Lead


@pytest.mark.django_db
def test_admin_lead_consent_is_readonly(admin_client):
    lead = Lead.objects.create(name="Alex", phone="+375298308649", consent=True)
    response = admin_client.get(reverse("admin:leads_lead_change", args=[lead.pk]))
    assert response.status_code == 200
    assert 'name="consent"' not in response.content.decode()
