"""Search metadata for public Science in Service pages."""
import html
import re
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = 'https://scienceinservice.com/'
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

def render(root):
    root = Path(root)
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', ns)
    sitemap = ET.Element(f'{{{ns}}}urlset')
    for p in sorted(root.glob('*.html')):
        name = p.name
        s = p.read_text(encoding='utf8')
        # Google ownership-verification files are plain text despite their HTML extension.
        if name.startswith('google') and s.startswith('google-site-verification:'):
            continue
        desc = DESCRIPTIONS.get(name)
        if desc is None:
            title = re.search(r'<title>(.*?)</title>', s, re.S)
            desc = html.unescape(title.group(1)) if title else 'Science in Service health education.'
        canonical = url(DUPLICATES.get(name, name))
        meta = ('<meta name="description" content="'+html.escape(desc, quote=True)+'">'
                '<link rel="canonical" href="'+canonical+'">')
        if name == 'search.html':
            meta += '<meta name="robots" content="noindex">'
        # Idempotent, including when called independently of the page generators.
        s = re.sub(r'<!-- seo -->.*?<!-- /seo -->','',s,flags=re.S)
        assert '</title>' in s, name
        p.write_text(s.replace('</title>','</title><!-- seo -->'+meta+'<!-- /seo -->',1),encoding='utf8')
        if name != 'search.html' and name not in DUPLICATES:
            entry = ET.SubElement(sitemap, f'{{{ns}}}url')
            ET.SubElement(entry, f'{{{ns}}}loc').text = canonical
    ET.ElementTree(sitemap).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    (root/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n',encoding='utf8')
