""
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request

MCP_VERSION = '2.7.9.03'
PROTOCOLS = ('2025-06-18', '2025-03-26', '2024-11-05')
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
DOOR = os.path.join(HOME, '05_프로젝트 목록', '_MCP 문.json')
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

KEY = {'type': 'string', 'description': '이 프로젝트의 열쇠: 작가공방 폴더(자료 폴더)\\통합관제 안내\\_MCP 열쇠.txt 의 gbk_ 로 시작하는 한 줄을 그대로. 부를 때마다 넣습니다 (그래야 시험의 회로 셉니다). 서류 · 대화 · 기록에는 옮겨 적지 않습니다.'}
KEY_FILE = {'type': 'string', 'description': '열쇠 값 대신 열쇠 파일의 길 (v2.7.1.07.fix): 「<작가공방 폴더>\\통합관제 안내\\_MCP 열쇠.txt」 — 바탕화면에서부터의 길(예: AI Project\\…\\96_작가공방\\통합관제 안내\\_MCP 열쇠.txt)이나 전체 길. MCP 가 그 파일에서 gbk_ 줄을 읽어 열쇠로 씁니다 — 대화방은 열쇠 값을 보지도 옮기지도 않습니다. key 와 key_file 가운데 하나만 넣습니다 (둘 다 있으면 key_file).'}
PAGE = {'type': 'integer', 'minimum': 1, 'description': '긴 글의 쪽 (1부터). 글 끝에 「이어짐」이 보이면 다음 쪽을 부릅니다.'}
TOOLS = [
    {'name': 'gongbang_status', 'title': '작가공방 상태',
     'description': '작가공방이 켜져 있는지 · 판 · Jev · 이 PC 모델 · MCP 대조(부른 수 · 어긋남) · 사용자를 부르는 말(기본 정보)을 봅니다. '
                    '일하는 중 알리기 (v2.7.5.04): tab(이 방의 탭 이름 · 닉네임)과 working(무엇을 하는지 한 줄)을 같이 넣으면 작가공방 화면의 그 팀원이 일하는 모습이 됩니다 — '
                    '오래 걸리면 minutes(분)를 적거나 20분마다 다시 부르고, 끝나면 tab 과 done=true 로 한 번 더 부릅니다. 소식 없이 정한 때가 지나면 작가공방이 저절로 거둡니다.\n'
                    '언제: 일을 시작할 때 맨 먼저 (tab · working 을 넣어서) · 일을 끝냈을 때 (done=true). 꺼져 있으면 지금처럼 파일로 일합니다.',
     'inputSchema': {'type': 'object', 'properties': {
         'key': KEY, 'key_file': KEY_FILE,
         'tab': {'type': 'string', 'description': '이 방의 탭 이름 또는 닉네임 (예: 「하나」) — 일하는 중 알리기에 씁니다. 열쇠가 있어야 합니다'},
         'working': {'type': 'string', 'description': '지금 하는 일 한 줄 (예: 「v2.7.5.04 시험을 돌리는 중」) — 화면의 그 팀원 머리 위에 잠깐 뜨고, 그 팀원이 일하는 모습이 됩니다. 키 · 열쇠는 적지 않습니다'},
         'minutes': {'type': 'integer', 'minimum': 1, 'maximum': 180, 'description': '얼마나 걸릴지(분) — 그동안 일하는 모습으로 보입니다. 비우면 20분. 더 걸리면 그 전에 다시 부릅니다'},
         'done': {'type': 'boolean', 'description': 'true 면 일을 끝낸 것으로 알립니다 (tab 과 함께)'}}}},
    {'name': 'gongbang_first_read', 'title': '먼저 읽기',
     'description': '이 프로젝트의 「통합관제 안내\\_먼저 읽기.md」 전문 — 공지 · 안내문 · 문서 표, 보낸 요청의 답, 탭 표, 탭마다 온 전달.\n언제: 작업을 시작할 때. 공지와 지침이 다르면 공지가 먼저입니다.',
     'inputSchema': {'type': 'object', 'properties': {'key': KEY, 'key_file': KEY_FILE, 'page': PAGE}, }},
    {'name': 'gongbang_doc', 'title': '문서 읽기',
     'description': '공지 · 안내문 · 인수인계문서(쓰는 법) · 요청 답 한 편을 전문으로, 또는 한 대목만 읽습니다. name 없이 부르면 목록.\n언제: 서류를 쓰기 전에 쓰는 법을 볼 때, 새 공지를 읽을 때. 「요청 답」은 열쇠가 있어야 합니다.',
     'inputSchema': {'type': 'object', 'properties': {
         'kind': {'type': 'string', 'enum': ['공지', '안내문', '인수인계문서', '요청 답'], 'description': '글의 종류 (비우면 모두에서 찾음)'},
         'name': {'type': 'string', 'description': '파일 이름 또는 그 일부 (예: 「02 검증 요청」)'},
         'section': {'type': 'string', 'description': '대목만 볼 때: 머리글(#)에 든 낱말 (예: 「보고서 꼴」). 비우면 전문'},
         'page': PAGE, 'key': KEY, 'key_file': KEY_FILE}}},
    {'name': 'gongbang_check', 'title': '서류 검사',
     'description': '검증 요청 서류를 넣기 전에 검사합니다: 틀(승인하면 · 미승인하면 · 생길 수 있는 문제) · 보고서 꼴 · 전체 길 · 키 · 근거 대조 · 이미 답하신 것과 겹침 · 작가님 답이 갈린 갈래(앞 답 둘을 근거로) · 그림 근거.\n언제: 서류를 다 쓴 뒤, 파일로 넣기 전. 이용허가서 초안도 됩니다(kind=이용허가서). 근거 대조와 겹침은 열쇠가 있어야 봅니다.',
     'inputSchema': {'type': 'object', 'properties': {
         'text': {'type': 'string', 'description': '검사할 서류의 글 그대로 (검증 요청은 json 글 전체)'},
         'kind': {'type': 'string', 'enum': ['검증 요청', '이용허가서'], 'description': '서류의 종류 (처음 값: 검증 요청)'},
         'key': KEY, 'key_file': KEY_FILE}, 'required': ['text']}},
    {'name': 'gongbang_result', 'title': '결과 읽기',
     'description': '판정 결과 전문과 서류마다의 「마지막 결정」(싫어요는 미승인 — 절대 우선 원칙 3번) · 작가의 말 전문 · 작가 지시 · 작가가 붙인 그림의 길 · 「이해 확인」 서류는 회수율. name 없이 부르면 목록.\n언제: 작가가 답했다고 할 때, 다시 올리기 전. basis=true 면 판정 근거 전문.',
     'inputSchema': {'type': 'object', 'properties': {
         'key': KEY, 'key_file': KEY_FILE, 'name': {'type': 'string', 'description': '요청 파일 이름 또는 그 일부 (예: 「MCP — 3회차」)'},
         'basis': {'type': 'boolean', 'description': 'true 면 판정 결과 대신 판정 근거(무엇을 보고 그렇게 판정했나)의 전문'},
         'page': PAGE}, }},
    {'name': 'gongbang_journal', 'title': '기록 일지',
     'description': '묶음(판)마다의 기록 일지 — 작가님의 물음 · 판단 노트 · 그 묶음의 판정 기록 · 작가가 답할 것. batch 없이 부르면 묶음 목록.\n언제: 같은 묶음에서 다시 물을 때, 작가가 전에 뭐라고 했는지 볼 때.',
     'inputSchema': {'type': 'object', 'properties': {'key': KEY, 'key_file': KEY_FILE, 'batch': {'type': 'string', 'description': '묶음 이름 (예: 「작가공방 MCP」)'}, 'page': PAGE}, }},
    {'name': 'gongbang_precedent', 'title': '선례',
     'description': '학습자료 — 작가가 확인한 선례 · 작가 지시 · 질문과 근거에 대한 작가 평가. word 나 dept 로 찾거나, 없으면 요약 전문.\n언제: 서류를 쓰기 전에 비슷한 일을 작가가 어떻게 정했는지 볼 때.',
     'inputSchema': {'type': 'object', 'properties': {'key': KEY, 'key_file': KEY_FILE, 'word': {'type': 'string', 'description': '찾을 낱말 (선례의 꼬리표도 찾음)'}, 'dept': {'type': 'string', 'description': '부서 이름 (예: 안전실)'}, 'page': PAGE}, }},
    {'name': 'gongbang_depts', 'title': '부서와 탭',
     'description': '이 프로젝트의 부서와 기준(부서 구성.json) · 탭(자리 구성.json) 전문. 읽기만 합니다 — 바꿀 것은 「부서와 탭 요청서」로 통합관제에 보냅니다.\n언제: 서류의 dept · seat 를 정할 때.',
     'inputSchema': {'type': 'object', 'properties': {'key': KEY, 'key_file': KEY_FILE, 'page': PAGE}, }},
    {'name': 'gongbang_submit', 'title': '서류 넣기',
     'description': '검증 요청 서류(json 글 전체)를 이 프로젝트의 「검증 요청\\」에 넣습니다 — 통합관제의 정식 열쇠만 됩니다 (임시 열쇠는 파일로 넣음). '
                    '작가공방이 먼저 서류 검사를 하고, 막힘이 하나라도 있으면 넣지 않습니다. 같은 이름의 서류가 있으면 넣지 않습니다 — 다시 올리는 서류는 새 이름으로 (revises · round 를 적어서).\n'
                    '언제: gongbang_check 로 막힘 0 을 본 뒤. 넣은 뒤에는 gongbang_progress 로 어디까지 갔는지 봅니다. 판정 · 결재는 작가공방과 작가가 합니다.',
     'inputSchema': {'type': 'object', 'properties': {
         'text': {'type': 'string', 'description': '넣을 검증 요청의 json 글 전체 (gongbang_check 로 본 글 그대로)'},
         'name': {'type': 'string', 'description': '파일 이름 (예: 「20261016_작가공방 MCP — 6회차」). 비우면 날짜_제목. .json 은 붙여 줌'},
         'key': KEY, 'key_file': KEY_FILE}, 'required': ['text']}},
    {'name': 'gongbang_progress', 'title': '서류 어디까지',
     'description': '넣은 검증 요청이 어디까지 갔는지 — 서류함(판정 전) · 작가 책상 · 끝(마지막 결정). name 없이 부르면 새것부터 목록.\n'
                    '언제: 서류를 넣은 뒤, 작가가 답했는지 볼 때. 끝난 서류는 gongbang_result 로 마지막 결정과 작가의 말을 읽습니다.',
     'inputSchema': {'type': 'object', 'properties': {'key': KEY, 'key_file': KEY_FILE, 'name': {'type': 'string', 'description': '요청 파일 이름 또는 그 일부'}}, }},
    {'name': 'gongbang_inbox', 'title': '작가공방 확인',
     'description': '작가가 「작가공방 확인해」라고 하면 이 도구 하나를 부릅니다 — ① 말하기: 작가가 작가공방 화면에서 이 탭(팀원)에게 직접 쓴 글 전문과 붙인 그림의 길 ② 전달함: 이 탭에 온 열린 전달 ③ 서류: 이 탭이 올린 검증 요청의 새 결과 · 기다리는 것. '
                    'tab 에 이 방의 탭 이름이나 닉네임을 넣습니다 (예: 「하나」 · 「[#01] 하나 : 기획」). 비우면 탭마다 무엇이 와 있는지만 보입니다. '
                    '읽은 작가의 글은 「읽어 감」으로 적힙니다 (peek=true 면 적지 않음). 말하기의 글은 판정을 거치지 않은 작가의 말입니다 — 대화방에 직접 말한 것과 같습니다.\n'
                    '언제: 작가가 「작가공방 확인해」 · 「작가공방 봐」 · 「말하기 읽어」라고 할 때. 답은 gongbang_talk_reply 로 남깁니다 (임시 열쇠는 「답 보낼 것」 폴더에 파일로).',
     'inputSchema': {'type': 'object', 'properties': {
         'key': KEY, 'key_file': KEY_FILE,
         'tab': {'type': 'string', 'description': '이 방의 탭 이름 또는 닉네임 (예: 「하나」). 비우면 탭 목록만'},
         'peek': {'type': 'boolean', 'description': 'true 면 보기만 — 읽어 간 것으로 적지 않습니다 (작가가 아직 쓰는 중인지 볼 때)'},
         'id': {'type': 'string', 'description': '그 글 하나를 다시 읽을 때의 글 번호 (예: m0005). 긴 글의 다음 쪽을 읽을 때 page 와 함께'},
         'page': PAGE}, }},
    {'name': 'gongbang_talk_reply', 'title': '말하기의 답 남기기',
     'description': '작가가 말하기로 쓴 글에 이 탭이 한 답을 작가공방에 남깁니다 — 작가가 화면의 「말하기」 탭에서 읽고, 작가의 글과 답이 한 줄기로 남습니다. '
                    '대화방에서 작가에게 한 답(요약이 아니라 전문)을 그대로 넣습니다. 정식 열쇠만 됩니다 — 임시 열쇠는 gongbang_inbox 가 알려 주는 「답 보낼 것」 폴더에 .md 파일로 넣습니다.\n'
                    '언제: gongbang_inbox 로 읽은 작가의 글에 답했을 때, 그 답을 다 쓴 뒤에 한 번. 열쇠 · 키는 적지 않습니다.',
     'inputSchema': {'type': 'object', 'properties': {
         'key': KEY, 'key_file': KEY_FILE,
         'tab': {'type': 'string', 'description': '이 방의 탭 이름 또는 닉네임 (gongbang_inbox 에 넣은 것 그대로)'},
         'text': {'type': 'string', 'description': '남길 답의 글 전체'},
         'reply_to': {'type': 'string', 'description': '답하는 작가의 글 번호 (예: m0005). 비우면 가장 새 글'}}, 'required': ['tab', 'text']}},
    {'name': 'gongbang_quick', 'title': '간이 검사지',
     'description': '체크 문장 여럿과 대상(게임 등)마다의 근거 글을 내면, 작가공방이 대상마다 판정 모델에 물어 체크마다 O(맞음) · X(틀림) · ?(모르겠음)와 그 답의 확률을 돌려주고 점수를 매깁니다 (v2.7.9.02 · 점수 · 의도 · 평가 v2.7.9.03). '
                    '판정 모델은 그 프로젝트의 판정 방식(작가가 화면에서 고른 것)을 따릅니다 — Jev만 · 님블만 · Jev + 님블이면 같이 재 보기(점수는 Jev, 님블은 같은 질문을 같이 재어 두 모델이 같은 답인지 남김). '
                    '낼 때 tab(이 방의 탭)과 purpose(무엇을 알려고 돌리나 · 한두 문장)를 꼭 적습니다. 점수는 Jev 의 답과 확률로만 — O 0.70 이상 1점 · O 0.50 이상 0.5점 · 명백한 X 0점 · 그 밖 0.25점. '
                    '끝나면 돌린 팀원이 sheet + review(평가 글 · 판정과 다르게 본 칸은 disagree)로 평가를 적습니다 — 평가는 점수를 바꾸지 않고, 평가 없이 다섯 장이 쌓이면 새로 낼 수 없습니다. 작가님은 작가공방 화면의 「간이 검사지」 칸에서 의도 · 점수 · 평가를 봅니다. '
                    '서류함 · 작가 책상 · 선례 · 학습자료에 들어가지 않습니다 — 결정이 아니라 채점입니다. 작가님이 누를 것이 없고, 작가님이 자리에 없어도 끝납니다. '
                    '판정 모델은 까닭 글을 쓰지 않습니다(확률만). 결과는 그 프로젝트의 자료 폴더\\간이 검사\\<날짜>\\ 에 .md · .json 으로 남습니다. '
                    '한 장: 체크 100개 · 대상 20개 · 대상마다 근거 글 8,000자까지. 하루: 프로젝트마다 검사지 60장 · 판정 모델 부름 400번까지. '
                    '오래 걸리면(기본 40초) 「도는 중」과 번호를 돌려줍니다 — sheet 에 그 번호를 넣어 다시 부르면 결과를 읽습니다. '
                    '작가공방이 꺼져 있거나 Jev 열쇠가 없거나 한도에 닿으면 바로 그렇게 돌려줍니다 — 그때는 다른 채점자로 바꾸고 리포트에 적습니다.\n'
                    '언제: 점수표의 O/X 칸을 판정 모델에게 맡길 때 (예약 실행에서도 — 그 시각에 작가님 PC · Claude 앱 · 작가공방이 켜져 있어야 함).',
     'inputSchema': {'type': 'object', 'properties': {
         'key': KEY, 'key_file': KEY_FILE,
         'tab': {'type': 'string', 'description': '이 방의 탭 이름 또는 닉네임 (꼭) — 누가 돌렸는지 검사지에 적히고, 도는 동안 화면의 그 팀원이 일하는 모습이 됩니다. 평가도 이 탭으로 적습니다'},
         'purpose': {'type': 'string', 'description': '의도 (새 검사지에 꼭 · 6~300자) — 이 검사지로 무엇을 알려고 하는지 한두 문장. 예: 「오늘 아침 인기 게임 15편이 고정 기준표의 재미 기준을 얼마나 채우는지 보려고」'},
         'title': {'type': 'string', 'description': '검사지 이름 한 줄 (예: 「12/03 아침 — 고정 기준표」)'},
         'checks': {'type': 'array', 'description': '체크 문장 목록 — 문장 하나씩(300자까지) 또는 {"id": "c1", "text": "…", "tag": "개념"}. id 를 비우면 c1, c2 … 로 붙습니다. tag(개념 · 30자 · 예: 조작감 · 재미)를 달면 점수가 개념마다도 나옵니다. O 또는 X 로 갈리게 씁니다 — 체크 하나에 사실 하나 · 근거 글에서 찾을 수 있는 것만',
                    'items': {'anyOf': [{'type': 'string'}, {'type': 'object', 'properties': {'id': {'type': 'string'}, 'text': {'type': 'string'}, 'tag': {'type': 'string'}}, 'required': ['text']}]}},
         'targets': {'type': 'array', 'description': '채점할 대상 목록 — {"name": 대상 이름, "evidence": 근거 글(공개된 정보만 · 8,000자까지), "id": 비우면 t1, t2 …}',
                     'items': {'type': 'object', 'properties': {'id': {'type': 'string'}, 'name': {'type': 'string'}, 'evidence': {'type': 'string'}}, 'required': ['name', 'evidence']}},
         'sure': {'type': 'number', 'minimum': 0, 'maximum': 0.95, 'description': '고른 답의 확률이 이것보다 낮으면 ? 로 셉니다 (기본 0 — 모델이 고른 그대로)'},
         'sheet': {'type': 'string', 'description': '앞서 낸 검사지의 번호 (q로 시작) — 결과를 다시 읽을 때 · 평가를 적을 때. 이것만 넣으면 새로 묻지 않습니다'},
         'review': {'type': 'string', 'description': '돌린 팀원의 평가 (sheet 와 함께 · 6~1000자) — 결과가 의도대로 나왔는지, 어느 대상 · 체크가 어긋나 보이는지 짧게. 점수는 바꾸지 않습니다'},
         'disagree': {'type': 'array', 'description': '평가 때 판정과 다르게 본 칸 (없으면 비움) — 「판정과 같게 본 정도」가 이것으로 셈해집니다',
                      'items': {'type': 'object', 'properties': {'target': {'type': 'string', 'description': '대상 번호(t1) 또는 이름'}, 'check': {'type': 'string', 'description': '체크 번호(c2)'},
                                                                 'mine': {'type': 'string', 'enum': ['O', 'X', '?'], 'description': '팀원이 보기에 맞는 답'}, 'why': {'type': 'string', 'description': '까닭 한 줄 (200자)'}},
                                'required': ['target', 'check', 'mine']}},
         'wait': {'type': 'number', 'minimum': 0, 'maximum': 45, 'description': '결과를 기다릴 초 (기본 40)'},
         'page': PAGE}}},
]
WRITES = ('gongbang_submit', 'gongbang_inbox', 'gongbang_talk_reply', 'gongbang_quick')
for _t in TOOLS:
    w = _t['name'] in WRITES
    _t['annotations'] = {'title': _t['title'], 'readOnlyHint': not w, 'destructiveHint': False, 'idempotentHint': not w, 'openWorldHint': False}
INSTRUCTIONS = ('작가공방 MCP (v%s · 시험 중) — 이 PC 의 작가공방 프로그램을 읽는 앞문입니다. 판정 · 결재는 작가공방과 작가가 합니다. '
                '도구는 읽기 · 검사가 주입니다. 검증 요청은 통합관제의 정식 열쇠만 gongbang_submit 으로도 넣고, 그 밖의 서류 · 전달 · 통합관제 요청은 지금처럼 파일로 넣습니다. '
                '작가가 「작가공방 확인해」라고 하면 gongbang_inbox (tab=이 방의 탭 이름 · 닉네임) 하나로 말하기 · 전달함 · 서류의 새 결과를 읽고, 말하기의 답은 gongbang_talk_reply 로 남깁니다. '
                '프로젝트의 일은 그 프로젝트의 열쇠로 부릅니다 — key_file 에 열쇠 파일의 길(<작가공방 폴더>\\통합관제 안내\\_MCP 열쇠.txt · 바탕화면에서부터)을 넣으면 MCP 가 읽습니다 (권함 · 대화방은 값을 보지 않음). 값을 아는 경우에만 key. 부를 때마다 넣어야 시험의 회로 셉니다. 열쇠는 서류 · 대화 · 기록 어디에도 옮겨 적지 않습니다. '
                '작가공방이 꺼져 있거나 「어긋남」이 보이면 그 글은 파일로 읽습니다.') % MCP_VERSION
OFF = ('작가공방이 꺼져 있습니다 (또는 MCP 창구가 없는 옛 판이 켜져 있습니다) — 지금처럼 파일로 일하세요.\n'
       '검증 요청은 자료 폴더의 「검증 요청\\」에 넣고, 결과는 「판정 결과\\」에서 읽습니다. 작가공방은 꺼져 있는 동안 놓인 서류를 켰을 때 그대로 받습니다.\n'
       '작가에게: _작가공방\\작가공방_시작_v<판>.bat (v2.7.0 이상) 으로 켜면 MCP 도 다시 됩니다.')


def log(*a):
    try:
        sys.stderr.write('[gongbang-mcp] ' + ' '.join(str(x) for x in a) + '\n')
        sys.stderr.flush()
    except Exception:
        pass


def door():
    try:
        with open(DOOR, 'r', encoding='utf-8-sig') as f:
            d = json.load(f)
        return d if isinstance(d, dict) and d.get('on') and d.get('door') and d.get('port') else None
    except (OSError, ValueError):
        return None


BASE = os.path.dirname(HOME)
KEY_FILE_NAME = '_MCP 열쇠.txt'
KEY_RE = re.compile(r'gbk_[A-Za-z0-9_-]{8,}')
NEEDS_KEY = ('first_read', 'result', 'journal', 'precedent', 'depts', 'submit', 'progress', 'inbox', 'talk_reply', 'quick')
NEW_275 = ('inbox', 'talk_reply')
NEW_2792 = ('quick',)


def key_from_file(path):
    ""
    t = str(path or '').strip().strip('"').strip("'")
    if not t:
        return '', 'key_file 이 비었습니다'
    t = t.replace('/', os.sep).replace('\\', os.sep)
    if os.path.basename(t) != KEY_FILE_NAME:
        return '', 'key_file 은 「통합관제 안내%s%s」 의 길이어야 합니다' % (os.sep, KEY_FILE_NAME)
    cands = [t] if os.path.isabs(t) or re.match(r'^[A-Za-z]:', t) else [os.path.join(BASE, t), os.path.join(HOME, t)]
    cands.append(os.path.join(BASE, re.sub(r'^(바탕화면|Desktop)' + re.escape(os.sep), '', t)))
    for c in cands:
        if os.path.isfile(c):
            try:
                with open(c, 'r', encoding='utf-8-sig', errors='replace') as f:
                    text = f.read()
            except OSError as e:
                return '', '열쇠 파일을 읽지 못했습니다: %s' % type(e).__name__
            if '닫힘' in text and not KEY_RE.search(text):
                return '', '열쇠 파일에 「닫힘」이 적혀 있습니다 — 임시 열쇠가 거둬졌습니다. 파일로 일하세요.'
            m = KEY_RE.search(text)
            return (m.group(0), '') if m else ('', '열쇠 파일에 gbk_ 로 시작하는 줄이 없습니다')
    return '', '열쇠 파일을 찾지 못했습니다: ' + t


def hub_call(tool, args):
    ""
    body = json.dumps(args, ensure_ascii=False).encode('utf-8')
    for attempt in (1, 2):
        d = door()
        if not d:
            return None
        rq = urllib.request.Request('http://127.0.0.1:%d/mcp/%s' % (int(d['port']), tool), data=body, method='POST',
                                    headers={'Content-Type': 'application/json; charset=utf-8', 'X-Gongbang-Door': str(d['door'])})
        try:
            with OPENER.open(rq, timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            try:
                j = json.loads(e.read().decode('utf-8'))
            except Exception:
                j = {}
            if e.code == 403 and attempt == 1:
                continue
            return {'ok': False, 'error': str(j.get('error') or ('작가공방이 %d 로 답했습니다' % e.code))}
        except (urllib.error.URLError, OSError, ValueError) as e:
            log('hub unreachable:', type(e).__name__)
            return None
    return None


def sha1t(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()


def report(tool, where, why, key=''):
    ""
    a = {'tool': tool, 'path': where, 'why': why}
    if key:
        a['key'] = key
    hub_call('report', a)


def reply_text(args):
    ""
    t = args.get('text')
    return ('' if t is None else str(t)).replace('\r\n', '\n').replace('\r', '\n').strip('\n')


def sent_text(args):
    ""
    t = args.get('text')
    if isinstance(t, (dict, list)):
        return json.dumps(t, ensure_ascii=False, indent=2)
    return str(t or '')


def render(res, tool, key=''):
    ""
    head = '작가공방 MCP · %s%s · 작가공방 v%s' % (res.get('title') or tool, ' · ' + res['project'] if res.get('project') else '', res.get('version') or '?')
    out = [head]
    for part in res.get('parts') or []:
        text = str(part.get('text') or '')
        if sha1t(text) != str(part.get('sha1') or ''):
            where = part.get('path') or '(설명 글)'
            report(tool, where, '지문 다름 · %s쪽' % part.get('page', '-'), key)
            out.append('')
            out.append('어긋남 — 이 글은 작가공방에서 MCP로 옮기는 사이에 달라졌습니다. 이 글은 쓰지 말고 파일로 읽으세요: %s' % where)
            continue
        if part.get('kind') == 'file':
            pg, pgs = int(part.get('page') or 1), int(part.get('pages') or 1)
            sec = ' · 대목 「%s」' % part['section'] if part.get('section') else ''
            out.append('')
            out.append('━━ 파일 %s%s · %d/%d쪽 · %s~%s자 / 모두 %s자 · 고친 때 %s · 지문 %s ━━' % (
                part.get('path'), sec, pg, pgs, format(int(part.get('from') or 1), ','), format(int(part.get('to') or 0), ','), format(int(part.get('chars') or 0), ','),
                part.get('mtime') or '', str(part.get('file_sha1') or '')[:10]))
            out.append(text[:-1] if text.endswith('\n') else text)
            out.append('━━ %s 끝%s ━━' % (part.get('path'), (' · 이어짐: page=%d 로 다음 쪽 (모두 %d쪽)' % (pg + 1, pgs)) if pg < pgs else ''))
        else:
            out.append('')
            out.append(text)
    return '\n'.join(out)


def call_tool(name, args):
    tool = name[len('gongbang_'):] if name.startswith('gongbang_') else name
    if name not in [t['name'] for t in TOOLS]:
        return '없는 도구입니다: ' + name, True
    args = dict(args) if isinstance(args, dict) else {}
    kf = args.pop('key_file', None)
    if kf:
        k, why = key_from_file(kf)
        if not k:
            return '작가공방 MCP · %s — %s' % (tool, why), True
        args['key'] = k
    key = str(args.get('key') or '').strip()
    if tool in NEEDS_KEY and not key:
        return ('작가공방 MCP · %s — 이 도구는 열쇠가 있어야 합니다. key_file 에 열쇠 파일의 길(<작가공방 폴더>\\통합관제 안내\\_MCP 열쇠.txt)을 넣으세요 (권함) — 값을 아는 경우에만 key.' % tool), True
    res = hub_call(tool, args)
    if res is None:
        return OFF, True
    if not res.get('ok', True):
        err = str(res.get('error') or '알 수 없는 문제')
        if tool in NEW_275 and err.startswith('없는 도구'):
            err = ('이 도구는 작가공방 v2.7.5 부터 있습니다 — 지금 켜져 있는 작가공방이 그 앞 판입니다. 말하기는 파일로 읽으세요(자료 폴더\\말하기\\<탭 id>\\말하기.md 가 있으면). '
                   '작가에게: 작가공방을 끄고 작가공방_시작_v2.7.5.01.bat (또는 더 새 판)으로 켜 주세요.')
        if tool in NEW_2792 and err.startswith('없는 도구'):
            err = ('간이 검사지는 작가공방 v2.7.9.02 부터 있습니다 — 지금 켜져 있는 작가공방이 그 앞 판입니다. 이번에는 다른 채점자로 바꾸세요. '
                   '작가에게: 「설정 → 판 → 새 판으로 다시 켜기」.')
        return '작가공방 MCP · %s — %s' % (tool, err), True
    text = render(res, tool, key)
    if tool == 'quick' and (str(args.get('review') or '').strip() or args.get('disagree')) and not res.get('review_saved'):
        text = ('평가를 적지 못했습니다 — 지금 켜져 있는 작가공방이 v2.7.9.03 앞 판이라 평가 칸이 없습니다. 결과만 다시 읽었습니다. '
                '작가에게: 「설정 → 판 → 새 판으로 다시 켜기」.\n\n') + text
    if tool == 'submit' and res.get('submitted'):
        mine = hashlib.sha1(sent_text(args).encode('utf-8')).hexdigest()
        if mine != str(res.get('written_sha1') or ''):
            where = '검증 요청\\' + str(res.get('file') or '')
            report(tool, where, '넣은 파일의 지문이 보낸 글과 다름', key)
            return ('작가공방 MCP · 서류 넣기 — 어긋남: 넣은 파일(%s)이 보낸 글과 다릅니다. 이 서류로 판정을 기다리지 말고 작가께 알리세요. '
                    '작가공방의 대조 기록에 남았습니다.' % where), True
        text += '\n\n(넣은 파일의 지문이 보낸 글과 같습니다: %s)' % mine[:10]
    if tool == 'talk_reply' and res.get('replied'):
        mine = hashlib.sha1(reply_text(args).encode('utf-8')).hexdigest()
        if mine != str(res.get('written_sha1') or ''):
            report(tool, '말하기 ' + str(res.get('id') or ''), '적힌 답의 지문이 보낸 글과 다름', key)
            return ('작가공방 MCP · 말하기의 답 — 어긋남: 적힌 답(%s)이 보낸 글과 다릅니다. 작가께 알리고, 같은 답을 다시 남기지 마세요. '
                    '작가공방의 대조 기록에 남았습니다.' % str(res.get('id') or '')), True
        text += '\n\n(적힌 답의 지문이 보낸 글과 같습니다: %s)' % mine[:10]
    return text, False


def reply(mid, result=None, error=None):
    msg = {'jsonrpc': '2.0', 'id': mid}
    if error is not None:
        msg['error'] = error
    else:
        msg['result'] = result
    data = json.dumps(msg, ensure_ascii=False, separators=(',', ':')).encode('utf-8') + b'\n'
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def handle(msg):
    if not isinstance(msg, dict):
        return
    mid, method, params = msg.get('id'), msg.get('method'), msg.get('params') or {}
    if method is None:
        return
    if mid is None:
        return
    try:
        if method == 'initialize':
            want = str(params.get('protocolVersion') or '')
            reply(mid, {'protocolVersion': want if want in PROTOCOLS else PROTOCOLS[0],
                        'capabilities': {'tools': {'listChanged': False}},
                        'serverInfo': {'name': 'gongbang', 'title': '작가공방', 'version': MCP_VERSION},
                        'instructions': INSTRUCTIONS})
        elif method == 'ping':
            reply(mid, {})
        elif method == 'tools/list':
            reply(mid, {'tools': TOOLS})
        elif method == 'tools/call':
            text, bad = call_tool(str(params.get('name') or ''), params.get('arguments') or {})
            reply(mid, {'content': [{'type': 'text', 'text': text}], 'isError': bad})
        elif method in ('resources/list',):
            reply(mid, {'resources': []})
        elif method in ('prompts/list',):
            reply(mid, {'prompts': []})
        else:
            reply(mid, error={'code': -32601, 'message': 'Method not found: ' + str(method)})
    except Exception as e:
        log('error:', type(e).__name__, e)
        reply(mid, error={'code': -32603, 'message': 'Internal error'})


def main():
    stdin = sys.stdin.buffer
    while True:
        line = stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line.decode('utf-8'))
        except ValueError:
            reply(None, error={'code': -32700, 'message': 'Parse error'})
            continue
        if isinstance(msg, list):
            for m in msg:
                handle(m)
        else:
            handle(msg)
    return 0


if __name__ == '__main__':
    sys.exit(main())
