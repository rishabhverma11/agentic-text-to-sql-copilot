import httpx
import pytest
from agent.llm import call_llm, IntentResult
from agent.http_client import request_json


def test_output_budget_is_honored(monkeypatch):
    seen = {}
    def fake(method, url, **kwargs):
        seen.update(kwargs)
        return {"message":{"content":'{"intent":"data_query"}'},"eval_count":10}
    monkeypatch.setattr("agent.http_client.request_json",fake)
    assert call_llm("classify",{},IntentResult,num_predict=700).intent == "data_query"
    assert seen["json"]["options"]["num_predict"] == 700


@pytest.mark.parametrize("status,expected",[(503,2),(400,1),(401,1)])
def test_only_transient_http_errors_retry(monkeypatch,status,expected):
    calls = []
    def fail(*args,**kwargs):
        calls.append(1)
        return httpx.Response(status,request=httpx.Request("POST","http://localhost/test"))
    monkeypatch.setattr(httpx,"request",fail)
    monkeypatch.setattr("agent.http_client.time.sleep",lambda seconds:None)
    with pytest.raises(httpx.HTTPStatusError):
        request_json("POST","http://localhost/test")
    assert len(calls) == expected


def test_model_transport_timeout_is_bounded(monkeypatch):
    calls = []
    def timeout(*args, **kwargs):
        calls.append(kwargs["timeout"])
        raise httpx.ReadTimeout("private transport details")
    monkeypatch.setattr(httpx, "request", timeout)
    monkeypatch.setattr("agent.http_client.time.sleep", lambda seconds: None)
    with pytest.raises(httpx.ReadTimeout):
        request_json("POST", "http://localhost/test", timeout=7)
    assert len(calls) == 2
    assert all(item.read == 7 and item.connect == 5 for item in calls)
