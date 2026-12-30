import logging

from ape.logging import logger

from silverback import SilverbackBot
from silverback.settings import Settings


def test_startup_does_not_log_credentials(create_settings, monkeypatch, caplog):
    cluster_key = "fake-cluster-key"
    broker_password = "fake-broker-password"
    result_password = "fake-result-password"
    settings = Settings(
        BOT_NAME="test-bot",
        CLUSTER_URI="http://127.0.0.1:47171",
        CLUSTER_API_KEY=cluster_key,
        BROKER_KWARGS={"url": f"redis://:{broker_password}@127.0.0.1:6379"},
        RESULT_BACKEND_KWARGS={"redis_url": f"redis://:{result_password}@127.0.0.1:6379"},
    )
    fake = create_settings()
    monkeypatch.setattr(Settings, "get_provider_context", lambda self: fake.get_provider_context())
    monkeypatch.setattr(Settings, "get_broker", lambda self: fake.get_broker())

    with caplog.at_level(logging.DEBUG), logger.at_level(logging.DEBUG):
        bot = SilverbackBot(settings=settings)

    output = caplog.text
    assert 'BOT_NAME="test-bot"' in output
    assert 'BROKER_CLASS="taskiq:InMemoryBroker"' in output
    assert 'CLUSTER_URI="http://127.0.0.1:47171"' in output
    for secret in (cluster_key, broker_password, result_password):
        assert secret not in output
    assert bot.cluster.headers["X-API-Key"] == cluster_key
