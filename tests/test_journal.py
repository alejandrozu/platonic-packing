"""Scientific status, source identity and stable journal navigation boundaries."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import journal


class JournalTests(unittest.TestCase):
    def test_cover_source_and_artwork_bytes_match_the_provenance(self):
        provenance=json.loads((ROOT/'docs/journal/cover-provenance.json').read_text(encoding='utf8'))
        paths={'q4-2026-cover.svg':'web/assets/journal-cover-q4-2026.svg',
               'q4-2026-cover.png':'web/assets/journal-cover-q4-2026.png',
               'render_cover.py':'docs/journal/cover/render_cover.py',
               'icoinico_n16.json':'docs/journal/cover/icoinico_n16.json',
               'icosahedron-geometry.json':'docs/journal/cover/icosahedron-geometry.json'}
        for name,path in paths.items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),provenance['files'][name])

    def test_launch_cannot_silently_claim_peer_review_acceptance(self):
        data = journal.load_catalogue(ROOT)
        self.assertEqual(data['issue']['accepted_articles'], 0)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'docs/journal').mkdir(parents=True)
            data['papers'][0]['accepted_by_journal'] = True
            (root/'docs/journal/papers.json').write_text(json.dumps(data), encoding='utf8')
            with self.assertRaisesRegex(ValueError, 'independently accepted'):
                journal.load_catalogue(root)

    def test_desktop_version_is_immutable_and_the_joatp_doi_is_not_reassigned(self):
        data = journal.load_catalogue(ROOT)
        papers = {p['id']:p for p in data['papers']}
        patterns = papers['patterns-2026-11-08']
        pdf = ROOT/'web/journal/downloads/patterns-2026-11-08.pdf'
        self.assertEqual(hashlib.sha256(pdf.read_bytes()).hexdigest(), patterns['pdf_sha256'])
        self.assertEqual(patterns['pages'], 21)
        joatp = papers['architecture-transfer']
        self.assertNotIn('doi', joatp)
        self.assertIn('no independent external referee review', joatp['review_status'])
        self.assertIn('uncalibrated', joatp['summary'])
        self.assertIn('23629684', joatp['related_links'][0]['url'])
        self.assertIn('konoha-ily2', joatp['record_lineage'])
        self.assertIn('Zarzuelo Urdiales, Alejandro', journal.bibtex(patterns))

    def test_rejects_unsafe_links_and_preserves_source_attribution(self):
        for value in ('javascript:alert(1)','http://example.org/','https://user:password@example.org/','/local'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                journal.web_url(value)
        item = dict(id='test',title='<script>x</script> & {title}',authors=['A & B'],
                    group='project',kind='Preprint',date='2026',summary='<img src=x>',
                    url='https://example.org/',review_status='Preprint')
        self.assertNotIn('<script>',journal.card(item))
        self.assertIn(r'\{title\}',journal.bibtex(item))
        item['date']='Undated'
        self.assertNotIn('year =',journal.bibtex(item))

    def test_all_catalogue_entries_have_individual_pages_and_citations(self):
        data=journal.load_catalogue(ROOT)
        def page(path,title,desc,body,active,**kwargs):
            return '<html><head></head><body>'+body+'</body></html>'
        def fill(body,values,root):
            return body.replace('{{ROOT}}',root).replace('{{REPO}}','https://github.com/alejandrozu/platonic-packing').replace('{{TOC}}','')
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)
            urls=journal.build_journal(ROOT,out,'https://github.com/alejandrozu/platonic-packing',
                'https://polyhedrainpolyhedra.wiki/',page,fill)
            self.assertEqual(len(urls),len(data['papers'])+3)
            index = (out/'journal/index.html').read_text(encoding='utf8')
            issue = (out/'journal/issues/2026-q4/index.html').read_text(encoding='utf8')
            for item in data['papers']:
                content=(out/'journal/articles'/item['id']/'index.html').read_text(encoding='utf8')
                self.assertIn(journal.esc(item['review_status']),content)
                self.assertTrue((out/'journal/citations'/(item['id']+'.bib')).is_file())
                if item.get('review_url'):
                    listed = (index, issue) if item['group'] == 'preprints' else (index,)
                    for rendered in (*listed, content):
                        self.assertIn('href="' + item['review_url'] + '"', rendered)
                    for rendered in listed:
                        self.assertIn(journal.esc(item['review_summary']), rendered)
                if item['group'] in journal.PAPER_GROUPS:
                    self.assertIn('citation_author',content)
                    self.assertIn('application/ld+json',content)
                else:
                    self.assertNotIn('citation_title',content)
            self.assertTrue((out/'journal/downloads/patterns-2026-11-08.pdf').is_file())
            self.assertIn('is in progress',(out/'journal/issues/2026-q4/index.html').read_text(encoding='utf8'))


    def test_series_papers_match_their_pdfs_and_carry_the_revision_note(self):
        data = journal.load_catalogue(ROOT)
        papers = {p['id']: p for p in data['papers']}
        for pid, pages in (('cube-centre-2026-11-10', 17), ('width-ball-2026-11-10', 22), ('all-dimensions-2026-11-10', 23)):
            with self.subTest(paper=pid):
                item = papers[pid]
                pdf = ROOT/'web/journal/downloads'/(pid + '.pdf')
                self.assertEqual(hashlib.sha256(pdf.read_bytes()).hexdigest(), item['pdf_sha256'])
                self.assertEqual(item['pages'], pages)
                self.assertFalse(item['accepted_by_journal'])
                self.assertIn('small revisions', item['version_note'])

    def test_reviewed_nakano_papers_remain_preprints_pending_expert_reports(self):
        data = journal.load_catalogue(ROOT)
        expected = {245: 7981193648, 246: 7981203640, 252: 7981204380,
                    253: 7981205502, 254: 7981206278}
        papers = {p['submission_issue']: p for p in data['papers']
                  if p.get('submission_issue') in expected}
        self.assertEqual(set(papers), set(expected))
        self.assertEqual(data['issue']['accepted_articles'], 0)
        for issue, comment in expected.items():
            with self.subTest(issue=issue):
                item = papers[issue]
                self.assertEqual(item['group'], 'preprints')
                self.assertEqual(item['kind'], 'Journal preprint')
                self.assertFalse(item['accepted_by_journal'])
                self.assertEqual(item['review_url'],
                                 f'https://github.com/alejandrozu/platonic-packing/issues/{issue}#issuecomment-{comment}')
                self.assertIn('pending', item['review_summary'].lower())
                self.assertIn('independent expert', item['review_status'].lower())

    def test_received_manuscripts_do_not_become_issue_preprints(self):
        data = journal.load_catalogue(ROOT)
        data['papers'].append(dict(
            id='received-test-fixture', title='Received test manuscript', authors=['Test author'],
            date='2026-12-24', group='submissions', kind='Received manuscript',
            summary='Fixture for the received-submission boundary.',
            url='https://example.org/manuscript', submission_url='https://example.org/submission',
            review_status='Received for editorial consideration; initial review pending.',
            accepted_by_journal=False))
        received = [p for p in data['papers'] if p['group'] == 'submissions']
        def page(path, title, desc, body, active, **kwargs):
            return '<html><head></head><body>' + body + '</body></html>'
        def fill(body, values, root):
            return body.replace('{{ROOT}}', root).replace('{{REPO}}', 'https://github.com/alejandrozu/platonic-packing').replace('{{TOC}}', '')
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            with patch.object(journal, 'load_catalogue', return_value=data):
                journal.build_journal(ROOT, out, 'https://github.com/alejandrozu/platonic-packing',
                                      'https://polyhedrainpolyhedra.wiki/', page, fill)
            index = (out/'journal/index.html').read_text(encoding='utf8')
            issue = (out/'journal/issues/2026-q4/index.html').read_text(encoding='utf8')
            for item in received:
                with self.subTest(manuscript=item['id']):
                    self.assertFalse(item['accepted_by_journal'])
                    self.assertIn('articles/' + item['id'] + '/', index)
                    self.assertNotIn('articles/' + item['id'] + '/', issue)
                    detail = (out/'journal/articles'/item['id']/'index.html').read_text(encoding='utf8')
                    self.assertIn(journal.RECEIVED_NOTE, detail)
                    self.assertNotIn(journal.PREPRINT_NOTE, detail)
                    self.assertIn('Submission and discussion', detail)

    def test_journal_and_issue_pages_open_with_the_revision_disclaimer(self):
        def page(path, title, desc, body, active, **kwargs):
            return '<html><head></head><body>' + body + '</body></html>'
        def fill(body, values, root):
            return body.replace('{{ROOT}}', root).replace('{{REPO}}', 'https://github.com/alejandrozu/platonic-packing').replace('{{TOC}}', '')
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            journal.build_journal(ROOT, out, 'https://github.com/alejandrozu/platonic-packing',
                                  'https://polyhedrainpolyhedra.wiki/', page, fill)
            for rel in ('journal/index.html', 'journal/issues/2026-q4/index.html'):
                body = (out/rel).read_text(encoding='utf8').split('<body>', 1)[1]
                self.assertTrue(body.startswith('<p class="j-revision-note"'), rel)
                self.assertIn('until an issue is published, the papers in it are still subject to potential small revisions', body)
            for pid in ('cube-centre-2026-11-10', 'width-ball-2026-11-10', 'all-dimensions-2026-11-10'):
                self.assertTrue((out/'journal/downloads'/(pid + '.pdf')).is_file())


if __name__=='__main__':
    unittest.main()
