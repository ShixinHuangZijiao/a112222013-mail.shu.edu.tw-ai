"""Offline only: scripted model and HTTP fixtures; no external requests.
Run the original student App entry point through Streamlit AppTest.
This is not a real model/API record. Never submit as one.
"""
from pathlib import Path
from types import SimpleNamespace as N
from unittest.mock import patch
import os, json
import openai, httpx, streamlit as st
from streamlit.testing.v1 import AppTest

HERE=Path(__file__).resolve().parent
APP=HERE/'week14_agent_lite/student/app.py'
OUT=HERE/'results'; OUT.mkdir(exist_ok=True)
URL='https://docs.streamlit.io/develop/api-reference/execution-flow/st.stop'
NORMAL='Streamlit 的 st.stop() 呼叫之後，後面寫的 Python 指令還會執行嗎？請找官方依據。'
INSUFF='Python 官方文件是否已公布 4.0 版確切發布日期？'
MODEL='OFFLINE_SIMULATED_NOT_OPENAI'

def fn(name,args,idx):
    return N(status='completed',output=[N(type='function_call',name=name,arguments=json.dumps(args),call_id=f'demo_{idx}')],output_text='')
def search(urls, summary):
    return N(status='completed',output=[N(type='web_search_call', action=N(sources=[N(url=u) for u in urls]))],output_text=summary)
def answer(status,text,sources):
    return N(status='completed',output=[],output_text=json.dumps(dict(status=status,answer=text,source_ids=sources),ensure_ascii=False))

class FakeClient:
    def __init__(self,replies):
        self.replies=list(replies); self.calls=[]; self.responses=self
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def create(self,**kw):
        self.calls.append(kw)
        if not self.replies: raise AssertionError('Unexpected extra simulated response request')
        return self.replies.pop(0)

real_download=st.download_button

def run_case(name,question,replies,expected_stop,expected_count,http_body=None):
    client=FakeClient(replies); captured=[]; hits=[]
    def http_stub(url,**kw):
        hits.append(str(url)); assert str(url)==URL; assert kw['follow_redirects'] is False
        return httpx.Response(200,headers={'content-type':'text/html'},text=http_body)
    def capture(label,data,*args,**kw):
        captured.append(data); return real_download(label,data,*args,**kw)
    with patch.dict(os.environ, {'OPENAI_API_KEY':'offline-test-placeholder-not-a-real-key','OPENAI_MODEL':MODEL}), patch.object(openai,'OpenAI',side_effect=lambda **kw:client), patch.object(httpx,'get',side_effect=http_stub),patch.object(st,'download_button',side_effect=capture):
        app=AppTest.from_file(str(APP),default_timeout=30).run(); assert not app.exception
        app.checkbox(key='api_on').check().run(); assert len(client.calls)==0
        app.text_area(key='question').set_value(question)
        app.button[0].click().run(); assert not app.exception
        record=app.session_state['agent_record']; assert record['stop']==expected_stop,record
        assert record['api_calls']==len(client.calls)==expected_count and not client.replies
        assert captured and json.loads(captured[-1])==record
        (OUT/f'{name}_SIMULATED.json').write_text(captured[-1]+'\n',encoding='utf-8')
        app.run(); assert len(client.calls)==expected_count # rerun sends no requests
    return {'case':name,'stop':expected_stop,'simulated_responses':expected_count,'simulated_http':len(hits),'real_api_requests':0,'download_matches_state':True,'rerun_does_not_request':True}

# Quote is a short excerpt visible in the official Streamlit docs; mock HTTP produced locally.
# Independent source checked on 2026-12-30: https://docs.streamlit.io/develop/api-reference/execution-flow/st.stop
with patch.object(openai,'OpenAI',side_effect=AssertionError('offline mode must not create OpenAI client')):
    with patch.dict(os.environ,{'OPENAI_MODEL':MODEL}):
        app=AppTest.from_file(str(APP),default_timeout=30).run();app.button[0].click().run()
        assert not app.exception and any('8筆檢查通過' in s.value for s in app.success)
report=[{'case':'A offline button','teacher_a_cases':8,'real_api_requests':0,'passed':True}]
report.append(run_case('normal',NORMAL,[fn('search_official',{'search_query':'Streamlit st.stop execution','scope':'Streamlit'},1),search([URL],'模擬搜尋找到 st.stop 官方文件。'),fn('read_official_page',{'source_id':'s1'},2),answer('answered','不會。呼叫 st.stop() 後，Streamlit 不會執行接在後面的敘述。',['s1'])],'answered',4,'<html><main>Streamlit will not run any statements after st.stop().</main></html>'))
report.append(run_case('insufficient',INSUFF,[fn('search_official',{'search_query':'Python 4.0 release date official','scope':'Python'},1),search([],'模擬情境：查無足以回答的候選。'),fn('search_official',{'search_query':'Python 4.0 release schedule roadmap','scope':'Python'},2),search([],'模擬情境：換詞查詢仍未取得候選。'),answer('insufficient','本次沒有可讀的官方依據可支持確切日期，不能斷言官方從未公布。',[])],'insufficient',5))
report.append(run_case('search_limit',INSUFF,[fn('search_official',{'search_query':'release date','scope':'Python'},1),search([],'模擬無候選'),fn('search_official',{'search_query':'release roadmap','scope':'Python'},2),search([],'模擬無候選'),fn('search_official',{'search_query':'third search','scope':'Python'},3),answer('insufficient','搜尋已達上限，資料不足。',[])],'insufficient',6))
# Repeated tool blocked even before a third search, no second web request.
report.append(run_case('repeat',INSUFF,[fn('search_official',{'search_query':'release date','scope':'Python'},1),search([],'模擬無候選'),fn('search_official',{'search_query':'release date','scope':'Python'},2),answer('insufficient','重複動作已擋下，資料不足。',[])],'insufficient',4))
(OUT/'offline_app_test_report.json').write_text(json.dumps({'mode':'AppTest with mocked OpenAI and HTTP: not live','real_api_requests':0,'cases':report},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
