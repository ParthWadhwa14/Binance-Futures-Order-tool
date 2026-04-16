import logging
import os


def setup_logger(log_file: str = "logs/app.log", level: int = logging.INFO) -> None:
    """Configure file logging once for the whole app.

    Writes INFO+ logs to `logs/info.log` and ERROR+ logs to `logs/error.log`.
    """

    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    root = logging.getLogger()
    if root.handlers:
        return

    root.setLevel(level)

    fmt = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    # INFO log
    info_handler = logging.FileHandler("logs/info.log")
    info_handler.setLevel(logging.INFO)
    info_handler.setFormatter(fmt)

    # ERROR log
    error_handler = logging.FileHandler("logs/error.log")
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(fmt)

    root.addHandler(info_handler)
    root.addHandler(error_handler)
