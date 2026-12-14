"""Search metadata for public Science in Service pages."""
from datetime import date
import html
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = 'https://scienceinservice.com/'
FAVICON = BASE + 'favicon.svg'
FAVICON_PNG = BASE + 'favicon.png'
IMAGES = {
    'glp1.html': 'og-glp1.png',
    'ramadan.html': 'og-ramadan.png',
    'ramadan-guide.html': 'og-ramadan.png',
    'ramadan-poster.html': 'og-ramadan.png',
    'ramadan-manuscript.html': 'og-ramadan.png',
    'south-asian.html': 'og-south-asian.png',
    'south-asian-guide.html': 'og-south-asian.png',
    'south-asian-poster.html': 'og-south-asian.png',
    'south-asian-manuscript.html': 'og-south-asian.png',
    'levothyroxine.html': 'og-levothyroxine.png',
}
AUTHOR = {
    '@type': 'Person',
    'name': 'Mohammad Kiyani',
    'url': BASE + 'about.html',
    'sameAs': [
        'https://www.linkedin.com/in/mohammadkiyani/',
        'https://github.com/k8yani/scienceinservice',
    ],
}
ARTICLES = {'glp1.html', 'ramadan.html', 'south-asian.html', 'ramadan-poster.html', 'south-asian-poster.html'}
GUIDES = {'levothyroxine.html', 'ramadan-guide.html', 'south-asian-guide.html'}
DESCRIPTIONS = {
    'index.html': 'Science in Service by Mohammad Kiyani is an independent student-led project sharing health research, community education and evidence-based medicine guides.',
    'about.html': 'Learn about Science in Service, Mohammad Kiyani, its research principles, editorial disclosures and community health mission.',
    'research.html': 'Explore independent health research and educational guides on GLP-1 medicines, Ramadan fasting, South Asian cardiometabolic health and thyroid medicine.',
    'topics.html': 'Browse health topics including diabetes, medicine safety, heart health, thyroid function and community health.',
    'methods.html': 'Learn how to interpret clinical research, compare risks and understand the limitations of independent research pilots.',
    'glp1.html': 'An exploratory reanalysis of the SELECT trial explores cardiovascular outcomes, digestive adverse events and treatment discontinuation.',
    'levothyroxine.html': 'An introductory medication guide to levothyroxine, thyroid hormone, blood tests, interactions, and safety. Clinical review pending.',
    'ramadan.html': 'An independent pilot review of Ramadan fasting and type 2 diabetes, including published glucose outcomes and research limitations.',
    'ramadan-guide.html': 'A draft community discussion guide for preparing to discuss Ramadan fasting and diabetes with a healthcare professional.',
    'ramadan-manuscript.html': 'Printable manuscript for the Ramadan fasting and type 2 diabetes research pilot.',
    'ramadan-poster.html': 'Printable educational research poster for the Ramadan fasting and type 2 diabetes pilot.',
    'south-asian.html': 'An independent pilot analysis of diabetes incidence and screening measures in South Asian populations.',
    'south-asian-guide.html': 'A draft community guide to cardiometabolic health and diabetes screening discussions for South Asian families.',
    'south-asian-manuscript.html': 'Printable manuscript for the South Asian cardiometabolic health research pilot.',
    'south-asian-poster.html': 'Printable research poster for the South Asian cardiometabolic health pilot.',
    'search.html': 'Search the Science in Service health research library.'
}
# Standalone manuscripts repeat the main reports. Prefer the main report for discovery.
DUPLICATES = {'ramadan-manuscript.html': 'ramadan.html',
              'south-asian-manuscript.html': 'south-asian.html'}

def url(name):
    return BASE if name == 'index.html' else BASE + name

def structured_data(name, title_text, desc, canonical, image_url):
    """Build Schema.org JSON-LD metadata matched to the page role."""
    image_obj = {'@type': 'ImageObject', 'url': image_url, 'width': 1200, 'height': 675}
    if name == 'index.html':
        return {
            '@context': 'https://schema.org',
            '@type': 'WebSite',
            'name': 'Science in Service',
            'url': BASE,
            'description': desc,
            'image': image_obj,
            'primaryImageOfPage': image_obj,
            'author': AUTHOR,
            'potentialAction': {
                '@type': 'SearchAction',
                'target': BASE + 'search.html?q={search_term_string}',
                'query-input': 'required name=search_term_string',
            },
        }
    if name == 'about.html':
        return {
            '@context': 'https://schema.org',
            '@type': 'AboutPage',
            'name': title_text,
            'url': canonical,
            'description': desc,
            'primaryImageOfPage': image_obj,
            'mainEntity': AUTHOR,
        }
    if name in ARTICLES:
        return {
            '@context': 'https://schema.org',
            '@type': 'ScholarlyArticle',
            'headline': title_text,
            'url': canonical,
            'description': desc,
            'image': image_obj,
            'author': AUTHOR,
            'isAccessibleForFree': True,
            'dateModified': date.today().isoformat(),
        }
    if name in GUIDES:
        return {
            '@context': 'https://schema.org',
            '@type': 'MedicalWebPage',
            'name': title_text,
            'url': canonical,
            'description': desc,
            'image': image_obj,
            'primaryImageOfPage': image_obj,
            'author': AUTHOR,
            'isAccessibleForFree': True,
            'educationalUse': 'Patient and community health education',
        }
    return {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        'name': title_text,
        'url': canonical,
        'description': desc,
        'primaryImageOfPage': image_obj,
    }

def render(root):
    root = Path(root)
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', ns)
    sitemap = ET.Element(f'{{{ns}}}urlset')
    today = date.today().isoformat()
    for p in sorted(root.glob('*.html')):
        name = p.name
        s = p.read_text(encoding='utf8')
        # Google ownership-verification files are plain text despite their HTML extension.
        if name.startswith('google') and s.startswith('google-site-verification:'):
            continue
        desc = DESCRIPTIONS.get(name)
        title_match = re.search(r'<title>(.*?)</title>', s, re.S)
        raw_title = html.unescape(title_match.group(1)).strip() if title_match else 'Science in Service'
        clean_title = raw_title.removesuffix(' | Science in Service')
        if desc is None:
            desc = raw_title or 'Science in Service health education.'
        canonical = url(DUPLICATES.get(name, name))
        escaped_desc = html.escape(desc, quote=True)
        escaped_title = html.escape(clean_title, quote=True)
        meta = (
            f'<link rel="icon" type="image/svg+xml" href="{FAVICON}">'
            f'<link rel="icon" type="image/png" sizes="192x192" href="{FAVICON_PNG}">'
            f'<link rel="apple-touch-icon" href="{FAVICON_PNG}">'
            f'<meta name="description" content="{escaped_desc}">'
            f'<link rel="canonical" href="{canonical}">'
        )
        if name == 'search.html':
            meta += '<meta name="robots" content="noindex">'
        else:
            og_type = 'article' if name in ARTICLES or name in GUIDES else 'website'
            image_url = BASE + IMAGES.get(name, 'og-default.png')
            meta += (
                f'<meta name="robots" content="max-image-preview:large">'
                f'<meta property="og:site_name" content="Science in Service">'
                f'<meta property="og:type" content="{og_type}">'
                f'<meta property="og:title" content="{escaped_title}">'
                f'<meta property="og:description" content="{escaped_desc}">'
                f'<meta property="og:url" content="{canonical}">'
                f'<meta property="og:image" content="{image_url}">'
                f'<meta property="og:image:width" content="1200">'
                f'<meta property="og:image:height" content="675">'
                f'<meta name="twitter:card" content="summary_large_image">'
                f'<meta name="twitter:title" content="{escaped_title}">'
                f'<meta name="twitter:description" content="{escaped_desc}">'
                f'<meta name="twitter:image" content="{image_url}">'
            )
            ld = structured_data(name, clean_title, desc, canonical, image_url)
            if ld is not None:
                payload = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
                meta += f'<script type="application/ld+json">{payload}</script>'
        # Idempotent, including when called independently of the page generators.
        s = re.sub(r'<!-- seo -->.*?<!-- /seo -->','',s,flags=re.S)
        assert '</title>' in s, name
        p.write_text(s.replace('</title>','</title><!-- seo -->'+meta+'<!-- /seo -->',1),encoding='utf8')
        if name != 'search.html' and name not in DUPLICATES:
            entry = ET.SubElement(sitemap, f'{{{ns}}}url')
            ET.SubElement(entry, f'{{{ns}}}loc').text = canonical
            ET.SubElement(entry, f'{{{ns}}}lastmod').text = today
    ET.ElementTree(sitemap).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    (root/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n',encoding='utf8')
