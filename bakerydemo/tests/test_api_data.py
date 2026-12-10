"""외부 연동 API 응답과 DB 데이터."""
from django.test import TestCase

from wagtail.core.models import Page
from wagtail.images.models import Image
from wagtail.documents.models import Document
from bakerydemo.tests.helpers import check_golden, norm_json


class ApiTests(TestCase):
    def get(self, url):
        r = self.client.get(url)
        return [r.status_code, norm_json(r.json())]

    def test_api_pages(self):
        out = {}
        for url in ('/api/v2/pages/', '/api/v2/pages/?limit=100', '/api/v2/pages/?type=breads.BreadPage&fields=*&limit=50',
                    '/api/v2/pages/?type=blog.BlogPage&fields=*&limit=50',
                    '/api/v2/pages/?type=locations.LocationPage&fields=*&limit=50',
                    '/api/v2/pages/?search=bread', '/api/v2/pages/?order=title&limit=5&offset=5',
                    '/api/v2/pages/?child_of=3&limit=100', '/api/v2/pages/?slug=bagel',
                    '/api/v2/pages/?type=nope.Nope', '/api/v2/pages/99999/'):
            out[url] = self.get(url)
        for pid in Page.objects.filter(depth__gt=1).values_list('id', flat=True).order_by('id'):
            out['/api/v2/pages/%d/' % pid] = self.get('/api/v2/pages/%d/' % pid)
        check_golden(self, 'api_pages', out)

    def test_api_images_documents(self):
        out = {}
        for url in ('/api/v2/images/', '/api/v2/images/?limit=100', '/api/v2/images/?fields=*&limit=5',
                    '/api/v2/documents/', '/api/v2/images/99999/'):
            out[url] = self.get(url)
        for iid in Image.objects.values_list('id', flat=True).order_by('id'):
            out['/api/v2/images/%d/' % iid] = self.get('/api/v2/images/%d/' % iid)
        check_golden(self, 'api_images', out)


class DataTests(TestCase):
    def test_counts(self):
        self.assertEqual(Page.objects.count(), 31)
        self.assertEqual(Image.objects.count(), 37)
        self.assertEqual(Document.objects.count(), 0)

    def test_pages_data_unchanged(self):
        rows = []
        for p in Page.objects.order_by('path'):
            s = p.specific
            row = {'id': p.id, 'path': p.path, 'depth': p.depth, 'title': p.title, 'slug': p.slug,
                   'type': type(s).__name__, 'live': p.live, 'url_path': p.url_path}
            for f in s._meta.concrete_fields:
                if f.name in ('page_ptr', 'id') or f.model is Page:
                    continue
                v = getattr(s, f.attname)
                row[f.name] = v if isinstance(v, (int, str, bool, type(None))) else str(v)
            rows.append(row)
        check_golden(self, 'data_pages', rows)

    def test_snippets_images_and_relations(self):
        from bakerydemo.breads.models import Country, BreadIngredient, BreadType, BreadPage
        from bakerydemo.base.models import People, FooterText
        from bakerydemo.blog.models import BlogPage
        data = {
            'countries': list(Country.objects.order_by('id').values_list('id', 'title')),
            'ingredients': list(BreadIngredient.objects.order_by('id').values_list('id', 'name')),
            'types': list(BreadType.objects.order_by('id').values_list('id', 'title')),
            'people': list(People.objects.order_by('id').values_list('id', 'first_name', 'last_name', 'job_title')),
            'footer': list(FooterText.objects.values_list('id', 'body')),
            'images': list(Image.objects.order_by('id').values_list('id', 'title', 'file', 'width', 'height')),
            'bread_ingredients': {b.id: sorted(i.name for i in b.ingredients.all()) for b in BreadPage.objects.all()},
            'blog_tags': {b.id: sorted(t.name for t in b.tags.all()) for b in BlogPage.objects.all()},
            'blog_authors': {b.id: [a.last_name for a in b.authors()] for b in BlogPage.objects.all()},
        }
        check_golden(self, 'data_snippets', data)
