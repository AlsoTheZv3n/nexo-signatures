import asyncio
import logging
import os
import signal
import ssl

from aiosmtpd.controller import Controller

from src.config import config
from src.handler import NexoSmtpHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("nexo.smtp")


def create_tls_context() -> ssl.SSLContext | None:
    if not config.enable_tls:
        logger.warning("TLS disabled – running in plaintext mode (dev only)")
        return None

    if not os.path.exists(config.tls_cert_path) or not os.path.exists(config.tls_key_path):
        logger.warning("TLS cert/key not found at %s / %s – running without TLS", config.tls_cert_path, config.tls_key_path)
        return None

    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(config.tls_cert_path, config.tls_key_path)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    return ctx


async def run_server() -> None:
    handler = NexoSmtpHandler()
    tls_context = create_tls_context()

    controller = Controller(
        handler,
        hostname="0.0.0.0",
        port=config.smtp_port,
        tls_context=tls_context,
        require_starttls=tls_context is not None,
    )

    controller.start()
    logger.info("NEXO SMTP Relay listening on port %d (TLS: %s)", config.smtp_port, tls_context is not None)

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()

    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            # Windows doesn't support add_signal_handler
            pass

    try:
        await stop_event.wait()
    except KeyboardInterrupt:
        pass
    finally:
        logger.info("Shutting down SMTP Relay...")
        controller.stop()


if __name__ == "__main__":
    asyncio.run(run_server())
