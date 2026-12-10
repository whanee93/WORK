"""문의 양식, 관리자 화면, 편집자가 글을 올리는 흐름."""
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase

from wagtail.core.models import Page
from bakerydemo.breads.models import BreadPage, BreadsIndexPage
from bakerydemo.base.models import FormPage, FormField
from bakerydemo.tests.helpers import check_golden, page_view


class ContactFormTests(TestCase):
    def test_form_get_shows_fields(self):
        r = self.client.get('/contact-us/')
        self.assertEqual(r.status_code, 200)
        check_golden(self, 'contact_get', page_view(r.content.decode()))

    def test_form_invalid_and_valid_post(self):
        page = FormPage.objects.get()
        fields = list(FormField.objects.filter(page=page).order_by('sort_order').values_list('clean_name', 'label', 'field_type', 'required'))
        r = self.client.post('/contact-us/', {})
        invalid = [r.status_code, 'required' in r.content.decode().lower() or 'This field is required' in r.content.decode()]
        data = {}
        for clean_name, label, ftype, required in fields:
            data[clean_name] = {'email': 'a@example.com', 'checkbox': 'on', 'checkboxes': 'x', 'number': '3'}.get(ftype, 'hello')
        r = self.client.post('/contact-us/', data, follow=True)
        valid = [r.status_code, page_view(r.content.decode()), len(mail.outbox)]
        check_golden(self, 'contact_post', {'fields': fields, 'invalid': invalid, 'valid': valid})


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser('tester', 't@example.com', 'pw-tester-1')

    def test_login_page_and_login(self):
        r = self.client.get('/admin/login/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'name="username"')
        r = self.client.post('/admin/login/', {'username': 'tester', 'password': 'pw-tester-1'})
        self.assertEqual(r.status_code, 302)
        bad = self.client.post('/admin/login/', {'username': 'tester', 'password': 'nope'})
        self.assertEqual(bad.status_code, 200)

    def test_anonymous_admin_redirects_to_login(self):
        r = self.client.get('/admin/')
        self.assertEqual(r.status_code, 302)
        self.assertIn('/admin/login/', r['Location'])

    def test_admin_screens_render(self):
        self.client.force_login(self.admin)
        urls = ['/admin/', '/admin/pages/', '/admin/pages/3/', '/admin/images/', '/admin/documents/',
                '/admin/snippets/', '/admin/snippets/breads/country/', '/admin/snippets/breads/breadtype/',
                '/admin/snippets/breads/breadingredient/', '/admin/snippets/base/footertext/',
                '/admin/users/', '/admin/sites/', '/admin/redirects/', '/admin/forms/',
                '/admin/search/', '/admin/search/?q=bread', '/admin/pages/search/?q=bread',
                '/admin/pages/34/edit/', '/admin/pages/62/edit/', '/admin/pages/64/edit/',
                '/admin/pages/60/edit/', '/admin/pages/69/edit/', '/admin/pages/3/add_subpage/',
                '/admin/pages/add/breads/breadpage/3/', '/admin/pages/add/blog/blogpage/61/',
                '/admin/images/37/', '/admin/images/add/', '/django-admin/login/']
        got = {}
        for u in urls:
            r = self.client.get(u, follow=True)
            got[u] = r.status_code
        check_golden(self, 'admin_status', got)

    def test_admin_page_explorer_lists_children(self):
        self.client.force_login(self.admin)
        r = self.client.get('/admin/pages/3/')
        self.assertContains(r, 'Anadama')
        self.assertContains(r, 'Bolani')

    def test_admin_publish_flow_via_orm_and_view(self):
        """편집자가 빵 글을 만들어 올리면 목록·상세·검색에 나타난다."""
        index = BreadsIndexPage.objects.get()
        before = self.client.get('/breads/').content.decode().count('Test Loaf')
        bread = BreadPage(title='Test Loaf', slug='test-loaf', introduction='A loaf made by a test')
        index.add_child(instance=bread)
        bread.save_revision().publish()
        r = self.client.get('/breads/test-loaf/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Test Loaf')
        self.assertEqual(before, 0)
        self.assertContains(self.client.get('/breads/'), 'Test Loaf')
        bread.unpublish()
        self.assertEqual(self.client.get('/breads/test-loaf/').status_code, 404)
