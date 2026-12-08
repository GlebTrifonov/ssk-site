import pytest
from django.urls import reverse

from leads.forms import LeadForm
from projects.models import Project, Review
from services.models import Service


@pytest.mark.django_db
def test_home_shows_only_active_services(client):
    active = Service.objects.create(title="Active")
    hidden = Service.objects.create(title="Hidden", is_active=False)
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert active in response.context["services"]
    assert hidden not in response.context["services"]


@pytest.mark.django_db
def test_home_shows_only_active_reviews(client):
    active = Review.objects.create(author="Active", text="test_active")
    hidden = Review.objects.create(author="Hidden", text="text_hidden", is_active=False)
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert active in response.context["reviews"]
    assert hidden not in response.context["reviews"]


@pytest.mark.django_db
def test_home_shows_only_active_projects(client):
    service = Service.objects.create(title="Roof")
    active = Project.objects.create(title="Active", service=service)
    hidden = Project.objects.create(title="Hidden", service=service, is_active=False)
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert active in response.context["projects"]
    assert hidden not in response.context["projects"]


def test_privacy_page_opens(client):
    response = client.get(reverse("privacy"))
    assert response.status_code == 200


def test_robots_txt(client):
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/plain")
    assert "Sitemap: http://testserver/sitemap.xml" in response.content.decode()


def test_sitemap_xml(client):
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    body = response.content.decode()
    assert "<loc>http://testserver/</loc>" in body
    assert "<loc>http://testserver/privacy/</loc>" in body
    assert "/lead/" not in body


@pytest.mark.django_db
def test_home_has_lead_form(client):
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert isinstance(response.context["form"], LeadForm)
