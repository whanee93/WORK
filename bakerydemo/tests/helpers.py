import json
import os
import re

from bs4 import BeautifulSoup

GOLDEN_DIR = os.path.join(os.path.dirname(__file__), 'golden')
UPDATE = os.environ.get('BAKERY_UPDATE_GOLDEN') == '1'


def check_golden(testcase, name, actual):
    """기대값 파일과 비교한다. BAKERY_UPDATE_GOLDEN=1 은 업그레이드 전 '원본'에서 기대값을 만들 때만 쓴다."""
    path = os.path.join(GOLDEN_DIR, name + '.json')
    actual = json.loads(json.dumps(actual, ensure_ascii=False))
    if UPDATE:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(actual, f, ensure_ascii=False, indent=1, sort_keys=True)
        return
    with open(path, encoding='utf-8') as f:
        expected = json.load(f)
    testcase.assertEqual(actual, expected)


_RENDITION = re.compile(r'\.[0-9a-f]{8}\.')


def norm_url(u):
    u = re.sub(r'^https?://(testserver|localhost(:[0-9]+)?)(?=/|$)', '', u or '')
    return _RENDITION.sub('.<h>.', u)


def page_view(html):
    """화면 비교용 요약: 제목, 제목 태그 글, 보이는 글, 링크, 이미지."""
    soup = BeautifulSoup(html, 'html.parser')
    for t in soup(['script', 'style', 'noscript']):
        t.decompose()
    text = re.sub(r'\s+', ' ', soup.get_text(' ')).strip()
    return {
        'title': soup.title.get_text().strip() if soup.title else None,
        'headings': [re.sub(r'\s+', ' ', h.get_text()).strip() for h in soup.find_all(['h1', 'h2', 'h3', 'h4'])],
        'text': text,
        'links': [norm_url(a['href']) for a in soup.find_all('a', href=True)],
        'images': [[norm_url(i.get('src')), i.get('alt')] for i in soup.find_all('img')],
        'forms': [[f.get('method'), norm_url(f.get('action'))] for f in soup.find_all('form')],
    }


def norm_json(o):
    if isinstance(o, dict):
        return {k: norm_json(v) for k, v in o.items()}
    if isinstance(o, list):
        return [norm_json(v) for v in o]
    if isinstance(o, str):
        return norm_url(o) if o.startswith('http') else o
    return o
