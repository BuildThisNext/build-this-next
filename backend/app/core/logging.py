from logging.config import dictConfig
import sys


def configure_logging():
    """Configure logging for the application."""
    log_level = "INFO"
    log_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s [%(name)s] %(levelname)s: %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "stream": sys.stdout,
                "formatter": "default",
                "level": log_level,
            },
            "logfile": {
                "class": "logging.FileHandler",
                "filename": "app.log",
                "formatter": "default",
                "level": log_level,
                "encoding": "utf-8",
            },
        },
        "loggers": {
            "app": {
                "handlers": ["console", "logfile"],
                "level": log_level,
                "propagate": False,
            },
            "app.infrastructure": {
                "handlers": ["console", "logfile"],
                "level": log_level,
                "propagate": False,
            },
            "app.application": {
                "handlers": ["console", "logfile"],
                "level": log_level,
                "propagate": False,
            },
            "app.domain": {
                "handlers": ["console", "logfile"],
                "level": log_level,
                "propagate": False,
            },
            "app.api": {
                "handlers": ["console", "logfile"],
                "level": log_level,
                "propagate": False,
            },
            "uvicorn": {
                "handlers": ["console", "logfile"],
                "level": log_level,
                "propagate": False,
            },
            "uvicorn.access": {
                "handlers": ["console", "logfile"],
                "level": log_level,
                "propagate": False,
            },
        },
        "root": {"handlers": ["console", "logfile"], "level": log_level},
    }
    dictConfig(log_config)
