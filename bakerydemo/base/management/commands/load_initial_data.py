import json
import os
import tempfile

from django.conf import settings
from django.core.files.storage import default_storage, FileSystemStorage
from django.core.management.base import BaseCommand
from django.core.management import call_command

from wagtail.models import Locale, Site, Page


PAGE_PERMISSION_CODENAMES = {
    'add': 'add_page',
    'edit': 'change_page',
    'publish': 'publish_page',
    'bulk_delete': 'bulk_delete_page',
    'lock': 'lock_page',
    'unlock': 'unlock_page',
}


class Command(BaseCommand):
    def _copy_files(self, local_storage, path):
        """
        Recursively copy files from local_storage to default_storage. Used
        to automatically bootstrap the media directory (both locally and on
        cloud providers) with the images linked from the initial data (and
        included in MEDIA_ROOT).
        """
        directories, file_names = local_storage.listdir(path)
        for directory in directories:
            self._copy_files(local_storage, path + directory + '/')
        for file_name in file_names:
            with local_storage.open(path + file_name) as file_:
                default_storage.save(path + file_name, file_)

    def _upgraded_fixture(self, fixture_file):
        """
        시드 파일(bakerydemo.json)은 2022년 원본 그대로 두고, 로드할 때 새 판에 맞게 바꾼다.
        - Query · QueryDailyHits 는 wagtailsearch 앱에서 wagtailsearchpromotions 앱으로 옮겨졌다.
        - 페이지는 locale 을 명시해야 한다(Wagtail 7.3). 시드에는 없어서 기본 로케일을 넣는다.
        - 그룹 페이지 권한의 permission_type 은 auth 권한(permission)으로 바뀌었다.
        """
        with open(fixture_file, encoding='utf-8') as f:
            records = json.load(f)

        default_locale_id = Locale.get_default().pk
        for record in records:
            if record['model'] in ('wagtailsearch.query', 'wagtailsearch.querydailyhits'):
                record['model'] = record['model'].replace(
                    'wagtailsearch.', 'wagtailsearchpromotions.')
            elif record['model'] == 'wagtailcore.page':
                record['fields'].setdefault('locale', default_locale_id)
            elif record['model'] == 'wagtailcore.grouppagepermission':
                permission_type = record['fields'].pop('permission_type', None)
                if permission_type is not None:
                    record['fields']['permission'] = [
                        PAGE_PERMISSION_CODENAMES[permission_type], 'wagtailcore', 'page']

        handle, path = tempfile.mkstemp(suffix='.json', prefix='bakerydemo-')
        with os.fdopen(handle, 'w', encoding='utf-8') as f:
            json.dump(records, f)
        return path

    def handle(self, **options):
        fixtures_dir = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
        fixture_file = os.path.join(fixtures_dir, 'bakerydemo.json')

        print("Copying media files to configured storage...")
        local_storage = FileSystemStorage(os.path.join(fixtures_dir, 'media'))
        self._copy_files(local_storage, '')  # file storage paths are relative

        # Wagtail creates default Site and Page instances during install, but we already have
        # them in the data load. Remove the auto-generated ones.
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()

        upgraded_fixture = self._upgraded_fixture(fixture_file)
        try:
            call_command('loaddata', upgraded_fixture, verbosity=0)
        finally:
            os.remove(upgraded_fixture)
        call_command('update_index', verbosity=0)

        print("Awesome. Your data is loaded! The bakery's doors are almost ready to open...")
