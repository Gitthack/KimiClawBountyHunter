import logging
import sys


class SimpleLogger:
    def __init__(self, name: str):
        self.name = name
    
    def info(self, msg: str) -> None:
        print(f"[{self.name}] INFO: {msg}")
    
    def error(self, msg: str) -> None:
        print(f"[{self.name}] ERROR: {msg}", file=sys.stderr)


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    logger.setLevel(logging.INFO)
    return logger
