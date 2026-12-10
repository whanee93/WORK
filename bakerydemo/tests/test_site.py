"""유저가 보는 화면: 사이트 전체를 링크로 돌아다니며 각 화면을 원본 기대값과 비교한다."""
import re
from collections import deque

from django.test import TestCase

from bakerydemo.tests.helpers import check_golden, page_view

SKIP = ('/admin', '/django-admin', '/static', '/media', '/__debug__', '/documents', '/api', '/sitemap')


def internal(href):
    href = re.sub(r'^https?://testserver', '', href)
    if not href.startswith('/') or href.startswith('//'):
        return None
    href = href.split('#')[0]
    if not href or href.startswith(SKIP):
        return None
    return href


class SiteTests(TestCase):
    def test_crawl_every_screen(self):
        seen, queue, result = set(), deque(['/']), {}
        while queue:
            url = queue.popleft()
            if url in seen:
                continue
            seen.add(url)
            r = self.client.get(url, follow=False)
            entry = {'status': r.status_code}
            if r.status_code == 200 and 'text/html' in r['Content-Type']:
                view = page_view(r.content.decode())
                entry['view'] = view
                for href in view['links']:
                    h = internal(href)
                    if h and h not in seen:
                        queue.append(h)
            elif r.status_code in (301, 302):
                entry['location'] = r['Location']
            result[url] = entry
        self.assertGreater(len(result), 30)
        check_golden(self, 'site_crawl', result)

    def test_breads_pagination(self):
        out = {}
        for q in ('/breads/', '/breads/?page=2', '/breads/?page=999', '/breads/?page=abc'):
            r = self.client.get(q)
            out[q] = [r.status_code, page_view(r.content.decode())]
        check_golden(self, 'breads_pagination', out)

    def test_blog_tags(self):
        out = {}
        for q in ('/blog/tags/', '/blog/tags/bread/', '/blog/tags/no-such-tag/', '/blog/?page=2'):
            r = self.client.get(q)
            out[q] = [r.status_code, page_view(r.content.decode())]
        check_golden(self, 'blog_tags', out)

    def test_search(self):
        out = {}
        for q in ('', '?q=bread', '?q=baguette', '?q=iceland', '?q=zzzznothing', '?q=bread&page=2', '?q=bread&page=x'):
            r = self.client.get('/search/' + q)
            out[q] = [r.status_code, page_view(r.content.decode())]
        check_golden(self, 'search', out)

    def test_404_and_misc(self):
        out = {}
        for q in ('/no-such-page/', '/breads/no-such-bread/', '/sitemap.xml'):
            r = self.client.get(q)
            body = r.content.decode()
            if q.endswith('.xml'):
                body = re.sub(r'<lastmod>[^<]*</lastmod>', '', body)
                body = re.sub(r'http://testserver', '', body)
                out[q] = [r.status_code, body]
            else:
                out[q] = [r.status_code, page_view(body)]
        check_golden(self, 'misc', out)
