"""Execute the submitted App with AppTest; real calls require an explicit flag.

Local: python verify_app.py (offline, zero API).
Colab: runpy.run_path('verify_app.py', init_globals={'RUN_REAL_API': True}).
No Streamlit server is launched and no credential is printed or saved.
"""
import ast
import importlib.metadata
import json
import os
import platform
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import streamlit as st
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results'
RESULTS.mkdir(exist_ok=True)
QUESTIONS = [
    'Python 3.10.0 正式版在哪一天發布？該系列新增了結構化模式比對嗎？',
    'Python 3.10 的結構化模式比對能保證所有程式都比 if/elif 快至少 20% 嗎？',
]
captured = []
original_download = st.download_button


def capture_download(label, data, *args, **kwargs):
    captured.append(json.loads(data))
    return original_download(label, data, *args, **kwargs)


def run(at):
    captured.clear()
    at.run(timeout=160)
    assert not list(at.exception), str(at.exception)
    return captured[-1] if captured else None


def checked_record(record):
    from urllib.parse import urlsplit
    expected = {'Python': ['docs.python.org', 'www.python.org'],
                'Streamlit': ['docs.streamlit.io']}
    arguments, task = record['function_call']['arguments'], record['task']
    assert task['allowed_domains'] == expected[arguments['scope']]
    assert task['query'] == arguments['search_query'].strip()
    page = lambda u: (urlsplit(u).hostname or '').lower() + urlsplit(u).path.rstrip('/')
    consulted = {page(u) for u in record['consulted_urls']}
    assert record['answer'] and record['citations'] and record['consulted_urls']
    for citation in record['citations']:
        host = (urlsplit(citation['url']).hostname or '').lower()
        assert any(host == d or host.endswith('.' + d) for d in task['allowed_domains'])
        assert page(citation['url']) in consulted


report = {'tested_at_utc': datetime.now(timezone.utc).isoformat(),
          'execution': 'Streamlit AppTest；執行原App，未啟動Streamlit網頁伺服器',
          'python': platform.python_version(),
          'packages': {n: importlib.metadata.version(n) for n in ['streamlit', 'openai', 'python-dotenv']},
          'offline_api_requests': 0, 'offline_cases': [], 'real_api': {}}

# Only extract the self-contained A function to check its input contract.
source = (ROOT / 'student/app.py').read_text(encoding='utf-8')
node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'build_search_task')
scope = {}
exec(compile(ast.Module(body=[node], type_ignores=[]), 'submitted_A', 'exec'), scope)
build = scope['build_search_task']
assert build('  f-string syntax  ', 'Python') == {'query': 'f-string syntax', 'allowed_domains': ['docs.python.org', 'www.python.org']}
assert build('requirements dependencies', 'Streamlit')['allowed_domains'] == ['docs.streamlit.io']
for query, selection in [(' ', 'Python'), ('https://docs.python.org', 'Python'),
                         ('WWW.PYTHON.ORG', 'Python'), ('a\nb', 'Python'),
                         ('a' * 81, 'Python'), (1, 'Python'), ('weather', '不在範圍'),
                         ('cache', 'Django'), ('cache', None)]:
    try:
        build(query, selection)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid A input accepted')
report['offline_cases'].append('A：兩種範圍、strip、空白、網址大小寫、換行、81字、非字串、不在範圍與無效scope均通過')

with patch('streamlit.download_button', side_effect=capture_download):
    at = AppTest.from_file(str(ROOT / 'student/app.py'))
    run(at)
    assert at.checkbox[0].value is False
    at.text_area[0].set_value(QUESTIONS[0])
    at.selectbox[0].set_value('Python')
    at.text_input[0].set_value('Python 3.10 release date')
    at.button[1].click()
    assert run(at) is None and not list(at.error)
    assert json.loads(at.json[0].value)['allowed_domains'] == ['docs.python.org', 'www.python.org']
    report['offline_cases'].append('有效離線提案顯示A規格，無搜尋答案與下載')

    at.text_input[0].set_value('https://docs.python.org')
    at.button[1].click()
    assert run(at) is None and any('不可含網址或換行' in e.value for e in at.error)
    report['offline_cases'].append('錯誤：search_query含網址→拒絕，沒有紀錄與下載')
    at.text_input[0].set_value('Python 3.10 release date')
    at.button[1].click()
    assert run(at) is None and not list(at.error) and len(at.json) == 1
    report['offline_cases'].append('修正與重測：改成英文關鍵字→恢復正確規格，0次API')

    at.selectbox[0].set_value('不在範圍')
    at.button[1].click()
    assert run(at) is None and any('本週不搜尋' in e.value for e in at.error)
    at.selectbox[0].set_value('Python')
    at.text_area[0].set_value(' ')
    at.button[1].click()
    assert run(at) is None and any('問題須為1至300字元' in e.value for e in at.error)
    at.text_area[0].set_value('字' * 301)
    at.button[1].click()
    assert run(at) is None and any('問題須為1至300字元' in e.value for e in at.error)
    report['offline_cases'].append('不在範圍、空白與301字問題均拒絕，無下載')
    at.button[0].click()
    assert run(at) is None and not list(at.error)

    if globals().get('RUN_REAL_API', False):
        if not os.getenv('OPENAI_API_KEY'):
            raise ValueError('未讀到金鑰；請使用Colab Secrets，不要把金鑰寫入程式')
        # If the original two successful App exports exist, read them instead of billing again.
        names = ['app_normal.json', 'app_insufficient.json']
        if all((RESULTS / name).exists() for name in names):
            records = [json.loads((RESULTS / name).read_text(encoding='utf-8')) for name in names]
            for record in records:
                checked_record(record)
            report['real_api'] = {'mode': '沿用此runtime既有App匯出檔，0次新增請求', 'new_responses_attempted': 0}
        else:
            from openai.resources.responses import Responses
            real_create = Responses.create
            counter = {'attempted': 0, 'completed_web_search': 0}

            def counted_create(self, *args, **kwargs):
                if counter['attempted'] >= 4:
                    raise RuntimeError('已達本次兩題4次Responses上限；不再重試')
                counter['attempted'] += 1
                response = real_create(self, *args, **kwargs)
                counter['completed_web_search'] += sum(x.type == 'web_search_call' and x.status == 'completed' for x in response.output)
                return response

            records = []
            failures = []
            at.checkbox[0].set_value(True)
            run(at)
            with patch.object(Responses, 'create', counted_create):
                for name, question in zip(names, QUESTIONS):
                    at.text_area[0].set_value(question)
                    at.button[1].click()
                    result = run(at)
                    if result is None:
                        failure = {'question': question, 'status': 'failed', 'error': [e.value for e in at.error],
                                   'recorded_at_utc': datetime.now(timezone.utc).isoformat()}
                        (RESULTS / (name.removesuffix('.json') + '_failure.json')).write_text(json.dumps(failure, ensure_ascii=False, indent=2), encoding='utf-8')
                        failures.append(failure)
                    else:
                        checked_record(result)
                        (RESULTS / name).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
                        records.append(result)
            report['real_api'] = {'mode': '同一學生App真實API實測，非模擬client',
                                  'new_responses_attempted': counter['attempted'],
                                  'completed_web_search': counter['completed_web_search'],
                                  'successful_exports': len(records), 'failures': failures}

            # Rerun/render/download must reuse data and send no additional request.
            if records and at.session_state.record is not None:
                before = counter.copy()
                with patch.object(Responses, 'create', side_effect=AssertionError('rerun不可重送API')):
                    rerendered = run(at)
                    assert rerendered == records[-1] and counter == before
                    at.text_area[0].set_value(' ')
                    at.button[1].click()
                    assert run(at) is None and at.session_state.record is None
                report['real_api']['state_checks'] = '成功後rerun未重送；再送空白即清除舊結果與下載'
        report['real_api']['records'] = records

destination = RESULTS / ('app_test_colab.json' if globals().get('RUN_REAL_API', False) else 'app_test_python314.json')
destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('WEEK13_APP_REPORT_BEGIN')
print(json.dumps(report, ensure_ascii=False, indent=2))
print('WEEK13_APP_REPORT_END')
