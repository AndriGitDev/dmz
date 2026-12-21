import base64
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

from entity_review import prepare, package_reviewer, sha


class EditorMarkup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.blocks = []
        self.tags = []
        self.active = None

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag in ('script', 'style'):
            self.active = (tag, attrs, [])

    def handle_data(self, data):
        if self.active is not None:
            self.active[2].append(data)

    def handle_endtag(self, tag):
        if self.active is not None and tag == self.active[0]:
            name, attrs, chunks = self.active
            self.blocks.append((name, attrs, ''.join(chunks)))
            self.active = None


class ReviewEditorTests(unittest.TestCase):
    def test_editor_is_self_contained_hash_bound_and_escapes_source_markup(self):
        with TemporaryDirectory() as directory:
            root=Path(directory); source=root/'source.jsonl'; packet=root/'packet'
            text='🙂 Ása Demo\r\n</script><img src="https://example.invalid/private">'
            source.write_text(json.dumps(dict(document_id='synthetic',page=1,text=text,text_sha256=sha(text.encode()),entities=None,reviewed=False))+'\n')
            prepare([source],packet)
            report=package_reviewer(packet,'a',root/'a.zip')
            self.assertEqual((root/'a.zip').stat().st_mode & 0o077,0)
            with zipfile.ZipFile(root/'a.zip') as bundle:
                html=bundle.read('review.html').decode()
                metadata=json.loads(bundle.read('packet.json'))
                self.assertEqual(metadata['editor_sha256'],sha(html.encode()))
                self.assertEqual(report['editor_sha256'],metadata['editor_sha256'])
                self.assertNotIn('reviewer-b.jsonl',bundle.namelist())
                self.assertNotIn('adjudication.jsonl',bundle.namelist())
                markup = EditorMarkup()
                markup.feed(html)
                markup.close()
                self.assertIsNone(markup.active)
                self.assertNotIn('img', markup.tags)
                self.assertEqual([(name, attrs) for name, attrs, _ in markup.blocks], [
                    ('style', []),
                    ('script', [('id', 'packet'), ('type', 'application/json')]),
                    ('script', []),
                ])
                style, packet_json, script = (block[2] for block in markup.blocks)
                payload = json.loads(packet_json)
                self.assertEqual(payload['texts']['excerpt-0001'],text)
                self.assertNotIn('<img src=',html)
                self.assertNotIn(str(root),html)
                self.assertEqual(payload['slot'],'a')
                self.assertIsNone(json.loads(payload['form_jsonl'])['entities'])
                for kind,content in [('script',script),('style',style)]:
                    digest=base64.b64encode(hashlib.sha256(content.encode()).digest()).decode()
                    self.assertIn(f"{kind}-src 'sha256-{digest}'",html)
                self.assertIn("connect-src 'none'",html)
                self.assertNotIn('<script src=',html)
                self.assertNotIn('localStorage',script)
                self.assertNotIn('indexedDB',script)


if __name__=='__main__':unittest.main()
