from django.template.loader import render_to_string
from pytest_django.asserts import assertTemplateUsed


def test_404_page(client):
    response = client.get("/no-such-page/")
    assert response.status_code == 404
    assertTemplateUsed(response, "404.html")


def test_500_page_renders_without_request():
    html = render_to_string("500.html")
    assert "Что-то пошло не так" in html
