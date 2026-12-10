import pytest

from leads.forms import LeadForm


def test_lead_form_valid_phone(lead_data):
    form = LeadForm(data=lead_data)
    result = form.is_valid()
    assert result


@pytest.mark.parametrize("phone", ["123", "375298308649", "+8487678980"])
def test_lead_form_invalid_phone(lead_data, phone):
    lead_data["phone"] = phone
    form = LeadForm(data=lead_data)
    result = form.is_valid()
    assert not result
    assert "phone" in form.errors


def test_lead_form_invalid_without_consent(lead_data):
    lead_data.pop("consent")
    form = LeadForm(data=lead_data)
    result = form.is_valid()
    assert not result
    assert "consent" in form.errors


def test_lead_form_invalid_with_website(lead_data):
    lead_data["website"] = "test"
    form = LeadForm(data=lead_data)
    result = form.is_valid()
    assert not result
    assert "website" in form.errors


def test_lead_form_invalid_with_too_long_message(lead_data):
    lead_data["message"] = "a" * 2001
    form = LeadForm(data=lead_data)
    result = form.is_valid()
    assert not result
    assert "message" in form.errors
