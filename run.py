#!/usr/bin/env python
"""Точка входа для Flask приложения."""

import os
from src.task_manager import create_app

app = create_app()

if __name__ == '__main__':
    debug = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    app.run(debug=debug)