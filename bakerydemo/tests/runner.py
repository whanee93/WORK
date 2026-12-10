"""테스트 러너: 기준점 DB(업그레이드 전 사이트의 실제 DB)를 복사해 그 위에서 migrate 후 테스트한다."""
import os
import shutil
import tempfile

from django.conf import settings
from django.core.management import call_command
from django.db import connections
from django.test.runner import DiscoverRunner

BASELINE_DB = os.path.join(os.path.dirname(__file__), 'baseline', 'bakerydemodb.sqlite3')


class BaselineRunner(DiscoverRunner):
    def setup_databases(self, **kwargs):
        self._tmpdir = tempfile.mkdtemp(prefix='bakery-test-')
        path = os.path.join(self._tmpdir, 'db.sqlite3')
        shutil.copyfile(BASELINE_DB, path)
        conn = connections['default']
        conn.close()
        settings.DATABASES['default']['NAME'] = path
        conn.settings_dict['NAME'] = path
        call_command('migrate', interactive=False, verbosity=0)
        return []

    def teardown_databases(self, old_config, **kwargs):
        connections['default'].close()
        shutil.rmtree(self._tmpdir, ignore_errors=True)
