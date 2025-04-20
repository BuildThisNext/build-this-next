"""
This package contains service integrations with external systems.
"""

from services.firestore import (
    init_firestore,
    fetch_latest_news_document,
    save_problem_space
)

__all__ = [
    'init_firestore',
    'fetch_latest_news_document',
    'save_problem_space'
]
