import csv
import re
import unittest
from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch
import build
from research.community import community_analysis as analysis
from research.glp1.metrics import metrics

class Integrity(unittest.TestCase):
    def test_narrative(self):
        analysis.validate()
        data=analysis.narrative()
        self.assertAlmostEqual(data['pool'][6],0.5119645,6)
        self.assertEqual(data['total'],1869)
        for slug in ('ramadan','ramadan-manuscript','ramadan-poster'):
            text=(build.DOCS/(slug+'.html')).read_text(encoding='utf8')
            places=2 if slug.endswith('poster') else 3
            self.assertIn(format(data['pool'][6],f'.{places}f'),text)
        with patch.dict(analysis.sensitivity,{25:60}):
            self.assertEqual(analysis.narrative()['missed'][25],40)
        rows=[dict(r) for r in build.rows]
        gi=next(r for r in rows if r['id']=='gi')
        gi['per1000']-=1
        self.assertNotEqual(metrics(rows)['share'],build.values['share'])
        with patch.object(build,'rows',rows):
            self.assertNotEqual(build.pdf_signature(), (build.GLP/'pdf-source.txt').read_text().strip())

    def test_pages(self):
        with open(build.ROOT/'website/languages.csv',encoding='utf8') as f:
            words={r['key']:r for r in csv.DictReader(f,delimiter='|')}
        for p in build.DOCS.glob('*.html'):
            if p.name.startswith('google'): continue
            text=p.read_text(encoding='utf8')
            self.assertEqual(text.count('<dialog id="welcome"'),1,p)
            self.assertNotIn('LANGUAGE_DATA',text)
            self.assertNotRegex(text,r'\{(pool|first|second|missed|sens|Men|Women|stop|gi)\[')
            for k in re.findall('data-word="([^"]+)"',text):
                self.assertTrue(all(words[k][l] for l in ('ar','bn','ur','en')))
            for link in re.findall('href="([^"]+)"',text):
                name=re.split('[?#]',link)[0]
                if name and ':' not in name:
                    self.assertTrue((build.DOCS/name).is_file(),(p,link))
        for archive in ('source.zip','site.zip'):
            with ZipFile(build.DOCS/archive) as z:
                self.assertFalse(any('portal' in n or '.sqlite' in n for n in z.namelist()))
                self.assertIsNone(z.testzip())
