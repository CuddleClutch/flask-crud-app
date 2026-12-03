import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    os.environ['DATABASE'] = db_path

    if 'app' in sys.modules:
        del sys.modules['app']
    import app as app_module

    app_module.app.config['TESTING'] = True
    app_module.app.config['WTF_CSRF_ENABLED'] = False
    app_module.app.config['DATABASE'] = db_path
    app_module.init_db()

    with app_module.app.test_client() as client:
        yield client

    os.close(db_fd)
    os.unlink(db_path)
