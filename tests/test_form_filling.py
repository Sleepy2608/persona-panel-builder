"""Regression tests for the actual parsing, DOM and no-duplicate-send failures."""
from __future__ import annotations

import copy
import importlib.util
import json
import os
import sys
import tempfile
import unittest
import unicodedata
from unittest.mock import patch
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/persona-panel-builder/scripts'


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


parser = module('form_parser_regression', 'parse_google_form.py')
validator = module('panel_validator_regression', 'validate_panel.py')
runner = module('form_runner_regression', 'fill_google_form.py')


def sample():
    schema = {'source_url': 'https://docs.google.com/forms/d/e/TEST/viewform', 'sections': [
        {'section_id': 'S1', 'questions': [
            {'question_id': 'Q1', 'entry_id': 'entry.1', 'text': '1. Platform?', 'type': 'radio', 'required': True, 'options': ['Codex / Other', 'A "quoted" choice']},
            {'question_id': 'Q2', 'entry_id': 'entry.2', 'text': '2. Count?', 'type': 'dropdown', 'required': True, 'options': ['1\u20135', '6\u201310']},
            {'question_id': 'Q3', 'entry_id': 'entry.3', 'text': '3. Sources?', 'type': 'checkbox', 'required': True, 'options': ['Web', 'YouTube']},
        ]},
        {'section_id': 'S2', 'questions': [
            {'question_id': 'Q4', 'entry_id': 'entry.4', 'text': '4. Components?', 'type': 'grid', 'required': True, 'options': ['1 - Poor', '5 - Excellent'], 'rows': [
                {'text': 'Parser', 'entry_id': 'entry.4', 'required': True},
                {'text': 'Browser', 'entry_id': 'entry.5', 'required': True},
            ]},
            {'question_id': 'Q5', 'entry_id': 'entry.6', 'text': '5. Rating?', 'type': 'scale', 'required': True, 'options': ['1', '5']},
        ]},
        {'section_id': 'S3', 'questions': [
            {'question_id': 'Q6', 'entry_id': 'entry.7', 'text': '6. Game?', 'type': 'short_text', 'required': False, 'options': []},
            {'question_id': 'Q7', 'entry_id': 'entry.8', 'text': '7. Comments?', 'type': 'paragraph', 'required': False, 'options': []},
        ]},
    ]}
    personas = [{'id': 'p001'}, {'id': 'p002'}]
    responses = [{'persona_id': p['id'], 'answers': {'Q1': schema['sections'][0]['questions'][0]['options'][i], 'Q2': '6\u201310', 'Q3': ['Web', 'YouTube'], 'Q4': {'Parser': '5 - Excellent', 'Browser': '1 - Poor'}, 'Q5': 5, 'Q6': 'Hades', 'Q7': '[SYNTHETIC SANDBOX] Test '+p['id']}} for i,p in enumerate(personas)]
    return schema, personas, responses


class TestGridRegression(unittest.TestCase):
    def test_all_row_ids_options_and_required_flags_survive(self):
        payload = [None, ['Intro', [[1, 'Ratings', None, 7, [
            [101, [['Low'], ['High']], 0, ['Parser']],
            [202, [['Low'], ['High']], 1, ['Browser']],
        ]]], None, None, None, None, None, None, 'Grid survey']]
        q = parser.parse_form_payload(payload)['sections'][0]['questions'][0]
        self.assertTrue(q['required'])  # First row is optional, second is mandatory.
        self.assertEqual(q['rows'], [
            {'text': 'Parser', 'entry_id': 'entry.101', 'required': False, 'options': ['Low', 'High']},
            {'text': 'Browser', 'entry_id': 'entry.202', 'required': True, 'options': ['Low', 'High']},
        ])

    def test_malformed_grid_does_not_silently_drop_rows(self):
        payload = [None, ['', [[1, 'Ratings', None, 7, [[101, [['1']], 1, []]]]]]]
        with self.assertRaisesRegex(ValueError, 'row label'):
            parser.parse_form_payload(payload)

    def test_validator_rejects_partial_grid_and_unknown_choice(self):
        schema, personas, responses = sample()
        responses[0]['answers']['Q4'] = {'Parser': '5 - Excellent'}
        responses[1]['answers']['Q4']['Browser'] = 'Not an option'
        errors, _ = validator.validate_responses(personas, responses, schema)
        self.assertTrue(any('missing required row: Browser' in e for e in errors))
        self.assertTrue(any('invalid choice for row: Browser' in e for e in errors))

    def test_validator_rejects_first_row_only_schema_and_duplicate_response(self):
        schema, personas, responses = sample()
        del schema['sections'][1]['questions'][0]['rows']
        errors, _ = validator.validate_responses(personas, responses+[responses[0]], schema)
        self.assertTrue(any('no row metadata' in e for e in errors))
        self.assertTrue(any('Duplicate response' in e for e in errors))


class TestRunState(unittest.TestCase):
    def test_unicode_button_and_confirmation_normalization(self):
        self.assertEqual(runner.normalized('Gư\u0309i'), 'Gửi')
        self.assertTrue(runner.confirmed_text(unicodedata.normalize('NFD', 'Câu trả lời của bạn đã được ghi lại.')))
        self.assertFalse(runner.confirmed_text('HTTP 200 /formResponse'))
        self.assertEqual(runner.css_value('6\u201310'), '"6\u201310"')
        self.assertNotIn('\\u2013', runner.css_value('6\u201310'))

    def test_fingerprint_changes_with_answers_but_not_submission_status(self):
        schema, personas, responses = sample()
        original = runner.input_fingerprint(schema, personas, responses)
        personas[0]['submission_status'] = 'submitted'
        responses[0]['submitted_at'] = 'later'
        self.assertEqual(original, runner.input_fingerprint(schema, personas, responses))
        responses[0]['answers']['Q5'] = 1
        self.assertNotEqual(original, runner.input_fingerprint(schema, personas, responses))

    def test_ledger_refuses_uncertain_submitting_blocked_and_changed_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'submission-log.json'
            for status in ['uncertain', 'submitting', 'blocked']:
                runner.atomic_json(path, {'version':1,'input_sha256':'same','source_url':'url','submissions':[{'persona_id':'p001','status':status}]})
                with self.subTest(status=status), self.assertRaises(ValueError):
                    runner.load_ledger(path, 'same', 'url')
            with self.assertRaisesRegex(ValueError, 'inputs changed'):
                runner.load_ledger(path, 'different', 'url')

    def test_ledger_rejects_unproven_or_duplicate_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'submission-log.json'
            entry = {'persona_id':'p001','status':'submitted','confirmation_text':'HTTP 200'}
            ledger = {'version':1,'input_sha256':'same','source_url':'url','submissions':[entry]}
            runner.atomic_json(path, ledger)
            with self.assertRaisesRegex(ValueError, 'Invalid or duplicate'):
                runner.load_ledger(path, 'same', 'url')
            entry['confirmation_text'] = 'Your response has been recorded.'
            ledger['submissions'].append(copy.deepcopy(entry))
            runner.atomic_json(path, ledger)
            with self.assertRaisesRegex(ValueError, 'Invalid or duplicate'):
                runner.load_ledger(path, 'same', 'url')

    def test_existing_lock_and_partial_answers_stop_before_browser(self):
        schema, personas, responses = sample()
        with tempfile.TemporaryDirectory() as tmp:
            with runner.run_lock(Path(tmp)):
                with self.assertRaisesRegex(ValueError, 'locked'):
                    runner.run_panel(None, schema, personas, responses, Path(tmp))
        responses[0]['answers']['Q4'].pop('Browser')
        with self.assertRaisesRegex(ValueError, 'missing required row'):
            runner.validate_inputs(schema, personas, responses)

    def test_status_from_prior_run_is_not_silently_resent(self):
        schema, personas, responses = sample()
        personas[0]['submission_status'] = 'submitted'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, 'already contain submitted'):
            runner.run_panel(None, schema, personas, responses, Path(tmp), submit=True)


class FakeVideo:
    def __init__(self, target: Path):
        self._target = target

    def path(self) -> str:
        return str(self._target)


class FakeLocator:
    def __init__(self, count_value: int = 1):
        self._count = count_value

    def filter(self, **_kwargs):
        return self

    def count(self) -> int:
        return self._count

    def wait_for(self, **_kwargs):
        return None

    def click(self):
        return None


class FakePage:
    def __init__(self, question_counts: list[int], video_path: Path | None = None, fail_on_submit: bool = False):
        self.url = 'https://docs.google.com/forms/d/e/test/viewform'
        self._counts = list(question_counts)
        self._section_idx = 0
        self.screenshots: list[Path] = []
        self.video = FakeVideo(video_path) if video_path is not None else None
        self._fail_on_submit = fail_on_submit

    def set_default_timeout(self, _ms: int):
        return None

    def on(self, _event: str, _cb):
        return None

    def goto(self, url: str, **_kwargs):
        self.url = url
        return type('Resp', (), {'status': 200})()

    def locator(self, selector: str):
        if selector == '[role="listitem"]:visible':
            cnt = self._counts[min(self._section_idx, len(self._counts) - 1)]
            return FakeLocator(cnt)
        return FakeLocator(1)

    def screenshot(self, path: str, **_kwargs):
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b'\x89PNG\r\n\x1a\nfake-png-bytes')
        self.screenshots.append(p)


class FakeContext:
    def __init__(self, question_counts: list[int], record_video_dir: str | None = None, fail_on_submit: bool = False):
        self._counts = question_counts
        self._video_dir = Path(record_video_dir) if record_video_dir else None
        self._fail_on_submit = fail_on_submit
        self.page: FakePage | None = None
        self.closed = False

    def new_page(self) -> FakePage:
        raw_video = None
        if self._video_dir is not None:
            self._video_dir.mkdir(parents=True, exist_ok=True)
            raw_video = self._video_dir / 'playwright-raw-temp.webm'
        self.page = FakePage(self._counts, video_path=raw_video, fail_on_submit=self._fail_on_submit)
        return self.page

    def close(self):
        self.closed = True
        if self.page and self.page.video is not None:
            Path(self.page.video.path()).write_bytes(b'WEBM-fake-video-payload')


class FakeBrowser:
    def __init__(self, question_counts: list[int], fail_on_submit: bool = False):
        self._counts = question_counts
        self._fail_on_submit = fail_on_submit
        self.context_kwargs_log: list[dict] = []
        self.contexts: list[FakeContext] = []

    def new_context(self, **kwargs) -> FakeContext:
        self.context_kwargs_log.append(dict(kwargs))
        ctx = FakeContext(
            self._counts,
            record_video_dir=kwargs.get('record_video_dir'),
            fail_on_submit=self._fail_on_submit,
        )
        self.contexts.append(ctx)
        return ctx


class TestMediaRecording(unittest.TestCase):
    def _single_section_sample(self):
        schema, personas, responses = sample()
        schema['sections'] = [schema['sections'][0]]
        qids = {q['question_id'] for q in schema['sections'][0]['questions']}
        for r in responses:
            r['answers'] = {k: v for k, v in r['answers'].items() if k in qids}
        return schema, personas, responses

    def test_parse_bool_flag_and_run_name_derivation(self):
        for truthy in ('true', 'TRUE', '1', 'yes', 'on'):
            self.assertTrue(runner.parse_bool_flag(truthy))
        for falsy in ('false', 'False', '0', 'no', 'off'):
            self.assertFalse(runner.parse_bool_flag(falsy))
        with self.assertRaises(Exception):
            runner.parse_bool_flag('maybe')
        self.assertEqual(runner.derive_run_name(Path('outputs/coffee-survey/browser-run')), 'coffee-survey')
        self.assertEqual(runner.derive_run_name(Path('outputs/my-custom-run')), 'my-custom-run')

    def test_record_video_true_writes_video_and_readme_without_normal_screenshots(self):
        schema, personas, responses = self._single_section_sample()
        browser = FakeBrowser([len(schema['sections'][0]['questions'])])
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            run_dir = base / 'outputs' / 'coffee-survey' / 'browser-run'
            video_dir = base / 'outputs' / 'videos'
            shot_dir = base / 'outputs' / 'screenshots'
            with patch.object(runner, 'check_gates', return_value='ok'), \
                 patch.object(runner, 'fill_question'), \
                 patch.object(runner, 'button_named', return_value=FakeLocator()), \
                 patch.object(runner, 'wait_for_confirmation', return_value='Your response has been recorded.'):
                ledger = runner.run_panel(
                    browser, schema, personas, responses, run_dir,
                    submit=True, limit=1, delay=0,
                    record_video=True, video_dir=video_dir, screenshot_dir=shot_dir,
                )
            self.assertIn('record_video_dir', browser.context_kwargs_log[0])
            entry = ledger['submissions'][0]
            self.assertEqual(entry['status'], 'submitted')
            self.assertTrue(entry['record_video'])
            self.assertEqual(entry['video'], 'coffee-survey/attempt-0001-p001.webm')
            self.assertGreater(entry['video_bytes'], 0)
            self.assertTrue((video_dir / entry['video']).exists())
            self.assertNotIn('screenshot', entry)
            self.assertFalse((shot_dir / 'README.md').exists())
            readme = (video_dir / 'README.md').read_text(encoding='utf-8')
            self.assertIn('# Recorded Videos Log', readme)
            self.assertIn('coffee-survey/attempt-0001-p001.webm', readme)
            self.assertIn('Safe cleanup:', readme)

    def test_record_video_false_writes_screenshots_and_readme_without_video(self):
        schema, personas, responses = self._single_section_sample()
        browser = FakeBrowser([len(schema['sections'][0]['questions'])])
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            run_dir = base / 'outputs' / 'pricing-test' / 'browser-run'
            video_dir = base / 'outputs' / 'videos'
            shot_dir = base / 'outputs' / 'screenshots'
            with patch.object(runner, 'check_gates', return_value='ok'), \
                 patch.object(runner, 'fill_question'), \
                 patch.object(runner, 'button_named', return_value=FakeLocator()), \
                 patch.object(runner, 'wait_for_confirmation', return_value='Your response has been recorded.'):
                ledger = runner.run_panel(
                    browser, schema, personas, responses, run_dir,
                    submit=True, limit=1, delay=0,
                    record_video=False, video_dir=video_dir, screenshot_dir=shot_dir,
                )
            self.assertNotIn('record_video_dir', browser.context_kwargs_log[0])
            entry = ledger['submissions'][0]
            self.assertEqual(entry['status'], 'submitted')
            self.assertFalse(entry['record_video'])
            self.assertNotIn('video', entry)
            self.assertEqual(entry['screenshot'], 'pricing-test/attempt-0001-p001-confirmation.png')
            self.assertTrue((shot_dir / entry['screenshot']).exists())
            self.assertFalse((video_dir / 'README.md').exists())
            readme = (shot_dir / 'README.md').read_text(encoding='utf-8')
            self.assertIn('# Captured Screenshots Log', readme)
            self.assertIn('pricing-test/attempt-0001-p001-confirmation.png', readme)

    def test_record_video_true_preserves_stopped_screenshot_and_video_on_error(self):
        schema, personas, responses = self._single_section_sample()
        browser = FakeBrowser([len(schema['sections'][0]['questions'])])
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            run_dir = base / 'outputs' / 'error-case' / 'browser-run'
            video_dir = base / 'outputs' / 'videos'
            shot_dir = base / 'outputs' / 'screenshots'
            with patch.object(runner, 'check_gates', return_value='Some page text'), \
                 patch.object(runner, 'fill_question'), \
                 patch.object(runner, 'button_named', return_value=FakeLocator()), \
                 patch.object(runner, 'wait_for_confirmation', side_effect=RuntimeError('Timeout waiting')):
                with self.assertRaisesRegex(RuntimeError, 'Timeout waiting'):
                    runner.run_panel(
                        browser, schema, personas, responses, run_dir,
                        submit=True, limit=1, delay=0,
                        record_video=True, video_dir=video_dir, screenshot_dir=shot_dir,
                    )
            saved_log = json.loads((run_dir / 'submission-log.json').read_text(encoding='utf-8'))
            entry = saved_log['submissions'][0]
            self.assertEqual(entry['status'], 'uncertain')
            self.assertTrue((video_dir / entry['video']).exists())
            self.assertTrue((shot_dir / entry['screenshot']).exists())
            self.assertTrue((video_dir / 'README.md').exists())
            self.assertTrue((shot_dir / 'README.md').exists())

    def test_media_readme_preserves_prior_runs_and_updates_same_run_in_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'videos'
            runner.update_media_readme(
                root, kind='videos', run_name='run-a', source_url='https://docs.google.com/forms/d/e/a/viewform',
                mode='submit', run_dir=Path('outputs/run-a/browser-run'),
                submissions=[{'attempt': 1, 'persona_id': 'p001', 'status': 'submitted', 'sections': [{}], 'video': 'run-a/attempt-0001-p001.webm', 'video_bytes': 2048, 'confirmed_at': '2026-12-13T00:00:00Z'}],
            )
            runner.update_media_readme(
                root, kind='videos', run_name='run-b', source_url='https://docs.google.com/forms/d/e/b/viewform',
                mode='preview', run_dir=Path('outputs/run-b/browser-run'),
                submissions=[{'attempt': 1, 'persona_id': 'p001', 'status': 'filled_not_submitted', 'sections': [{}], 'video': 'run-b/attempt-0001-p001.webm', 'video_bytes': 4096, 'finished_at': '2026-12-13T00:05:00Z'}],
            )
            runner.update_media_readme(
                root, kind='videos', run_name='run-a', source_url='https://docs.google.com/forms/d/e/a/viewform',
                mode='submit', run_dir=Path('outputs/run-a/browser-run'),
                submissions=[
                    {'attempt': 1, 'persona_id': 'p001', 'status': 'submitted', 'sections': [{}], 'video': 'run-a/attempt-0001-p001.webm', 'video_bytes': 2048, 'confirmed_at': '2026-12-13T00:00:00Z'},
                    {'attempt': 2, 'persona_id': 'p002', 'status': 'submitted', 'sections': [{}], 'video': 'run-a/attempt-0002-p002.webm', 'video_bytes': 3072, 'confirmed_at': '2026-12-13T00:01:00Z'},
                ],
            )
            text = (root / 'README.md').read_text(encoding='utf-8')
            self.assertEqual(text.count('## Run: `run-a`'), 1)
            self.assertEqual(text.count('## Run: `run-b`'), 1)
            self.assertIn('attempt-0002-p002.webm', text)


def fixture_html(schema):
    """A local Google-Forms-shaped UI, with delayed updates and cloned menus."""
    return '''<!doctype html><meta charset="utf-8"><body><main></main><script>
const schema=SCHEMA; let current=0; const answers={};
const main=document.querySelector('main');
function el(tag,attrs,text){const e=document.createElement(tag);for(const [k,v] of Object.entries(attrs||{}))e.setAttribute(k,v);if(text)e.textContent=text;return e;}
function radio(parent,choice,write){const r=el('div',{role:'radio','data-value':choice,'aria-checked':'false'},choice);r.onclick=()=>setTimeout(()=>{parent.querySelectorAll('[role=radio]').forEach(x=>x.setAttribute('aria-checked','false'));r.setAttribute('aria-checked','true');write(choice);},40);parent.append(r);}
function render(){main.replaceChildren();
const section=el('div',{role:'listitem'});section.append(el('div',{role:'heading','aria-level':'2'},'Section title'));main.append(section);
for(const q of schema.sections[current].questions){const card=el('div',{role:'listitem'});card.append(el('div',{role:'heading','aria-level':'3'},q.text));main.append(card);
if(['radio','scale'].includes(q.type))for(const choice of q.options)radio(card,choice,v=>answers[q.question_id]=v);
else if(q.type==='checkbox')for(const choice of q.options){const c=el('div',{role:'checkbox','aria-label':choice,'aria-checked':'false'},choice);c.onclick=()=>setTimeout(()=>{c.setAttribute('aria-checked','true');answers[q.question_id]=[...(answers[q.question_id]||[]),choice];},40);card.append(c);}
else if(q.type==='dropdown'){const input=el('input',{name:q.entry_id,type:'hidden',value:''});main.append(input);const box=el('div',{role:'listbox','aria-expanded':'false'},'Choose');card.append(box);
for(const choice of q.options){const hidden=el('div',{role:'option','data-value':choice,'aria-selected':'false'},choice);hidden.style.display='none';card.append(hidden);}
box.onclick=()=>{box.setAttribute('aria-expanded','true');const menu=el('div');main.append(menu);for(const choice of q.options){const option=el('div',{role:'option','data-value':choice},choice);option.onclick=()=>setTimeout(()=>{input.value=choice;answers[q.question_id]=choice;box.setAttribute('aria-expanded','false');menu.remove();},40);menu.append(option);}};}
else if(q.type==='grid')for(const row of q.rows){const group=el('div',{role:'radiogroup','aria-label':row.text});card.append(group);for(const choice of q.options)radio(group,choice,v=>{answers[q.question_id]??={};answers[q.question_id][row.text]=v;});}
else{const t=el(q.type==='paragraph'?'textarea':'input',{type:'text'});t.oninput=()=>answers[q.question_id]=t.value;card.append(t);}}
const next=el('button',{},current<schema.sections.length-1?'Tiếp':'Gư\\u0309i');
next.onclick=()=>{if(current<schema.sections.length-1){current++;setTimeout(render,40);}else fetch('/submit',{method:'POST',body:JSON.stringify(answers)}).then(r=>r.text()).then(text=>{document.body.innerHTML=text;});};main.append(next);}
render();</script></body>'''.replace('SCHEMA',json.dumps(schema,ensure_ascii=False))


class OfflineBrowser:
    """Fulfill every browser request locally, including the fake submit endpoint."""
    def __init__(self, browser, schema, submissions, result='Câu trả lời của bạn đã được ghi lại.'):
        self.browser, self.schema, self.submissions, self.result = browser, schema, submissions, result

    def new_context(self, **kwargs):
        context=self.browser.new_context(**kwargs)
        def route(request):
            if request.request.method=='POST':
                self.submissions.append(json.loads(request.request.post_data))
                request.fulfill(content_type='text/html',body=self.result)
            else:
                request.fulfill(content_type='text/html',body=fixture_html(self.schema))
        context.route('**/*',route)
        return context


@unittest.skipUnless(os.environ.get('PERSONA_BROWSER_TESTS') == '1', 'Opt-in local Playwright fixture tests')
class TestLocalBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright  # type: ignore[import-not-found]
        cls.playwright = sync_playwright().start()
        channel = os.environ.get('PERSONA_BROWSER_CHANNEL','chrome')
        cls.browser = cls.playwright.chromium.launch(headless=True, **({} if channel=='chromium' else {'channel':channel}))

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def test_three_pages_all_controls_submit_resume_and_preview(self):
        schema, personas, responses = sample()
        bodies=[]
        browser=OfflineBrowser(self.browser,schema,bodies)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            preview=runner.run_panel(browser,schema,personas,responses,path,limit=1)
            self.assertEqual(preview['submissions'][-1]['status'],'filled_not_submitted')
            self.assertEqual(bodies,[])
            first=runner.run_panel(browser,schema,personas,responses,path,submit=True,limit=1,delay=0)
            self.assertEqual(first['submissions'][-1]['status'],'submitted')
            final=runner.run_panel(browser,schema,personas,responses,path,submit=True,delay=0)
            self.assertEqual(len(bodies),2)
            for i,body in enumerate(bodies):
                self.assertEqual(set(body),set(responses[i]['answers']))
                for qid,value in responses[i]['answers'].items():
                    self.assertEqual(str(body[qid]) if qid=='Q5' else body[qid],str(value) if qid=='Q5' else value)
            self.assertEqual(sum(x['status']=='submitted' for x in final['submissions']),2)
            runner.run_panel(browser,schema,personas,responses,path,submit=True,delay=0)
            self.assertEqual(len(bodies),2)  # Resume never sends confirmed personas again.

    def test_post_click_error_recovers_confirmation_without_second_send(self):
        schema, personas, responses=sample()
        bodies=[]
        browser=OfflineBrowser(self.browser,schema,bodies)
        real_wait=runner.wait_for_confirmation
        def transient_error(page):
            real_wait(page,2000)
            raise RuntimeError('Simulated transient post-click wait error')
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(runner,'wait_for_confirmation',side_effect=transient_error):
                log=runner.run_panel(browser,schema,personas,responses,Path(tmp),submit=True,limit=1,delay=0)
            self.assertEqual(log['submissions'][0]['status'],'submitted')
            self.assertIn('no resubmission',log['submissions'][0]['recovery_note'])
            self.assertEqual(len(bodies),1)
            runner.run_panel(browser,schema,personas,responses,Path(tmp),submit=True,delay=0)
            self.assertEqual(len(bodies),2)

    def test_missing_confirmation_stays_uncertain_and_blocks_retry(self):
        schema, personas, responses=sample()
        bodies=[]
        browser=OfflineBrowser(self.browser,schema,bodies,result='Processing request')
        def no_confirmation(page):
            page.wait_for_function("() => document.body && document.body.innerText.includes('Processing request')",timeout=2000)
            raise RuntimeError('No confirmation')
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(runner,'wait_for_confirmation',side_effect=no_confirmation):
                with self.assertRaisesRegex(RuntimeError,'No confirmation'):
                    runner.run_panel(browser,schema,personas,responses,Path(tmp),submit=True,limit=1,delay=0)
            log=json.loads((Path(tmp)/'submission-log.json').read_text(encoding='utf-8'))
            self.assertEqual(log['submissions'][0]['status'],'uncertain')
            with self.assertRaisesRegex(ValueError,'Uncertain submission'):
                runner.run_panel(browser,schema,personas,responses,Path(tmp),submit=True,delay=0)
            self.assertEqual(len(bodies),1)

    def test_null_body_confirmation_and_gate_detection(self):
        page=self.browser.new_page()
        try:
            page.set_content('<body>Đăng nhập vào Google để lưu tiến trình của bạn.</body>')
            runner.check_gates(page)  # Optional sign-in banner must not block filling.
            page.evaluate("() => { document.body.remove(); setTimeout(() => { const b=document.createElement('body'); b.textContent='Câu trả lời của bạn đã được ghi lại.'.normalize('NFD'); document.documentElement.append(b); },100); }")
            self.assertTrue(runner.confirmed_text(runner.wait_for_confirmation(page,2000)))
            page.set_content('<body>Verify you are human</body>')
            with self.assertRaises(runner.HardStop):
                runner.wait_for_confirmation(page,2000)
            page.set_content('<body>Sign in to continue</body>')
            with self.assertRaises(runner.HardStop):
                runner.check_gates(page)
            page.set_content('<body>Access denied</body>')
            with self.assertRaises(runner.HardStop):
                runner.check_gates(page,429)
        finally:
            page.close()


if __name__=='__main__':
    unittest.main()
