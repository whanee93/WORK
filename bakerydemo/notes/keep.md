# 유지할 기능 체크리스트 (Wagtail 8.1 · Django 6 · Python 3.12 업그레이드)

기준: 업그레이드 전 사이트(Wagtail 2.16 / Django 4.0 / Python 3.10)가 실제로 내는 결과.
범위: 유저가 쓰는 화면과 외부 연동 API. 관리자 화면(`/admin`)과 내부 코드는 제외.

## 요청서(bakerydemo/notes/request.md)의 유지할 기능 — 원문

- [ ] 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- [ ] 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- [ ] 빵: 빵마다 원산지와 종류가 보인다
- [ ] 매장: 영업시간과 영업 상태 문구가 보인다
- [ ] 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
- [ ] 문의: 문의를 보내면 감사 화면이 뜬다
- [ ] 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- [ ] 데이터: DB의 페이지와 이미지가 그대로다

아래는 위 여덟 줄을 화면·API 단위로 풀어 쓴 것이다. 매장의 "영업 상태 문구"(지점 상세의 열림/닫힘 표시)는 아래 지점 항목에 포함한다.

## 유저가 쓰는 화면

### 공통
- [ ] 모든 화면에서 상단 메뉴와 하위 메뉴, 푸터, 검색창(`GET /search`)이 같다.
- [ ] 모바일 메뉴(☰) 접기가 동작한다. 지금은 jQuery 1.12.4와 bootstrap.js 3.3.7에 기댄다. 브라우저로 따로 확인한다.
- [ ] 없는 주소는 404 화면이 뜬다. 예: `/no-such-page/`, `/breads/no-such-bread/`.
- [ ] 사이트 내부 링크는 모두 200이다. 지금은 `/blog/tags/<태그>` 8개가 301로 이동한다.
- [ ] 기존에 깨진 링크는 지금 상태 그대로다(고치지 않는다): `/maps/…`, `/en/stable/getting_started/index.html`, `/blog/rich-text-fields-and-faster-horses/`는 404.
- [ ] `/sitemap.xml`이 같은 주소 목록을 낸다.

### 홈 `/`
- [ ] 제목 "Welcome to the Wagtail Bakery!"와 "Our most excellent bread" 섹션이 있다.
- [ ] 대표 빵과 이미지 14장이 같은 순서로 나온다.

### 빵 `/breads/`
- [ ] 목록 11개가 같은 순서로 나온다. 한 페이지 12개씩 나누고, `?page=2`, `?page=999`, `?page=abc`가 지금과 똑같이 처리된다.
- [ ] 빵 상세 11개가 열린다: anadama-bread, anpan, appam-hoppers, arepa, bagel, baguette-french-stick-french-bread, bammy, bazin, bhakri, black-bread, bolani.
- [ ] 각 상세에 Origin(원산지), Type(종류), 재료, 소개, 본문, 이미지가 같다.

### 블로그 `/blog/`
- [ ] 글 6편이 같은 순서로 나온다. 제목, 이미지, 저자, 태그도 같다.
- [ ] 태그별 글 목록(`/blog/tags/<태그>/`)이 같다.
- [ ] 없는 태그는 "There are no blog posts tagged with …" 안내가 뜬다.
- [ ] 글 본문의 소제목, 인용, 이미지, 임베드 블록이 같다.

### 지점 `/locations/`
- [ ] 지점 6곳(new-york, reykjavik, london, wellington, hofn, akranes)이 열린다.
- [ ] 주소, 영업시간, 영업 상태 문구, 좌표(지도 링크)가 같다.

### 그 밖의 화면
- [ ] `/about/`, `/gallery/`가 열린다. 갤러리에는 이미지 11장이 있다.
- [ ] 문의 `/contact-us/`에는 입력 항목이 있고, 비워서 보내면 필수 오류가 나온다.
- [ ] 올바르게 보내면 감사 화면이 나오고, 메일이 한 통 나간다.
- [ ] 검색 `/search/`: 빈 검색어는 결과 없음.
- [ ] `?q=bread`, `?q=baguette`, `?q=iceland`는 같은 결과를 내고, 없는 말(`zzzznothing`)은 "결과 없음"이다.
- [ ] 검색 결과는 10개씩 나누고, 잘못된 `page` 값도 지금처럼 처리된다.

## 외부 연동 API (`/api/v2/`)

- [ ] `pages/`: 목록, `limit`, `offset`, `order=title`, `search=`, `child_of=`, `slug=`, `type=`, `fields=*`가 지금과 같은 결과를 낸다.
- [ ] 페이지 종류별 응답 필드(`type=breads.BreadPage`, `blog.BlogPage`, `locations.LocationPage`)가 같다.
- [ ] `pages/<id>/` 상세가 페이지 30개 모두 같다.
- [ ] 없는 `type`은 400, 없는 id는 404를 지금처럼 낸다.
- [ ] `images/` 목록과 `images/<id>/` 상세 37개가 같다. `fields=*`와 `download_url`도 같다.
- [ ] `documents/` 목록이 같다(지금 문서 0건).
- [ ] JSON 키 이름, 중첩 구조, `meta`(`type`, `detail_url`, `html_url`, `slug`), `total_count`가 같다.

## DB 데이터(화면과 API 아래의 것)

- [ ] 페이지 31개(루트 포함), 이미지 37개, 문서 0개가 그대로다.
- [ ] 빵의 재료·원산지·종류, 블로그의 태그·저자, 푸터 문구가 그대로다.
