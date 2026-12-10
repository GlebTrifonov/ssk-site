from datetime import timedelta

import pytest
from django.core.management import call_command
from django.utils import timezone

from leads.models import Lead


@pytest.mark.django_db
def test_delete_old_leads_removes_only_old():
    old = Lead.objects.create(name="Old", phone="+375298308649")
    new = Lead.objects.create(name="New", phone="+375298308649")
    Lead.objects.filter(pk=old.pk).update(
        created_at=timezone.now() - timedelta(days=366)
    )

    call_command("delete_old_leads")

    assert not Lead.objects.filter(pk=old.pk).exists()
    assert Lead.objects.filter(pk=new.pk).exists()
