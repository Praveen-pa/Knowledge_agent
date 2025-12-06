import logging

LOG_FILE = "app_logs.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

def log_info(msg: str):
    print("[INFO]", msg)
    logging.info(msg)

def log_error(msg: str):
    print("[ERROR]", msg)
    logging.error(msg)