import os
from pathlib import Path

APP_NAME = '本地知识库'
APP_VERSION = '1.0.0'

BASE_DIR = Path(__file__).parent.absolute()
DATA_DIR = BASE_DIR / 'data'

DB_NAME = 'knowledge.db'
DB_PATH = DATA_DIR / DB_NAME

WINDOW_TITLE = '本地知识库'
WINDOW_MIN_WIDTH = 1200
WINDOW_MIN_HEIGHT = 800
WINDOW_DEFAULT_WIDTH = 1400
WINDOW_DEFAULT_HEIGHT = 900

MARKDOWN_EXTENSIONS = [
    'extra',
    'tables',
    'codehilite',
    'toc',
    'fenced_code',
    'meta',
    'nl2br',
    'sane_lists'
]

AUTO_SAVE_INTERVAL = 1000
RECENT_NOTES_LIMIT = 50
RELATED_NOTES_LIMIT = 10

DEFAULT_THEME = 'dark'
FONT_SIZE = 14
FONT_FAMILY = 'Consolas'
