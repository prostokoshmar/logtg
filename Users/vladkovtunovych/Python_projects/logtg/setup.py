from setuptools import setup

APP = ['telegram_logger.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': True,
    'iconfile': 'icon.icns',  # або прибери цей рядок, якщо не маєш іконки
    'packages': ['telethon', 'rumps'],
    'plist': {
        'LSUIElement': True,  # не показує іконку в Dock
    }
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)