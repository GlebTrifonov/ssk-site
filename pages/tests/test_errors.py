from django.template.loader import render_to_string
from pytest_django.asserts import assertTemplateUsed


def test_404_page(client):
    response = client.get("/no-such-page/")
    assert response.status_code == 404
    assertTemplateUsed(response, "404.html")


def test_500_page_renders_without_request():
    html = render_to_string("500.html")
    assert "Что-то пошло не так" in html


def test_500_sends_telegram_message(client, settings, mocker):
    settings.TELEGRAM_BOT_TOKEN = "token"
    settings.TELEGRAM_CHAT_ID = "123"
    mock_post = mocker.patch("leads.telegram.requests.post")
    mocker.patch(
        "django.views.generic.base.TemplateView.get",
        side_effect=ValueError("+375291112233"),
    )
    client.raise_request_exception = False

    response = client.get("/privacy/?phone=%2B375291112233")

    assert response.status_code == 500
    mock_post.assert_called_once()
    text = mock_post.call_args.kwargs["json"]["text"]
    assert text == "Ошибка на сайте: Internal Server Error: /privacy/"


def test_404_does_not_send_telegram_message(client, settings, mocker):
    settings.TELEGRAM_BOT_TOKEN = "token"
    settings.TELEGRAM_CHAT_ID = "123"
    mock_post = mocker.patch("leads.telegram.requests.post")

    response = client.get("/no-such-page/")

    assert response.status_code == 404
    mock_post.assert_not_called()
