import logging
import urllib.request

logger = logging.getLogger("app.imds")

IMDS_URL = "http://169.254.169.254/latest"
IMDS_TIMEOUT_SECONDS = 2


def fetch_token() -> str:
    request = urllib.request.Request(
        f"{IMDS_URL}/api/token",
        method="PUT",
        headers={"X-aws-ec2-metadata-token-ttl-seconds": "60"},
    )
    with urllib.request.urlopen(request, timeout=IMDS_TIMEOUT_SECONDS) as response:
        return response.read().decode()


def fetch_metadata(path: str) -> str:
    """Read an instance metadata value from IMDSv2. Returns "unknown" outside EC2 or on any error."""
    try:
        request = urllib.request.Request(
            f"{IMDS_URL}/meta-data/{path}",
            headers={"X-aws-ec2-metadata-token": fetch_token()},
        )
        with urllib.request.urlopen(request, timeout=IMDS_TIMEOUT_SECONDS) as response:
            return response.read().decode().strip()
    except Exception as error:  # noqa: BLE001 - any failure falls back to "unknown"
        logger.warning("Could not read %s from IMDS: %s", path, error)
        return "unknown"
