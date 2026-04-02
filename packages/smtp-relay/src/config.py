import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    backend_url: str = os.getenv("BACKEND_URL", "http://localhost:8000")
    tls_cert_path: str = os.getenv("TLS_CERT_PATH", "/certs/fullchain.pem")
    tls_key_path: str = os.getenv("TLS_KEY_PATH", "/certs/privkey.pem")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_port_plain: int = int(os.getenv("SMTP_PORT_PLAIN", "25"))
    smtp_hostname: str = os.getenv("SMTP_HOSTNAME", "smtp.nexo.ch")
    exchange_smart_host: str = os.getenv("EXCHANGE_SMART_HOST", "smtp.office365.com")
    exchange_smart_host_port: int = int(os.getenv("EXCHANGE_SMART_HOST_PORT", "25"))
    enable_tls: bool = os.getenv("ENABLE_TLS", "true").lower() == "true"


config = Config()
