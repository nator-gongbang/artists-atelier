""
import argparse
import base64
import binascii
import calendar
import datetime
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = '2.7.9.03'
IS_WIN = os.name == 'nt'
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE)) if re.match(r'^v\d+(\.\d+)+(\.fix\d*)?$', os.path.basename(HERE)) else os.path.dirname(HERE)
BASE = os.path.dirname(HOME)
MOVED_FROM = []
RUN_MARK = '지금 켜진 판.json'
BAT_NAME = '작가공방_시작_v%s.bat' % VERSION
LAUNCH_NAME = '작가공방.exe'
TEMPLATE_DIR = os.path.join(HOME, '04_Jev 틀')
PRESET_DIR = os.environ.get('GONGBANG_PRESET_DIR') or os.path.join(HOME, '06_부서 묶음')
DOCS_DIR = os.environ.get('GONGBANG_DOCS_DIR') or os.path.join(HOME, '08_인수인계문서')
CHAR_DIR = os.environ.get('GONGBANG_CHAR_DIR') or os.path.join(HOME, '11_캐릭터 프리셋')
CHAR_MOTIONS = ('walk', 'desk', 'tableF', 'tableB', 'sit', 'report')
CHAR_ICON_DIR = '_아이콘'
CHAR_INLINE_MAX = 600 * 1024
CHAR_MAX = 40
FEED_DIR = os.environ.get('GONGBANG_FEED_DIR') or os.path.join(HOME, '09_피드백')
FEEDBACK_SUB = '보낼 의견'
FEEDBACK_MAX_TEXT, FEEDBACK_MAX_SHOTS = 20000, 6
FEEDBACK_JUDGE = {'nimble': '님블 (이 PC)', 'jev': 'Jev', 'later': '나중에 하기', '': '고르지 않음'}
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

TEXT_EXT = ('.md', '.txt', '.markdown')
SOURCE_EXT = TEXT_EXT + ('.py', '.pyw', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.vue', '.svelte', '.html', '.htm', '.css', '.scss',
                         '.json', '.jsonl', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.xml', '.csv', '.tsv', '.sql',
                         '.c', '.h', '.cpp', '.hpp', '.cs', '.java', '.kt', '.go', '.rs', '.rb', '.php', '.swift', '.lua', '.gd',
                         '.lsp', '.dcl', '.scr', '.sh', '.bat', '.cmd', '.ps1')
READ_ROLES = ('world', 'story', 'character', 'draft', 'source', 'doc', 'test')
ROLES = READ_ROLES + ('none',)
REQUEST_DIR = '검증 요청'
SOURCE_RE = re.compile(r'(' + '|'.join(re.escape(x) for x in SOURCE_EXT) + r')(\s|$|[(（])')
SAVE_DIRS = {'result': '판정 결과', 'basis': '판정 근거', 'learning': '학습자료', 'log': '기록 내보내기', 'flow': '질문흐름 내보내기',
             'journal': '기록 일지', 'compare': '방식 견주기', 'deptsold': '부서 구성 이전',
             'ideas': '아이디어'}
DEPTS_FILE = '부서 구성.json'
SEATS_FILE = '자리 구성.json'
SEAT_MAX = 24
DEPT_MAX_EACH, DEPT_MAX_ALL = 12, 60
SHOT_DIR = '_스크린샷'
SHOT_MAX_BYTES = 12 * 1024 * 1024
SHOT_MAX_EACH = 30
SHOT_CTYPE = {'.png': 'image/png', '.jpg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp'}
SHOT_LOCK = threading.Lock()
MEMO_DIR = '전달함'
MEMO_OUT = '보낼 것'
MEMO_BOOK = '_장부.json'
MEMO_LOST = '_받는 곳 모름'
TALK_DIR = '말하기'
TALK_FILE, TALK_MD = '말하기.json', '말하기.md'
TALK_IMG = '그림'
TALK_OUT = '답 보낼 것'
TALK_TEXT_MAX = 60000
TALK_REPLY_MAX = 200000
TALK_IMG_MAX = 20
TALK_SHOW = 60
TALK_INLINE = 8000
TALK_SEAT_RE = re.compile(r'^t[0-9a-z]{2,10}$')
TALK_IMG_RE = re.compile(r'^\d{8}-\d{6}-\d{1,3}\.(png|jpg|gif|webp)$')
TALK_LOCK = threading.RLock()
MEMO_AUTHOR = '작가에게'
MEMO_AWAY = '_다른 프로젝트로 보낸 것'
MEMO_KINDS = ('검토 요청', '올림', '알림', '답', '확인', '보완 요청', '다시 올림')
AUTHOR_TEAM = '작가전담'
MEMO_STATUS = {'new': '새로 옴', 'answered': '답함', 'done': '끝남', 'hold': '보류', 'no': '반려', 'lost': '받는 곳을 못 찾음'}
MAIN_WORDS = ('메인', '메인 아키텍처', '메인아키텍처', '메인 탭', 'main')
NEWS_DIR = '통합관제 안내'
LINKS_FILE = '이웃 프로젝트.json'
LINK_MAX = 60
ATTACH_DIR = '붙임'
ATTACH_MAX_FILES = 300
ATTACH_MAX_BYTES = 200 * 1024 * 1024
ATTACH_SKIP_RE = re.compile(r'(?i)(^|[\\/])(_MCP 열쇠\.txt|MCP 열쇠\.json|_MCP 문\.json|바깥 접속\.json|\.env[^\\/]*|[^\\/]*\.(key|pem|pfx|p12))$')
QUICK_DIR = '간이 검사'
QUICK_MAX_CHECKS = 100
QUICK_MAX_TARGETS = 20
QUICK_MAX_TEXT = 300
QUICK_MAX_EVIDENCE = 8000
QUICK_CHUNK = 50
QUICK_PAR = 4
QUICK_DAY_SHEETS = 60
QUICK_DAY_CALLS = 400
QUICK_WAIT = 40
QUICK_KEEP = 2000
QUICK_CRIT = {'o': 'Judging only from the evidence, the statement is true for this target.',
              'x': 'Judging only from the evidence, the statement is false for this target.',
              'unknown': 'The evidence does not say enough to tell whether the statement is true or false for this target.'}
QUICK_MARK = {'o': 'O', 'x': 'X', 'unknown': '?'}
QUICK_PURPOSE_MIN, QUICK_PURPOSE_MAX = 6, 300
QUICK_TAG_MAX = 30
QUICK_REVIEW_MIN, QUICK_REVIEW_MAX = 6, 1000
QUICK_UNREVIEWED_MAX = 5
QUICK_SCAN_DAYS = 14
QUICK_LIST_MAX = 200
QUICK_SIG_DAYS = 30
QUICK_BOTH_KR = {'shadow': '같이 재 보기', 'backed': '받쳐 주기', 'cross': '맞대기', 'cascade': '님블 먼저'}
QUICK_POINTS_RULE = '칸마다 점수를 매기는 모델(판정 방식이 「님블만」이면 님블, 그 밖에는 Jev)의 답과 그 답의 확률(신뢰도)로만 — O 0.70 이상 1점 · O 0.50 이상 0.70 미만 0.5점 · 명백한 X(X 0.70 이상) 0점 · 그 밖(O 0.50 미만 · ? · X 0.70 미만) 0.25점 · ! (묻지 못함)은 세지 않음. 대상의 점수 = 칸 점수의 합 ÷ 센 칸 수 × 100. 작가 판단도 돌린 팀원의 평가도 점수를 바꾸지 않습니다.'
MERGED_FILE = '합친 폴더.json'
OWNER_FILE = '기본 정보.json'
OWNER_DEFAULT = {'call': '작가님', 'title': '작가', 'tone': '존댓말', 'about': ''}
OWNER_TONES = ('존댓말', '편한 말')
OWNER_LIMIT = {'call': 20, 'title': 12, 'about': 300, 'desk': 16, 'team': 16}
GUIDE_JUDGES = ('', 'nimble', 'jev', 'later')
NIMBLE_SIZE = '9.5GB'
OLLAMA_MIN = (0, 35)
WORK_HOLD, WORK_MAX, WORK_SOFT = 20, 180, 10
try:
    WORK_UNIT = max(0.5, float(os.environ.get('GONGBANG_WORK_UNIT') or 60))
except ValueError:
    WORK_UNIT = 60.0
ASK_DIR = '통합관제 요청'
ASK_SENT = '_보냄'
FEED_IN, FEED_OUT, FEED_ORDER = '받은 요청', '보낸 답', '부서와 탭 명령'
FEED_NOTICE, FEED_GUIDE = '_공지', '_안내문'
FEED_RESERVED = (FEED_NOTICE, FEED_GUIDE, '_Old', '_Trash', '_old', '_trash')
DOC_EXT = ('.md', '.txt', '.json')
ORDER_DONE = '_처리함.json'
DEPT_KEYS = ('name', 'tab', 'group', 'scope_kr', 'rule_kr', 'scope', 'rule', 'author_rule', 'threshold', 'always_ask_author', 'note', 'icon')
WEIGH_DEFAULT = {
    'ask': True,
    'instructions': 'The state describes one review request that the reviewing models could not settle. It now waits for the project owner. '
                    'Decide how it should be handled. If request.blocks_work is true, work is stopped until this is answered.',
    'owner_now': 'Only the project owner can settle this: a choice of direction or taste, a change to a fixed principle, permissions, money, deleting or sending something outside, '
                 'a value marked as undecided, or work is blocked until it is answered.',
    'can_wait': 'It does not block the current work, or a capable assistant model could settle it from the evidence. It needs an answer eventually, for example before the next release.',
}
SAVE_EXT = ('.json', '.md', '.jsonl')
RUNNER = 'jev_auto_run.py'
MAX_FILE = 3 * 1024 * 1024
JEV_DEFAULT_URL = 'https://api.typesafe.ai/v1/systemone'
JEV_DEFAULT_MODEL = 'jev-1.13.0'
KEY_ENV = 'TYPESAFE_API_KEY'
DEFAULT_PORT = 8795
REMOTE_PORT = int(os.environ.get('GONGBANG_REMOTE_PORT') or 8796)
REMOTE_CFG = '바깥 접속.json'
REMOTE_ANS = '바깥 답.json'
REMOTE_APP = os.environ.get('GONGBANG_REMOTE_APP') or os.path.join(HERE, '바깥.html')
REMOTE_PIN_RE = re.compile(r'^[\x21-\x7e]{6,15}$')
REMOTE_PIN_HELP = '비밀번호는 6 ~ 15자 — 숫자 · 영문 · 특수문자를 섞어도 되고 숫자만도 됩니다 (공백 없이)'
REMOTE_COOKIE = 'gb_r'
REMOTE_DAYS = 30
REMOTE_TRIES, REMOTE_LOCK_SEC = 5, 600
REMOTE_PC_ALIVE = 150
REMOTE_CHOICES = {'desk': ('approve', 'reject', 'direct', 'revise', 'move', 'send'), 'review': ('good', 'bad')}
REMOTE_ORDERS = ('run', 'bring', 'next', 'memo', 'memo_status', 'export')
REMOTE_GET_OK = ('hub', 'jev', 'local', 'control', 'tick', 'presets', 'chars', 'links')
REMOTE_GET_PROJ = ('scan', 'requests', 'read', 'consist', 'image', 'exports', 'shots', 'depts', 'seats', 'memos', 'jev', 'mcp', 'peek', 'talk', 'owner', 'quick')
IMG_EXT = tuple(SHOT_CTYPE) + ('.jpeg',)
IMG_RE = re.compile(r'(' + '|'.join(re.escape(x) for x in IMG_EXT) + r')(\s|$|[(（])')
KIND_UNDERSTAND = '이해 확인'
DOUBT_RE = re.compile(r'모르겠|무슨\s*말|이해(?:가|를|이)?\s*(?:안|못|어렵)|설명해|헷갈')
CONSIST_FILE, CONSIST_MD = '일관성 기록.json', '일관성 기록.md'
CONSIST_SIM = 0.22
CONSIST_LOW = 0.8
FOLLOW_FILE = '따라 보기.json'
OUTER_TOPS = ()
OLLAMA_DEFAULT = 'http://127.0.0.1:11434'

ROLE_RULES = [
    ('none', r'jev\s*틀|template|템플릿'),
    ('jev', r'(^|[^a-z])jev'),
    ('data', r'작가공방'),
    ('none', r'trash|휴지|_old|backup|백업'),
    ('none', r'참고|레퍼런스|reference'),
    ('none', r'매뉴얼|지침|manual|클로드|claude'),
    ('none', r'프로그램|program|mcp|tool|도구'),
    ('world', r'세계관|세계|world|lore'),
    ('story', r'스토리|줄거리|플롯|시놉|story|plot|outline'),
    ('character', r'캐릭터|인물|등장|character|cast'),
    ('draft', r'원고|작성중|집필|회차|연재|본문|소설|draft|chapter|manuscript'),
    ('test', r'(^|[^a-z])tests?($|[^a-z])|시험|테스트'),
    ('doc', r'(^|[^a-z])docs?($|[^a-z])|문서|설계|명세|spec'),
    ('source', r'(^|[^a-z])(src|source|sources|lib|app|core)($|[^a-z])|소스|코드'),
]

DATA_README = '''이 폴더는 작가공방의 프로젝트 자료 자리입니다. 프로그램은 바탕화면의 _작가공방 폴더에 있습니다.

검증 요청\\      Claude 가 넣는 검증 요청 파일(.json). 한 건마다 질문 · 제안 · 근거 자료가 들어 있습니다.
                  batch(묶음 이름) · asks(작가가 한 말과 Claude 의 판단 노트)를 함께 적습니다.
판정 결과\\      요청 파일마다 결과 한 장(.md). Claude 가 읽고 이어서 일합니다.
판정 근거\\      요청 파일마다 근거 한 장(.md). 무엇을 보고 그렇게 판정했는지 — 근거 글 · 붙은 선례와 지시 · 모델마다의 답.
기록 일지\\      묶음(판)마다 일지 한 장(.md). 작가의 물음 · 판단 노트 · 그 묶음의 판정 기록 · 작가가 답할 것.
방식 견주기\\    Jev만 · 맞대기 · 이 PC 모델 먼저를 같은 서류로 견준 표(.md).
학습자료\\       작가가 확인한 판정에서 만든 자료 (이 PC 에만 있음)
                  학습자료_JEV.json     부서별 선례 · 작가 지시 · 기준 제안 — Jev 에 붙여 보내는 근거
                  학습자료_요약.md      Claude 가 다음 검증 요청을 쓸 때 읽는 요약
                  학습자료_NIMBLE.jsonl Nimble 을 따로 맞출 때 쓰는 문제-정답 묶음
부서 구성.json   이 프로젝트의 부서와 기준 (공통 부서 · 탭마다의 부서). 화면에서 고치면 여기에 적힙니다. 대화방(Claude)은 이 파일을 직접 고치지 않고,
                  「통합관제 요청」에 부서와 탭 요청서를 넣습니다. 통합관제가 작가와 의논해 반영합니다.
부서 구성 이전\\ 부서 구성이 밖에서 바뀔 때마다 그 앞의 구성을 남겨 둡니다.
자리 구성.json   이 프로젝트의 탭(대화방)입니다. 작가가 화면의 「탭 관리」에서 고치거나, 통합관제가 명령으로 바꿉니다. 대화방은 고치지 않습니다.
전달함\\        탭 사이에 오가는 문서. 「보낼 것」에 새 전달 · 답을 넣으면 작가공방이 받는 탭의 폴더로 옮겨 적습니다 (다른 프로젝트의 탭으로도 갑니다).
                  탭마다 온 것은 「통합관제 안내\\_먼저 읽기.md」의 표에 보입니다. 쓰는 법은 인수인계문서의 06번 문서.
통합관제 안내\\  통합관제에서 온 것. 작업을 시작할 때 이 폴더의 「_먼저 읽기.md」부터 읽습니다.
                  인수인계문서\\ (쓰는 법 문서) · 안내문\\ · 공지\\ · 요청 답\\ (이 프로젝트가 보낸 요청의 답)
_스크린샷\\     작가가 답에 붙인 그림 (v2.6.4). 화면의 「작가의 말」 · 「덧붙일 말」에 붙이고 확인을 누르면 여기에 남습니다.
                  <요청 파일 이름>\\<서류 제목>-1.png · -2.png … 판정 결과의 「작가가 붙인 그림」 줄에 그 길이 적힙니다. 대화방은 읽기만 합니다.
아이디어\\      작가가 서류에 답하며 「아이디어」 칸에 따로 적어 둔 것 (v2.7.1.10). 아이디어 모음.md — 새것부터 · 어느 서류에서 · 글.
                  그 장면의 결과가 아니라 떠오른 생각입니다. 판정 결과 · MCP 결과에도 「아이디어」로 따로 나옵니다. 검증 요청으로 올릴지는 그 탭이 정합니다.
말하기\\        작가가 화면의 「말하기」에서 탭(팀원)에게 직접 쓴 글과 그 탭의 답 (v2.7.5). <탭 id>\\말하기.md 를 읽습니다 — 읽는 법 · 답하는 법이 그 머리에 있습니다.
                  <탭 id>\\그림\\ 은 작가가 붙인 그림, <탭 id>\\답 보낼 것\\ 은 대화방이 답을 .md 로 넣는 곳입니다. 판정을 거치지 않는 작가의 말 그대로입니다.
통합관제 요청\\  이 프로젝트의 대화방이 통합관제에 보내는 것 (.md · .json). 작가공방에 고칠 것 · 부서와 탭 요청서.
                  작가공방이 몇 초 안에 바탕화면 _작가공방\\09_피드백 으로 옮겨 적고, 보낸 파일은 「_보냄」으로 옮겨 둡니다.
질문흐름.json    부서와 판정 기준 · 판정 방식(Jev만 / 이 PC 모델만 / 둘 같이) — 이 프로젝트에만 적용
결정기록.json    판정 기록과 작가 평가
project.json     폴더 역할 지도

판정은 결정이 아닙니다. 승인 · 미승인을 정하는 것은 작가입니다. 아무것도 지우지 않습니다 (말하기에서 작가가 붙였다가 뺀 그림만 지웁니다).
'''


class HubError(Exception):
    def __init__(self, code, msg, kind=''):
        Exception.__init__(self, msg)
        self.code = code
        self.msg = msg
        self.kind = kind


def now():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def norm_path(p):
    p = str(p or '').strip().strip('"').strip("'").strip()
    if not p:
        raise HubError(400, '폴더 경로가 비어 있습니다')
    return os.path.abspath(os.path.expanduser(p))


def inside(root, p):
    r, q = os.path.normcase(os.path.realpath(root)), os.path.normcase(os.path.realpath(p))
    return q == r or q.startswith(r + os.sep)


ALLOW_FILE = os.environ.get('GONGBANG_ALLOW_FILE') or os.path.join(HOME, '_건드릴 수 있는 폴더.txt')
ALLOW_OPEN = bool(os.environ.get('GONGBANG_TEST_TOKEN')) and os.environ.get('GONGBANG_ALLOW_ALL') == '1'


def _real(p):
    return os.path.normcase(os.path.realpath(p))


def _fold(s):
    ""
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', str(s))).strip().casefold()


def find_dir(path):
    ""
    path = os.path.abspath(path)
    if os.path.isdir(path):
        return path
    parts, cur = [], path
    while not os.path.isdir(cur):
        up = os.path.dirname(cur)
        if not up or up == cur:
            return None
        parts.insert(0, os.path.basename(cur))
        cur = up
    for name in parts:
        hit = None
        try:
            with os.scandir(cur) as it:
                for e in it:
                    if _fold(e.name) == _fold(name) and e.is_dir():
                        hit = e.name
                        break
        except OSError:
            return None
        if not hit:
            return None
        cur = os.path.join(cur, hit)
    return cur


DESK_NAMES = ('desktop', '바탕화면')


def _segs(p):
    return [x for x in re.split(r'[\\/]+', str(p or '')) if x not in ('', '.')]


def _desk(name):
    f = _fold(name).replace(' ', '')
    return f in DESK_NAMES or f == _fold(os.path.basename(BASE)).replace(' ', '')


def rel_under(p, base):
    ""
    a, b = _segs(p), _segs(base)
    if not b or len(a) < len(b) or [_fold(x) for x in a[:len(b)]] != [_fold(x) for x in b]:
        return None
    return a[len(b):]


def same_path(a, b):
    return [_fold(x) for x in _segs(a)] == [_fold(x) for x in _segs(b)]


def moved_path(p, olds=None):
    ""
    for ob in (MOVED_FROM if olds is None else olds):
        rest = rel_under(p, ob)
        if rest is not None:
            return find_dir(os.path.join(BASE, *rest)) if rest else BASE
    return None


def desk_path(p):
    ""
    a = _segs(p)
    for i in range(len(a) - 1, -1, -1):
        if _desk(a[i]):
            rest = a[i + 1:]
            return find_dir(os.path.join(BASE, *rest)) if rest else BASE
    return None


def rel_line(t):
    ""
    s = str(t or '').strip().replace('\\', '/')
    m = re.match(r'^(%userprofile%|%homepath%|~)(/+|$)', s, re.I)
    if m:
        segs = _segs(s[m.end():])
        if segs and _desk(segs[0]):
            return os.path.join(BASE, *segs[1:])
        return os.path.join(os.path.expanduser('~'), *segs)
    if '/' not in s:
        return os.path.join(BASE, s) if s and os.path.isdir(os.path.join(BASE, s)) else None
    segs = [x for x in s.split('/') if x not in ('', '.')]
    ups = 0
    while segs and segs[0] == '..':
        ups, segs = ups + 1, segs[1:]
    if segs and _desk(segs[0]):
        return os.path.join(BASE, *segs[1:])
    return os.path.normpath(os.path.join(BASE, *((['..'] * ups) + segs)))


class Allow:
    ""

    def __init__(self, path):
        self.path = path
        self.lock = threading.RLock()
        self.mark, self.rows, self.checked = None, [], 0.0

    def load(self, force=False):
        try:
            st = os.stat(self.path)
            mark = '%d|%d|%s' % (st.st_mtime_ns, st.st_size, '|'.join(MOVED_FROM))
        except OSError:
            mark = 'none'
        with self.lock:
            if not force and mark == self.mark and time.time() - self.checked < 20:
                return False
            rows = []
            if mark != 'none':
                try:
                    with _open(self.path, 'rb') as f:
                        raw = f.read()
                    text = raw.decode('utf-8-sig', 'replace') if raw[:3] == b'\xef\xbb\xbf' or not _looks_cp949(raw) else raw.decode('cp949', 'replace')
                except OSError:
                    text = ''
                seen = set()
                for line in text.splitlines():
                    t = line.strip().strip('`').strip('"').strip("'").strip()
                    t = re.sub(r'^[-*·]\s+', '', t)
                    if not t or t.startswith('#'):
                        continue
                    how = ''
                    if re.match(r'^[A-Za-z]:[\\/]', t) or t.startswith(('/', '\\\\')):
                        found = moved_path(t) if MOVED_FROM else None
                        if found:
                            how = 'moved'
                        else:
                            found = find_dir(t)
                            if not found:
                                found = desk_path(t)
                                how = 'moved' if found else ''
                    else:
                        cand = rel_line(t)
                        if cand is None:
                            continue
                        found, how = find_dir(cand), 'rel'
                    key = _real(found) if found else _fold(t)
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append({'text': t, 'path': found, 'real': _real(found) if found else '', 'how': how})
            before = [(r['text'], r['real']) for r in self.rows]
            self.rows, self.mark, self.checked = rows, mark, time.time()
            return before != [(r['text'], r['real']) for r in rows]

    def roots(self):
        ""
        home = _real(HOME)
        with self.lock:
            return [(r['real'], r['path']) for r in self.rows if r['real'] and r['real'] != home]

    def ok(self, p):
        if ALLOW_OPEN:
            return True
        q, home = _real(p), _real(HOME)
        if q == home or q.startswith(home + os.sep):
            return True
        for r, _ in self.roots():
            if q == r or q.startswith(r + os.sep):
                return True
        return False

    def check(self, path, reg=None):
        ""
        p = str(path or '').strip().strip('"').rstrip('\\/')
        if not p:
            raise HubError(400, '폴더의 길을 적어 주세요')
        if not os.path.isabs(p):
            p = os.path.join(BASE, p)
        p = os.path.normpath(p)
        self.load(True)
        real = _real(p)
        with self.lock:
            listed = ALLOW_OPEN or any(r['real'] == real for r in self.rows)
        hit = next((x for x in (reg.projects if reg else []) if _real(x['path']) == real), None)
        line = os.path.relpath(p, BASE) if inside(BASE, p) else p
        return {'path': p, 'line': line, 'listed': bool(listed), 'exists': os.path.isdir(p), 'looks': '작가공방' in os.path.basename(p),
                'file': os.path.basename(HOME) + '\\' + os.path.basename(self.path), 'pid': hit['id'] if hit else '', 'name': (hit.get('label') or hit['name']) if hit else ''}

    def info(self, reg=None):
        with self.lock:
            rows = [dict(r) for r in self.rows]
        have = {}
        for x in (reg.projects if reg else []):
            have[_real(x['path'])] = x
        home = _real(HOME)
        out = []
        merged_of = getattr(self, 'merged_of', None)
        for r in rows:
            x = have.get(r['real']) if r['real'] else None
            out.append({'text': r['text'], 'found': bool(r['path']), 'home': r['real'] == home, 'pid': x['id'] if x else '', 'name': x['name'] if x else '', 'label': (x.get('label') or '') if x else '',
                        'path': r['path'] or '', 'how': r.get('how') or '',
                        'merged': (merged_of(r['text'], r['path'] or '') if merged_of and not x and r['real'] != home else None)})
        blocked = [{'name': b.get('name') or '', 'path': b.get('path') or ''} for b in (reg.blocked if reg else [])]
        sig = hashlib.sha1(json.dumps([out, blocked, [[x['id'], x.get('label') or ''] for x in (reg.projects if reg else [])]], ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:12]
        return {'active': not ALLOW_OPEN, 'file': os.path.basename(self.path), 'exists': self.mark not in (None, 'none'), 'rows': out, 'blocked': blocked, 'sig': sig}


def _looks_cp949(raw):
    try:
        raw.decode('utf-8')
        return False
    except UnicodeDecodeError:
        return True


ALLOW = Allow(ALLOW_FILE)


class Outside(HubError, PermissionError):
    ""

    def __init__(self, p):
        HubError.__init__(self, 403, '건드릴 수 있는 폴더 목록 밖이라 쓰지 않았습니다: ' + str(p), 'outside')


def guard(p):
    if not ALLOW.ok(p):
        raise Outside(p)
    return p


_open, _makedirs, _replace, _copyfile = open, os.makedirs, os.replace, shutil.copyfile


def open(p, mode='r', *a, **k):
    if isinstance(mode, str) and any(c in mode for c in 'wax+'):
        guard(p)
    return _open(p, mode, *a, **k)


def g_makedirs(p, *a, **k):
    guard(p)
    return _makedirs(p, *a, **k)


def g_replace(a, b):
    guard(a)
    guard(b)
    return _replace(a, b)


def g_copyfile(a, b, *x, **k):
    guard(b)
    return _copyfile(a, b, *x, **k)


def g_remove(p):
    ""
    guard(p)
    return os.remove(p)


def read_text(p):
    with open(p, 'rb') as f:
        b = f.read()
    for enc in ('utf-8-sig', 'cp949'):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode('utf-8', 'replace')


def replace_retry(a, b, tries=6):
    ""
    for i in range(tries):
        try:
            return g_replace(a, b)
        except Outside:
            raise
        except PermissionError:
            if i == tries - 1:
                raise
            time.sleep(0.25 * (i + 1))


def write_atomic(p, text):
    g_makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(redact(text))
    replace_retry(tmp, p)


def mark_running(reg_path, port, started, on=True):
    ""
    try:
        d = {'format': 'gongbang-running', 'version': VERSION, 'on': bool(on), 'port': port, 'program': HERE, 'bat': BAT_NAME, 'started': started, 'beat': now()}
        if not on:
            d['stopped'] = now()
        write_atomic(os.path.join(os.path.dirname(reg_path), RUN_MARK), json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    except Exception:
        pass


class RawOut:
    ""
    def __init__(self, data, ctype):
        self.data, self.ctype = data, ctype


def shot_ext(data):
    ""
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return '.png'
    if data[:3] == b'\xff\xd8\xff':
        return '.jpg'
    if data[:6] in (b'GIF87a', b'GIF89a'):
        return '.gif'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return '.webp'
    return ''


def shot_word(s, n):
    ""
    s = unicodedata.normalize('NFC', str(s or ''))
    s = re.sub(r'\s+', ' ', re.sub(r'[\\/:*?"<>|\x00-\x1f]', ' ', s)).strip(' .')
    return s[:n].strip(' .')


def load_json(p, default):
    try:
        with open(p, 'r', encoding='utf-8-sig') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def clean_asks(raw):
    ""
    out = []
    for i, a in enumerate(raw if isinstance(raw, list) else []):
        if not isinstance(a, dict):
            continue
        said = a.get('said') or a.get('text')
        if not isinstance(said, str) or not said.strip():
            continue
        aid = a.get('id')
        out.append({'id': str(aid) if aid not in (None, '') else 'a%d' % (i + 1), 'said': said.strip()[:8000],
                    'when': str(a.get('when') or '')[:40], 'note': str(a.get('note') or '').strip()[:8000]})
    return out


ROBOT_OK = set("""AI OK PC UI UX API APP OS USB PDF PNG JPG JPEG GIF SVG JSON CSV TXT MD HTML CSS JS TS PY SQL DB ID URL URI HTTP HTTPS TV CPU GPU RAM SSD HDD
LLM GPT ADB APK SDK IDE GUI CLI EXE DLL BAT ZIP VPN LAN WIFI QR AM PM FAQ KPI UTF BOM LF CRLF RAG NFC XP RPG HUD NPC FPS DLC PVP PVE CEO PR KR EN US UK
DPI RGB HEX TTF OTF OCR ARM MP4 MP3 WAV OBJ FBX STL DWG DXF CAD BIM HWP MS KB MB GB TB SNS SMS LTE IP DNS SSH FTP MCP JEV NIMBLE OLLAMA WSL""".split())
ROBOT_RE = [
    ('항목', re.compile(r'항목\s*(?:[A-Za-z]\d{0,2}|\d{1,2}[A-Za-z])(?![A-Za-z0-9])')),
    ('code', re.compile(r'(?<![A-Za-z0-9.\-_/\\#])[A-Z]{1,3}-?\d{1,3}(?![A-Za-z0-9.\-_/\\])')),
    ('snake', re.compile(r'(?<![A-Za-z0-9_./\\-])[a-z]+_[a-z0-9_]+(?![A-Za-z0-9_./\\(-])')),
    ('camel', re.compile(r'(?<![A-Za-z0-9_./\\-])[a-z]+(?:[A-Z][a-z0-9]+)+(?![A-Za-z0-9_./\\(-])')),
    ('caps', re.compile(r'(?<![A-Za-z0-9_./\\-])[A-Z]{2,}(?![A-Za-z0-9_./\\-])')),
]
ROBOT_FN = re.compile(r'(?<![A-Za-z0-9_.])[A-Za-z_][A-Za-z0-9_]*\(\)')
ROBOT_FIELDS = ('title', 'background', 'question', 'proposal', 'if_approve', 'if_reject', 'risk', 'after')
FIELD_KR = {'title': '제목', 'background': '배경', 'question': '질문', 'proposal': '제안', 'if_approve': '승인하면', 'if_reject': '미승인하면', 'risk': '생길 수 있는 문제', 'after': '승인되면 할 일', 'options': '선택지'}


def robot_strip(t):
    ""
    t = re.sub(r'`[^`\n]*`', ' ', str(t or ''))
    t = re.sub(r'\(\)', '()', t)
    t = re.sub(r'\([^()\n]+\)', ' ', t)
    return re.sub(r'（[^（）\n]*）', ' ', t)


def robot_words(text, said=''):
    ""
    t = str(text or '')
    body = robot_strip(t)
    ok = set(ROBOT_OK)
    if said:
        for _, rx in ROBOT_RE:
            ok.update(m.group(0) for m in rx.finditer(str(said)))
        ok.update(m.group(0) for m in ROBOT_FN.finditer(str(said)))
    out = []
    keyish = lambda w: len(w) > 24 or re.match(r'(?i)(gbk|apikey|api_key|sk|key|token|secret|bearer)_', w)
    for name, rx in ROBOT_RE:
        for m in rx.finditer(body):
            w = m.group(0)
            if w not in ok and w not in out and not keyish(w):
                out.append(w)
    for m in ROBOT_FN.finditer(body):
        w = m.group(0)
        if w not in ok and w not in out:
            if w[:-2] in out:
                out.remove(w[:-2])
            out.append(w)
    for line in t.split('\n'):
        l = line.strip()
        if len(re.findall(r'[A-Za-z]', l)) >= 12 and not re.search(r'[가-힣]', l):
            w = '영어만인 줄 「' + l[:30] + '」'
            if w not in out:
                out.append(w)
    return out


def robot_item(it, said=''):
    ""
    out = []
    if not isinstance(it, dict):
        return out
    for k in ROBOT_FIELDS:
        v = it.get(k)
        if k == 'if_approve' and not v:
            v = it.get('if_approved')
        if k == 'if_reject' and not v:
            v = it.get('if_rejected')
        w = robot_words(v, said) if isinstance(v, str) else []
        if w:
            out.append((k, w))
    ow = []
    for o in (it.get('options') if isinstance(it.get('options'), list) else []):
        txt = o if isinstance(o, str) else ((o.get('text') or o.get('what') or '') if isinstance(o, dict) else '')
        for w in robot_words(txt, said):
            if w not in ow:
                ow.append(w)
    if ow:
        out.append(('options', ow))
    return out


def good_items(data):
    items = data.get('items') if isinstance(data, dict) else (data if isinstance(data, list) else None)
    if not isinstance(items, list):
        return None
    return [x for x in items if isinstance(x, dict) and (x.get('question') or x.get('title'))]


def norm_kind(v):
    ""
    t = re.sub(r'\s+', '', unicodedata.normalize('NFC', str(v or ''))).lower()
    if not t:
        return ''
    if '이해확인' in t or t in ('understand', 'understanding', 'comprehension'):
        return KIND_UNDERSTAND
    return re.sub(r'\s+', ' ', str(v)).strip()[:20]


def item_key(name, it, i):
    iid = it.get('id')
    return name + '#' + (str(iid) if iid not in (None, '') else 'n%d' % (i + 1))


PENDING_CACHE = {}
AGENDA_CACHE = {}


_TIME_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?\s*(Z|[+-]\d{2}:?\d{2})?$')


def local_time(v):
    ""
    m = _TIME_RE.match(str(v or '').strip())
    if not m:
        return None
    try:
        d = datetime.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6) or 0))
        z = m.group(7)
        if not z:
            return d
        if z != 'Z':
            digits = z[1:].replace(':', '')
            off = datetime.timedelta(hours=int(digits[:2]), minutes=int(digits[2:4] or 0))
            d = d - off if z[0] == '+' else d + off
        return datetime.datetime.fromtimestamp(calendar.timegm(d.timetuple()))
    except (ValueError, OverflowError, OSError):
        return None


def seat_norm(s):
    ""
    return re.sub(r'\s+', ' ', re.sub('["\'\u201c\u201d\u2018\u2019]', '', str(s if s is not None else ''))).strip()[:60]


def seat_no(s):
    m = re.search(r'\[\s*#\s*(\d+)\s*\]', str(s or ''))
    return str(int(m.group(1))) if m else ''


LICENSE_PREFIX = '작가공방 이용허가서'
LICENSE_SKIP = '_허가서 채움.json'
LICENSE_DEPT_MAX = 36
LICENSE_MARK = '<!-- 작가공방 이용허가서 양식 v1 — 이 줄은 지우지 않습니다 -->'
LICENSE_MARK_RE = re.compile(r'작가공방 이용허가서 양식 v1')
LICENSE_FORM_MD = '_허가서 양식.md'
HELLO_DIR = '연결 확인'
HELLO_MAX = 200
TODO_FILE = '_허가 뒤 할 일.json'


def _md_cells(line):
    t = line.strip()
    if not t.startswith('|'):
        return None
    t = t[1:-1] if t.endswith('|') and len(t) > 1 else t[1:]
    return [c.strip() for c in re.split(r'(?<!\\)\|', t)]


def _md_plain(t):
    t = re.sub(r'`([^`]*)`', r'\1', str(t or '')).replace('\\|', '|').replace('**', '').replace('__', '')
    t = re.sub(r'<br\s*/?>', ' · ', t, flags=re.I)
    return re.sub(r'\s+', ' ', t).strip()


def md_tables(text):
    ""
    lines, out, i = str(text or '').replace('\r', '').split('\n'), [], 0
    while i < len(lines) - 1:
        h, sep = _md_cells(lines[i]), _md_cells(lines[i + 1])
        if h and sep and len(h) >= 2 and all(re.match(r'^:?-{2,}:?$', c.replace(' ', '')) for c in sep if c):
            rows, j = [], i + 2
            while j < len(lines):
                r = _md_cells(lines[j])
                if r is None:
                    break
                rows.append([_md_plain(c) for c in r])
                j += 1
            out.append(([_md_plain(c) for c in h], rows))
            i = j
        else:
            i += 1
    return out


def _lic_col(head, *pats):
    for i, h in enumerate(head):
        if any(re.search(p, h, re.I) for p in pats):
            return i
    return -1


def _lic_cell(row, i):
    v = row[i] if 0 <= i < len(row) else ''
    return '' if re.match(r'^[-—–·]?$|^(없음|없다|해당 ?없음|n/?a)$|^[(（][^()（）]{0,12}[)）]$', v, re.I) else v


def _lic_unfilled(name):
    ""
    return bool(re.search(r'[(（]\s*(이름|맡은 일|본부|부서|\s*)\s*[)）]', str(name or '')))


def _lic_ai(v):
    t = str(v or '').lower()
    if not t:
        return ''
    for o in ai_list():
        if not o['builtin']:
            base = re.sub(r'\s*·\s*(대화창|pc.*)$', '', o['name'].lower()).strip()
            if base and base in t:
                return o['id']
    if 'claude' in t or '클로드' in t:
        return 'claude'
    if 'grok' in t or '그록' in t:
        return 'grok'
    if 'gemini' in t or '제미나이' in t or '제미니' in t:
        return 'gemini'
    return 'other'


def _lic_run(v):
    t = str(v or '').lower()
    if re.search(r'대화창|웹|앱|web|브라우저|채팅', t):
        return 'web'
    if re.search(r'pc|명령창|cli|폴더|터미널|컴퓨터', t):
        return 'pc'
    return ''


def license_parse(text):
    ""
    one = lambda v, n: re.sub(r'\s+', ' ', str(v or '')).strip()[:n]
    seats, groups, depts, seen = [], [], [], {'s': set(), 'g': set(), 'd': set()}
    for head, rows in md_tables(text):
        if not head:
            continue
        h0 = head[0]
        c_role = _lic_col(head, r'맡은 ?일|하는 ?일|역할')
        if re.match(r'^(팀원|탭|방)', h0) and c_role > 0:
            c_grp, c_ai, c_run, c_main = _lic_col(head, r'^본부'), _lic_col(head, r'^ai\b|어떤 ?ai|^모델'), _lic_col(head, r'도는 ?곳|어디서'), _lic_col(head, r'^메인')
            for r in rows:
                raw = r[0] if r else ''
                if _lic_unfilled(raw):
                    continue
                main = bool(re.search(r'[(（]\s*메인\s*[)）]', raw))
                name = one(re.sub(r'\s*[(（]\s*메인\s*[)）]\s*', ' ', raw), 60).strip(' -—')
                if not name or re.search(r'[|<>\\"]', name):
                    continue
                k = seat_norm(name)
                if k in seen['s']:
                    continue
                seen['s'].add(k)
                m = _lic_cell(r, c_main)
                if m and not re.match(r'^(아니오|아니|x|×|no)$', m, re.I):
                    main = True
                ai, run = _lic_ai(_lic_cell(r, c_ai)), _lic_run(_lic_cell(r, c_run))
                if ai.startswith('x'):
                    run = next((o['run'] for o in ai_list() if o['id'] == ai), run)
                o = {'name': name, 'role': one(_lic_cell(r, c_role), 40)}
                g = one(_lic_cell(r, c_grp), 24)
                if g:
                    o['group'] = g
                if ai:
                    o['ai'] = ai
                if run:
                    o['run'] = run
                if main:
                    o['main'] = True
                seats.append(o)
        elif re.match(r'^본부', h0) and len(head) >= 2:
            c_cl, c_fd = _lic_col(head, r'claude|클로드|프로젝트'), _lic_col(head, r'보는 ?폴더|폴더')
            for r in rows:
                name = one(re.sub(r'\s*본부$', '', _lic_cell(r, 0)), 20)
                if not name or _lic_unfilled(name) or re.search(r'[\[\]:|<>"\\/]', name) or name in seen['g']:
                    continue
                seen['g'].add(name)
                groups.append({'name': name, 'claude': one(_lic_cell(r, c_cl), 40), 'role': one(_lic_cell(r, c_role), 120), 'folders': one(_lic_cell(r, c_fd), 400).replace(' · ', '\n')})
        elif re.match(r'^부서', h0) and _lic_col(head, r'기준') > 0:
            c_sc, c_ru, c_at, c_ask = _lic_col(head, r'보는 ?것|무엇을 ?보|범위'), _lic_col(head, r'기준'), _lic_col(head, r'붙는 ?곳|소속'), _lic_col(head, r'항상|작가에게')
            for r in rows:
                name = one(_lic_cell(r, 0), 20)
                if _lic_unfilled(name):
                    continue
                at = one(_lic_cell(r, c_at), 60)
                at = '' if re.match(r'^공통', at) else at
                key = (at, name)
                if not name or key in seen['d']:
                    continue
                seen['d'].add(key)
                ask = _lic_cell(r, c_ask)
                depts.append({'name': name, 'at': at, 'scope_kr': one(_lic_cell(r, c_sc), 600), 'rule_kr': one(_lic_cell(r, c_ru), 2000),
                              'ask': bool(ask) and not re.match(r'^(아니오|아니|x|×|no)$', ask, re.I)})
    for o in seats:
        g = o.get('group')
        if g and g not in seen['g'] and re.sub(r'\s*본부$', '', g) in seen['g']:
            o['group'] = re.sub(r'\s*본부$', '', g)
    for o in seats:
        g = o.get('group')
        if g and g not in seen['g']:
            if re.search(r'[\[\]:|<>"\\/]', g) or len(g) > 20:
                o.pop('group')
                continue
            seen['g'].add(g)
            groups.append({'name': g, 'claude': '', 'role': '', 'folders': ''})
    for d in depts:
        if d['at'] and d['at'] not in seen['g'] and re.sub(r'\s*본부$', '', d['at']) in seen['g']:
            d['at'] = re.sub(r'\s*본부$', '', d['at'])
    instr, lines, on = {}, str(text or '').replace('\r', '').split('\n'), False
    sec = []
    for ln in lines:
        if re.match(r'^#{1,4}\s', ln):
            on = bool(re.search(r'지킬 ?것', ln))
            continue
        if on:
            sec.append(ln)
    if sec:
        found = instr_parse('\n'.join(sec))
        for n in (2, 4, 5):
            v = str(found.get(n) or '').strip()
            if v and not re.match(r'^[(（]\s*[)）]$', v):
                instr[str(n)] = v
    return {'seats': seats[:SEAT_MAX], 'groups': groups[:GROUP_MAX], 'depts': depts[:LICENSE_DEPT_MAX], 'instr': instr}


def lic_match(seats, s):
    ""
    t = seat_norm(s.get('name'))
    for x in seats:
        if seat_norm(x.get('name')) == t or any(seat_norm(w) == t for w in x.get('was') or []):
            return x
    nick = seat_nick_of(s.get('name'))
    if nick:
        for x in seats:
            if seat_norm(x.get('nick') or seat_nick_of(x.get('name'))) == seat_norm(nick):
                return x
    return None


def seat_nick_of(name):
    ""
    t = re.sub(r'^\s*\[\s*#\s*\d+\s*\]\s*', '', str(name or ''))
    return re.split(r'\s*[:：]\s*', t, 1)[0].strip()[:16]


def seat_find(seats, name):
    ""
    t = seat_norm(name)
    if not t:
        return None
    for x in seats:
        if seat_norm(x.get('name')) == t:
            return x
    for x in seats:
        if any(seat_norm(w) == t for w in x.get('was') or []):
            return x
    n = seat_no(t)
    if n:
        for x in seats:
            if seat_no(x.get('name')) == n:
                return x
    return None


SEAT_LOOKS = (('nick', 16, r'^.{1,16}$'), ('icon', 48, r'^(px:[a-z]{2,12}|em:.{1,8}|img:[^\\/:*?"<>|]{1,30})$'), ('species', 30, r'^[0-9A-Za-z가-힣 _\-]{1,30}$'),
              ('ai', 10, r'^(claude|grok|gemini|other|x[0-9a-f]{6})$'), ('run', 4, r'^(pc|web)$'))
AI_NAME = {'claude': 'Claude', 'grok': '그록', 'gemini': '제미나이', 'other': '기타 AI'}


AI_LIST_PATH = ''
AI_BUILTIN = [('claude|pc', 'Claude'), ('grok|web', '그록 · 대화창'), ('grok|pc', '그록 · PC (폴더를 읽음)'), ('gemini|web', '제미나이 · 대화창'),
              ('gemini|pc', '제미나이 · PC (폴더를 읽음)'), ('other|web', '기타 AI · 대화창'), ('other|pc', '기타 AI · PC (폴더를 읽음)')]
AI_LIST_MAX = 24
_AI_CACHE = {'mt': None, 'items': None}


def ai_list():
    ""
    p = AI_LIST_PATH
    try:
        mt = os.path.getmtime(p) if p else None
    except OSError:
        mt = None
    if _AI_CACHE['items'] is not None and _AI_CACHE['mt'] == mt:
        return _AI_CACHE['items']
    d = load_json(p, {}) if mt else {}
    raw = d.get('items') if isinstance(d, dict) and isinstance(d.get('items'), list) else None
    out = ai_clean(raw) if raw is not None else [{'id': k, 'name': n, 'run': k.split('|')[1], 'builtin': True} for k, n in AI_BUILTIN]
    _AI_CACHE.update(mt=mt, items=out)
    return out


def ai_clean(raw):
    names = dict(AI_BUILTIN)
    out, seen = [], set()
    for x in raw if isinstance(raw, list) else []:
        if not isinstance(x, dict):
            continue
        i, nm = str(x.get('id') or '').strip(), re.sub(r'\s+', ' ', str(x.get('name') or '')).replace('|', '/').strip()[:24]
        if i in names:
            o = {'id': i, 'name': nm or names[i], 'run': i.split('|')[1], 'builtin': True}
        elif re.match(r'^x[0-9a-f]{6}$', i) and nm:
            o = {'id': i, 'name': nm, 'run': 'web' if x.get('run') == 'web' else 'pc', 'builtin': False}
        else:
            continue
        if i in seen:
            continue
        seen.add(i)
        out.append(o)
    if 'claude|pc' not in seen:
        out.insert(0, {'id': 'claude|pc', 'name': names['claude|pc'], 'run': 'pc', 'builtin': True})
    return out[:AI_LIST_MAX]


def ai_list_save(raw, by='작가 (화면)'):
    if not isinstance(raw, list):
        raise HubError(400, 'AI 목록의 모양이 다릅니다')
    items = []
    for x in raw:
        if not isinstance(x, dict):
            continue
        x = dict(x)
        if not str(x.get('id') or '').strip():
            x['id'] = 'x' + secrets.token_hex(3)
        if not re.sub(r'\s+', '', str(x.get('name') or '')) and not str(x['id']).count('|'):
            raise HubError(400, '이름이 빈 줄이 있습니다')
        items.append(x)
    clean = ai_clean(items)
    if len(items) > AI_LIST_MAX:
        raise HubError(400, 'AI 목록은 %d줄까지입니다' % AI_LIST_MAX)
    if not AI_LIST_PATH:
        raise HubError(500, 'AI 목록 파일의 자리를 모릅니다')
    write_atomic(AI_LIST_PATH, json.dumps({'format': 'gongbang-ai-list', 'version': 1, 'updated': now(), 'updated_by': by,
        'how': '팀원을 맡는 AI 의 보기 이름 목록입니다 — 작가가 「프로젝트 관리 → 4 팀원 · 본부 → AI 목록」에서 고칩니다. 이름은 보기용이고, run(pc = 이 PC 에서 폴더를 읽음 · web = 대화창)이 「한 줄 복사」의 내용을 가릅니다. 모든 프로젝트가 함께 씁니다.',
        'items': [{k: o[k] for k in ('id', 'name', 'run')} for o in clean]}, ensure_ascii=False, indent=2) + '\n')
    _AI_CACHE['items'] = None
    return {'items': ai_list()}


def seat_run(x):
    ""
    ai = (x or {}).get('ai') or 'claude'
    if re.match(r'^x[0-9a-f]{6}$', ai):
        hit = next((o for o in ai_list() if o['id'] == ai), None)
        return hit['run'] if hit else ((x or {}).get('run') or 'web')
    return (x or {}).get('run') or ('pc' if ai == 'claude' else 'web')


def seat_ai(x):
    ""
    ai = (x or {}).get('ai') or 'claude'
    run = seat_run(x)
    key = ai if re.match(r'^x[0-9a-f]{6}$', ai) else ai + '|' + run
    hit = next((o for o in ai_list() if o['id'] == key), None)
    if hit:
        return hit['name']
    return AI_NAME.get(ai, '기타 AI') + (' · 대화창' if run == 'web' else (' · PC' if ai != 'claude' else ''))


GROUP_FOLD_MAX = 800


GROUP_MAX = 12
GROUP_OFF_MAX = 20


def _gone(x):
    one = lambda v, n: re.sub(r'\s+', ' ', str(v or '')).strip()[:n]
    return {'name': one(x.get('name'), 20), 'claude': one(x.get('claude'), 80), 'role': one(x.get('role'), 200),
            'folders': '\n'.join(one(l, 200) for l in str(x.get('folders') or '').splitlines() if one(l, 200))[:GROUP_FOLD_MAX]}


def clean_groups(raw, seats):
    ""
    one = lambda v, n: re.sub(r'\s+', ' ', str(v or '')).strip()[:n]
    out, seen = [], set()
    for x in raw if isinstance(raw, list) else []:
        g = _gone(x) if isinstance(x, dict) else None
        if g and g['name'] and g['name'] not in seen:
            seen.add(g['name'])
            out.append(g)
    for x in seats or []:
        g = one(x.get('group'), 20)
        if g and not x.get('off') and g not in seen:
            seen.add(g)
            out.append({'name': g, 'claude': '', 'role': '', 'folders': ''})
    return out[:GROUP_MAX + 12]


def clean_groups_off(raw):
    ""
    out = []
    for x in raw if isinstance(raw, list) else []:
        if not isinstance(x, dict):
            continue
        g = _gone(x)
        if g['name']:
            g['seats'] = [str(v)[:40] for v in (x.get('seats') if isinstance(x.get('seats'), list) else []) if str(v).strip()][:SEAT_MAX]
            g['at'] = str(x.get('at') or '')[:40]
            out.append(g)
    return out[:GROUP_OFF_MAX]


def clean_seats(raw, prev=None):
    ""
    one = lambda v, n: re.sub(r'\s+', ' ', str(v or '')).strip()[:n]
    prev = [q for q in (prev or []) if isinstance(q, dict)]
    out, seen, ids, taken = [], set(), set(), set()
    for x in raw if isinstance(raw, list) else []:
        if isinstance(x, str):
            x = {'name': x}
        if not isinstance(x, dict):
            continue
        name = one(x.get('name'), 60)
        key = seat_norm(name)
        if not key or key in seen:
            continue
        seen.add(key)
        was = [one(w, 60) for w in (x.get('was') if isinstance(x.get('was'), list) else []) if one(w, 60)]
        sid, old = str(x.get('id') or ''), None
        if re.match(r'^t[0-9a-z]{2,10}$', sid) and sid not in ids:
            old = next((q for q in prev if q.get('id') == sid and id(q) not in taken), None)
        else:
            sid = ''
            cands = [q for q in prev if id(q) not in taken]
            old = seat_find(cands, name)
            for w in was:
                old = old or seat_find(cands, w)
            if old and old.get('id') and old['id'] not in ids:
                sid = old['id']
        if old:
            taken.add(id(old))
            was = ([old['name']] if seat_norm(old.get('name')) != key else []) + was + [w for w in (old.get('was') or []) if isinstance(w, str)]
        if sid:
            ids.add(sid)
        depts = [one(d, 20) for d in (x.get('depts') if isinstance(x.get('depts'), list) else []) if one(d, 20)]
        o = {'id': sid, 'name': name, 'role': one(x.get('role'), 40), 'depts': depts[:12]}
        for k, n, pat in SEAT_LOOKS:
            v = one(x.get(k), n) if k in x else one((old or {}).get(k), n)
            if v and re.match(pat, v):
                o[k] = v
        if one(x.get('group'), 20):
            o['group'] = one(x.get('group'), 20)
        if x.get('main') and not any(s.get('main') for s in out):
            o['main'] = True
        if was:
            o['was'] = was
        if str(x.get('note') or '').strip():
            o['note'] = str(x['note']).strip()[:300]
        if x.get('off'):
            o['off'] = True
        out.append(o)
    out = out[:SEAT_MAX]
    names, n = set(seat_norm(o['name']) for o in out), 1
    for o in out:
        if not o['id']:
            while 't%02d' % n in ids:
                n += 1
            o['id'] = 't%02d' % n
            ids.add(o['id'])
        if o.get('was'):
            keep, had = [], set()
            for w in o['was']:
                k = seat_norm(w)
                if k and k not in names and k not in had:
                    had.add(k)
                    keep.append(w)
            if keep:
                o['was'] = keep[:8]
            else:
                del o['was']
    return out


def memo_status_of(text):
    ""
    t = str(text or '').strip().lower()
    for code, pats in (('done', ('끝', '완료', '반영', 'done')), ('no', ('반려',)), ('hold', ('보류',)), ('new', ('다시', '열어', '열림'))):
        if any(x in t for x in pats):
            return code
    return ''


def rule_weight(row):
    ""
    steps = [st for st in (row.get('steps') or []) if isinstance(st, dict)]
    last = steps[-1] if steps else None
    if not last:
        return 'heavy'
    if last.get('lowWhy') == 'split':
        return 'light'
    if last.get('key') == 'ask_author':
        return 'heavy'
    return 'mid'


def weight_key(row):
    w = row.get('weight')
    if isinstance(w, dict) and w.get('key') in ('heavy', 'mid', 'light'):
        return w['key']
    return rule_weight(row)


def unique_path(d, name):
    ""
    p = os.path.join(d, name)
    if not os.path.exists(p):
        return p
    stem, ext = os.path.splitext(name)
    for i in range(2, 1000):
        p = os.path.join(d, '%s (%d)%s' % (stem, i, ext))
        if not os.path.exists(p):
            return p
    return os.path.join(d, '%s (%s)%s' % (stem, secrets.token_hex(3), ext))


def first_line(text, n=90):
    ""
    for line in str(text or '').splitlines():
        t = line.strip().lstrip('#').strip()
        if t and not t.startswith(('---', '```')):
            return t[:n]
    return ''


def skip_name(n):
    return n.startswith('.') or n.startswith('_') or n.lower() in ('node_modules', '__pycache__', '90_trash')


def guess_role(name):
    low = re.sub(r'[(（\[][^()（）\[\]]*[)）\]]', ' ', name).lower()
    for role, pat in ROLE_RULES:
        if re.search(pat, low):
            return role
    return 'none'


def count_texts(d, depth=0):
    n = 0
    try:
        with os.scandir(d) as it:
            for e in it:
                if skip_name(e.name):
                    continue
                if e.is_dir(follow_symlinks=False):
                    if depth < 6:
                        n += count_texts(e.path, depth + 1)
                elif e.name.lower().endswith(SOURCE_EXT):
                    n += 1
    except OSError:
        pass
    return n


def api_key():
    ""
    return (os.environ.get(KEY_ENV) or '').strip()


def api_key_untidy():
    raw = os.environ.get(KEY_ENV) or ''
    return bool(raw) and raw != raw.strip()


KEY_PATTERNS = [(re.compile(r'apikey_[A-Za-z0-9]{6,}(?:_[A-Za-z0-9]{6,})*'), 'apikey_[가림]'),
                (re.compile(r'(Bearer\s+)(?!\[가림\])[^\s\'"\\,;)]{12,}'), r'\1[가림]'),
                (re.compile(r'gbk_[A-Za-z0-9]{16,}'), 'gbk_[가림]')]


def redact(s):
    ""
    s = str(s)
    raw = os.environ.get(KEY_ENV) or ''
    for k in {raw, raw.strip(), repr(raw)[1:-1], repr(raw.strip())[1:-1]}:
        if k and len(k) >= 8:
            s = s.replace(k, '[가림]')
    for rx, to in KEY_PATTERNS:
        s = rx.sub(to, s)
    return s


def scrub(s):
    return redact(s)


def pid_alive(pid, must_be=None):
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    if IS_WIN:
        try:
            r = subprocess.run(['tasklist', '/FI', 'PID eq %d' % pid, '/FO', 'CSV', '/NH'], capture_output=True, timeout=8, creationflags=NO_WINDOW)
            out = r.stdout.decode('utf-8', 'replace').lower()
            return ('"%d"' % pid) in out and (must_be is None or any(m in out for m in must_be))
        except (OSError, subprocess.SubprocessError):
            return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def open_folder(path):
    hook = os.environ.get('GONGBANG_TEST_HOOK')
    if hook:
        with open(hook, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'kind': 'open', 'path': path}, ensure_ascii=False) + '\n')
        return
    if not IS_WIN:
        raise HubError(400, '이 기능은 윈도우에서만 됩니다')
    os.startfile(path)


def reveal_path(path, select):
    ""
    hook = os.environ.get('GONGBANG_TEST_HOOK')
    if hook:
        with open(hook, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'kind': 'reveal', 'path': path, 'select': bool(select)}, ensure_ascii=False) + '\n')
        return
    if not IS_WIN:
        raise HubError(400, '이 기능은 윈도우에서만 됩니다')
    if '"' in path:
        raise HubError(400, '열 수 없는 길입니다')
    subprocess.Popen(('explorer /select,"%s"' if select else 'explorer "%s"') % path)


def browse_folder():
    preset = os.environ.get('GONGBANG_TEST_BROWSE')
    if preset is not None:
        return preset
    code = ("import sys, tkinter as tk\nfrom tkinter import filedialog\nr = tk.Tk(); r.withdraw(); r.attributes('-topmost', True)\n"
            "p = filedialog.askdirectory(title='작가공방 — 프로젝트 폴더 고르기')\nsys.stdout.buffer.write((p or '').encode('utf-8'))\n")
    if browse_how() == 'ps':
        return browse_folder_ps()
    try:
        r = subprocess.run([sys.executable, '-c', code], capture_output=True, timeout=600)
    except (OSError, subprocess.SubprocessError):
        raise HubError(500, '폴더 고르는 창을 띄우지 못했습니다. 경로를 붙여 넣어 주세요.')
    if r.returncode != 0 and b'tkinter' in (r.stderr or b'') and IS_WIN:
        return browse_folder_ps()
    p = r.stdout.decode('utf-8', 'replace').strip()
    return os.path.normpath(p) if p else ''


def browse_how():
    ""
    if os.environ.get('GONGBANG_TEST_NO_TK') == '1':
        return 'ps'
    try:
        import importlib.util
        return 'tk' if importlib.util.find_spec('tkinter') else 'ps'
    except (ImportError, ValueError):
        return 'ps'


BROWSE_PS = ("Add-Type -AssemblyName System.Windows.Forms; [Console]::OutputEncoding = [Text.Encoding]::UTF8; "
             "$d = New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description = '작가공방 — 프로젝트 폴더 고르기'; $d.ShowNewFolderButton = $true; "
             "$w = New-Object System.Windows.Forms.Form; $w.TopMost = $true; "
             "if ($d.ShowDialog($w) -eq [System.Windows.Forms.DialogResult]::OK) { [Console]::Write($d.SelectedPath) }")


def browse_folder_ps():
    hook = os.environ.get('GONGBANG_TEST_HOOK')
    if hook and not IS_WIN:
        with open(hook, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'kind': 'browse', 'how': 'powershell', 'script': BROWSE_PS}, ensure_ascii=False) + '\n')
        return ''
    if not IS_WIN:
        raise HubError(400, '이 기능은 윈도우에서만 됩니다')
    enc = base64.b64encode(BROWSE_PS.encode('utf-16-le')).decode('ascii')
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-STA', '-ExecutionPolicy', 'Bypass', '-EncodedCommand', enc], capture_output=True, timeout=600,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except (OSError, subprocess.SubprocessError):
        raise HubError(500, '폴더 고르는 창을 띄우지 못했습니다. 경로를 붙여 넣어 주세요.')
    p = r.stdout.decode('utf-8', 'replace').strip().lstrip('\ufeff')
    return os.path.normpath(p) if p else ''


class Jev:
    ""

    def __init__(self):
        self.url, self.source, self.model = self._discover()
        self.last = None

    @staticmethod
    def _discover():
        ""
        url, source = os.environ.get('GONGBANG_JEV_URL'), '시험 설정'
        skill = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'jev')
        models = []
        if os.path.isdir(skill):
            for d, dirs, names in os.walk(skill):
                dirs[:] = [x for x in dirs if not x.startswith('.') and x != '__pycache__']
                for n in sorted(names):
                    if not n.lower().endswith(('.py', '.json')):
                        continue
                    p = os.path.join(d, n)
                    try:
                        if os.path.getsize(p) > 400000:
                            continue
                        t = read_text(p)
                    except OSError:
                        continue
                    if not url:
                        m = re.search(r'https://[A-Za-z0-9.\-]+(?::\d+)?/[A-Za-z0-9_\-./]*systemone', t)
                        if m:
                            url, source = m.group(0), 'jev 스킬(' + n + ')과 같은 주소'
                    models += re.findall(r'jev-\d+(?:\.\d+)+', t)
        if not url:
            url, source = JEV_DEFAULT_URL, '공개 문서의 공식 주소'
        best = max(models, key=lambda v: [int(x) for x in v[4:].split('.')]) if models else None
        return url, source, os.environ.get('GONGBANG_JEV_MODEL') or best or JEV_DEFAULT_MODEL

    def info(self):
        u = urllib.parse.urlsplit(self.url)
        return {'key_present': bool(api_key()), 'key_untidy': api_key_untidy(), 'host': u.netloc, 'source': self.source, 'model': self.model, 'last': self.last}

    def ask(self, state, questions):
        key = api_key()
        if not key:
            raise HubError(400, '키 환경변수(%s)가 관리 프로그램에 보이지 않습니다. 환경변수를 넣은 뒤 「설정 → 작가공방 끄기」로 끄고 %s 를 다시 눌러 주세요.' % (KEY_ENV, LAUNCH_NAME), 'nokey')
        u = urllib.parse.urlsplit(self.url)
        if u.scheme != 'https' and u.hostname not in ('127.0.0.1', 'localhost'):
            raise HubError(500, 'Jev 주소가 안전한 주소(https)가 아닙니다')
        if not isinstance(questions, dict) or not questions:
            raise HubError(400, '물을 질문이 없습니다')
        body = json.dumps({'model': self.model, 'state': state, 'questions': questions}, ensure_ascii=False).encode('utf-8')
        req = urllib.request.Request(self.url, data=body, method='POST', headers={
            'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json', 'Accept': 'application/json', 'User-Agent': 'gongbang/' + VERSION})
        t0, err = time.time(), None
        for attempt in (1, 2):
            try:
                with urllib.request.urlopen(req, timeout=45) as r:
                    data = json.loads(r.read().decode('utf-8'))
                if not isinstance(data, dict) or not isinstance(data.get('answers'), dict):
                    raise HubError(502, 'Jev 의 응답 모양이 다릅니다')
                ms = int((time.time() - t0) * 1000)
                self.last = {'ok': True, 'at': now(), 'ms': ms, 'model': data.get('model') or self.model}
                return {'model': data.get('model') or self.model, 'answers': data['answers'], 'usage': data.get('usage') or {}, 'ms': ms}
            except urllib.error.HTTPError as e:
                detail = ''
                try:
                    detail = e.read().decode('utf-8', 'replace')[:300]
                except OSError:
                    pass
                if e.code in (429, 500, 502, 503, 529) and attempt == 1:
                    time.sleep(1.2)
                    continue
                msg = {401: 'Jev 가 키를 받아 주지 않습니다 (401). 키를 확인해 주세요.', 403: 'Jev 가 이 키로는 쓸 수 없다고 합니다 (403).',
                       404: 'Jev 주소가 맞지 않습니다 (404).', 422: 'Jev 가 질문 모양을 받아 주지 않습니다 (422).',
                       429: 'Jev 가 잠시 쉬라고 합니다 (429). 조금 뒤에 다시 해 주세요.'}.get(e.code, 'Jev 가 오류를 돌려주었습니다 (%d).' % e.code)
                err = HubError(502, scrub(msg + (' ' + detail if detail and e.code in (422, 400) else '')), 'jevkey' if e.code in (401, 403) else 'server')
                break
            except urllib.error.URLError as e:
                err = HubError(502, scrub('Jev 에 닿지 못했습니다. 인터넷 연결을 확인해 주세요. (%s)' % e.reason), 'jevnet')
                break
            except (ValueError, OSError) as e:
                err = HubError(502, scrub('Jev 의 응답을 읽지 못했습니다. (%s)' % e))
                break
        self.last = {'ok': False, 'at': now(), 'error': err.msg if err else '알 수 없는 문제'}
        raise err or HubError(502, 'Jev 가 답하지 않습니다')

    def check(self):
        r = self.ask({'text': 'This is a short connection test.'}, {'ok': {'type': 'noul', 'instructions': 'Is this text a short test message?'}})
        return dict(self.info(), ms=r['ms'], usage=r['usage'])


class Local:
    ""
    WARM_STATE = {'text': 'This is a short warm-up message.'}
    WARM_Q = {'ok': {'type': 'noul', 'instructions': 'Is this text a short test message?'}}

    def __init__(self):
        self.base = (os.environ.get('GONGBANG_OLLAMA_URL') or OLLAMA_DEFAULT).rstrip('/')
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.lock = threading.Lock()
        self.proc = None
        self.starting = False
        self.error = ''
        self.last = None
        self.limits = {}
        self.warm = {}
        self._tags = (0, [])

    def _call(self, method, path, body=None, timeout=3.0):
        data = None if body is None else json.dumps(body, ensure_ascii=False).encode('utf-8')
        req = urllib.request.Request(self.base + path, data=data, method=method, headers={'Content-Type': 'application/json'} if data else {})
        try:
            with self.opener.open(req, timeout=timeout) as r:
                return r.status, r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            try:
                return e.code, e.read().decode('utf-8', 'replace')
            except OSError:
                return e.code, ''
        except (urllib.error.URLError, OSError, ValueError):
            return 0, ''

    def _json(self, path, timeout=2.5):
        code, text = self._call('GET', path, None, timeout)
        if code != 200:
            return None
        try:
            return json.loads(text)
        except ValueError:
            return None

    def up(self):
        v = self._json('/api/version', 1.5)
        return v.get('version') if isinstance(v, dict) and v.get('version') else ''

    def models(self, fresh=False):
        if not fresh and time.time() - self._tags[0] < 20:
            return self._tags[1]
        t = self._json('/api/tags') or {}
        out = [{'name': m.get('name') or m.get('model') or '', 'size': m.get('size') or 0} for m in t.get('models', []) if isinstance(m, dict)]
        out = [m for m in out if m['name']]
        self._tags = (time.time(), out)
        return out

    def resolve(self, want, fresh=False):
        want = str(want or 'nimble').strip()
        ms = self.models(fresh)
        names = [m['name'] for m in ms]
        if want in names:
            return want
        if want + ':latest' in names:
            return want + ':latest'
        if ':' in want:
            return None
        same = sorted((m for m in ms if m['name'].split(':')[0] == want), key=lambda m: m['size'], reverse=True)
        return same[0]['name'] if same else None

    def mine(self):
        return bool(self.proc and self.proc.poll() is None)

    def status(self):
        ver = self.up()
        out = {'up': bool(ver), 'version': ver, 'models': [], 'loaded': [], 'started_by_hub': self.mine(), 'starting': self.starting,
               'can_start': bool(self._cmd()), 'error': self.error, 'last': self.last, 'limits': self.limits, 'warm': self.warm, 'checked_at': now()}
        if ver:
            out['models'] = self.models(True)
            p = self._json('/api/ps') or {}
            out['loaded'] = [{'name': m.get('name') or m.get('model') or '', 'size_vram': m.get('size_vram') or 0, 'size': m.get('size') or 0,
                              'expires_at': m.get('expires_at') or ''} for m in p.get('models', []) if isinstance(m, dict)]
        return out

    @staticmethod
    def _cmd():
        raw = os.environ.get('GONGBANG_OLLAMA_CMD')
        if raw:
            try:
                return json.loads(raw)
            except ValueError:
                return None
        exe = shutil.which('ollama')
        if not exe and IS_WIN:
            for base, sub in ((os.environ.get('LOCALAPPDATA'), ('Programs', 'Ollama', 'ollama.exe')), (os.environ.get('ProgramFiles'), ('Ollama', 'ollama.exe'))):
                if base and os.path.isfile(os.path.join(base, *sub)):
                    exe = os.path.join(base, *sub)
                    break
        return [exe, 'serve'] if exe else None

    def start(self, wait=25):
        with self.lock:
            if self.up():
                self.error = ''
                return
            cmd = self._cmd()
            if not cmd:
                self.error = 'Ollama 를 이 PC 에서 찾지 못했습니다. 설치되어 있는지 확인해 주세요.'
                raise HubError(400, self.error, 'noexe')
            self.starting = True
            try:
                self.proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
                t0 = time.time()
                while time.time() - t0 < wait and not self.up() and self.proc.poll() is None:
                    time.sleep(0.4)
            except OSError as e:
                self.error = scrub('Ollama 를 켜지 못했습니다: %s' % e)
                raise HubError(500, self.error, 'down')
            finally:
                self.starting = False
            if not self.up():
                self.error = 'Ollama 를 켰지만 답하지 않습니다.'
                raise HubError(502, self.error, 'down')
            self.error = ''

    def autostart(self):
        try:
            self.start()
        except HubError:
            pass

    def stop(self):
        ""
        p = self.proc
        if not p or p.poll() is not None:
            self.proc = None
            return False
        try:
            if IS_WIN:
                subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True, timeout=10, creationflags=NO_WINDOW)
            else:
                p.terminate()
            p.wait(8)
        except (OSError, subprocess.SubprocessError):
            pass
        self.proc = None
        self.warm = {}
        return True

    def ask(self, model, state, questions, timeout=300, note=True):
        if not isinstance(questions, dict) or not questions:
            raise HubError(400, '물을 질문이 없습니다')
        if not self.up():
            raise HubError(503, '이 PC 의 Ollama 가 켜져 있지 않습니다.', 'down')
        use = self.resolve(model) or self.resolve(model, True)
        if not use:
            raise HubError(404, '고른 모델(%s)을 이 PC 의 Ollama 에서 찾지 못했습니다.' % model, 'nomodel')
        t0 = time.time()
        code, text = self._call('POST', '/v1/systemone', {'model': use, 'state': state, 'questions': questions}, timeout)
        ms = int((time.time() - t0) * 1000)
        data = None
        try:
            data = json.loads(text) if text else None
        except ValueError:
            data = None
        if code == 200 and isinstance(data, dict) and isinstance(data.get('answers'), dict):
            if note:
                self.last = {'ok': True, 'at': now(), 'ms': ms, 'model': use}
            return {'model': use, 'answers': data['answers'], 'usage': data.get('usage') or {}, 'ms': ms}
        msg = ''
        if isinstance(data, dict):
            e = data.get('error')
            msg = (e.get('message') if isinstance(e, dict) else e) or data.get('message') or ''
        msg = str(msg or text or '')[:300]
        m = re.search(r'has\s+(\d+)\s+tokens\D+\d+\D+?(\d+)', msg)
        if m:
            self.limits[use] = {'tokens': int(m.group(2)), 'exact': True, 'at': now()}
            err = HubError(413, '보낸 글이 %s 가 한 번에 읽는 양을 넘었습니다 (%s토큰 · %s토큰까지).' % (use, m.group(1), m.group(2)), 'toolong')
        elif code == 0:
            err = HubError(503, '이 PC 의 Ollama 가 답하지 않습니다.', 'down')
        elif re.search(r'not found', msg, re.I) and re.search(r'model', msg, re.I):
            err = HubError(404, '모델 %s 을(를) Ollama 에서 찾지 못했습니다.' % use, 'nomodel')
        elif code == 404:
            err = HubError(502, '이 Ollama 에는 판단 기능(/v1/systemone)이 없습니다. 0.35 이상이 필요합니다.', 'old')
        else:
            err = HubError(502, 'Ollama 가 오류를 돌려주었습니다 (%s). %s' % (code, msg), 'server')
        if note:
            self.last = {'ok': False, 'at': now(), 'error': err.msg, 'model': use}
        raise err

    def probe(self, use):
        long_text = '가나다라마바사 아자차카타파하 ' * 1100
        try:
            r = self.ask(use, {'text': long_text}, self.WARM_Q, 120, note=False)
            self.limits[use] = {'tokens': int((r.get('usage') or {}).get('input_tokens') or 0) or 8192, 'exact': False, 'at': now()}
        except HubError:
            pass

    def warm_async(self, model):
        use = self.resolve(model, True) or str(model)
        w = self.warm.get(use)
        if w and w.get('state') == 'loading':
            return use
        self.warm[use] = {'state': 'loading', 'at': now()}

        def run():
            t0 = time.time()
            try:
                if not self.up():
                    self.start()
                self.ask(use, self.WARM_STATE, self.WARM_Q, 300, note=False)
                self.warm[use] = {'state': 'ready', 'at': now(), 'ms': int((time.time() - t0) * 1000)}
                if use not in self.limits:
                    self.probe(use)
            except HubError as e:
                self.warm[use] = {'state': 'failed', 'at': now(), 'error': e.msg}
        threading.Thread(target=run, daemon=True).start()
        return use

    def unload(self, model):
        use = self.resolve(model, True) or str(model)
        code, text = self._call('POST', '/api/generate', {'model': use, 'keep_alive': 0}, 20)
        self.warm.pop(use, None)
        if code != 200:
            raise HubError(502, '모델을 내리지 못했습니다 (%s). 쓰지 않으면 몇 분 뒤 스스로 내려갑니다.' % code, 'server')
        time.sleep(0.5)
        return use


class Mailbox:
    ""

    def __init__(self):
        self.boxes = {}
        self.lock = threading.Lock()

    def status(self, pid):
        b = self.boxes.get(pid)
        if not b or not b['thread'].is_alive():
            return {'on': False, 'since': None, 'runs': b['runs'] if b else 0, 'error': b['error'] if b else ''}
        return {'on': True, 'since': b['since'], 'runs': b['runs'], 'error': b['error']}

    @staticmethod
    def waiting(jev_dir):
        ""
        out = []
        try:
            for e in os.scandir(os.path.join(jev_dir, 'cards', '_inbox')):
                if e.is_file() and not e.name.startswith(('_', '.')) and e.name.lower().endswith(('.md', '.jsonl')):
                    st = e.stat()
                    out.append('%s|%d|%d' % (e.name, st.st_size, int(st.st_mtime * 1000)))
        except OSError:
            pass
        return ';'.join(sorted(out))

    @staticmethod
    def _run(jev_dir, extra):
        runner = os.path.join(jev_dir, '_auto', RUNNER)
        env = dict(os.environ)
        env['PYTHONIOENCODING'] = 'utf-8'
        r = subprocess.run([sys.executable, runner, '--root', jev_dir] + extra, cwd=jev_dir, capture_output=True, timeout=900, env=env, creationflags=NO_WINDOW)
        return r.returncode

    def _loop(self, pid, jev_dir, stop):
        b = self.boxes[pid]
        try:
            self._run(jev_dir, ['--start', '0'])
            seen = self.waiting(jev_dir)
            while not stop.wait(3):
                sig = self.waiting(jev_dir)
                if sig and sig != seen:
                    if stop.wait(1.5):
                        break
                    self._run(jev_dir, [])
                    b['runs'] += 1
                    seen = self.waiting(jev_dir)
                elif not sig:
                    seen = ''
        except (OSError, subprocess.SubprocessError) as e:
            b['error'] = scrub('자동우편함이 멈췄습니다: %s' % e)
        finally:
            try:
                self._run(jev_dir, ['--stop', '작가공방에서 끔'])
            except (OSError, subprocess.SubprocessError):
                pass

    def start(self, pid, jev_dir):
        guard(jev_dir)
        with self.lock:
            if self.status(pid)['on']:
                return
            if not os.path.isfile(os.path.join(jev_dir, '_auto', RUNNER)):
                raise HubError(400, '이 프로젝트의 00_Jev 에 판정 절차(_auto\\%s)가 없습니다' % RUNNER)
            stop = threading.Event()
            t = threading.Thread(target=self._loop, args=(pid, jev_dir, stop), daemon=True)
            self.boxes[pid] = {'thread': t, 'stop': stop, 'since': now(), 'runs': 0, 'error': ''}
            t.start()

    def stop(self, pid, wait=8):
        b = self.boxes.get(pid)
        if b and b['thread'].is_alive():
            b['stop'].set()
            b['thread'].join(wait)

    def stop_all(self):
        for pid in list(self.boxes):
            self.stop(pid, 4)


class Registry:
    def __init__(self, path):
        self.path = path
        self.lock = threading.RLock()
        d = load_json(path, {})
        if not isinstance(d, dict):
            d = {}
        self.projects = [p for p in d.get('projects', []) if isinstance(p, dict) and p.get('path')]
        self.blocked = [p for p in d.get('blocked', []) if isinstance(p, dict) and p.get('path')]
        self.base_was = str(d.get('base') or '')
        self.moved_from = d.get('moved_from') if isinstance(d.get('moved_from'), list) else []
        self.moved = self.relocate()
        for p in self.projects + self.blocked:
            p['id'] = p.get('id_fixed') or self.make_id(p.get('id_path') or p['path'], p.get('win'))
            p.setdefault('name', os.path.basename(p['path'].rstrip('\\/')) or p['path'])
        self.last = d.get('last')
        self.apply_allow()
        if self.moved or not same_path(self.base_was, BASE) or MOVED_FROM != self.moved_from:
            try:
                self.save()
            except OSError:
                pass

    @staticmethod
    def make_id(path, win=None):
        key = os.path.normcase(os.path.abspath(path)) + ('|' + win if win else '')
        return 'p' + hashlib.sha1(key.encode('utf-8')).hexdigest()[:10]

    def relocate(self):
        ""
        olds = [x for x in (self.moved_from or []) if isinstance(x, str) and x and not same_path(x, BASE)]
        if self.base_was and not same_path(self.base_was, BASE) and not any(same_path(x, self.base_was) for x in olds):
            olds.append(self.base_was)
        if not self.base_was:
            hn = _fold(os.path.basename(HOME))
            for p in self.projects + self.blocked:
                a = _segs(p['path'])
                if a and _fold(a[-1]) == hn and _real(p['path']) != _real(HOME):
                    up = re.sub(r'[\\/]+[^\\/]+[\\/]*$', '', str(p['path']))
                    if up and not any(same_path(x, up) for x in olds):
                        olds.append(up)
        MOVED_FROM[:] = olds
        moved = []
        for p in self.projects + self.blocked:
            new = moved_path(p['path'], olds) if olds else None
            if not new and not os.path.isdir(p['path']):
                new = desk_path(p['path'])
            if new and _real(new) != _real(p['path']):
                p.setdefault('id_path', p['path'])
                if p.get('id') and not p.get('id_fixed'):
                    p['id_fixed'] = p['id']
                moved.append({'name': p.get('label') or p.get('name') or '', 'from': p['path'], 'to': new})
                p['path'] = new
        return moved

    def save(self):
        with self.lock:
            d = {'format': 'gongbang-projects', 'version': 1, 'base': BASE, 'last': self.last, 'projects': self.projects}
            if MOVED_FROM:
                d['moved_from'] = list(MOVED_FROM)
            if self.blocked:
                d['blocked'] = self.blocked
            write_atomic(self.path, json.dumps(d, ensure_ascii=False, indent=2))

    def apply_allow(self):
        ""
        if ALLOW_OPEN:
            return False
        ALLOW.load()
        roots = ALLOW.roots()
        rmap, home = dict(roots), _real(HOME)
        changed = False
        with self.lock:
            keep, blocked = [], []
            for p in self.projects + self.blocked:
                was_blocked = any(p is b for b in self.blocked)
                real = _real(p['path'])
                if real == home or real.startswith(home + os.sep):
                    ok = True
                elif p.get('self') and real in rmap:
                    ok = True
                else:
                    dd = p.get('data_dir') if not p.get('self') and not p.get('win') else None
                    hit = rmap.get(_real(os.path.join(p['path'], dd))) if dd else None
                    if not hit and not p.get('self') and not p.get('win'):
                        kids = [a for r, a in roots if _real(os.path.dirname(a)) == real]
                        hit = kids[0] if len(kids) == 1 else None
                    if hit:
                        p.setdefault('id_path', p['path'])
                        p['path'], p['self'] = hit, True
                        p.pop('data_dir', None)
                        p['mailbox_auto'] = False
                        ok, changed = True, True
                    else:
                        ok = False
                if ok:
                    keep.append(p)
                    changed = changed or was_blocked
                else:
                    blocked.append(p)
                    changed = changed or not was_blocked
            self.projects, self.blocked = keep, blocked
            if self.last and not any(q['id'] == self.last for q in keep):
                self.last = keep[0]['id'] if keep else None
            if changed:
                try:
                    self.save()
                except OSError:
                    pass
        return changed

    def get(self, pid):
        for p in self.projects:
            if p['id'] == pid:
                return p
        raise HubError(404, '목록에 없는 프로젝트입니다')

    def add(self, path, win=None):
        ""
        path = norm_path(path)
        if not ALLOW_OPEN:
            path = find_dir(path) or path
            if not os.path.isdir(path):
                raise HubError(400, '그런 폴더가 없습니다: ' + path)
            real, home = _real(path), _real(HOME)
            if real != home:
                if win:
                    raise HubError(400, '창을 더하는 것은 쓰지 않습니다. 프로젝트 하나에 작가공방 폴더 하나입니다.')
                ALLOW.load(force=True)
                roots = ALLOW.roots()
                hit = dict(roots).get(real)
                if not hit:
                    kids = [a for r, a in roots if _real(os.path.dirname(a)) == real]
                    hit = kids[0] if len(kids) == 1 else None
                if not hit:
                    raise HubError(403, '이 폴더는 건드릴 수 있는 폴더 목록에 없습니다. 「' + os.path.basename(ALLOW_FILE) + '」에 작가가 그 프로젝트의 작가공방 폴더를 한 줄 더한 뒤 다시 넣어 주세요.', 'outside')
                self.apply_allow()
                with self.lock:
                    for q in self.projects:
                        if _real(q['path']) == _real(hit):
                            return q
                    base = os.path.basename(hit.rstrip('\\/'))
                    up = os.path.basename(os.path.dirname(hit.rstrip('\\/')).rstrip('\\/'))
                    name = unicodedata.normalize('NFC', up or base)
                    if any(q.get('name') == name for q in self.projects):
                        name += ' · ' + unicodedata.normalize('NFC', base)
                    q = {'id': self.make_id(hit), 'name': name, 'path': hit, 'self': True, 'added': now(), 'mailbox_auto': False}
                    self.projects.append(q)
                    self.save()
                    return q
        if not os.path.isdir(path):
            raise HubError(400, '그런 폴더가 없습니다: ' + path)
        hint = None
        base0, up = os.path.basename(path.rstrip('\\/')), os.path.dirname(path.rstrip('\\/'))
        if ('작가공방' in base0 and not win and up and os.path.isdir(up) and os.path.normcase(up) != os.path.normcase(path)
                and os.path.normcase(os.path.realpath(path)) != os.path.normcase(os.path.realpath(HOME))
                and not os.path.isfile(os.path.join(path, '00_프로그램', 'gongbang_server.py')) and os.path.dirname(up.rstrip('\\/')) not in ('', up)):
            hint, path = base0, up
        win = re.sub(r'[\\/:*?"<>|()\x00-\x1f]', ' ', str(win or '')).strip()[:24].strip() or None
        pid = self.make_id(path, win)
        with self.lock:
            for p in self.projects:
                if p['id'] == pid:
                    return p
            base = os.path.basename(path.rstrip('\\/')) or path
            p = {'id': pid, 'name': base + (' · ' + win if win else ''), 'path': path, 'added': now()}
            if win:
                p['win'] = win
                p['data_dir'] = '_작가공방 (%s)' % win
            elif hint:
                p['data_dir'] = hint
            self.projects.append(p)
            self.save()
            return p

    @staticmethod
    def clean_label(label):
        return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', re.sub(r'[\x00-\x1f]', ' ', str(label or ''))).strip()[:40]).strip()

    def arrange(self, items):
        ""
        if not isinstance(items, list):
            raise HubError(400, '차례를 읽지 못했습니다')
        with self.lock:
            by = {p['id']: p for p in self.projects}
            order, labels = [], {}
            for it in items[:200]:
                if not isinstance(it, dict):
                    continue
                pid = str(it.get('id') or '')
                if pid not in by or pid in order:
                    continue
                order.append(pid)
                if 'label' in it:
                    labels[pid] = self.clean_label(it.get('label'))
            final = {}
            for p in self.projects:
                lb = labels[p['id']] if p['id'] in labels else (p.get('label') or '')
                final[p['id']] = '' if lb == p.get('name') else lb
            for p in self.projects:
                lb = final[p['id']]
                if lb and any(q['id'] != p['id'] and lb in (final[q['id']], q.get('name')) for q in self.projects):
                    raise HubError(400, '같은 이름의 프로젝트가 이미 있습니다: ' + lb)
            self.projects = [by[i] for i in order] + [p for p in self.projects if p['id'] not in order]
            for p in self.projects:
                if final[p['id']]:
                    p['label'] = final[p['id']]
                else:
                    p.pop('label', None)
            self.save()
            return self.projects

    def set_label(self, pid, label):
        ""
        label = self.clean_label(label)
        with self.lock:
            rec = self.get(pid)
            if label and any(p['id'] != pid and label in (p.get('label'), p.get('name')) for p in self.projects):
                raise HubError(400, '같은 이름의 프로젝트가 이미 있습니다: ' + label)
            if label and label != rec.get('name'):
                rec['label'] = label
            else:
                rec.pop('label', None)
            self.save()
            return rec

    def remove(self, pid):
        with self.lock:
            rec = self.get(pid)
            self.projects = [p for p in self.projects if p['id'] != pid]
            if self.last == pid:
                self.last = self.projects[0]['id'] if self.projects else None
            self.save()


class Project:
    def __init__(self, rec, mailbox):
        self.rec = rec
        self.root = rec['path']
        self.mailbox = mailbox

    def exists(self):
        return os.path.isdir(self.root)

    def is_self(self):
        return bool(self.rec.get('self'))

    def shown_root(self):
        return os.path.dirname(self.root.rstrip('\\/')) if self.is_self() else self.root

    OWN_DIRS = None
    LIC_BRIEF = {}

    def tops(self):
        out = []
        if Project.OWN_DIRS is None:
            Project.OWN_DIRS = set([REQUEST_DIR, MEMO_DIR, NEWS_DIR, ASK_DIR, SHOT_DIR, TALK_DIR] + list(SAVE_DIRS.values()))
        try:
            with os.scandir(self.root) as it:
                for e in it:
                    if e.is_dir(follow_symlinks=False) and not e.name.startswith('.'):
                        if self.is_self() and e.name in Project.OWN_DIRS:
                            continue
                        out.append(e.name)
        except OSError:
            pass
        return sorted(out)

    def data_name(self):
        if self.is_self():
            return os.path.basename(self.root.rstrip('\\/')) or self.root
        if self.rec.get('data_dir') and os.path.isdir(os.path.join(self.root, self.rec['data_dir'])):
            return self.rec['data_dir']
        if self.rec.get('win'):
            return self.rec.get('data_dir') or '_작가공방 (%s)' % self.rec['win']
        for n in self.tops():
            if '작가공방' in n and not re.match(r'^_작가공방 \(.+\)$', n):
                return n
        return self.rec.get('data_dir') or '_작가공방'

    def data_dir(self):
        return self.root if self.is_self() else os.path.join(self.root, self.data_name())

    def ensure_data(self):
        d = self.data_dir()
        for sub in (REQUEST_DIR, SAVE_DIRS['result'], SAVE_DIRS['basis'], SAVE_DIRS['learning'], ASK_DIR, os.path.join(MEMO_DIR, MEMO_OUT)):
            g_makedirs(os.path.join(d, sub), exist_ok=True)
        readme = os.path.join(d, '_작가공방 자료 안내.txt')
        try:
            old = read_text(readme).replace('\r\n', '\n')
        except OSError:
            old = None
        if old != DATA_README:
            with open(readme, 'w', encoding='utf-8', newline='\r\n') as f:
                f.write(DATA_README)
        if not self.is_self():
            self.rec['data_dir'] = self.data_name()

    def jev_dir(self):
        cands = [n for n in self.tops() if guess_role(n) == 'jev']
        if '00_Jev' in cands:
            return os.path.join(self.root, '00_Jev')
        return os.path.join(self.root, cands[0]) if cands else None

    def meta(self):
        d = load_json(os.path.join(self.data_dir(), 'project.json'), {})
        return d if isinstance(d, dict) else {}

    def roles(self):
        saved = self.meta().get('roles', {})
        out = {}
        for n in self.tops():
            g = guess_role(n)
            out[n] = g if g in ('jev', 'data') else (saved[n] if saved.get(n) in ROLES else g)
        return out

    def summary(self):
        ok = self.exists()
        return {'id': self.rec['id'], 'name': self.rec['name'], 'label': self.rec.get('label') or '', 'path': self.root, 'exists': ok, 'win': self.rec.get('win') or '',
                'data_dir': self.data_name(), 'has_jev': bool(self.jev_dir()) if ok else False, 'self': self.is_self(), 'writable': ALLOW.ok(self.data_dir())}

    def mb_key(self):
        jd = self.jev_dir()
        return os.path.normcase(os.path.realpath(jd)) if jd else self.rec['id']

    def scan(self):
        if not self.exists():
            raise HubError(404, '프로젝트 폴더를 찾지 못했습니다: ' + self.root)
        roles, saved = self.roles(), self.meta().get('roles', {})
        folders = []
        for n in self.tops():
            p = os.path.join(self.root, n)
            kids = []
            try:
                kids = sorted(e.name for e in os.scandir(p) if e.is_dir(follow_symlinks=False) and not e.name.startswith('.'))[:6]
            except OSError:
                pass
            folders.append({'name': n, 'role': roles[n], 'guess': guess_role(n), 'chosen': n in saved, 'texts': count_texts(p), 'children': kids})
        return {'folders': folders, 'scanned_at': now()}

    def set_roles(self, roles):
        tops = set(self.tops())
        clean = {k: v for k, v in (roles or {}).items() if k in tops and v in ROLES and guess_role(k) not in ('jev', 'data')}
        m = self.meta()
        m.update({'format': 'gongbang-project', 'version': 1, 'name': self.rec['name'], 'roles': clean, 'updated': now()})
        m.setdefault('created', now())
        write_atomic(os.path.join(self.data_dir(), 'project.json'), json.dumps(m, ensure_ascii=False, indent=2))

    def requests_sig(self):
        d, parts = os.path.join(self.data_dir(), REQUEST_DIR), []
        try:
            for e in sorted(os.scandir(d), key=lambda e: e.name):
                if e.is_file() and e.name.lower().endswith('.json') and not skip_name(e.name):
                    st = e.stat()
                    parts.append('%s|%d|%d' % (e.name, st.st_mtime_ns, st.st_size))
        except OSError:
            pass
        return hashlib.sha1('\n'.join(parts).encode('utf-8')).hexdigest()[:12]

    def requests(self):
        d, out, cache = os.path.join(self.data_dir(), REQUEST_DIR), [], {}
        try:
            names = sorted(e.name for e in os.scandir(d) if e.is_file() and e.name.lower().endswith('.json') and not skip_name(e.name))
        except OSError:
            names = []
        for n in names:
            p = os.path.join(d, n)
            mt = os.path.getmtime(p)
            item = {'file': n, 'mtime': datetime.datetime.fromtimestamp(mt).strftime('%Y-%m-%d %H:%M'), 'mts': int(mt)}
            if os.path.getsize(p) > MAX_FILE:
                item['error'] = '파일이 너무 큽니다'
            elif has_mcp_key(p):
                item['error'] = 'MCP 열쇠(gbk_…)가 적혀 있어 받지 않습니다 — 그 줄을 지우고 다시 넣으세요'
            else:
                data = load_json(p, None)
                good = good_items(data)
                if data is None:
                    item['error'] = 'json 으로 읽히지 않는 파일입니다'
                elif good is None:
                    item['error'] = '검증 요청 모양이 아닙니다 (items 목록이 없음)'
                else:
                    self._check_evidence(good, cache)
                    meta = data if isinstance(data, dict) else {}
                    item.update({'title': meta.get('title') or n[:-5], 'created': meta.get('created'), 'by': meta.get('by'),
                                 'batch': str(meta.get('batch') or '').strip()[:60], 'trial': bool(meta.get('trial')),
                                 'seat': re.sub(r'\s+', ' ', str(meta.get('seat') or '')).strip()[:60],
                                 'asks': clean_asks(meta.get('asks')), 'items': good,
                                 'summary': str(meta.get('summary') or '').strip()[:1200]})
                    kd = norm_kind(meta.get('kind'))
                    if kd:
                        item['kind'] = kd
                    if isinstance(meta.get('revised'), dict):
                        rv = meta['revised']
                        item['revised'] = {'memo': str(rv.get('memo') or '')[:24], 'by_tab': str(rv.get('by_tab') or '')[:60], 'of': str(rv.get('of') or '')[:300],
                                           'round': rv.get('round') if isinstance(rv.get('round'), int) else 1}
            out.append(item)
        return {'dir': self.data_name() + '\\' + REQUEST_DIR, 'files': out, 'sig': self.requests_sig()}

    def source_path(self, source):
        rel = str(source or '').replace('\\', '/').strip().lstrip('/')
        cands = [rel, re.sub(r'\s*[(（][^()（）]*[)）]\s*$', '', rel).strip()]
        if self.is_self():
            own = self.data_name() + '/'
            cands += [c[len(own):] for c in list(cands) if _fold(c[:len(own)]) == _fold(own)]
        for cand in cands:
            if not cand or not cand.lower().endswith(SOURCE_EXT):
                continue
            p = os.path.normpath(os.path.join(self.root, cand))
            if inside(self.root, p) and os.path.isfile(p) and os.path.getsize(p) <= MAX_FILE:
                return cand, p
        return None

    def outside_source(self, source):
        ""
        if not self.is_self():
            return False
        parts = [x for x in str(source or '').replace('\\', '/').strip().split('/') if x.strip()]
        if len(parts) > 1 and _fold(parts[0]) == _fold(self.data_name()):
            parts = parts[1:]
        if len(parts) < 2:
            return False
        return not os.path.exists(os.path.join(self.root, parts[0]))

    def _check_evidence(self, items, cache):
        squash = lambda t: re.sub(r'\s+', '', t)
        for it in items:
            ev = it.get('evidence')
            if not isinstance(ev, list):
                continue
            for e in ev:
                if not isinstance(e, dict) or e.get('quote') is False:
                    continue
                src, txt = str(e.get('source') or ''), str(e.get('text') or '')
                if not SOURCE_RE.search(src.lower()) or not txt.strip():
                    continue
                found = self.source_path(src)
                if not found and self.is_home():
                    other = self.other_source(src)
                    if other:
                        found = other[:2]
                        if other[2]:
                            e['in_project'] = other[2]
                if not found:
                    e['check'] = 'outside' if (self.outside_source(src) or (self.is_home() and self.home_outside(src))) else 'nofile'
                    continue
                p = found[1]
                if p not in cache:
                    try:
                        cache[p] = squash(read_text(p))
                    except OSError:
                        cache[p] = None
                if cache[p] is None:
                    e['check'] = 'nofile'
                    continue
                parts = [squash(x) for x in re.split(r'…|\.{3,}|\[중략\]|\(중략\)', txt)]
                parts = [x for x in parts if len(x) >= 4]
                e['check'] = 'match' if parts and all(x in cache[p] for x in parts) else 'nomatch'

    def read_file(self, source):
        found = self.source_path(source)
        other = self.other_source(source) if not found and self.is_home() else None
        if other:
            found = other[:2]
        if not found:
            raise HubError(404, '그 파일을 프로젝트 폴더에서 찾지 못했습니다: ' + str(source or ''))
        out = {'path': found[0], 'text': read_text(found[1])}
        if other and other[2]:
            out['project'] = other[2]
        return out

    HUB = None

    def is_home(self):
        return _real(self.root) == _real(HOME)

    @staticmethod
    def _src_segs(source):
        rel = re.sub(r'\s*[(（][^()（）]*[)）]\s*$', '', str(source or '').replace('\\', '/').strip()).strip()
        segs = _segs(rel)
        while segs and (segs[0] in ('..', '~') or segs[0].lower() in ('%userprofile%', '%homepath%')):
            segs = segs[1:]
        if segs and _desk(segs[0]):
            segs = segs[1:]
        return segs

    @staticmethod
    def other_dirs():
        ""
        hub, out = Project.HUB, []
        if hub is None:
            return out
        for rec in list(hub.reg.projects):
            try:
                pr = Project(rec, None)
                if not pr.exists():
                    continue
                own = pr.is_home()
                dd = pr.root if own else pr.data_dir()
                if not os.path.isdir(dd) or not (own or ALLOW.ok(dd)):
                    continue
                rel = rel_under(dd, BASE)
                if rel:
                    out.append((rel, dd, '' if own else (rec.get('label') or rec.get('name') or '')))
            except (OSError, HubError, KeyError, TypeError):
                continue
        return out

    def other_source(self, source, exts=SOURCE_EXT, limit=MAX_FILE):
        ""
        segs = self._src_segs(source)
        if len(segs) < 2 or any(x in ('.', '..') for x in segs):
            return None
        for rel, dd, name in self.other_dirs():
            if len(segs) <= len(rel) or [_fold(x) for x in segs[:len(rel)]] != [_fold(x) for x in rel]:
                continue
            rest = segs[len(rel):]
            if not rest[-1].lower().endswith(exts):
                return None
            p = os.path.normpath(os.path.join(dd, *rest))
            if inside(dd, p) and os.path.isfile(p) and os.path.getsize(p) <= limit:
                return '\\'.join(segs), p, name
            return None
        return None

    def home_outside(self, source):
        ""
        raw = _segs(str(source or '').replace('\\', '/').strip())
        if len(raw) < 2:
            return False
        if raw[0] in ('..', '~') or raw[0].lower() in ('%userprofile%', '%homepath%') or _desk(raw[0]):
            return True
        tops = set(_fold(x) for x in OUTER_TOPS)
        for rel, dd, name in self.other_dirs():
            tops.add(_fold(rel[0]))
        return _fold(raw[0]) in tops and not os.path.exists(os.path.join(self.root, raw[0]))

    def image_path(self, source):
        rel = str(source or '').replace('\\', '/').strip().lstrip('/')
        cands = [rel, re.sub(r'\s*[(（][^()（）]*[)）]\s*$', '', rel).strip()]
        own = self.data_name() + '/'
        cands += [c[len(own):] for c in list(cands) if _fold(c[:len(own)]) == _fold(own)]
        base = self.root if (self.is_self() or self.is_home()) else self.data_dir()
        for cand in cands:
            if not cand or not cand.lower().endswith(IMG_EXT) or '..' in _segs(cand):
                continue
            p = os.path.normpath(os.path.join(base, cand))
            if inside(base, p) and os.path.isfile(p) and os.path.getsize(p) <= SHOT_MAX_BYTES:
                return cand, p
        if self.is_home():
            o = self.other_source(source, IMG_EXT, SHOT_MAX_BYTES)
            if o:
                return o[0], o[1]
        return None

    def image_read(self, source):
        found = self.image_path(source)
        if not found:
            raise HubError(404, '그 그림을 작가공방 폴더에서 찾지 못했습니다 — 그림 근거는 작가공방 폴더(_근거)에 사본을 둡니다')
        with open(found[1], 'rb') as f:
            data = f.read(SHOT_MAX_BYTES + 1)
        ext = shot_ext(data)
        if not ext or len(data) > SHOT_MAX_BYTES:
            raise HubError(404, '그림 파일이 아닙니다 (PNG · JPG · GIF · WEBP)')
        return RawOut(data, SHOT_CTYPE[ext])

    REVEAL_BAD = re.compile(r'[<>"|?*\x00-\x1f]')

    def reveal_source(self, source):
        raw = str(source or '').strip()
        if not raw or len(raw) > 1000 or self.REVEAL_BAD.search(raw) or re.match(r'^[\\/]{2}', raw) or ':' in raw[2:] or (':' in raw[:2] and not re.match(r'^[A-Za-z]:', raw)):
            raise HubError(400, '열 수 없는 길입니다 — 작가공방 폴더 · 프로젝트 폴더 · 바탕화면 안의 길만 엽니다')
        if re.match(r'^[A-Za-z]:', raw) and not re.match(r'^[A-Za-z]:[\\/]', raw):
            raise HubError(400, '열 수 없는 길입니다 — 드라이브 글자 뒤에 \\ 가 있어야 합니다')
        cut = re.sub(r'\s*[(（][^()（）]*[)）]\s*$', '', raw).strip()
        cands = []
        for one in [raw] + ([cut] if cut and cut != raw else []):
            if re.match(r'^[A-Za-z]:[\\/]', one):
                cands.append(one)
                mp = moved_path(one)
                if mp:
                    cands.append(mp)
                continue
            if not IS_WIN and one.startswith('/'):
                cands.append(one)
            rel = one.replace('\\', '/').lstrip('/')
            own = self.data_name() + '/'
            rels = [rel] + ([rel[len(own):]] if _fold(rel[:len(own)]) == _fold(own) else [])
            for r in rels:
                cands.append(os.path.join(self.data_dir(), *_segs(r)))
            cands.append(os.path.join(self.shown_root(), *_segs(rel)))
            if not self.is_self():
                cands.append(os.path.join(self.root, *_segs(rel)))
            segs = self._src_segs(one)
            if segs:
                cands.append(os.path.join(BASE, *segs))
        seen = set()
        for c in cands:
            p = os.path.normpath(c)
            k = os.path.normcase(p)
            if k in seen:
                continue
            seen.add(k)
            if IS_WIN and not re.match(r'^[A-Za-z]:$', os.path.splitdrive(p)[0]):
                continue
            if not (os.path.isfile(p) or os.path.isdir(p)):
                continue
            rp = os.path.realpath(p)
            if IS_WIN and re.match(r'^[\\/]{2}(?![?.][\\/])', rp):
                continue
            isf = os.path.isfile(p)
            reveal_path(p, isf)
            return {'opened': p, 'select': isf}
        raise HubError(404, '그 길에서 파일을 찾지 못했습니다 — 작가공방 폴더 · 프로젝트 폴더 · 바탕화면에서 찾아보았습니다: ' + raw[:200])

    def context(self):
        jd = self.jev_dir()
        if not jd:
            return ''
        p = os.path.join(jd, '.claude', 'jev_context.md')
        try:
            return read_text(p)[:20000] if os.path.isfile(p) and os.path.getsize(p) <= MAX_FILE else ''
        except OSError:
            return ''

    def state_sig(self):
        ""
        parts = []
        for n in ('결정기록.json', '질문흐름.json'):
            try:
                st = os.stat(os.path.join(self.data_dir(), n))
                parts.append('%s|%d|%d' % (n, st.st_mtime_ns, st.st_size))
            except OSError:
                parts.append(n + '|-')
        return hashlib.sha1('\n'.join(parts).encode('utf-8')).hexdigest()[:12]

    def state(self):
        d = self.data_dir()
        flow = load_json(os.path.join(d, '질문흐름.json'), None)
        rec = load_json(os.path.join(d, '결정기록.json'), {})
        if not isinstance(rec, dict):
            rec = {}
        return {'cfg': flow if isinstance(flow, dict) else None, 'log': rec.get('log', []), 'counters': rec.get('counters'), 'ceo': rec.get('ceo', []),
                'asks': rec.get('asks', []), 'seen': rec.get('seen', [])}

    def save_state(self, body):
        ""
        d = self.data_dir()
        if isinstance(body.get('cfg'), dict):
            write_atomic(os.path.join(d, '질문흐름.json'), json.dumps(body['cfg'], ensure_ascii=False, indent=2))
        rec_p = os.path.join(d, '결정기록.json')
        old = load_json(rec_p, {})
        old_log = [r for r in ((old.get('log') if isinstance(old, dict) else None) or []) if isinstance(r, dict) and r.get('uid')]
        new_log = [r for r in (body.get('log') or []) if isinstance(r, dict)]
        seen = set(str(k) for k in (body.get('seen') or []) if isinstance(k, str))
        have = set(str(r.get('uid')) for r in new_log if r.get('uid'))
        restored = [r for r in old_log if str(r['uid']) not in have and r.get('key') and str(r['key']) not in seen and not r.get('demo') and not r.get('sample')]
        if restored:
            new_log = sorted(new_log + restored, key=lambda r: str(r.get('doneAt') or r.get('time') or ''), reverse=True)
            self.note_restore(d, restored, body, old, len(new_log))
        if os.path.isfile(rec_p):
            try:
                shutil.copyfile(rec_p, os.path.join(d, '_결정기록 전.json'))
            except OSError:
                pass
        write_atomic(rec_p, json.dumps({
            'format': 'gongbang-record', 'version': 2, 'saved_at': now(),
            'counters': body.get('counters') or {}, 'ceo': body.get('ceo') or [], 'asks': body.get('asks') or [], 'seen': body.get('seen') or [],
            'log': new_log}, ensure_ascii=False))
        return len(restored), new_log

    def note_restore(self, d, restored, body, old, total):
        ""
        lines = ['%s  되살림 %d건 · 화면이 보낸 기록 %d건 → 쓴 기록 %d건 · 화면 %s · 앞 파일 saved_at %s'
                 % (now(), len(restored), len(body.get('log') or []), total, str(body.get('page') or '?')[:12], str((old or {}).get('saved_at') or '?') if isinstance(old, dict) else '?')]
        for r in restored[:12]:
            lines.append('    - %s · %s · %s · %s' % (str(r.get('key') or '')[:80], DECISION_KR.get(r.get('decision'), str(r.get('actionLabel') or '')[:20]), str(r.get('decidedBy') or ''), str(r.get('doneAt') or r.get('time') or '')[:19]))
        if len(restored) > 12:
            lines.append('    … 외 %d건' % (len(restored) - 12))
        try:
            with _open(os.path.join(d, '결정기록 되살림.txt'), 'a', encoding='utf-8') as f:
                f.write('\n'.join(lines) + '\n')
        except OSError:
            pass
        print('결정기록 되살림 %d건 (%s)' % (len(restored), os.path.basename(d)))

    def pending(self):
        d = self.data_dir()
        rec_p, rd = os.path.join(d, '결정기록.json'), os.path.join(d, REQUEST_DIR)
        sig, files = [], []
        try:
            st = os.stat(rec_p)
            sig.append((st.st_mtime_ns, st.st_size))
        except OSError:
            sig.append(None)
        try:
            for e in sorted(os.scandir(rd), key=lambda e: e.name):
                if e.is_file() and e.name.lower().endswith('.json') and not skip_name(e.name):
                    st = e.stat()
                    sig.append((e.name, st.st_mtime_ns, st.st_size))
                    if st.st_size <= MAX_FILE:
                        files.append(e.name)
        except OSError:
            pass
        sig.append(self.memo_sig())
        sig = tuple(sig)
        hit = PENDING_CACHE.get(d)
        if hit and hit[0] == sig:
            return hit[1]
        rec = load_json(rec_p, {})
        if not isinstance(rec, dict):
            rec = {}
        log = [r for r in rec.get('log', []) if isinstance(r, dict)]
        ceo = [c for c in rec.get('ceo', []) if isinstance(c, dict) and isinstance(c.get('row'), dict)]
        known = set(r.get('key') for r in log) | set(c['row'].get('key') for c in ceo) | set(k for k in rec.get('seen', []) if isinstance(k, str))
        seats = {}
        out = {'author': len(ceo), 'fresh': 0, 'review': 0, 'heavy': 0, 'mid': 0, 'light': 0, 'done': 0, 'last': '', 'waiting_since': ''}

        def seat(name):
            name = re.sub(r'\s+', ' ', str(name or '')).strip()[:60]
            return seats.setdefault(name, {'author': 0, 'fresh': 0, 'review': 0, 'heavy': 0, 'mid': 0, 'light': 0, 'done': 0, 'last': '', 'waiting_since': ''})

        def later(a, b):
            return b if b and (not a or str(b) > str(a)) else a

        def earlier(a, b):
            return b if b and (not a or str(b) < str(a)) else a
        for n in files:
            if has_mcp_key(os.path.join(rd, n)):
                continue
            data = load_json(os.path.join(rd, n), None)
            fseat = data.get('seat') if isinstance(data, dict) else ''
            good = good_items(data)
            for i, it in enumerate(good or []):
                if item_key(n, it, i) not in known:
                    out['fresh'] += 1
                    seat(it.get('seat') or fseat)['fresh'] += 1
        for c in ceo:
            row = c['row']
            k, s = weight_key(row), seat(row.get('seat'))
            out[k] += 1
            s['author'] += 1
            s[k] += 1
            t = str(row.get('time') or '')
            out['waiting_since'], s['waiting_since'] = earlier(out['waiting_since'], t), earlier(s['waiting_since'], t)
            out['last'], s['last'] = later(out['last'], t), later(s['last'], t)
        newest = set(c['row'].get('key') for c in ceo if c['row'].get('key'))
        for r in log:
            if r.get('status') != 'done' or r.get('demo') or r.get('sample') or r.get('trial'):
                continue
            old = bool(r.get('key')) and r.get('key') in newest
            if r.get('key'):
                newest.add(r['key'])
            s = seat(r.get('seat'))
            out['done'] += 1
            s['done'] += 1
            t = str(r.get('doneAt') or r.get('time') or '')
            out['last'], s['last'] = later(out['last'], t), later(s['last'], t)
            if not old and r.get('decidedBy') != 'author' and not (isinstance(r.get('feedback'), dict) and r['feedback'].get('verdict')):
                out['review'] += 1
                s['review'] += 1
        out['seats'] = seats
        out['memos'] = self.memo_counts()
        PENDING_CACHE[d] = (sig, out)
        return out

    def agenda(self):
        d = self.data_dir()
        rec_p, flow_p = os.path.join(d, '결정기록.json'), os.path.join(d, '질문흐름.json')
        sig = []
        for q in (rec_p, flow_p):
            try:
                st = os.stat(q)
                sig.append((st.st_mtime_ns, st.st_size))
            except OSError:
                sig.append(None)
        sig = tuple(sig)
        hit = AGENDA_CACHE.get(d)
        if hit and hit[0] == sig:
            return hit[1]
        rec, flow = load_json(rec_p, {}), load_json(flow_p, {})
        ch = flow.get('characters') if isinstance(flow, dict) and isinstance(flow.get('characters'), dict) else {}
        out = []
        for c in (rec.get('ceo', []) if isinstance(rec, dict) else []):
            row = c.get('row') if isinstance(c, dict) else None
            if not isinstance(row, dict) or row.get('demo'):
                continue
            dc = ch.get(row.get('deptId')) if isinstance(row.get('deptId'), str) else None
            out.append({'key': str(row.get('key') or row.get('uid') or ''), 'title': str(row.get('title') or '')[:90], 'seat': re.sub(r'\s+', ' ', str(row.get('seat') or '')).strip()[:60],
                        'dept': str(dc.get('dept') or '') if isinstance(dc, dict) else '', 'dept_tab': str(dc.get('team') or '') if isinstance(dc, dict) else '', 'guess': bool(row.get('deptGuess')),
                        'why': str(row.get('ceoWhy') or '')[:240], 'w': weight_key(row), 'time': str(row.get('time') or ''), 'batch': str(row.get('batch') or '')[:60], 'blocks': bool(row.get('blocks'))})
        AGENDA_CACHE[d] = (sig, out)
        return out

    def mode_info(self):
        flow = load_json(os.path.join(self.data_dir(), '질문흐름.json'), None)
        if not isinstance(flow, dict):
            return {'mode': '', 'both': '', 'local_model': '', 'setup_done': False, 'depts': 0}
        ch, qs = flow.get('characters'), flow.get('questions')
        n = sum(1 for k in ch if isinstance(qs, dict) and ('decide_' + k) in qs) if isinstance(ch, dict) else 0
        return {'mode': flow.get('mode') or 'jev', 'both': flow.get('both') or 'shadow', 'local_model': flow.get('localModel') or '',
                'setup_done': flow.get('setupDone') is not False, 'depts': n}

    def seats_read(self):
        out = {'sig': '', 'seats': [], 'groups': [], 'groups_off': [], 'by': '', 'updated': ''}
        try:
            with open(os.path.join(self.data_dir(), SEATS_FILE), 'rb') as f:
                b = f.read()
        except OSError:
            return out
        out['sig'] = hashlib.sha1(b).hexdigest()[:16]
        try:
            d = json.loads(b.decode('utf-8-sig'))
        except ValueError:
            return out
        out['seats'] = clean_seats(d.get('seats') if isinstance(d, dict) else d)
        out['groups'] = clean_groups(d.get('groups') if isinstance(d, dict) else None, out['seats'])
        out['groups_off'] = clean_groups_off(d.get('groups_off') if isinstance(d, dict) else None)
        if isinstance(d, dict):
            out['by'], out['updated'] = str(d.get('updated_by') or '')[:40], str(d.get('updated') or '')[:40]
        return out

    def seats_write(self, seats, by='통합관제', groups=None, groups_off=None):
        before = self.seats_read()
        clean = clean_seats(seats, before['seats'])
        gs = clean_groups(groups if groups is not None else before['groups'], clean)
        write_atomic(os.path.join(self.data_dir(), SEATS_FILE), json.dumps({
            'format': 'gongbang-seats', 'version': 2, 'updated': now(), 'updated_by': by,
            'how': '이 프로젝트의 탭(대화방)입니다. 작가가 작가공방 화면의 「탭 관리」에서 고치거나, 통합관제가 명령으로 바꿉니다. 대화방은 이 파일을 고치지 않고, 통합관제 요청 폴더에 부서와 탭 요청서를 넣습니다. '
                   'id 는 고치지 않습니다. was 는 옛 이름입니다 — 옛 이름으로 온 서류도 이 탭으로 갑니다. group 은 본부(탭 묶음), off 는 치운 탭입니다. groups 는 본부의 정식 칸(이름 · Claude 프로젝트 이름 · 맡은 일 · 보는 폴더), groups_off 는 지운 본부(되살릴 수 있게 남겨 둔 것)입니다.',
            'seats': clean, 'groups': gs, 'groups_off': clean_groups_off(groups_off if groups_off is not None else before['groups_off'])}, ensure_ascii=False, indent=2) + '\n')
        return clean

    def groups_put(self, body):
        ""
        body = body if isinstance(body, dict) else {}
        one = lambda v, n: re.sub(r'\s+', ' ', str(v or '')).strip()[:n]
        sr = self.seats_read()
        seats, off = [dict(x) for x in sr['seats']], list(sr['groups_off'])
        rows = body.get('groups')
        groups, renames = (list(sr['groups']), {}) if not isinstance(rows, list) else ([], {})
        if isinstance(rows, list):
            seen = set()
            for x in rows:
                if not isinstance(x, dict):
                    continue
                g, was = _gone(x), one(x.get('was'), 20)
                if not g['name']:
                    raise HubError(400, '본부 이름을 적어 주세요' + (' (「%s」 줄)' % was if was else ''))
                if re.search(r'[\[\]:|<>"\\/]', g['name']):
                    raise HubError(400, '본부 이름에는 [ ] : | < > " \\ / 를 쓰지 않습니다: ' + g['name'])
                if g['name'] in seen:
                    raise HubError(400, '같은 이름의 본부가 둘 있습니다: ' + g['name'])
                seen.add(g['name'])
                if was and was != g['name']:
                    renames[was] = g['name']
                groups.append(g)
            for g in sr['groups']:
                if g['name'] not in seen and g['name'] not in renames:
                    members = [x.get('id') or x['name'] for x in seats if x.get('group') == g['name']]
                    for x in seats:
                        if x.get('group') == g['name']:
                            x.pop('group', None)
                    off.insert(0, dict(g, seats=members, at=now()))
        if len(groups) > GROUP_MAX:
            raise HubError(400, '본부는 %d개까지입니다' % GROUP_MAX)
        for x in seats:
            if x.get('group') in renames:
                x['group'] = renames[x['group']]
        rm, rs = one(body.get('remove'), 20), one(body.get('restore'), 20)
        if rm:
            hit = next((g for g in groups if g['name'] == rm), None)
            if not hit:
                raise HubError(404, '그 본부가 없습니다: ' + rm)
            groups.remove(hit)
            members = [x.get('id') or x['name'] for x in seats if x.get('group') == rm]
            for x in seats:
                if x.get('group') == rm:
                    x.pop('group', None)
            off.insert(0, dict(hit, seats=members, at=now()))
        if rs:
            hit = next((g for g in off if g['name'] == rs), None)
            if not hit:
                raise HubError(404, '지운 본부에 그 이름이 없습니다: ' + rs)
            if any(g['name'] == rs for g in groups):
                raise HubError(400, '같은 이름의 본부가 이미 있습니다 — 그 본부의 이름을 먼저 바꿔 주세요: ' + rs)
            if len(groups) >= GROUP_MAX:
                raise HubError(400, '본부는 %d개까지입니다' % GROUP_MAX)
            off.remove(hit)
            groups.append({k: hit[k] for k in ('name', 'claude', 'role', 'folders')})
            back = set(hit.get('seats') or [])
            for x in seats:
                if (x.get('id') in back or x['name'] in back) and not x.get('group') and not x.get('off'):
                    x['group'] = rs
        self.seats_write(seats, '작가 (화면)', groups=groups, groups_off=off)
        out = self.seats_read()
        out['done'] = {'renamed': renames, 'removed': rm, 'restored': rs}
        return out

    def license_files(self):
        ""
        d, out = self.data_dir(), []
        try:
            names = [n for n in os.listdir(d) if n.startswith(LICENSE_PREFIX) and n.lower().endswith(('.md', '.txt')) and os.path.isfile(os.path.join(d, n))]
        except OSError:
            return out
        for n in names:
            p = os.path.join(d, n)
            try:
                mt = os.path.getmtime(p)
                head = read_text(p)[:600]
            except OSError:
                continue
            out.append({'name': n, 'mt': mt, 'at': time.strftime('%Y-%m-%d %H:%M', time.localtime(mt)), 'form': bool(LICENSE_MARK_RE.search(head))})
        return sorted(out, key=lambda x: (x['mt'], x['name']), reverse=True)

    def _lic_rec(self):
        d = load_json(os.path.join(self.data_dir(), LICENSE_SKIP), {})
        return d if isinstance(d, dict) else {}

    def _lic_rec_save(self, d):
        d = dict(d, format='gongbang-license-skip', version=2, updated=now(),
                 how='「프로젝트 관리 → 4 팀원 · 본부」의 이용허가서 기록입니다 — sig: 「덮어 두기」 한 표의 지문(표가 바뀌면 다시 보임) · pick: 작가가 고른 허가서 · undo: 「허가 전으로 되돌리기」에 쓰는 허가 전의 팀원 · 본부 · 부서 · 지침. 작가공방이 씁니다.')
        write_atomic(os.path.join(self.data_dir(), LICENSE_SKIP), json.dumps(d, ensure_ascii=False, indent=2) + '\n')

    def license_file(self):
        ""
        files = self.license_files()
        pick = str(self._lic_rec().get('pick') or '')
        if pick and any(f['name'] == pick for f in files):
            return pick
        marked = [f for f in files if f['form']]
        return (marked or files or [{'name': ''}])[0]['name']

    def license_info(self):
        ""
        files = self.license_files()
        name = self.license_file()
        rec = self._lic_rec()
        out = {'file': '', 'at': '', 'seats': [], 'groups': [], 'depts': [], 'instr': {}, 'new_seats': [], 'fill_seats': [], 'new_groups': [], 'sig': '', 'skipped': False,
               'files': [{k: f[k] for k in ('name', 'at', 'form')} for f in files], 'form': False, 'picked': bool(rec.get('pick')) and rec.get('pick') == name,
               'undo': {k: (rec.get('undo') or {}).get(k) for k in ('at', 'file')} if isinstance(rec.get('undo'), dict) else None}
        if not name:
            return out
        p = os.path.join(self.data_dir(), name)
        try:
            text = read_text(p)
        except OSError:
            return out
        lic = license_parse(text)
        sig = hashlib.sha1(json.dumps(lic, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
        sr = self.seats_read()
        have_g = set(g['name'] for g in sr['groups'])
        new_g = [g for g in lic['groups'] if g['name'] not in have_g]
        new_s, fill = [], []
        for s in lic['seats']:
            hit = lic_match(sr['seats'], s)
            if not hit:
                new_s.append(s)
                continue
            dflt = 'pc' if (s.get('ai') or hit.get('ai') or 'claude') == 'claude' else 'web'
            gap = {k: s[k] for k in ('role', 'group', 'ai', 'run') if s.get(k) and not hit.get(k) and not (k == 'ai' and s[k] == 'claude') and not (k == 'run' and s[k] == dflt)}
            if gap:
                fill.append(dict(gap, name=hit['name']))
        out.update({'file': name, 'at': time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(p))), 'sig': sig, 'form': bool(LICENSE_MARK_RE.search(text[:600])),
                    'seats': lic['seats'], 'groups': lic['groups'], 'depts': lic['depts'], 'instr': lic.get('instr') or {}, 'new_seats': new_s, 'fill_seats': fill, 'new_groups': new_g,
                    'skipped': rec.get('sig') == sig})
        return out

    def license_act(self, body):
        body = body if isinstance(body, dict) else {}
        act = str(body.get('act') or '')
        rec = self._lic_rec()
        if act == 'pick':
            want = os.path.basename(str(body.get('file') or ''))
            if not any(f['name'] == want for f in self.license_files()):
                raise HubError(404, '그 허가서가 작가공방 폴더에 없습니다: ' + want)
            rec['pick'] = want
            self._lic_rec_save(rec)
            return dict(self.seats_read(), license=self.license_info())
        if act == 'undo':
            u = rec.get('undo')
            if not isinstance(u, dict) or not isinstance(u.get('seats'), dict):
                raise HubError(404, '되돌릴 허가 기록이 없습니다')
            b = u['seats']
            self.seats_write(b.get('seats') or [], '작가 (허가 되돌림 「%s」)' % str(u.get('file') or '')[:40], groups=b.get('groups') or [], groups_off=b.get('groups_off') or [])
            rec.pop('undo', None)
            rec.pop('sig', None)
            self._lic_rec_save(rec)
            return dict(self.seats_read(), license=self.license_info(), undone={'depts': u.get('depts') or {}, 'instr': u.get('instr') or {}, 'file': u.get('file') or ''})
        if act == 'undo_depts':
            u = rec.get('undo')
            if isinstance(u, dict):
                d = body.get('depts') if isinstance(body.get('depts'), dict) else {}
                u['depts'] = {'added': [x for x in (d.get('added') or []) if isinstance(x, dict)][:LICENSE_DEPT_MAX],
                              'changed': [x for x in (d.get('changed') or []) if isinstance(x, dict)][:LICENSE_DEPT_MAX]}
                rec['undo'] = u
                self._lic_rec_save(rec)
            return {'ok': True}
        info = self.license_info()
        if not info['file']:
            raise HubError(404, '이 프로젝트의 작가공방 폴더에 이용허가서가 없습니다')
        if str(body.get('sig') or '') != info['sig']:
            raise HubError(409, '허가서가 그 사이에 바뀌었습니다 — 새로 읽은 것을 보고 다시 눌러 주세요')
        if act == 'skip':
            rec.update(file=info['file'], sig=info['sig'])
            self._lic_rec_save(rec)
            return dict(self.seats_read(), license=self.license_info())
        if act != 'apply':
            raise HubError(400, '할 일을 알 수 없습니다')
        sr = self.seats_read()
        rec['undo'] = {'at': now(), 'file': info['file'], 'seats': {'seats': sr['seats'], 'groups': sr['groups'], 'groups_off': sr['groups_off']}, 'depts': {}, 'instr': body.get('instr_before') if isinstance(body.get('instr_before'), dict) else {}}
        rec.pop('sig', None)
        self._lic_rec_save(rec)
        groups = list(sr['groups'])
        for g in info['new_groups']:
            if len(groups) >= GROUP_MAX:
                raise HubError(400, '본부는 %d개까지입니다' % GROUP_MAX)
            groups.append(dict(g))
        gnames = set(g['name'] for g in groups)
        seats = [dict(x) for x in sr['seats']]
        for f in info['fill_seats']:
            x = next((q for q in seats if q['name'] == f['name']), None)
            if x:
                for k in ('role', 'group', 'ai', 'run'):
                    if f.get(k) and not x.get(k) and (k != 'group' or f[k] in gnames):
                        x[k] = f[k]
        used = set(seat_no(x['name']) for x in seats if seat_no(x['name']))
        top = max([int(n) for n in used] or [0])
        has_main = any(x.get('main') and not x.get('off') for x in seats)
        added = []
        for s in info['new_seats']:
            if len(seats) >= SEAT_MAX:
                raise HubError(400, '탭은 %d개까지입니다' % SEAT_MAX)
            name, n = s['name'], seat_no(s['name'])
            nick = seat_nick_of(name)
            if not n or n in used:
                top += 1
                body_ = re.sub(r'^\s*\[\s*#\s*\d+\s*\]\s*', '', name)
                if not re.search(r'[:：]', body_) and s.get('role'):
                    body_ = body_ + ' : ' + re.split(r'\s*[·,]\s*', s['role'])[0][:20]
                name = ('[#%02d] ' % top + body_)[:60]
                n = str(top)
            else:
                top = max(top, int(n))
            used.add(n)
            o = {'name': name, 'role': s.get('role') or '', 'nick': nick}
            for k in ('ai', 'run'):
                if s.get(k):
                    o[k] = s[k]
            if s.get('group') in gnames:
                o['group'] = s['group']
            o['role'] = o['role'][:40]
            if s.get('main') and not has_main:
                o['main'], has_main = True, True
            seats.append(o)
            added.append(name)
        if not has_main and added:
            next(q for q in seats if q['name'] == added[0])['main'] = True
        self.seats_write(seats, '작가 (허가서 「%s」)' % info['file'][:40], groups=groups)
        out = self.seats_read()
        out['license'] = self.license_info()
        out['done'] = {'seats': added, 'groups': [g['name'] for g in info['new_groups']], 'filled': [f['name'] for f in info['fill_seats']]}
        return out

    def hello_read(self):
        ""
        d = os.path.join(self.data_dir(), HELLO_DIR)
        try:
            names = sorted(os.listdir(d))
        except OSError:
            return []
        seats = self.seats_read()['seats']
        def by_no(t):
            m = re.match(r'^\[?#?(\d{1,3})\]?$', str(t or '').strip())
            if not m:
                return None
            pre = '[#%02d]' % int(m.group(1))
            return next((x for x in seats if str(x.get('name') or '').startswith(pre)), None)
        out = []
        for n in names[:HELLO_MAX]:
            p = os.path.join(d, n)
            if not os.path.isfile(p) or not n.lower().endswith(('.json', '.md', '.txt')):
                continue
            try:
                raw = read_text(p)[:20000]
                mt = os.path.getmtime(p)
            except OSError:
                continue
            tab = num = at = ai = ''
            try:
                j = json.loads(raw)
            except ValueError:
                j = None
            if isinstance(j, dict):
                tab = str(j.get('tab') or j.get('seat') or j.get('탭') or '')
                num = str(j.get('instr') or j.get('지침 번호') or j.get('number') or '')
                at, ai = str(j.get('at') or ''), str(j.get('ai') or '')
            if not re.match(r'^[0-9a-fA-F]{8}$', num.strip()):
                m = re.search(r'지침\s*번호\D{0,6}([0-9a-fA-F]{8})', raw) or re.search(r'(?<![0-9a-fA-F])([0-9a-fA-F]{8})(?![0-9a-fA-F])', num or '')
                num = m.group(1) if m else ('' if not re.search(r'없음', num) else 'none')
            if not tab:
                m = re.search(r'\[#\d{1,3}\][^\n"]{0,60}', raw)
                tab = m.group(0).strip() if m else ''
            stem = os.path.splitext(n)[0]
            st = (self.talk_seat(tab, seats) if tab else None) or by_no(tab) or self.talk_seat(stem, seats) or by_no(stem)
            out.append({'file': n, 'tab': tab.strip()[:80], 'sid': (st or {}).get('id') or '', 'seat': (st or {}).get('name') or '',
                        'instr': num.strip().lower()[:8], 'ai': ai.strip()[:40], 'at': (at.strip()[:16] or time.strftime('%Y-%m-%d %H:%M', time.localtime(mt))), 'mt': int(mt)})
        return out

    def todo_read(self):
        d = load_json(os.path.join(self.data_dir(), TODO_FILE), {})
        done = d.get('done') if isinstance(d, dict) and isinstance(d.get('done'), dict) else {}
        return {'done': {str(k)[:120]: str(v)[:40] for k, v in done.items() if v}}

    def todo_set(self, body):
        body = body if isinstance(body, dict) else {}
        key = re.sub(r'\s+', ' ', str(body.get('key') or '')).strip()
        if not re.match(r'^[a-z]{1,8}:.{1,110}$', key):
            raise HubError(400, '할 일의 이름을 알 수 없습니다')
        cur = self.todo_read()['done']
        if body.get('done'):
            cur[key] = now()
        else:
            cur.pop(key, None)
        if len(cur) > 400:
            raise HubError(400, '할 일 기록이 너무 많습니다')
        write_atomic(os.path.join(self.data_dir(), TODO_FILE), json.dumps({
            'format': 'gongbang-todo', 'version': 1, 'updated': now(),
            'how': '「프로젝트 관리 → 4 팀원 · 본부 → 허가 뒤 할 일」에서 작가가 「됨」으로 남긴 것과 그때입니다. 프로그램이 대신 못 하는 일(Claude 프로젝트 만들기 · 폴더 연결 · 첫 한 줄)을 빠뜨리지 않게 돕는 표일 뿐 — 판정에는 쓰지 않습니다. 작가공방이 씁니다.',
            'done': cur}, ensure_ascii=False, indent=2) + '\n')
        return {'done': cur}

    def license_brief(self):
        ""
        d = self.data_dir()
        def mt(n):
            try:
                return os.path.getmtime(os.path.join(d, n))
            except OSError:
                return 0
        try:
            name = self.license_file()
        except OSError:
            return 0
        if not name:
            return 0
        key = (name, mt(name), self.seats_read()['sig'], mt(DEPTS_FILE), mt(LICENSE_SKIP))
        hit = Project.LIC_BRIEF.get(self.rec['id'])
        if hit and hit[0] == key:
            return hit[1]
        try:
            info = self.license_info()
        except (OSError, ValueError):
            return 0
        n = 0
        if not info.get('skipped'):
            n = len(info['new_seats']) + len(info['new_groups']) + len(info['fill_seats'])
            sr = self.seats_read()
            gnames = set(g['name'] for g in sr['groups']) | set(g['name'] for g in info['groups'])
            dd = load_json(os.path.join(d, DEPTS_FILE), {})
            have = {}
            for x in (dd.get('depts') if isinstance(dd, dict) and isinstance(dd.get('depts'), list) else []):
                if not isinstance(x, dict) or not str(x.get('name') or '').strip():
                    continue
                if str(x.get('tab') or '').strip():
                    st = seat_find(sr['seats'], x['tab'])
                    sc = 't:' + seat_norm(st['name'] if st else x['tab'])
                else:
                    sc = 'g:' + str(x.get('group')).strip() if str(x.get('group') or '').strip() else ''
                have[(sc, str(x['name']).strip())] = x
            for x in info['depts']:
                at = x.get('at') or ''
                if not at:
                    sc = ''
                elif re.sub(r'\s*본부$', '', at) in gnames:
                    sc = 'g:' + re.sub(r'\s*본부$', '', at)
                else:
                    st = self.talk_seat(at) or lic_match(info['seats'], {'name': at})
                    if not st:
                        continue
                    sc = 't:' + seat_norm(st['name'])
                old = have.get((sc, x['name']))
                if not old or str(old.get('scope_kr') or '') != x['scope_kr'] or str(old.get('rule_kr') or '') != x['rule_kr'] or bool(old.get('always_ask_author')) != bool(x['ask']):
                    n += 1
        Project.LIC_BRIEF[self.rec['id']] = (key, n)
        return n

    def seats_put(self, body):
        if not isinstance(body, dict) or not isinstance(body.get('seats'), list):
            raise HubError(400, '탭 목록의 모양이 다릅니다')
        if len(body['seats']) > SEAT_MAX:
            raise HubError(400, '탭은 %d개까지입니다 (지금 %d개)' % (SEAT_MAX, len(body['seats'])))
        self.seats_write(body['seats'], '작가 (화면)', body['groups'] if isinstance(body.get('groups'), list) else None)
        return self.seats_read()

    def memo_path(self, *sub):
        return os.path.join(self.data_dir(), MEMO_DIR, *sub)

    def memo_sig(self):
        try:
            st = os.stat(self.memo_path(MEMO_BOOK))
            return '%d-%d' % (st.st_mtime_ns, st.st_size)
        except OSError:
            return ''

    def memo_book(self):
        d = load_json(self.memo_path(MEMO_BOOK), {})
        ms = d.get('memos') if isinstance(d, dict) else None
        return [m for m in ms if isinstance(m, dict) and m.get('id')] if isinstance(ms, list) else []

    def memo_book_save(self, memos):
        write_atomic(self.memo_path(MEMO_BOOK), json.dumps({
            'format': 'gongbang-memos', 'version': 1, 'updated': now(),
            'how': '전달함의 장부입니다. 작가공방이 씁니다. 대화방은 이 파일을 고치지 않습니다 — 새 전달 · 답 · 확인은 「보낼 것」 폴더에 파일로 넣습니다 (쓰는 법: 인수인계문서 06).',
            'memos': memos}, ensure_ascii=False, indent=1) + '\n')

    def memo_counts(self):
        ""
        seats = self.seats_read()['seats']
        out = {'open': 0, 'lost': 0, 'tabs': {}}
        for m in self.memo_book():
            if m.get('away'):
                continue
            if m.get('status') == 'lost':
                out['lost'] += 1
            if m.get('status') != 'new':
                continue
            hit = seat_find(seats, m.get('to'))
            name = '' if m.get('to_author') else (hit['name'] if hit else str(m.get('to') or ''))
            out['open'] += 1
            if m.get('kind') == '보완 요청':
                out['revise'] = out.get('revise', 0) + 1
            if m.get('to_author'):
                out['author'] = out.get('author', 0) + 1
            else:
                out['tabs'][name] = out['tabs'].get(name, 0) + 1
        return out

    def depts_sig(self):
        try:
            with open(os.path.join(self.data_dir(), DEPTS_FILE), 'rb') as f:
                return hashlib.sha1(f.read()).hexdigest()[:16]
        except OSError:
            return ''

    def depts_read(self):
        p = os.path.join(self.data_dir(), DEPTS_FILE)
        out = {'exists': os.path.isfile(p), 'sig': '', 'text': None, 'file': self.data_name() + '\\' + DEPTS_FILE, 'flow': None}
        if out['exists']:
            if os.path.getsize(p) > MAX_FILE:
                raise HubError(413, '부서 구성 파일이 너무 큽니다')
            out['sig'], out['text'] = self.depts_sig(), read_text(p)
        else:
            flow = load_json(os.path.join(self.data_dir(), '질문흐름.json'), None)
            if isinstance(flow, dict) and isinstance(flow.get('characters'), dict):
                out['flow'] = {k: flow.get(k) for k in ('characters', 'questions', 'about', 'aboutKr', 'samples')}
        return out

    def depts_write(self, text):
        if not isinstance(text, str) or len(text) > 1000000:
            raise HubError(400, '부서 구성의 모양이 다릅니다')
        try:
            ok = isinstance(json.loads(text), dict)
        except ValueError:
            ok = False
        if not ok:
            raise HubError(400, '부서 구성의 모양이 다릅니다')
        write_atomic(os.path.join(self.data_dir(), DEPTS_FILE), text)
        return {'sig': self.depts_sig()}

    def save_file(self, kind, name, text):
        if kind not in SAVE_DIRS:
            raise HubError(400, '모르는 저장 종류입니다')
        name = os.path.basename(str(name or '').replace('\\', '/'))
        name = re.sub(r'[<>:"|?*\x00-\x1f]', '_', name).strip(' .')
        if not name or not name.lower().endswith(SAVE_EXT):
            raise HubError(400, '파일 이름은 .json · .jsonl · .md 로 끝나야 합니다')
        if not isinstance(text, str):
            raise HubError(400, '내용이 글이 아닙니다')
        p = os.path.join(self.data_dir(), SAVE_DIRS[kind], name)
        if not inside(self.data_dir(), p):
            raise HubError(403, '자료 폴더 밖에는 쓰지 않습니다')
        write_atomic(p, text)
        return self.data_name() + '\\' + SAVE_DIRS[kind] + '\\' + name

    def shot_save(self, body):
        raw = body.get('data')
        if not isinstance(raw, str) or not raw.strip():
            raise HubError(400, '그림이 없습니다')
        if raw.startswith('data:'):
            raw = raw.split(',', 1)[-1]
        try:
            data = base64.b64decode(raw, validate=False)
        except (binascii.Error, ValueError):
            raise HubError(400, '그림을 읽지 못했습니다')
        if len(data) > SHOT_MAX_BYTES:
            raise HubError(413, '그림이 너무 큽니다 (한 장에 12MB까지)')
        ext = shot_ext(data)
        if not ext:
            raise HubError(400, 'PNG · JPG · GIF · WEBP 그림만 붙일 수 있습니다')
        root = os.path.join(self.data_dir(), SHOT_DIR)
        doc = shot_word(os.path.splitext(os.path.basename(str(body.get('file') or '').replace('\\', '/')))[0], 60) or '서류 없음'
        label = shot_word(body.get('label'), 40) or '그림'
        room = 232 - len(os.path.abspath(root)) - len('\\') * 2 - len('-99') - len(ext)
        if room < 16:
            raise HubError(400, '이 프로젝트 폴더의 길이 너무 길어 그림을 둘 수 없습니다')
        if len(doc) + len(label) > room:
            label = label[:max(8, room - min(len(doc), room // 2))].strip(' .')
            doc = doc[:max(8, room - len(label))].strip(' .')
        d = os.path.join(root, doc)
        if not inside(self.data_dir(), d):
            raise HubError(403, '자료 폴더 밖에는 쓰지 않습니다')
        with SHOT_LOCK:
            g_makedirs(d, exist_ok=True)
            pat = re.compile('^' + re.escape(label) + r'-(\d+)\.[a-z]+$')
            used = [int(m.group(1)) for m in (pat.match(n) for n in os.listdir(d)) if m]
            n = max(used or [0]) + 1
            if n > SHOT_MAX_EACH:
                raise HubError(400, '한 서류에 그림은 서른 장까지입니다')
            name = '%s-%d%s' % (label, n, ext)
            p = os.path.join(d, name)
            tmp = p + '.tmp'
            with open(tmp, 'wb') as f:
                f.write(data)
            g_replace(tmp, p)
        rel = SHOT_DIR + '\\' + doc + '\\' + name
        return {'path': rel, 'name': name, 'n': n, 'bytes': len(data), 'shown': self.data_name() + '\\' + rel}

    def shot_read(self, rel):
        parts = [x for x in str(rel or '').replace('\\', '/').split('/') if x]
        if len(parts) != 3 or parts[0] != SHOT_DIR or any(x in ('.', '..') for x in parts):
            raise HubError(404, '그런 그림이 없습니다')
        p = os.path.join(self.data_dir(), *parts)
        ctype = SHOT_CTYPE.get(os.path.splitext(p)[1].lower())
        if not ctype or not inside(os.path.join(self.data_dir(), SHOT_DIR), p) or not os.path.isfile(p):
            raise HubError(404, '그런 그림이 없습니다')
        with open(p, 'rb') as f:
            data = f.read(SHOT_MAX_BYTES + 1)
        if not shot_ext(data):
            raise HubError(404, '그런 그림이 없습니다')
        return RawOut(data, ctype)

    def talk_path(self, *sub):
        return os.path.join(self.data_dir(), TALK_DIR, *sub)

    def talk_shown(self, *sub):
        return '\\'.join([self.data_name(), TALK_DIR] + list(sub))

    def talk_seat(self, want, seats=None):
        ""
        seats = self.seats_read()['seats'] if seats is None else seats
        t = seat_norm(want)
        if not t:
            return None
        for x in seats:
            if x.get('id') == t:
                return x
        for x in seats:
            if x.get('nick') and seat_norm(x['nick']) == t:
                return x
        return seat_find(seats, t)

    def talk_need(self, want):
        s = self.talk_seat(want)
        if not s or not TALK_SEAT_RE.match(str(s.get('id') or '')):
            raise HubError(404, '그 탭(팀원)을 찾지 못했습니다: ' + str(want or '')[:60])
        return s

    def talk_load(self, sid):
        d = load_json(self.talk_path(sid, TALK_FILE), {})
        d = d if isinstance(d, dict) else {}
        msgs = [m for m in (d.get('messages') if isinstance(d.get('messages'), list) else [])
                if isinstance(m, dict) and re.match(r'^m\d{4,}$', str(m.get('id') or '')) and m.get('from') in ('author', 'ai')]
        dr = d.get('draft') if isinstance(d.get('draft'), dict) else {}
        imgs = [x for x in (dr.get('images') if isinstance(dr.get('images'), list) else []) if isinstance(x, str) and TALK_IMG_RE.match(x)][:TALK_IMG_MAX]
        draft = {'text': str(dr.get('text') or ''), 'images': imgs, 'saved_at': str(dr.get('saved_at') or ''), 'rev': dr.get('rev') if isinstance(dr.get('rev'), int) else 0}
        return {'messages': msgs, 'draft': draft, 'checked_t': d.get('checked_t') if isinstance(d.get('checked_t'), (int, float)) else 0, 'checked_at': str(d.get('checked_at') or '')}

    def talk_md(self, seat, th):
        ""
        sid = seat['id']
        who = seat.get('nick') or seat['name']
        base = self.talk_shown(sid)
        pics = lambda names: '그림: ' + ' · '.join('`%s\\%s\\%s`' % (base, TALK_IMG, n) for n in names) + '\n\n'
        md = '# %s에게 말하기 — %s\n\n' % (who, seat['name'])
        md += '작가가 작가공방 화면의 「말하기」에서 이 탭에 쓴 글과 이 탭의 답입니다. 이 파일은 작가공방이 씁니다 — 대화방은 읽기만 합니다 (고치지 않습니다).\n\n'
        md += ('- 읽기: 작가가 「작가공방 확인해」라고 하면 MCP 의 `gongbang_inbox` 를 부릅니다 (tab 에 이 탭의 이름이나 닉네임) — 말하기 · 전달함 · 서류의 새 결과를 한 번에 줍니다. '
               'MCP 가 없으면 이 파일의 「지금 쓰신 글」과 「아직 읽지 않음」인 글을 읽습니다.\n')
        md += ('- 답: MCP 정식 열쇠면 `gongbang_talk_reply`. 아니면 `%s\\%s\\` 에 .md 파일 하나를 넣습니다 — 파일의 글 전체가 답으로 적힙니다 '
               '(몇 초 안에 · 넣은 파일은 「_보냄」으로 옮겨 둡니다 · 어느 글의 답인지는 첫머리에 「- 답하는 글: m0001」처럼).\n') % (base, TALK_OUT)
        md += '- 그림은 `%s\\%s\\` 에 있습니다. 필요한 것만 파일로 열어 봅니다.\n' % (base, TALK_IMG)
        md += '- 이 글은 판정을 거치지 않습니다 — 작가가 대화방에 직접 말한 것과 같습니다. 작가가 정할 일이 생기면 지금처럼 검증 요청으로 올립니다.\n\n'
        dr = th['draft']
        if dr['text'].strip() or dr['images']:
            md += '## 지금 쓰신 글 (임시 저장 %s · 아직 읽어 가지 않음)\n\n' % (dr['saved_at'][:16] or '-')
            md += (dr['text'].strip('\n') or '(글 없이 그림만)') + '\n\n'
            if dr['images']:
                md += pics(dr['images'])
        else:
            md += '## 지금 쓰신 글\n\n없습니다.\n\n'
        msgs = th['messages']
        md += '## 오간 글 (새것부터 · 모두 %d편)\n\n' % len(msgs)
        if not msgs:
            md += '아직 없습니다.\n'
        for m in reversed(msgs[-TALK_SHOW:]):
            at = str(m.get('at') or '')[:16]
            if m['from'] == 'author':
                state = ('읽어 감 %s (%s)' % (str(m.get('read_at') or '')[:16], m.get('read_by') or '-')) if m.get('read_at') else '아직 읽지 않음'
                md += '### %s · 작가 · %s · %s\n\n' % (m['id'], at, state)
            else:
                md += '### %s · %s의 답 · %s%s%s\n\n' % (m['id'], who, at, (' · %s 에 답함' % m['reply_to']) if m.get('reply_to') else '', (' · ' + str(m['by'])) if m.get('by') else '')
            md += (str(m.get('text') or '').strip('\n') or '(글 없이 그림만)') + '\n\n'
            if m.get('images'):
                md += pics([n for n in m['images'] if isinstance(n, str)])
        if len(msgs) > TALK_SHOW:
            md += '앞의 글 %d편은 `%s\\%s` 에 있습니다.\n' % (len(msgs) - TALK_SHOW, base, TALK_FILE)
        return md

    def talk_store(self, seat, th):
        sid = seat['id']
        if not inside(self.data_dir(), self.talk_path(sid)):
            raise HubError(403, '자료 폴더 밖에는 쓰지 않습니다')
        doc = {'format': 'gongbang-talk', 'version': 1, 'updated': now(),
               'how': '작가가 작가공방 화면의 「말하기」에서 이 탭(팀원)에게 쓴 글과 이 탭의 답입니다. 작가공방이 씁니다 — 대화방은 이 파일과 말하기.md 를 고치지 않습니다. '
                      '읽기: MCP 의 gongbang_inbox 또는 말하기.md. 답: gongbang_talk_reply(정식 열쇠) 또는 「답 보낼 것」 폴더에 .md 파일. 판정을 거치지 않는 글입니다.',
               'seat': {'id': sid, 'name': seat['name'], 'nick': seat.get('nick') or ''},
               'draft': th['draft'], 'messages': th['messages'], 'checked_t': th.get('checked_t') or 0, 'checked_at': th.get('checked_at') or ''}
        write_atomic(self.talk_path(sid, TALK_FILE), json.dumps(doc, ensure_ascii=False, indent=1) + '\n')
        write_atomic(self.talk_path(sid, TALK_MD), self.talk_md(seat, th))
        g_makedirs(self.talk_path(sid, TALK_OUT), exist_ok=True)

    def talk_sig(self):
        parts = []
        try:
            with os.scandir(self.talk_path()) as it:
                for e in it:
                    if e.is_dir(follow_symlinks=False) and TALK_SEAT_RE.match(e.name):
                        try:
                            st = os.stat(os.path.join(e.path, TALK_FILE))
                            parts.append('%s|%d|%d' % (e.name, st.st_mtime_ns, st.st_size))
                        except OSError:
                            pass
        except OSError:
            pass
        return hashlib.sha1('\n'.join(sorted(parts)).encode('utf-8')).hexdigest()[:12] if parts else ''

    def talk_row(self, seat, th=None):
        if th is None:
            th = self.talk_load(seat['id']) if os.path.isfile(self.talk_path(seat['id'], TALK_FILE)) else {'messages': [], 'draft': {'text': '', 'images': [], 'saved_at': '', 'rev': 0}}
        msgs, dr = th['messages'], th['draft']
        last = msgs[-1] if msgs else None
        return {'id': seat['id'], 'name': seat['name'], 'nick': seat.get('nick') or '', 'off': bool(seat.get('off')),
                'draft': bool(dr['text'].strip() or dr['images']), 'draft_at': dr['saved_at'],
                'unread': sum(1 for m in msgs if m['from'] == 'author' and not m.get('read_at')),
                'new': sum(1 for m in msgs if m['from'] == 'ai' and not m.get('seen_at')),
                'total': len(msgs), 'last_at': str(last.get('at') or '') if last else '', 'last_from': last['from'] if last else ''}

    def talk_list(self):
        seats = [s for s in self.seats_read()['seats'] if TALK_SEAT_RE.match(str(s.get('id') or ''))]
        rows = [self.talk_row(s) for s in seats if not s.get('off') or os.path.isfile(self.talk_path(s['id'], TALK_FILE))]
        return {'dir': self.talk_shown(), 'sig': self.talk_sig(), 'seats': rows, 'new': sum(r['new'] for r in rows)}

    def talk_thread(self, want, whole=False):
        seat = self.talk_need(want)
        sid = seat['id']
        th = self.talk_load(sid)
        msgs = th['messages'] if whole else th['messages'][-TALK_SHOW:]
        return {'seat': {'id': sid, 'name': seat['name'], 'nick': seat.get('nick') or '', 'role': seat.get('role') or ''},
                'dir': self.talk_shown(sid), 'out_dir': self.talk_shown(sid, TALK_OUT), 'img_dir': self.talk_shown(sid, TALK_IMG),
                'draft': th['draft'], 'messages': msgs, 'total': len(th['messages']), 'checked_at': th['checked_at'],
                'row': self.talk_row(seat, th), 'sig': self.talk_sig(), 'max': {'text': TALK_TEXT_MAX, 'images': TALK_IMG_MAX}}

    def talk_draft(self, want, body):
        ""
        seat = self.talk_need(want)
        text = body.get('text') if isinstance(body.get('text'), str) else ''
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        if len(text) > TALK_TEXT_MAX:
            raise HubError(413, '글이 너무 깁니다 (한 편에 %s자까지) — 나눠 써 주세요' % format(TALK_TEXT_MAX, ','))
        taken = False
        with TALK_LOCK:
            th = self.talk_load(seat['id'])
            dr = th['draft']
            if isinstance(body.get('rev'), int) and body['rev'] != dr['rev']:
                taken = True
            elif text != dr['text']:
                dr['text'], dr['saved_at'] = text, now()
                self.talk_store(seat, th)
        out = self.talk_thread(seat['id'])
        out['taken' if taken else 'saved'] = True
        return out

    @staticmethod
    def _talk_take(th, by=''):
        ""
        dr = th['draft']
        if not (dr['text'].strip() or dr['images']):
            return None
        n = max([int(m['id'][1:]) for m in th['messages']] or [0]) + 1
        msg = {'id': 'm%04d' % n, 'from': 'author', 'at': dr['saved_at'] or now(), 'text': dr['text'], 'images': list(dr['images'])}
        if by:
            msg['read_at'], msg['read_by'] = now(), by
        th['messages'].append(msg)
        th['draft'] = {'text': '', 'images': [], 'saved_at': '', 'rev': dr['rev'] + 1}
        return msg

    def talk_next(self, want):
        ""
        seat = self.talk_need(want)
        with TALK_LOCK:
            th = self.talk_load(seat['id'])
            if not self._talk_take(th):
                raise HubError(400, '넘길 글이 없습니다')
            self.talk_store(seat, th)
        return self.talk_thread(seat['id'])

    def talk_read(self, seat, by, peek=False, before=None):
        ""
        def ts(v):
            try:
                return time.mktime(time.strptime(str(v)[:19], '%Y-%m-%d %H:%M:%S'))
            except (ValueError, OverflowError):
                return 0
        with TALK_LOCK:
            th = self.talk_load(seat['id'])
            prev = th.get('checked_t') or 0
            fresh = [m for m in th['messages'] if m['from'] == 'author' and not m.get('read_at') and (before is None or ts(m.get('at')) <= before)]
            dr = th['draft']
            has = bool(dr['text'].strip() or dr['images']) and (before is None or ts(dr['saved_at']) <= before)
            if peek:
                if has:
                    fresh = fresh + [{'id': '(임시 저장)', 'from': 'author', 'at': dr['saved_at'], 'text': dr['text'], 'images': list(dr['images']), 'draft': True}]
                return {'fresh': fresh, 'prev_t': prev, 'th': th}
            t = now()
            for m in fresh:
                m['read_at'], m['read_by'] = t, by
            if has:
                fresh = fresh + [self._talk_take(th, by)]
            th['checked_t'], th['checked_at'] = time.time(), t
            self.talk_store(seat, th)
            return {'fresh': fresh, 'prev_t': prev, 'th': th}

    def talk_reply_add(self, seat, text, by, reply_to=''):
        ""
        text = str(text if text is not None else '').replace('\r\n', '\n').replace('\r', '\n').strip('\n')
        if not text.strip():
            raise HubError(400, '답의 글이 비었습니다')
        if len(text) > TALK_REPLY_MAX:
            raise HubError(413, '답이 너무 깁니다 (한 편에 %s자까지) — 나눠 남겨 주세요' % format(TALK_REPLY_MAX, ','))
        with TALK_LOCK:
            th = self.talk_load(seat['id'])
            rt = str(reply_to or '').strip()
            if rt not in set(m['id'] for m in th['messages'] if m['from'] == 'author'):
                mine = [m for m in th['messages'] if m['from'] == 'author']
                rt = mine[-1]['id'] if mine else ''
            n = max([int(m['id'][1:]) for m in th['messages']] or [0]) + 1
            msg = {'id': 'm%04d' % n, 'from': 'ai', 'at': now(), 'text': text, 'by': str(by or '')[:100], 'reply_to': rt, 'seen_at': ''}
            th['messages'].append(msg)
            self.talk_store(seat, th)
        return msg

    def talk_seen(self, want):
        ""
        seat = self.talk_need(want)
        with TALK_LOCK:
            th = self.talk_load(seat['id'])
            todo = [m for m in th['messages'] if m['from'] == 'ai' and not m.get('seen_at')]
            if todo:
                t = now()
                for m in todo:
                    m['seen_at'] = t
                self.talk_store(seat, th)
        return self.talk_list()

    @staticmethod
    def _talk_image_bytes(body):
        raw = body.get('data')
        if not isinstance(raw, str) or not raw.strip():
            raise HubError(400, '그림이 없습니다')
        if raw.startswith('data:'):
            raw = raw.split(',', 1)[-1]
        try:
            data = base64.b64decode(raw, validate=False)
        except (binascii.Error, ValueError):
            raise HubError(400, '그림을 읽지 못했습니다')
        if len(data) > SHOT_MAX_BYTES:
            raise HubError(413, '그림이 너무 큽니다 (한 장에 12MB까지)')
        ext = shot_ext(data)
        if not ext:
            raise HubError(400, 'PNG · JPG · GIF · WEBP 그림만 붙일 수 있습니다')
        return data, ext

    def talk_image_add(self, want, body):
        ""
        seat = self.talk_need(want)
        data, ext = self._talk_image_bytes(body)
        sid = seat['id']
        d = self.talk_path(sid, TALK_IMG)
        if not inside(self.data_dir(), d):
            raise HubError(403, '자료 폴더 밖에는 쓰지 않습니다')
        with TALK_LOCK:
            th = self.talk_load(sid)
            dr = th['draft']
            if len(dr['images']) >= TALK_IMG_MAX:
                raise HubError(400, '한 글에 그림은 %d장까지입니다' % TALK_IMG_MAX)
            g_makedirs(d, exist_ok=True)
            stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
            have = set(os.path.splitext(n)[0] for n in os.listdir(d))
            n = 1
            while '%s-%d' % (stamp, n) in have:
                n += 1
            name = '%s-%d%s' % (stamp, n, ext)
            p = os.path.join(d, name)
            with open(p + '.tmp', 'wb') as f:
                f.write(data)
            g_replace(p + '.tmp', p)
            dr['images'].append(name)
            dr['saved_at'] = now()
            self.talk_store(seat, th)
        out = self.talk_thread(sid)
        out['added'] = name
        return out

    def talk_image_file(self, sid, name):
        name = str(name or '')
        p = self.talk_path(sid, TALK_IMG, name)
        if not TALK_IMG_RE.match(name) or not inside(self.talk_path(sid, TALK_IMG), p):
            raise HubError(404, '그런 그림이 없습니다')
        return p

    def talk_image_read(self, want, name):
        seat = self.talk_need(want)
        p = self.talk_image_file(seat['id'], name)
        ctype = SHOT_CTYPE.get(os.path.splitext(p)[1].lower())
        if not ctype or not os.path.isfile(p):
            raise HubError(404, '그런 그림이 없습니다')
        with open(p, 'rb') as f:
            data = f.read(SHOT_MAX_BYTES + 1)
        if not shot_ext(data):
            raise HubError(404, '그런 그림이 없습니다')
        return RawOut(data, ctype)

    def talk_image_remove(self, want, name):
        ""
        seat = self.talk_need(want)
        sid = seat['id']
        p = self.talk_image_file(sid, name)
        left = False
        with TALK_LOCK:
            th = self.talk_load(sid)
            dr = th['draft']
            if name not in dr['images']:
                if any(name in (m.get('images') or []) for m in th['messages']):
                    raise HubError(409, '이미 오간 글의 그림은 지우지 않습니다 (기록으로 남습니다)')
                raise HubError(404, '그런 그림이 없습니다')
            dr['images'] = [x for x in dr['images'] if x != name]
            dr['saved_at'] = now()
            self.talk_store(seat, th)
            try:
                if os.path.isfile(p):
                    g_remove(p)
            except OSError:
                left = True
        out = self.talk_thread(sid)
        out['removed'] = name
        if left:
            out['left'] = True
        return out

    def talk_reveal(self, want):
        seat = self.talk_need(want)
        d = self.talk_path(seat['id'])
        g_makedirs(d, exist_ok=True)
        open_folder(d)
        return {'opened': self.talk_shown(seat['id'])}

    def exports(self):
        out = {}
        for kind, sub in SAVE_DIRS.items():
            d, items = os.path.join(self.data_dir(), sub), []
            try:
                for e in os.scandir(d):
                    if e.is_file() and not e.name.endswith('.tmp'):
                        st = e.stat()
                        items.append({'name': e.name, 'size': st.st_size, 'mtime': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M')})
            except OSError:
                pass
            items.sort(key=lambda x: x['mtime'], reverse=True)
            out[kind] = {'dir': sub, 'count': len(items), 'files': items[:8]}
        return out

    def jev(self):
        jd = self.jev_dir()
        skill = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'jev', 'scripts', 'jev_ask.py')
        base = {'exists': bool(jd), 'skill_present': os.path.isfile(skill), 'key_present': bool(api_key()), 'checked_at': now()}
        if not jd:
            base['can_scaffold'] = os.path.isfile(os.path.join(TEMPLATE_DIR, '_auto', RUNNER))
            return base
        auto = os.path.join(jd, '_auto')
        st = load_json(os.path.join(auto, 'state.json'), {})
        if not isinstance(st, dict):
            st = {}
        outside = self.outside_watcher(jd)

        def count(d, pred):
            try:
                return sum(1 for e in os.scandir(d) if e.is_file() and pred(e.name))
            except OSError:
                return 0
        card = lambda n: not n.startswith(('_', '.')) and n.lower().endswith(('.md', '.jsonl'))
        hist = []
        try:
            hist = [x for x in read_text(os.path.join(auto, '자동우편함_기록.txt')).splitlines() if x.strip()][-6:]
        except OSError:
            pass
        mb = self.mailbox.status(self.mb_key())
        base.update({
            'dir': os.path.basename(jd), 'runner_present': os.path.isfile(os.path.join(auto, RUNNER)),
            'mailbox_on': mb['on'] or outside, 'mailbox_by': 'hub' if mb['on'] else ('outside' if outside else None),
            'mailbox_since': mb['since'] if mb['on'] else (st.get('since') if outside else None),
            'mailbox_runs': mb['runs'], 'mailbox_error': mb['error'],
            'mailbox_auto': self.rec.get('mailbox_auto', True), 'outside_watcher': outside,
            'last_run': st.get('last_run'), 'warning': st.get('warning') or '',
            'inbox': count(os.path.join(jd, 'cards', '_inbox'), card), 'failed': count(os.path.join(auto, '_failed'), card),
            'done': count(os.path.join(jd, 'cards', '_done'), card), 'logs': count(os.path.join(jd, '_jev_log'), lambda n: n.lower().endswith('.json')),
            'history': hist})
        return base

    @staticmethod
    def outside_watcher(jd):
        if not IS_WIN:
            return False
        try:
            pid = int(read_text(os.path.join(jd, '_auto', 'watch.pid')).strip() or 0)
        except (OSError, ValueError):
            return False
        return bool(pid and pid_alive(pid, ('powershell', 'pwsh')))

    def mailbox_set(self, on):
        jd = self.jev_dir()
        if not jd:
            raise HubError(400, '이 프로젝트에는 Jev 자리가 없습니다')
        self.rec['mailbox_auto'] = bool(on)
        if on:
            if not self.outside_watcher(jd):
                self.mailbox.start(self.mb_key(), jd)
                time.sleep(0.6)
        else:
            self.mailbox.stop(self.mb_key())
            if self.outside_watcher(jd):
                with open(os.path.join(jd, '_auto', 'switch.txt'), 'w', encoding='ascii', newline='\r\n') as f:
                    f.write('stop\n')
                for _ in range(16):
                    time.sleep(0.5)
                    if not self.outside_watcher(jd):
                        break
        return self.jev()

    def mailbox_auto_start(self):
        jd = self.jev_dir()
        if jd and self.rec.get('mailbox_auto', True) and os.path.isfile(os.path.join(jd, '_auto', RUNNER)) and not self.outside_watcher(jd):
            try:
                self.mailbox.start(self.mb_key(), jd)
            except HubError:
                pass

    def jev_scaffold(self):
        if self.jev_dir():
            raise HubError(400, '이미 Jev 자리가 있습니다')
        if not os.path.isfile(os.path.join(TEMPLATE_DIR, '_auto', RUNNER)):
            raise HubError(500, 'Jev 틀(04_Jev 틀)이 비어 있습니다')
        dst = os.path.join(self.root, '00_Jev')
        made = []
        for d, dirs, names in os.walk(TEMPLATE_DIR):
            rel = os.path.relpath(d, TEMPLATE_DIR)
            target = dst if rel == '.' else os.path.join(dst, rel)
            g_makedirs(target, exist_ok=True)
            for n in names:
                if n == '_틀 안내.txt':
                    continue
                src, out = os.path.join(d, n), os.path.join(target, n)
                if rel == '.' and n == '사정표_틀.md':
                    out = os.path.join(dst, '.claude', 'jev_context.md')
                    g_makedirs(os.path.dirname(out), exist_ok=True)
                if os.path.exists(out):
                    continue
                if n.lower().endswith('.md'):
                    t = read_text(src).replace('{{프로젝트 이름}}', self.rec['name']).replace('{{프로젝트 폴더}}', self.root).replace('{{오늘}}', datetime.date.today().isoformat())
                    with open(out, 'w', encoding='utf-8', newline='\n') as f:
                        f.write(t)
                else:
                    g_copyfile(src, out)
                made.append(os.path.relpath(out, dst).replace('\\', '/'))
        for sub in (('cards', '_inbox'), ('cards', '_done'), ('_jev_log',), ('_Trash',), ('_auto', '_working'), ('_auto', '_failed'), ('.claude',)):
            g_makedirs(os.path.join(dst, *sub), exist_ok=True)
        self.mailbox_auto_start()
        time.sleep(0.6)
        return {'made': sorted(made), 'jev': self.jev()}

    def reveal(self, which):
        target = {'root': self.root, 'data': self.data_dir(), 'jev': self.jev_dir(),
                  'requests': os.path.join(self.data_dir(), REQUEST_DIR), 'learning': os.path.join(self.data_dir(), SAVE_DIRS['learning']),
                  'result': os.path.join(self.data_dir(), SAVE_DIRS['result']), 'basis': os.path.join(self.data_dir(), SAVE_DIRS['basis']),
                  'journal': os.path.join(self.data_dir(), SAVE_DIRS['journal']), 'compare': os.path.join(self.data_dir(), SAVE_DIRS['compare']),
                  'memos': self.memo_path(), 'memo_out': self.memo_path(MEMO_OUT),
                  'ideas': os.path.join(self.data_dir(), SAVE_DIRS['ideas']), 'news': os.path.join(self.data_dir(), NEWS_DIR)}.get(which)
        if which in ('journal', 'compare', 'memos', 'memo_out', 'ideas') and target and inside(self.root, target):
            g_makedirs(target, exist_ok=True)
        if not target or not os.path.isdir(target) or not inside(self.root, target):
            raise HubError(400, '열 폴더가 없습니다')
        open_folder(target)
        return {'opened': target}


class Ledger:
    ""

    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self._cache = (None, [])

    def exists(self):
        return os.path.isfile(self.path)

    def add(self, events, stamp=True):
        t = datetime.datetime.now().isoformat(timespec='seconds')
        lines = []
        for e in events if isinstance(events, list) else []:
            if not isinstance(e, dict) or not isinstance(e.get('ev'), str):
                continue
            o = {'t': str(e['t'])[:19] if (not stamp and e.get('t')) else t}
            for k, v in e.items():
                if k == 't' or not isinstance(k, str) or len(k) > 16:
                    continue
                if isinstance(v, bool) or isinstance(v, (int, float)):
                    o[k] = v
                elif isinstance(v, str):
                    o[k] = v[:200]
            lines.append(json.dumps(o, ensure_ascii=False))
        if not lines:
            return 0
        with self.lock:
            g_makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, 'a', encoding='utf-8', newline='\n') as f:
                f.write(redact('\n'.join(lines)) + '\n')
        return len(lines)

    def read(self):
        try:
            st = os.stat(self.path)
        except OSError:
            return []
        sig = (st.st_mtime_ns, st.st_size)
        if self._cache[0] == sig:
            return self._cache[1]
        out = []
        with self.lock:
            try:
                with open(self.path, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            e = json.loads(line)
                        except ValueError:
                            continue
                        t = local_time(e.get('t')) if isinstance(e, dict) else None
                        if t:
                            e['_t'] = t
                            out.append(e)
            except OSError:
                return []
        self._cache = (sig, out)
        return out

    def backfill(self, projects):
        if self.exists():
            return 0
        ev = []
        iso = lambda v, d=None: (local_time(v) or d or datetime.datetime.now()).isoformat(timespec='seconds')
        for pr in projects:
            rec = load_json(os.path.join(pr.data_dir(), '결정기록.json'), {})
            if not isinstance(rec, dict):
                continue
            pid = pr.rec['id']
            rows = [(r, False) for r in rec.get('log', []) if isinstance(r, dict)]
            rows += [(c['row'], True) for c in rec.get('ceo', []) if isinstance(c, dict) and isinstance(c.get('row'), dict)]
            for r, waiting in rows:
                if r.get('demo'):
                    continue
                t0 = iso(r.get('time'))
                t1 = iso(r.get('doneAt'), local_time(r.get('time')))
                base = {'pid': pid, 'seat': str(r.get('seat') or ''), 'src': 'backfill'}
                for st in r.get('steps') or []:
                    if not isinstance(st, dict):
                        continue
                    ev.append(dict(base, t=t0, ev='call', eng='local' if st.get('engine') == 'local' else 'jev', kind='judge',
                                   tok=int(st.get('tokens') or 0), ms=int(st.get('ms') or 0)))
                    o = st.get('other')
                    if isinstance(o, dict) and not o.get('error'):
                        ev.append(dict(base, t=t0, ev='call', eng='local' if o.get('engine') == 'local' else 'jev', kind='judge', tok=0, ms=int(o.get('ms') or 0)))
                if r.get('sample') or r.get('trial'):
                    continue
                key = str(r.get('key') or r.get('uid') or '')
                if r.get('sentToAuthor') or waiting:
                    ev.append(dict(base, t=t0, ev='desk', key=key, w=weight_key(r)))
                if waiting:
                    continue
                if r.get('decidedBy') == 'author':
                    ev.append(dict(base, t=t1, ev='answer', key=key, dec=str(r.get('decision') or '')))
                elif r.get('status') == 'done':
                    ev.append(dict(base, t=t1, ev='auto', key=key, dec=str(r.get('decision') or '')))
                    fb = r.get('feedback')
                    if isinstance(fb, dict) and fb.get('verdict') in ('good', 'bad'):
                        ev.append(dict(base, t=iso(fb.get('savedAt'), local_time(r.get('doneAt'))), ev='review', key=key, v=fb['verdict']))
        ev.sort(key=lambda e: e['t'])
        if not ev:
            g_makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, 'a', encoding='utf-8'):
                pass
            return 0
        return self.add(ev, stamp=False)

    def summary(self, days=30):
        now_t = datetime.datetime.now()
        since = now_t - datetime.timedelta(days=days)
        ev = self.read()

        def blank():
            return {'final': {}, 'verdict': {}, 'jev_calls': 0, 'jev_tokens': 0, 'local_calls': 0, 'weigh_calls': 0, 'quick_calls': 0}
        tot, per = blank(), {}
        hours = [(now_t - datetime.timedelta(hours=i)).strftime('%Y-%m-%d %H') for i in range(23, -1, -1)]
        d7 = [(now_t - datetime.timedelta(days=i)).strftime('%Y-%m-%d') for i in range(6, -1, -1)]
        d30 = [(now_t - datetime.timedelta(days=i)).strftime('%Y-%m-%d') for i in range(29, -1, -1)]
        months, y, m = [], now_t.year, now_t.month
        for _ in range(12):
            months.append('%04d-%02d' % (y, m))
            m -= 1
            if m == 0:
                y, m = y - 1, 12
        months.reverse()
        series = {'24h': {k: [0, 0, 0] for k in hours}, '7d': {k: [0, 0, 0] for k in d7}, '30d': {k: [0, 0, 0] for k in d30}, '12m': {k: [0, 0, 0] for k in months}}
        fmt = {'24h': '%Y-%m-%d %H', '7d': '%Y-%m-%d', '30d': '%Y-%m-%d', '12m': '%Y-%m'}
        first = ''
        for e in ev:
            t, kind, pid = e['_t'], e.get('ev'), str(e.get('pid') or '')
            if not first:
                first = t.strftime('%Y-%m-%d')
            if kind == 'call':
                jev = e.get('eng') != 'local'
                tok = int(e.get('tok') or 0) if isinstance(e.get('tok'), (int, float)) else 0
                for rng, f in fmt.items():
                    b = series[rng].get(t.strftime(f))
                    if b is not None:
                        if jev:
                            b[0] += 1
                            b[1] += tok
                        else:
                            b[2] += 1
            if t < since:
                continue
            for box in (tot, per.setdefault(pid, blank())):
                if kind == 'call':
                    if e.get('eng') == 'local':
                        box['local_calls'] += 1
                    else:
                        box['jev_calls'] += 1
                        box['jev_tokens'] += int(e.get('tok') or 0) if isinstance(e.get('tok'), (int, float)) else 0
                    if e.get('kind') == 'weigh':
                        box['weigh_calls'] += 1
                    elif e.get('kind') == 'quick':
                        box['quick_calls'] += 1
                    continue
                key = pid + '|' + str(e.get('key') or '')
                if kind == 'auto':
                    box['final'][key] = 'auto'
                elif kind == 'desk':
                    box['final'][key] = 'desk'
                elif kind == 'answer':
                    box['final'][key] = 'author'
                elif kind == 'review':
                    if e.get('v') in ('good', 'bad'):
                        box['verdict'][key] = e['v']
                    else:
                        box['verdict'].pop(key, None)

        def rate(a, b):
            return round(a / b, 4) if b else None

        def close(box):
            f, v = box['final'], box['verdict']
            auto = [k for k in f if f[k] == 'auto']
            desk = sum(1 for k in f if f[k] == 'desk')
            author = sum(1 for k in f if f[k] == 'author')
            rated = [k for k in auto if k in v]
            good = sum(1 for k in rated if v[k] == 'good')
            n = len(auto) + desk + author
            return {'items': n, 'auto': len(auto), 'desk': desk, 'author': author, 'reviewed': len(rated), 'good': good, 'bad': len(rated) - good,
                    'answer_rate': rate(author + len(rated), n), 'self_rate': rate(len(auto), n), 'accuracy': rate(good, len(rated)),
                    'jev_calls': box['jev_calls'], 'jev_tokens': box['jev_tokens'], 'jev_avg': round(box['jev_tokens'] / box['jev_calls']) if box['jev_calls'] else None,
                    'local_calls': box['local_calls'], 'weigh_calls': box['weigh_calls']}
        lab = {'24h': lambda k: k[11:] + '시', '7d': lambda k: k[5:], '30d': lambda k: k[5:], '12m': lambda k: k[2:]}
        out = close(tot)
        out.update({'days': days, 'since': first, 'events': len(ev), 'by_project': {pid: close(b) for pid, b in per.items()},
                    'series': {rng: [{'key': k, 'label': lab[rng](k), 'jev': v[0], 'tokens': v[1], 'local': v[2]} for k, v in series[rng].items()] for rng in series}})
        return out


def owner_word(v, n):
    ""
    return re.sub(r'\s+', ' ', re.sub(r'[\r\n\t|`<>\\"「」『』]', ' ', str(v or ''))).strip()[:n]


def josa(word, a, b):
    ""
    t = re.sub(r'[^0-9A-Za-z가-힣]', '', str(word or ''))
    if not t or not ('가' <= t[-1] <= '힣'):
        return '%s(%s)' % (a, b)
    jong = (ord(t[-1]) - 0xAC00) % 28
    return b if not jong or (a == '으로' and jong == 8) else a


_OWNER_KEEP = re.compile(r'「[^」\n]*」|『[^』\n]*』|`[^`\n]*`|(?:(?<![0-9A-Za-z가-힣])\d\d |_)[^\n「」『』·,()]{0,48}?\.(?:md|json|txt|bat|py|html|jsonl)\b|[^\s\\/:*?"<>|「」『』()]*\.(?:md|json|txt|bat|py|html|jsonl)\b|작가공방')
_OWNER_V = (('가', '이', '가'), ('는', '은', '는'), ('를', '을', '를'), ('와', '과', '와'), ('로', '으로', '로'), ('라고', '이라고', '라고'), ('랑', '이랑', '랑'), ('야', '이야', '야'), ('여', '이여', '여'))
_OWNER_C = (('이', '이', '가'), ('은', '은', '는'), ('을', '을', '를'), ('과', '과', '와'), ('으로', '으로', '로'), ('이라고', '이라고', '라고'), ('이랑', '이랑', '랑'))
_OWNER_RE = re.compile(r'(?<![가-힣])(작가님|작가 책상|작가전담|작가)(이라고|이랑|으로|라고|이|은|을|과|가|는|를|와|로|랑|야|여)?(?=[^가-힣]|$|[가-힣])')


def owner_text(text, o):
    ""
    if not text or not o:
        return text
    word = {'작가님': o.get('call') or '작가님', '작가 책상': o.get('desk') or '작가 책상', '작가전담': o.get('team') or '작가전담', '작가': o.get('title') or '작가'}
    if all(word[k] == k for k in word):
        return text

    def one(m):
        w, p = m.group(1), m.group(2) or ''
        new = word[w]
        if p:
            table = _OWNER_C if w == '작가전담' else _OWNER_V
            if w == '작가 책상':
                table = _OWNER_V if p in ('가', '는', '를', '와', '로', '라고', '랑', '야', '여') else _OWNER_C
            elif w == '작가님':
                table = _OWNER_C if p in ('이', '은', '을', '과', '으로', '이라고', '이랑') else _OWNER_V
            hit = next((x for x in table if x[0] == p), None)
            if hit:
                p = josa(new, hit[1], hit[2])
        return new + p

    out, pos = [], 0
    for m in _OWNER_KEEP.finditer(text):
        out.append(_OWNER_RE.sub(one, text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_OWNER_RE.sub(one, text[pos:]))
    return ''.join(out)


def owner_title_of(call):
    ""
    t = re.sub(r'\s*님$', '', owner_word(call, OWNER_LIMIT['call'])).strip()
    return t[:OWNER_LIMIT['title']] or OWNER_DEFAULT['title']


class Owner:
    ""

    def __init__(self, hub):
        self.hub = hub
        self.path = os.path.join(os.path.dirname(os.path.abspath(hub.reg.path)), OWNER_FILE)

    @staticmethod
    def _load(p):
        d = load_json(p, None)
        return d if isinstance(d, dict) and d.get('format') == 'gongbang-owner' else None

    @staticmethod
    def _guard(*vals):
        for v in vals:
            if redact(str(v or '')) != str(v or '') or MCP_KEY_RE.search(str(v or '')):
                raise HubError(400, '키 · 열쇠로 보이는 글은 적지 않습니다')

    def base(self):
        d = self._load(self.path)
        out = dict(OWNER_DEFAULT, asked=bool(d) or os.environ.get('GONGBANG_OWNER_ASKED') == '1', updated='')
        if d:
            call = owner_word(d.get('call'), OWNER_LIMIT['call'])
            if call:
                out['call'] = call
            out['title'] = owner_word(d.get('title'), OWNER_LIMIT['title']) or owner_title_of(out['call'])
            if d.get('tone') in OWNER_TONES:
                out['tone'] = d['tone']
            out['about'] = re.sub(r'[ \t]+', ' ', str(d.get('about') or '').replace('\r', '')).strip()[:OWNER_LIMIT['about']]
            out['updated'] = str(d.get('updated') or '')[:19]
        out['guide'] = self.guide_of(d) if d or os.environ.get('GONGBANG_OWNER_ASKED') != '1' else {'step': 3, 'judge': '', 'done': True, 'later': False, 'old': True}
        return out

    @staticmethod
    def guide_of(d):
        ""
        if not d:
            return {'step': 1, 'judge': '', 'done': False, 'later': False, 'old': False}
        g = d.get('guide')
        if not isinstance(g, dict):
            return {'step': 3, 'judge': '', 'done': True, 'later': False, 'old': True}
        step = g.get('step') if isinstance(g.get('step'), int) and 1 <= g.get('step') <= 3 else 1
        return {'step': step, 'judge': g.get('judge') if g.get('judge') in GUIDE_JUDGES else '', 'done': bool(g.get('done')), 'later': bool(g.get('later')), 'old': False}

    def guide_save(self, body):
        body = body if isinstance(body, dict) else {}
        d = self._load(self.path)
        if not d:
            raise HubError(409, '부르는 말을 먼저 정해 주세요 (처음 켜기 안내 1단계)')
        g = self.guide_of(d)
        if body.get('judge') is not None:
            if body.get('judge') not in GUIDE_JUDGES:
                raise HubError(400, '판정 모델은 님블 · Jev · 나중에 가운데 하나입니다')
            g['judge'] = body['judge']
        if body.get('step') is not None:
            if not isinstance(body.get('step'), int) or not 1 <= body['step'] <= 3:
                raise HubError(400, '안내의 단계는 1 · 2 · 3 입니다')
            g['step'] = body['step']
        for k in ('done', 'later'):
            if body.get(k) is not None:
                g[k] = bool(body[k])
        d['guide'] = {k: g[k] for k in ('step', 'judge', 'done', 'later')}
        d['updated'] = now()
        write_atomic(self.path, json.dumps(d, ensure_ascii=False, indent=2) + '\n')
        return self.base()

    def base_save(self, body):
        body = body if isinstance(body, dict) else {}
        call = owner_word(body.get('call'), OWNER_LIMIT['call'])
        if not call:
            raise HubError(400, '부르는 말을 적어 주세요 (예: 작가님)')
        title = owner_word(body.get('title'), OWNER_LIMIT['title']) or owner_title_of(call)
        tone = body.get('tone') if body.get('tone') in OWNER_TONES else OWNER_DEFAULT['tone']
        about = re.sub(r'[ \t]+', ' ', str(body.get('about') or '').replace('\r', '')).strip()[:OWNER_LIMIT['about']]
        self._guard(call, title, about)
        old = self._load(self.path)
        guide = (old.get('guide') if isinstance(old.get('guide'), dict) else None) if old else {'step': 2, 'judge': '', 'done': False, 'later': False}
        write_atomic(self.path, json.dumps(dict({
            'format': 'gongbang-owner', 'version': 1, 'updated': now(),
            'how': '이 작가공방을 쓰는 사람의 기본 정보입니다 — 처음 켤 때 한 번 묻고, 화면의 「설정」에서 고칩니다. call 은 AI(대화방 · 화면)가 부르는 말, title 은 자리 이름에 쓰는 말(「<title> 책상」 · 「<title>전담」), '
                   'tone 은 말투, about 은 알아 둘 것입니다. 프로젝트마다 따로 정한 값은 그 프로젝트 자료 폴더의 같은 이름 파일에 있습니다. 대화방은 읽기만 합니다.',
            'call': call, 'title': title, 'tone': tone, 'about': about}, **({'guide': guide} if guide else {})), ensure_ascii=False, indent=2) + '\n')
        return self.base()

    def own_path(self, pr):
        return os.path.join(pr.data_dir(), OWNER_FILE)

    def own(self, pr):
        d = self._load(self.own_path(pr)) or {}
        return {k: owner_word(d.get(k), OWNER_LIMIT[k]) for k in ('call', 'desk', 'team')}

    def of(self, pr):
        ""
        b, o = self.base(), self.own(pr)
        call = o['call'] or b['call']
        title = owner_title_of(o['call']) if o['call'] else b['title']
        return {'call': call, 'title': title, 'tone': b['tone'], 'about': b['about'], 'asked': b['asked'],
                'desk': o['desk'] or (title + ' 책상')[:OWNER_LIMIT['desk']], 'team': o['team'] or (title + '전담')[:OWNER_LIMIT['team']],
                'own': o, 'base': {'call': b['call'], 'title': b['title']}, 'sig': self.sig(pr)}

    def own_save(self, pr, body):
        body = body if isinstance(body, dict) else {}
        if not ALLOW.ok(pr.data_dir()):
            raise HubError(403, '「건드릴 수 있는 폴더」 목록 밖이라 적지 않습니다')
        o = {k: owner_word(body.get(k), OWNER_LIMIT[k]) for k in ('call', 'desk', 'team')}
        self._guard(*o.values())
        p = self.own_path(pr)
        if not any(o.values()):
            if not os.path.isfile(p):
                return self.of(pr)
        g_makedirs(pr.data_dir(), exist_ok=True)
        write_atomic(p, json.dumps({
            'format': 'gongbang-owner', 'version': 1, 'updated': now(),
            'how': '이 프로젝트만의 값입니다 — 작가가 화면의 「팀원 관리」에서 고칩니다. 비운 칸은 이 PC 의 처음 값(_작가공방\\05_프로젝트 목록\\기본 정보.json)을 따릅니다. '
                   'call 은 이 프로젝트에서 부르는 말, desk 는 「작가 책상」 자리의 이름표, team 은 「작가전담」 자리의 이름표입니다. 서류 · 기록의 말(작가 · 작가전담)은 바뀌지 않습니다. 대화방은 읽기만 합니다.',
            'call': o['call'], 'desk': o['desk'], 'team': o['team']}, ensure_ascii=False, indent=2) + '\n')
        return self.of(pr)

    def sig(self, pr=None):
        parts = []
        for p in [self.path] + ([self.own_path(pr)] if pr else []):
            try:
                st = os.stat(p)
                parts.append('%d|%d' % (st.st_mtime_ns, st.st_size))
            except OSError:
                parts.append('-')
        return hashlib.sha1('\n'.join(parts).encode('utf-8')).hexdigest()[:12]

    def lines(self, pr):
        ""
        o = self.of(pr)
        out = ['이 작가공방을 쓰는 사람을 **「%s」** %s 부릅니다 — 말투는 %s.' % (o['call'], josa(o['call'], '이라고', '라고'), '존댓말' if o['tone'] == '존댓말' else '편한 말(반말)')]
        if o['about']:
            out.append('알아 둘 것: ' + o['about'].replace('\n', ' / '))
        if o['desk'] != '작가 책상' or o['team'] != AUTHOR_TEAM:
            out.append('이 프로젝트의 자리 이름: 「%s」(작가 책상) · 「%s」(작가전담) — 화면의 이름표와 대화에서 부르는 말입니다. 지침 글은 이 이름으로 쓰여 있고, 「…」 안의 이름표(「작가의 말」 · 「작가 지시」 · 「작가가 정함」 …)와 인수인계 문서 · 기록의 「작가」 · 「작가전담」은 이 사람과 이 자리를 가리킵니다.' % (o['desk'], o['team']))
        elif o['call'] != OWNER_DEFAULT['call']:
            out.append('지침 글은 「%s」(으)로 쓰여 있고, 「…」 안의 이름표(「작가의 말」 · 「작가 지시」 · 「작가가 정함」 …)와 인수인계 문서 · 기록에 적힌 「작가」도 이 사람을 가리킵니다.' % o['title'])
        return out


def _tail2(p):
    ""
    segs = [x for x in re.split(r'[\\/]+', str(p or '').strip()) if x]
    return '\\'.join(segs[-2:])


class Quick:
    ""

    def __init__(self, hub):
        self.hub = hub
        self.lock = threading.Lock()
        self.slock = threading.Lock()
        self.recs = {}
        self.order = []
        self.cache = {}

    @staticmethod
    def _items(raw, what):
        if isinstance(raw, str):
            s = raw.strip()
            if s.startswith('['):
                try:
                    raw = json.loads(s)
                except ValueError:
                    raise HubError(400, '%s 를 읽지 못했습니다 — 목록(배열)으로 넣습니다' % what)
            else:
                raw = [x for x in s.splitlines() if x.strip()]
        if not isinstance(raw, list):
            raise HubError(400, '%s 는 목록(배열)으로 넣습니다' % what)
        return raw

    @staticmethod
    def _id(v, n, prefix, seen):
        t = re.sub(r'[^0-9A-Za-z가-힣_.\-]', '', str(v or ''))[:24] or ('%s%d' % (prefix, n))
        if t in seen:
            raise HubError(400, '번호가 겹칩니다: ' + t)
        seen.add(t)
        return t

    def clean_checks(self, raw):
        out, seen = [], set()
        for c in self._items(raw, 'checks'):
            cid, text, tag = '', c, ''
            if isinstance(c, dict):
                cid, text = c.get('id'), c.get('text') or c.get('check') or ''
                tag = re.sub(r'\s+', ' ', str(c.get('tag') or c.get('concept') or c.get('개념') or '')).strip().lstrip('#').strip()
            text = re.sub(r'\s+', ' ', str(text or '')).strip()
            if not text:
                continue
            if len(text) > QUICK_MAX_TEXT:
                raise HubError(400, '체크 문장은 %d자까지입니다 (%d번째: %d자)' % (QUICK_MAX_TEXT, len(out) + 1, len(text)))
            if len(tag) > QUICK_TAG_MAX:
                raise HubError(400, '체크의 개념(tag)은 %d자까지입니다 (%d번째: %s)' % (QUICK_TAG_MAX, len(out) + 1, tag[:40]))
            item = {'id': self._id(cid, len(out) + 1, 'c', seen), 'text': text}
            if tag:
                item['tag'] = tag
            out.append(item)
        if not out:
            raise HubError(400, '체크 문장이 없습니다 — checks 에 문장 목록을 넣습니다 (예: ["시작할 때 어떤 사람이 될지 고른다", …])')
        if len(out) > QUICK_MAX_CHECKS:
            raise HubError(400, '한 장의 체크는 %d개까지입니다 (%d개) — 검사지를 나눠 내세요' % (QUICK_MAX_CHECKS, len(out)))
        return out

    def clean_targets(self, raw):
        out, seen = [], set()
        for x in self._items(raw, 'targets'):
            if not isinstance(x, dict):
                raise HubError(400, 'targets 의 한 칸은 {"name": 대상 이름, "evidence": 근거 글} 입니다')
            name = re.sub(r'\s+', ' ', str(x.get('name') or '')).strip()[:80]
            ev = str(x.get('evidence') or x.get('text') or '').replace('\r\n', '\n').strip()
            if not name or not ev:
                raise HubError(400, '대상마다 이름(name)과 근거 글(evidence)이 있어야 합니다 (%d번째)' % (len(out) + 1))
            if redact(ev) != ev or redact(name) != name:
                raise HubError(400, '근거 글에 키나 MCP 열쇠가 적혀 있습니다 — 그 줄을 지우고 다시 내세요 (%s)' % name)
            cut = len(ev) > QUICK_MAX_EVIDENCE
            out.append({'id': self._id(x.get('id'), len(out) + 1, 't', seen), 'name': name, 'evidence': ev[:QUICK_MAX_EVIDENCE], 'chars': len(ev), 'cut': cut})
        if not out:
            raise HubError(400, '대상이 없습니다 — targets 에 [{"name": …, "evidence": …}] 를 넣습니다')
        if len(out) > QUICK_MAX_TARGETS:
            raise HubError(400, '한 장의 대상은 %d개까지입니다 (%d개) — 검사지를 나눠 내세요' % (QUICK_MAX_TARGETS, len(out)))
        return out

    def day_dir(self, pr, day):
        return os.path.join(pr.data_dir(), QUICK_DIR, day)

    def day_use(self, pr, day):
        ""
        sheets, calls, ids = 0, 0, set()
        d = self.day_dir(pr, day)
        try:
            names = [n for n in os.listdir(d) if n.endswith('.json')]
        except OSError:
            names = []
        for n in names:
            j = load_json(os.path.join(d, n), {})
            if isinstance(j, dict) and j.get('format') == 'gongbang-quick':
                sheets += 1
                ids.add(j.get('id'))
                calls += max(int(j.get('calls') or 0), int(j.get('planned') or 0) if j.get('status') == 'running' else 0)
        with self.lock:
            for r in self.recs.values():
                if r['pid'] == pr.rec['id'] and r['day'] == day and r['id'] not in ids:
                    sheets += 1
                    calls += max(r['calls'], r['planned'] if r['status'] == 'running' else 0)
        return {'sheets': sheets, 'calls': calls}

    def start(self, pr, seat, body):
        checks = self.clean_checks(body.get('checks'))
        targets = self.clean_targets(body.get('targets'))
        mi = pr.mode_info()
        mode = mi.get('mode') if mi.get('mode') in ('jev', 'local', 'both') else 'jev'
        eng = 'local' if mode == 'local' else 'jev'
        lname = str(mi.get('local_model') or 'nimble').strip()[:60] or 'nimble'
        purpose = re.sub(r'\s+', ' ', str(body.get('purpose') or body.get('의도') or '')).strip()
        if len(purpose) < QUICK_PURPOSE_MIN:
            raise HubError(400, '의도(purpose)를 적어 주세요 — 이 검사지로 무엇을 알려고 하는지 한두 문장(%d~%d자). 작가님이 화면의 「간이 검사지」 칸에서 봅니다. '
                                '예: 「오늘 아침 인기 게임 15편이 고정 기준표의 재미 기준을 얼마나 채우는지 보려고」' % (QUICK_PURPOSE_MIN, QUICK_PURPOSE_MAX))
        if len(purpose) > QUICK_PURPOSE_MAX:
            raise HubError(400, '의도(purpose)는 %d자까지입니다 (%d자)' % (QUICK_PURPOSE_MAX, len(purpose)))
        if redact(purpose) != purpose:
            raise HubError(400, '의도에 키나 MCP 열쇠가 적혀 있습니다 — 그 부분을 지우고 다시 내세요')
        if not seat:
            want = str(body.get('tab') or '').strip()
            raise HubError(400, ('그 탭을 이 프로젝트에서 찾지 못했습니다: %s — ' % want[:40] if want else '')
                           + 'tab 에 이 방의 탭 이름(또는 닉네임)을 넣어 주세요 — 누가 돌렸는지 작가님이 화면에서 보고, 끝난 뒤 그 팀원이 평가를 적습니다.')
        try:
            sure = max(0.0, min(0.95, float(body.get('sure') or 0)))
        except (TypeError, ValueError):
            sure = 0.0
        if not ALLOW.ok(pr.data_dir()):
            raise HubError(403, '「건드릴 수 있는 폴더」 목록 밖이라 결과를 적지 못합니다 — 검사지를 내지 않았습니다.')
        if eng == 'jev' and not api_key():
            raise HubError(400, '이 PC 의 작가공방에 Jev 열쇠(환경변수 %s)가 보이지 않습니다 — 이 프로젝트의 판정 방식(%s)으로 물을 수 없어 검사지를 내지 않았습니다. 다른 채점자로 바꾸세요.'
                           % (KEY_ENV, self.mode_kr(mode, mi.get('both'))))
        model = lname if eng == 'local' else self.hub.jev.model
        if eng == 'local':
            if not self.hub.local.up():
                raise HubError(503, '이 PC 의 Ollama(님블)가 켜져 있지 않습니다 — 이 프로젝트의 판정 방식이 「님블만」이라 검사지를 내지 않았습니다. 다른 채점자로 바꾸세요.')
            model = self.hub.local.resolve(model) or self.hub.local.resolve(model, True) or model
        shadow, shadow_note = None, ''
        if mode == 'both':
            if self.hub.local.up():
                shadow = {'engine': 'local', 'model': self.hub.local.resolve(lname) or self.hub.local.resolve(lname, True) or lname}
            else:
                shadow_note = '이 PC 의 님블(Ollama)이 꺼져 있어 같이 재지 못했습니다 — Jev 만으로 매겼습니다'
        waiting = self.unreviewed(pr, seat)
        if len(waiting) >= QUICK_UNREVIEWED_MAX:
            raise HubError(409, '이 탭(%s)이 평가를 적지 않은 간이 검사지가 %d장입니다 — 결과를 보고 평가를 먼저 적어 주세요: gongbang_quick 에 sheet=<번호> · review=<평가 글> '
                                '(판정과 다르게 본 칸이 있으면 disagree=[{"target": "t1", "check": "c2", "mine": "X", "why": "…"}]). 평가를 적으면 다시 낼 수 있습니다. 평가를 기다리는 것: %s'
                           % (seat.get('name'), len(waiting), ' · '.join(waiting[:QUICK_UNREVIEWED_MAX])))
        chunks = (len(checks) + QUICK_CHUNK - 1) // QUICK_CHUNK
        planned = len(targets) * chunks
        day = time.strftime('%Y%m%d')
        use = self.day_use(pr, day)
        if use['sheets'] + 1 > QUICK_DAY_SHEETS or use['calls'] + planned > QUICK_DAY_CALLS:
            raise HubError(409, '오늘 이 프로젝트의 간이 검사지가 한도에 닿습니다 — 검사지 %d/%d장 · 판정 모델을 부른 수 %d+%d/%d. 내일 다시 내거나 다른 채점자로 바꾸세요.'
                           % (use['sheets'], QUICK_DAY_SHEETS, use['calls'], planned, QUICK_DAY_CALLS))
        title = first_line(body.get('title'), 60) or '간이 검사지'
        sid = 'q' + time.strftime('%Y%m%d-%H%M%S') + '-' + os.urandom(2).hex()
        safe = re.sub(r'[<>:"/\\|?*\x00-\x1f\[\]]', ' ', title).strip(' .')[:50] or '간이 검사지'
        base = os.path.join(self.day_dir(pr, day), '%s_%s [%s]' % (time.strftime('%H%M%S'), safe, sid))
        rec = {'id': sid, 'pid': pr.rec['id'], 'day': day, 'title': title, 'seat': (seat or {}).get('name') or '', 'seat_id': (seat or {}).get('id') or '', 'purpose': purpose, 'review': None,
               'version': 2, 'engine': eng, 'model': model, 'sure': sure, 'mode': mode, 'both': mi.get('both') or '', 'shadow': shadow, 'shadow_note': shadow_note, 'shadow_calls': 0,
               'made': now(), 'done': '', 'status': 'running', 'planned': planned, 'calls': 0, 'tokens': 0, 'ms': 0, 'checks': checks,
               'targets': [{'id': t['id'], 'name': t['name'], 'chars': t['chars'], 'cut': t['cut'], 'state': 'wait', 'answers': {}, 'error': '', 'tokens': 0, 'ms': 0} for t in targets],
               'closed': False, 'base': base, 'shown': '\\'.join([pr.data_name(), QUICK_DIR, day, os.path.basename(base)]), 'ev': {t['id']: t['evidence'] for t in targets}}
        with self.lock:
            self.recs[sid] = rec
            self.order.append(sid)
            while len(self.order) > QUICK_KEEP:
                old = self.order.pop(0)
                if self.recs.get(old, {}).get('status') != 'running':
                    self.recs.pop(old, None)
        self.save(rec)
        if seat:
            self.hub.work.start(pr, seat, '간이 검사지 — ' + title[:40], None, '간이 검사지', soft=True)
        threading.Thread(target=self.run, args=(pr, seat, rec), daemon=True).start()
        return rec

    def ask(self, rec, name, ev, part, eng=None, model=None):
        eng, model = eng or rec['engine'], model or rec['model']
        state = {'request': {'title': rec['title'],
                             'question': 'Check each statement against the evidence about one target (%s). Judge only from the evidence; do not guess beyond it.' % name,
                             'proposal': ''},
                 'evidence': [{'source': name, 'text': ev}]}
        qs = {}
        for i, c in enumerate(part):
            qs['q%d' % (i + 1)] = {'type': 'choice', 'instructions': 'Target: %s\nStatement: %s' % (name, c['text']), 'criteria': dict(QUICK_CRIT)}
        if eng == 'jev':
            r = self.hub.jev.ask(state, qs)
        else:
            r = self.hub.local.ask(model, state, qs, 300)
        self.hub.note_call(eng, {'pid': rec['pid'], 'seat': rec['seat'], 'kind': 'quick'}, r)
        out = {}
        for i, c in enumerate(part):
            a = (r.get('answers') or {}).get('q%d' % (i + 1))
            out[c['id']] = self.read_answer(a, rec['sure'])
        return out, int((r.get('usage') or {}).get('input_tokens') or 0), int(r.get('ms') or 0), r.get('model') or ''

    @staticmethod
    def read_answer(a, sure=0.0):
        ""
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        if not isinstance(a, dict):
            return {'v': '!', 'why': '답 없음'}
        if num(a.get('noul')):
            y = float(a['noul'])
            v = 'O' if y >= 0.65 else ('X' if y <= 0.35 else '?')
            return {'v': v, 'c': v, 'p': round(y if v == 'O' else (1 - y if v == 'X' else max(y, 1 - y)), 3), 'po': round(y, 3), 'px': round(1 - y, 3)}
        pr_ = a.get('probabilities') if isinstance(a.get('probabilities'), dict) else {}
        ch = str(a.get('choice') or '')
        o = {'v': QUICK_MARK.get(ch, '?')}
        o['c'] = o['v']
        if ch not in QUICK_MARK:
            o['why'] = '모르는 답(%s)' % ch[:20]
        p = pr_.get(ch)
        if num(p):
            o['p'] = round(float(p), 3)
        for k, s in (('o', 'po'), ('x', 'px'), ('unknown', 'pu')):
            if num(pr_.get(k)):
                o[s] = round(float(pr_[k]), 3)
        if num(a.get('confidence')):
            o['conf'] = round(float(a['confidence']), 3)
        if sure and o['v'] in ('O', 'X') and (not num(p) or float(p) < sure):
            o['v'], o['low'] = '?', True
        return o

    def run(self, pr, seat, rec):
        from concurrent.futures import ThreadPoolExecutor
        ev = rec.pop('ev', {})
        parts = [rec['checks'][i:i + QUICK_CHUNK] for i in range(0, len(rec['checks']), QUICK_CHUNK)]

        def one(t):
            with self.lock:
                t['state'] = 'asking'
            for part in parts:
                try:
                    got, tok, ms, model = self.ask(rec, t['name'], ev.get(t['id'], ''), part)
                except Exception as e:
                    with self.lock:
                        t['error'] = e.msg if isinstance(e, HubError) else scrub('작가공방 안에서 문제가 생겼습니다: %s' % e)
                        for c in part:
                            t['answers'][c['id']] = {'v': '!', 'why': '묻지 못함'}
                        if isinstance(e, HubError):
                            rec['calls'] += 1
                    continue
                with self.lock:
                    t['answers'].update(got)
                    t['tokens'] += tok
                    t['ms'] += ms
                    rec['calls'] += 1
                    rec['tokens'] += tok
                    rec['ms'] = max(rec['ms'], t['ms'])
                    if model:
                        rec['model'] = model
                if rec.get('shadow'):
                    try:
                        sg, _tok, _ms, smodel = self.ask(rec, t['name'], ev.get(t['id'], ''), part, rec['shadow']['engine'], rec['shadow']['model'])
                        with self.lock:
                            t.setdefault('shadow', {}).update(sg)
                            rec['shadow_calls'] += 1
                            if smodel:
                                rec['shadow']['model'] = smodel
                    except Exception as e:
                        with self.lock:
                            t['shadow_error'] = e.msg if isinstance(e, HubError) else scrub('작가공방 안에서 문제가 생겼습니다: %s' % e)
            with self.lock:
                t['state'] = 'done' if not t['error'] else 'failed'
            try:
                self.save(rec)
            except OSError:
                pass

        try:
            with ThreadPoolExecutor(max_workers=QUICK_PAR) as pool:
                list(pool.map(one, rec['targets']))
        finally:
            with self.lock:
                bad = [t for t in rec['targets'] if t['state'] != 'done']
                rec['done'] = now()
                rec['status'] = 'done' if not bad else ('failed' if len(bad) == len(rec['targets']) else 'partial')
            try:
                self.save(rec)
            except OSError:
                pass
            rec['closed'] = True
            if seat:
                self.hub.work.stop(pr, seat, ('간이 검사지',))

    @staticmethod
    def counts(t):
        n = {'O': 0, 'X': 0, '?': 0, '!': 0}
        for a in t['answers'].values():
            n[a.get('v', '?')] = n.get(a.get('v', '?'), 0) + 1
        return n

    def public(self, rec):
        return {k: v for k, v in rec.items() if k not in ('ev', 'base', 'closed')}

    @staticmethod
    def points(a):
        ""
        if not isinstance(a, dict) or a.get('v') in (None, '!'):
            return None
        c = a.get('c') or a.get('v')
        p = a.get('p')
        p = float(p) if isinstance(p, (int, float)) and not isinstance(p, bool) else None
        if c == 'O':
            if p is not None and p >= 0.70:
                return 1.0
            if p is None or p >= 0.50:
                return 0.5
            return 0.25
        if c == 'X' and p is not None and p >= 0.70:
            return 0.0
        return 0.25

    @staticmethod
    def num_kr(x):
        return ('%.2f' % x).rstrip('0').rstrip('.') if isinstance(x, float) else str(x)

    def score(self, rec):
        checks = rec.get('checks') or []
        tags = []
        for c in checks:
            g = c.get('tag') or ''
            if g and g not in tags:
                tags.append(g)
        if tags and any(not c.get('tag') for c in checks):
            tags.append('')
        qc = {c['id']: [0, 0] for c in checks}
        rows = []
        for t in rec.get('targets') or []:
            pts, by = [], {g: [0.0, 0] for g in tags}
            ans = t.get('answers') or {}
            for c in checks:
                a = ans.get(c['id'])
                pt = self.points(a)
                if pt is None:
                    continue
                pts.append(pt)
                if tags:
                    by[c.get('tag') or ''][0] += pt
                    by[c.get('tag') or ''][1] += 1
                qc[c['id']][1] += 1
                if a.get('v') == '?':
                    qc[c['id']][0] += 1
            n = self.counts(t)
            tot = round(sum(pts), 2)
            sh = t.get('shadow') if isinstance(t.get('shadow'), dict) else None
            same = both_n = 0
            spts = []
            if sh:
                for c in checks:
                    a, b = ans.get(c['id']) or {}, sh.get(c['id']) or {}
                    if a.get('v') in ('O', 'X', '?') and b.get('v') in ('O', 'X', '?'):
                        both_n += 1
                        same += 1 if a['v'] == b['v'] else 0
                    sp = self.points(b) if b else None
                    if sp is not None:
                        spts.append(sp)
            rows.append({'id': t['id'], 'name': t['name'], 'sum': tot, 'n': len(pts), 'score': int(100.0 * tot / len(pts) + 0.5) if pts else None,
                         'o': n['O'], 'x': n['X'], 'q': n['?'], 'bang': n['!'],
                         'pair': {'same': same, 'n': both_n, 'rate': int(100.0 * same / both_n + 0.5) if both_n else None, 'score': int(100.0 * sum(spts) / len(spts) + 0.5) if spts else None,
                                  'error': t.get('shadow_error') or ''} if (sh or t.get('shadow_error')) else None,
                         'tags': [{'tag': g or '그 밖', 'sum': round(v[0], 2), 'n': v[1], 'score': int(100.0 * v[0] / v[1] + 0.5) if v[1] else None} for g, v in by.items()]})
        got = [r['score'] for r in rows if r['score'] is not None]
        ps = [r['pair'] for r in rows if r.get('pair') and r['pair']['n']]
        pn, psame = sum(p['n'] for p in ps), sum(p['same'] for p in ps)
        pair = {'same': psame, 'n': pn, 'rate': int(100.0 * psame / pn + 0.5) if pn else None, 'model': (rec.get('shadow') or {}).get('model') or '', 'note': rec.get('shadow_note') or ''} \
            if (rec.get('shadow') or rec.get('shadow_note')) else None
        return {'targets': rows, 'avg': int(float(sum(got)) / len(got) + 0.5) if got else None, 'tags': [g or '그 밖' for g in tags], 'pair': pair,
                'qchecks': [{'id': k, 'q': v[0], 'n': v[1]} for k, v in qc.items() if v[0]], 'rule': QUICK_POINTS_RULE}

    def save(self, rec):
        with self.slock:
            with self.lock:
                pub = json.loads(json.dumps(self.public(rec), ensure_ascii=False))
            self._write(rec, pub)

    def _write(self, rec, pub):
        pub.update({'format': 'gongbang-quick', 'version': pub.get('version') or 1,
                    'how': '간이 검사지 (작가공방 v2.7.9.03). 작가공방이 씁니다 — 결정도 판정도 아닌 채점이라 서류함 · 작가 책상 · 선례 · 학습자료에 들어가지 않습니다. '
                           'v: O 맞음 · X 틀림 · ? 모르겠음 · ! 묻지 못함 · c 모델이 고른 답 · p 그 답의 확률 · po · px · pu 맞음 · 틀림 · 모르겠음의 확률 · conf 모델의 신뢰도. '
                           'purpose: 돌린 팀원이 적은 의도 · review: 돌린 팀원의 평가(점수를 바꾸지 않음). 점수: ' + QUICK_POINTS_RULE})
        write_atomic(rec['base'] + '.json', json.dumps(pub, ensure_ascii=False, indent=1) + '\n')
        write_atomic(rec['base'] + '.md', self.md(pub))

    @staticmethod
    def eng_kr(rec):
        out = ('Jev' if rec.get('engine') == 'jev' else '이 PC 의 님블') + (' (%s)' % rec['model'] if rec.get('model') else '')
        sh = rec.get('shadow') if isinstance(rec.get('shadow'), dict) else None
        if sh:
            out += ' + 님블 (%s) 같이 재 보기' % (sh.get('model') or 'nimble')
        return out

    @staticmethod
    def mode_kr(mode, both=''):
        if mode == 'local':
            return '님블만'
        if mode == 'both':
            return 'Jev + 님블 (%s)' % QUICK_BOTH_KR.get(both or 'shadow', both or '같이 재 보기')
        return 'Jev만'

    def mode_line(self, rec):
        if not rec.get('mode'):
            return ''
        s = '프로젝트 판정 방식 「%s」을 따름' % self.mode_kr(rec['mode'], rec.get('both'))
        if rec['mode'] == 'both':
            s += ' — 점수는 Jev 의 답으로 · 님블은 같은 질문을 같이 재어 두 모델이 같은 답인지 남김 (점수를 바꾸지 않음)'
        if rec.get('shadow_note'):
            s += ' · ' + rec['shadow_note']
        return s

    STATUS_KR = {'running': '도는 중', 'done': '끝남', 'partial': '끝남 — 일부 대상은 묻지 못함', 'failed': '묻지 못함'}

    def md(self, rec):
        sc = self.score(rec)
        rv = rec.get('review') or None
        L = ['# 간이 검사지 — %s' % rec['title'], '',
             '- 번호: %s' % rec['id'], '- 탭: %s' % (rec['seat'] or '-'),
             '- 의도 (돌린 팀원이 적음): %s' % (rec.get('purpose') or '(적지 않음 — v2.7.9.02 때 낸 검사지)'),
             '- 판정 모델: %s' % self.eng_kr(rec)] + (['- 판정 방식: ' + self.mode_line(rec)] if rec.get('mode') else []) + [
             '- 만든 때: %s · 끝난 때: %s' % (rec['made'], rec['done'] or '아직'), '- 상태: %s' % self.STATUS_KR.get(rec['status'], rec['status']),
             '- 대상 %d · 체크 %d · 판정 모델을 부른 수 %d · 토큰 %s' % (len(rec['targets']), len(rec['checks']), rec['calls'], format(rec['tokens'], ',')),
             '- 읽는 법: O = 근거로 보아 맞음 · X = 틀림 · ? = 모르겠음(근거만으로 알 수 없음) · ! = 묻지 못함. 뒤의 숫자는 그 답의 확률(0~1). 까닭 글은 판정 모델이 쓰지 않습니다.'
             + (' 고른 답의 확률이 %.2f 아래면 ? 로 셉니다.' % rec['sure'] if rec.get('sure') else ''),
             '- 점수 매기는 법: ' + QUICK_POINTS_RULE,
             '- 이 검사지는 결정도 판정도 아닌 채점입니다 — 서류함 · 작가 책상 · 선례 · 학습자료에 들어가지 않습니다.', '', '## 한눈에 — 점수', '']
        for i, r in enumerate(sc['targets'], 1):
            if r['score'] is None:
                L.append('- %d. %s — 점수 없음 (묻지 못함)' % (i, r['name']))
                continue
            tg = ' · 개념: ' + ' · '.join('%s %s' % (g['tag'], ('%d' % g['score']) if g['score'] is not None else '-') for g in r['tags']) if r['tags'] else ''
            pr_ = r.get('pair') or {}
            pt_ = ''
            if pr_.get('n'):
                pt_ = ' · 님블과 같은 답 %d/%d칸%s' % (pr_['same'], pr_['n'], (' (님블로 매기면 %d점)' % pr_['score']) if pr_.get('score') is not None else '')
            elif pr_.get('error'):
                pt_ = ' · 님블: ' + pr_['error']
            L.append('- %d. %s — %d점 (%s / %d칸) · O %d · X %d · ? %d%s%s%s' % (i, r['name'], r['score'], self.num_kr(r['sum']), r['n'], r['o'], r['x'], r['q'],
                                                                           (' · ! %d' % r['bang']) if r['bang'] else '', tg, pt_))
        if sc['avg'] is not None and len(sc['targets']) > 1:
            L.append('- 대상 평균: %d점' % sc['avg'])
        if sc.get('pair') and sc['pair'].get('n'):
            L.append('- 같이 재 보기: Jev 와 님블이 같은 답 %d/%d칸 (%d%%) — 점수는 Jev 의 답으로만' % (sc['pair']['same'], sc['pair']['n'], sc['pair']['rate']))
        elif sc.get('pair') and sc['pair'].get('note'):
            L.append('- 같이 재 보기: ' + sc['pair']['note'])
        if sc['qchecks']:
            L.append('- ? 가 나온 체크: ' + ' · '.join('%s %d/%d' % (q['id'], q['q'], q['n']) for q in sc['qchecks']) + ' — 잦으면 근거 글로 가리기 어려운 체크입니다')
        L += ['', '## 돌린 팀원의 평가', '']
        if not rv:
            L.append('- 아직 적지 않았습니다 — 돌린 팀원이 결과를 보고 적습니다 (gongbang_quick: sheet=%s · review=<평가 글>). 평가는 점수를 바꾸지 않습니다.' % rec['id'])
        else:
            L.append('- 적은 팀원: %s · %s' % (rv.get('by') or '-', rv.get('at') or ''))
            L.append('- 판정과 같게 본 정도: %s%% (%d칸 가운데 다르게 본 칸 %d) — %s' % (rv.get('fit') if rv.get('fit') is not None else '-', rv.get('cells') or 0, rv.get('wrong') or 0, rv.get('word') or ''))
            L += ['> ' + x for x in str(rv.get('text') or '').split('\n')]
            for d in rv.get('disagree') or []:
                L.append('- 다르게 본 칸 — %s · %s: 판정 %s%s → 팀원 %s%s' % (d.get('name'), d.get('check'), d.get('judged'), (' %.2f' % d['p']) if isinstance(d.get('p'), (int, float)) else '',
                                                                   d.get('mine'), (' — ' + d['why']) if d.get('why') else ''))
            L.append('- 평가는 점수를 바꾸지 않습니다.')
        L += ['', '## 체크', '']
        qmap = {q['id']: q for q in sc['qchecks']}
        for c in rec['checks']:
            extra = (' · 개념: %s' % c['tag']) if c.get('tag') else ''
            if c['id'] in qmap:
                extra += ' · ? %d/%d 대상' % (qmap[c['id']]['q'], qmap[c['id']]['n'])
            L.append('- %s — %s%s' % (c['id'], c['text'], extra))
        L += ['', '## 대상', '']
        mine = {(d.get('target'), d.get('check')): d.get('mine') for d in ((rv or {}).get('disagree') or [])}
        smap = {r['id']: r for r in sc['targets']}
        for i, t in enumerate(rec['targets'], 1):
            n = Quick.counts(t)
            r = smap.get(t['id']) or {}
            L.append('### %d. %s — O %d · X %d · ? %d%s%s' % (i, t['name'], n['O'], n['X'], n['?'], (' · ! %d' % n['!']) if n['!'] else '',
                                                           (' · %d점' % r['score']) if r.get('score') is not None else ''))
            L.append('- 근거 글: %s자%s · 토큰 %s' % (format(t['chars'], ','), (' (앞 %s자만 물음)' % format(QUICK_MAX_EVIDENCE, ',')) if t['cut'] else '', format(t['tokens'], ',')))
            if t['error']:
                L.append('- 묻지 못함: %s' % t['error'])
            cells = []
            for c in rec['checks']:
                a = t['answers'].get(c['id'])
                if not a:
                    cells.append('%s …' % c['id'])
                else:
                    m = mine.get((t['id'], c['id']))
                    b = (t.get('shadow') or {}).get(c['id']) if isinstance(t.get('shadow'), dict) else None
                    sb = (' [님블 %s%s]' % (b.get('v', '?'), (' %.2f' % b['p']) if isinstance(b.get('p'), (int, float)) else '')) if b else ''
                    cells.append('%s %s%s%s%s' % (c['id'], a.get('v', '?'), (' %.2f' % a['p']) if isinstance(a.get('p'), (int, float)) else '', sb, (' (팀원 %s)' % m) if m else ''))
            for k in range(0, len(cells), 5):
                L.append(' · '.join(cells[k:k + 5]))
            L.append('')
        return '\n'.join(L).rstrip('\n') + '\n'

    def review(self, pr, seat, rec, body):
        if not seat:
            want = str(body.get('tab') or '').strip()
            raise HubError(400, ('그 탭을 이 프로젝트에서 찾지 못했습니다: %s — ' % want[:40] if want else '') + '평가는 tab 에 이 방의 탭 이름을 넣고 적습니다.')
        if rec.get('status') == 'running' or rec.get('closed') is False:
            raise HubError(409, '아직 도는 중인 검사지입니다 — 끝난 뒤에 평가를 적어 주세요 (sheet=%s)' % rec['id'])
        text = re.sub(r'\n{3,}', '\n\n', str(body.get('review') or '').replace('\r\n', '\n')).strip()
        if len(text) < QUICK_REVIEW_MIN:
            raise HubError(400, '평가 글(review)을 적어 주세요 — 결과가 의도대로 나왔는지, 어느 대상 · 체크가 어긋나 보이는지 짧게(%d~%d자)' % (QUICK_REVIEW_MIN, QUICK_REVIEW_MAX))
        if len(text) > QUICK_REVIEW_MAX:
            raise HubError(400, '평가 글은 %d자까지입니다 (%d자)' % (QUICK_REVIEW_MAX, len(text)))
        if redact(text) != text:
            raise HubError(400, '평가 글에 키나 MCP 열쇠가 적혀 있습니다 — 그 부분을 지우고 다시 적어 주세요')
        raw = body.get('disagree') or []
        if isinstance(raw, str):
            try:
                raw = json.loads(raw) if raw.strip() else []
            except ValueError:
                raise HubError(400, 'disagree 를 읽지 못했습니다 — [{"target": "t1", "check": "c2", "mine": "X", "why": "…"}] 꼴로 넣습니다')
        if not isinstance(raw, list):
            raise HubError(400, 'disagree 는 목록(배열)으로 넣습니다')
        tmap = {t['id']: t for t in rec['targets']}
        nmap = {t['name']: t for t in rec['targets']}
        cids = {c['id'] for c in rec['checks']}
        marks = {'o': 'O', 'x': 'X', '?': '?', 'unknown': '?', '모르겠음': '?', '맞음': 'O', '틀림': 'X'}
        dis, seen = [], set()
        for x in raw:
            if not isinstance(x, dict):
                raise HubError(400, 'disagree 의 한 칸은 {"target": …, "check": …, "mine": "O|X|?", "why": …} 입니다')
            tk, ck = str(x.get('target') or '').strip(), str(x.get('check') or '').strip()
            t = tmap.get(tk) or nmap.get(tk)
            if not t or ck not in cids:
                raise HubError(400, '다르게 본 칸을 이 검사지에서 찾지 못했습니다: target=%s · check=%s' % (tk[:40], ck[:24]))
            a = t['answers'].get(ck) or {}
            if a.get('v') in (None, '!'):
                raise HubError(400, '묻지 못한 칸은 평가하지 않습니다: %s · %s' % (t['name'], ck))
            mine = marks.get(str(x.get('mine') or '').strip().lower())
            if not mine:
                raise HubError(400, 'mine 은 O · X · ? 가운데 하나입니다 (%s · %s)' % (t['name'], ck))
            if mine == a.get('v'):
                raise HubError(400, '판정과 같은 답입니다 — 다르게 본 칸만 적습니다 (%s · %s)' % (t['name'], ck))
            if (t['id'], ck) in seen:
                continue
            seen.add((t['id'], ck))
            dis.append({'target': t['id'], 'name': t['name'], 'check': ck, 'judged': a.get('v'), 'p': a.get('p'), 'mine': mine, 'why': redact(first_line(x.get('why'), 200) or '')})
        cells = sum(1 for t in rec['targets'] for c in rec['checks'] if (t['answers'].get(c['id']) or {}).get('v') in ('O', 'X', '?'))
        fit = int(100.0 * (cells - len(dis)) / cells + 0.5) if cells else None
        word = '' if fit is None else ('잘 맞음' if fit >= 90 else ('대체로 맞음' if fit >= 70 else '어긋난 칸이 많음'))
        rv = {'text': text, 'by': seat.get('name') or '', 'by_id': seat.get('id') or '', 'at': now(), 'disagree': dis, 'cells': cells, 'wrong': len(dis), 'fit': fit, 'word': word}
        with self.lock:
            old = rec.get('review')
            if isinstance(old, dict):
                rv['before'] = ([{k: old.get(k) for k in ('by', 'at', 'fit', 'text')}] + list(old.get('before') or []))[:5]
            rec['review'] = rv
        self.save(rec)
        return rec

    def _files(self, pr, days=None):
        root = os.path.join(pr.data_dir(), QUICK_DIR)
        try:
            ds = sorted((d for d in os.listdir(root) if re.match(r'^\d{8}$', d)), reverse=True)
        except OSError:
            return []
        if days:
            ds = ds[:days]
        out = []
        for d in ds:
            try:
                names = sorted((n for n in os.listdir(os.path.join(root, d)) if n.endswith('].json')), reverse=True)
            except OSError:
                continue
            out += [os.path.join(root, d, n) for n in names]
        return out

    def _load(self, path):
        try:
            mt = os.stat(path).st_mtime_ns
        except OSError:
            return None
        with self.lock:
            c = self.cache.get(path)
        if c and c[0] == mt:
            return c[1]
        j = load_json(path, {})
        if not isinstance(j, dict) or j.get('format') != 'gongbang-quick' or not j.get('id'):
            j = None
        else:
            j['base'] = path[:-5]
        with self.lock:
            if len(self.cache) > 4000:
                self.cache.clear()
            self.cache[path] = (mt, j)
        return j

    def sheets(self, pr, days=None, limit=None):
        ""
        with self.lock:
            mem = {r['id']: r for r in self.recs.values() if r['pid'] == pr.rec['id']}
        out, seen = [], set()
        for path in self._files(pr, days):
            j = self._load(path)
            if not j or j['id'] in seen:
                continue
            seen.add(j['id'])
            r = mem.get(j['id'])
            if r:
                with self.lock:
                    j = json.loads(json.dumps(self.public(r), ensure_ascii=False))
                j['base'] = r['base']
            elif j.get('status') == 'running':
                j = dict(j, status='partial' if any(t.get('state') == 'done' for t in j.get('targets') or []) else 'failed')
            out.append(j)
            if limit and len(out) >= limit:
                break
        return out

    def unreviewed(self, pr, seat):
        sid_, name = (seat or {}).get('id') or '', (seat or {}).get('name') or ''
        return [j['id'] for j in self.sheets(pr, days=QUICK_SCAN_DAYS)
                if int(j.get('version') or 1) >= 2 and ((sid_ and j.get('seat_id') == sid_) or (j.get('seat') or '') == name)
                and j.get('status') != 'running' and not j.get('review')]

    def sig(self, pr):
        root = os.path.join(pr.data_dir(), QUICK_DIR)
        try:
            st = os.stat(root).st_mtime_ns
            ds = sorted((d for d in os.listdir(root) if re.match(r'^\d{8}$', d)), reverse=True)[:QUICK_SIG_DAYS]
        except OSError:
            return ''
        h = hashlib.sha1(str(st).encode())
        for d in ds:
            try:
                h.update(('%s:%d;' % (d, os.stat(os.path.join(root, d)).st_mtime_ns)).encode())
            except OSError:
                pass
        with self.lock:
            run = sorted('%s:%d:%s' % (r['id'], sum(1 for t in r['targets'] if t.get('state') in ('done', 'failed')), r['status'])
                         for r in self.recs.values() if r['pid'] == pr.rec['id'] and r['status'] == 'running')
        h.update('|'.join(run).encode())
        return h.hexdigest()[:16]

    def summary(self, j):
        sc = self.score(j)
        rv = j.get('review') if isinstance(j.get('review'), dict) else None
        return {'id': j['id'], 'title': j.get('title') or '', 'seat': j.get('seat') or '', 'purpose': j.get('purpose') or '', 'version': int(j.get('version') or 1),
                'made': j.get('made') or '', 'done': j.get('done') or '', 'status': j.get('status') or '', 'status_kr': self.STATUS_KR.get(j.get('status'), j.get('status') or ''),
                'engine': self.eng_kr(j), 'targets': len(j.get('targets') or []), 'checks': len(j.get('checks') or []), 'calls': j.get('calls') or 0, 'tokens': j.get('tokens') or 0,
                'avg': sc['avg'], 'tscores': [{'name': r['name'], 'score': r['score']} for r in sc['targets']],
                'mode': j.get('mode') or '', 'mode_kr': self.mode_kr(j['mode'], j.get('both')) if j.get('mode') else '', 'pair': sc.get('pair'),
                'review': ({k: rv.get(k) for k in ('by', 'at', 'fit', 'word', 'wrong', 'cells')} if rv else None)}

    def view_list(self, pr):
        rows = [self.summary(j) for j in self.sheets(pr, limit=QUICK_LIST_MAX)]
        return {'sheets': rows, 'sig': self.sig(pr), 'dir': pr.data_name() + '\\' + QUICK_DIR, 'rule': QUICK_POINTS_RULE, 'max_unreviewed': QUICK_UNREVIEWED_MAX,
                'wait_review': sum(1 for r in rows if r['version'] >= 2 and r['status'] != 'running' and not r['review'])}

    def detail(self, pr, sid):
        j = self.get(pr, sid)
        if not j:
            return None
        with self.lock:
            pub = json.loads(json.dumps({k: v for k, v in j.items() if k not in ('ev', 'base', 'closed')}, ensure_ascii=False))
        pub['score'] = self.score(pub)
        for t in pub.get('targets') or []:
            t['points'] = {cid: self.points(a) for cid, a in (t.get('answers') or {}).items()}
            if isinstance(t.get('shadow'), dict):
                t['spoints'] = {cid: self.points(a) for cid, a in t['shadow'].items()}
        pub['engine_kr'] = self.eng_kr(pub)
        pub['mode_line'] = self.mode_line(pub)
        pub['status_kr'] = self.STATUS_KR.get(pub.get('status'), pub.get('status') or '')
        pub['file'] = (j.get('shown') or '') + '.md' if j.get('shown') else ''
        return pub

    def get(self, pr, sid):
        sid = str(sid or '').strip()
        with self.lock:
            r = self.recs.get(sid)
        if r and r['pid'] == pr.rec['id']:
            return r
        if not re.match(r'^q\d{8}-\d{6}-[0-9a-f]{4}$', sid):
            return None
        d = self.day_dir(pr, sid[1:9])
        try:
            names = [n for n in os.listdir(d) if n.endswith('[%s].json' % sid)]
        except OSError:
            names = []
        if not names:
            return None
        j = load_json(os.path.join(d, names[0]), {})
        if not isinstance(j, dict) or j.get('format') != 'gongbang-quick':
            return None
        j['base'] = os.path.join(d, names[0][:-5])
        if j.get('status') == 'running':
            j['status'] = 'partial' if any(t.get('state') == 'done' for t in j.get('targets') or []) else 'failed'
        return j

    def wait(self, rec, sec):
        t1 = time.time() + max(0, min(QUICK_WAIT + 5, sec))
        while (rec.get('status') == 'running' or rec.get('closed') is False) and time.time() < t1:
            time.sleep(0.2)
        return rec


class Links:
    ""

    def __init__(self, hub):
        self.hub = hub
        self.path = os.path.join(os.path.dirname(os.path.abspath(hub.reg.path)), LINKS_FILE)
        self.lock = threading.RLock()

    def _load(self):
        d = load_json(self.path, None)
        return d if isinstance(d, dict) and d.get('format') == 'gongbang-links' else {}

    def rows(self):
        out, seen = [], set()
        for x in (self._load().get('links') or []):
            if not isinstance(x, dict):
                continue
            a, b = str(x.get('a') or '')[:40], str(x.get('b') or '')[:40]
            lid = str(x.get('id') or '')
            if not re.match(r'^l[0-9a-f]{6,12}$', lid) or not a or not b or a == b or frozenset((a, b)) in seen:
                continue
            seen.add(frozenset((a, b)))
            out.append({'id': lid, 'a': a, 'b': b, 'a_seat': str(x.get('a_seat') or '')[:20], 'b_seat': str(x.get('b_seat') or '')[:20],
                        'note': re.sub(r'\s+', ' ', str(x.get('note') or '')).strip()[:200], 'at': str(x.get('at') or '')[:20], 'by': str(x.get('by') or '')[:40]})
        return out[:LINK_MAX]

    def _write(self, rows, off=None):
        d = self._load()
        gone = (off or []) + [x for x in (d.get('off') or []) if isinstance(x, dict)]
        write_atomic(self.path, json.dumps({'format': 'gongbang-links', 'version': 1, 'updated': now(),
                                            'how': '작가가 이어 둔 프로젝트끼리입니다 (v2.7.9.01). 작가공방 화면의 「프로젝트 관리 → 6 이웃 프로젝트」에서 잇고 끊습니다. a · b 는 프로젝트 번호, a_seat · b_seat 은 그 프로젝트의 창구 탭 번호(비면 메인). off 는 끊은 것(기록).',
                                            'links': rows, 'off': gone[:40]}, ensure_ascii=False, indent=2) + '\n')

    def linked(self, pa, pb):
        return any(frozenset((x['a'], x['b'])) == frozenset((pa, pb)) for x in self.rows())

    def _rec(self, pid):
        return next((p for p in self.hub.reg.projects if p.get('id') == pid), None)

    def _seat(self, rec, sid):
        ""
        if not rec:
            return None
        live = [x for x in Project(rec, self.hub.mailbox).seats_read()['seats'] if not x.get('off')]
        return next((x for x in live if sid and x.get('id') == sid), None) or next((x for x in live if x.get('main')), None) or (live[0] if live else None)

    def of(self, pid):
        ""
        out = []
        for x in self.rows():
            if pid not in (x['a'], x['b']):
                continue
            me, other = ('a', 'b') if x['a'] == pid else ('b', 'a')
            rec = self._rec(x[other])
            if not rec:
                continue
            their, mine = self._seat(rec, x[other + '_seat']), self._seat(self._rec(pid), x[me + '_seat'])
            out.append({'id': x['id'], 'pid': rec['id'], 'name': rec['name'], 'label': rec.get('label') or '', 'their': their['name'] if their else '', 'mine': mine['name'] if mine else '',
                        'note': x['note'], 'at': x['at']})
        return out

    def view(self):
        projs = []
        for rec in self.hub.reg.projects:
            pr = Project(rec, self.hub.mailbox)
            seats = [{'id': x['id'], 'name': x['name'], 'main': bool(x.get('main'))} for x in (pr.seats_read()['seats'] if pr.exists() else []) if not x.get('off')]
            projs.append({'id': rec['id'], 'name': rec['name'], 'label': rec.get('label') or '', 'seats': seats})
        names = {p['id']: p for p in projs}
        links = [dict(x, a_name=(names.get(x['a']) or {}).get('name', ''), b_name=(names.get(x['b']) or {}).get('name', '')) for x in self.rows()]
        return {'links': links, 'projects': projs, 'file': LINKS_FILE}

    def save(self, body):
        body = body if isinstance(body, dict) else {}
        a, b = str(body.get('a') or ''), str(body.get('b') or '')
        ra, rb = self._rec(a), self._rec(b)
        if not ra or not rb:
            raise HubError(400, '이을 두 프로젝트를 골라 주세요 (등록된 프로젝트만 이을 수 있습니다)')
        if a == b:
            raise HubError(400, '같은 프로젝트입니다 — 다른 프로젝트를 골라 주세요')
        sa, sb = str(body.get('a_seat') or '')[:20], str(body.get('b_seat') or '')[:20]
        for rec, sid in ((ra, sa), (rb, sb)):
            if sid and not any(x.get('id') == sid and not x.get('off') for x in Project(rec, self.hub.mailbox).seats_read()['seats']):
                raise HubError(400, '「%s」에 그 탭이 없습니다 — 탭 목록을 다시 불러 주세요' % rec['name'])
        note = re.sub(r'\s+', ' ', str(body.get('note') or '')).strip()[:200]
        with self.lock:
            rows = self.rows()
            hit = next((x for x in rows if frozenset((x['a'], x['b'])) == frozenset((a, b))), None)
            if hit:
                if hit['a'] != a:
                    sa, sb = sb, sa
                hit.update(a_seat=sa, b_seat=sb, note=note)
            else:
                if len(rows) >= LINK_MAX:
                    raise HubError(400, '이음이 %d개라 더 잇지 못합니다' % LINK_MAX)
                lid = ''
                while not lid or any(x['id'] == lid for x in rows):
                    lid = 'l' + secrets.token_hex(4)
                rows.append({'id': lid, 'a': a, 'b': b, 'a_seat': sa, 'b_seat': sb, 'note': note, 'at': now()[:16], 'by': '작가 (화면)'})
            self._write(rows)
        try:
            self.hub.ledger.add([{'ev': 'link', 'pid': a, 'to_pid': b, 'key': (hit or rows[-1])['id']}])
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        return self.view()

    def remove(self, lid):
        with self.lock:
            rows = self.rows()
            hit = next((x for x in rows if x['id'] == lid), None)
            if not hit:
                raise HubError(404, '그 이음이 없습니다')
            self._write([x for x in rows if x['id'] != lid], [dict(hit, off_at=now()[:16])])
        return self.view()


class Merged:
    ""

    def __init__(self, hub):
        self.hub = hub
        self.path = os.path.join(os.path.dirname(os.path.abspath(hub.reg.path)), MERGED_FILE)

    def rows(self):
        d = load_json(self.path, None)
        out = []
        for x in (d.get('merged') if isinstance(d, dict) and d.get('format') == 'gongbang-merged' and isinstance(d.get('merged'), list) else []):
            if isinstance(x, dict) and _tail2(x.get('folder')):
                out.append({'folder': _tail2(x.get('folder'))[:200], 'into': str(x.get('into') or '')[:40], 'into_folder': _tail2(x.get('into_folder'))[:200],
                            'when': str(x.get('when') or '')[:20], 'note': str(x.get('note') or '')[:300]})
        return out

    def _host(self, x):
        for p in self.hub.reg.projects:
            if (x.get('into') and p['id'] == x['into']) or (x.get('into_folder') and _fold(_tail2(p['path'])) == _fold(x['into_folder'])):
                return p
        return None

    def of(self, text, path=''):
        ""
        keys = set(_fold(k) for k in (_tail2(text), _tail2(path)) if k)
        for x in self.rows():
            if _fold(x['folder']) in keys:
                pr = self._host(x)
                return {'folder': x['folder'], 'into': pr['id'] if pr else '', 'into_name': ((pr.get('label') or pr['name']) if pr else ''), 'when': x['when'], 'note': x['note']}
        return None

    def save(self, body):
        body = body if isinstance(body, dict) else {}
        folder = _tail2(re.sub(r'\s+', ' ', str(body.get('folder') or '')).strip())
        if not folder:
            raise HubError(400, '합친 폴더를 알려 주세요')
        rows = [x for x in self.rows() if _fold(x['folder']) != _fold(folder)]
        if not body.get('undo'):
            pid = str(body.get('into') or '')
            pr = next((p for p in self.hub.reg.projects if p['id'] == pid), None)
            if not pr:
                raise HubError(400, '어느 프로젝트에 합쳤는지 골라 주세요')
            if _fold(_tail2(pr['path'])) == _fold(folder):
                raise HubError(400, '같은 폴더입니다 — 합친 곳은 다른 프로젝트여야 합니다')
            note = re.sub(r'[ \t]+', ' ', str(body.get('note') or '').replace('\r', ' ').replace('\n', ' ')).strip()[:300]
            if redact(note) != note or MCP_KEY_RE.search(note):
                raise HubError(400, '키 · 열쇠로 보이는 글은 적지 않습니다')
            rows.append({'folder': folder, 'into': pr['id'], 'into_folder': _tail2(pr['path']), 'when': now()[:10], 'note': note})
        write_atomic(self.path, json.dumps({
            'format': 'gongbang-merged', 'version': 1, 'updated': now(),
            'how': '다른 프로젝트에 합친 작가공방 폴더입니다. 「건드릴 수 있는 폴더」 목록에 줄이 남아 있어도 화면은 이 폴더에 「등록하고 열기」 대신 「○○에 합침」을 보입니다. '
                   'folder 는 합친 폴더의 끝 두 마디, into 는 합친 곳의 프로젝트 번호, into_folder 는 그 폴더의 끝 두 마디(번호가 바뀌어도 찾게), note 는 자료를 둔 곳. 화면의 「프로젝트」 탭에서 적고 거둡니다.',
            'merged': rows}, ensure_ascii=False, indent=2) + '\n')
        return {'merged': self.rows(), 'allow': ALLOW.info(self.hub.reg)}


class Work:
    ""

    def __init__(self):
        self.lock = threading.Lock()
        self.by = {}
        self.rev = 0

    @staticmethod
    def minutes(v, default=WORK_HOLD):
        try:
            return max(1, min(WORK_MAX, int(float(v))))
        except (TypeError, ValueError):
            return default

    def _live(self, pid, t=None):
        t = t or time.time()
        d = self.by.get(pid) or {}
        for k in [k for k, w in d.items() if w['t1'] <= t]:
            del d[k]
            self.rev += 1
        return d

    def start(self, pr, seat, note='', minutes=None, how='알림', soft=False):
        ""
        sid, t = str(seat.get('id') or seat.get('name') or ''), time.time()
        if not sid:
            return None
        note = owner_word(note, 80)
        with self.lock:
            d = self.by.setdefault(pr.rec['id'], {})
            self._live(pr.rec['id'], t)
            cur = d.get(sid)
            t1 = t + self.minutes(minutes, WORK_SOFT if soft else WORK_HOLD) * WORK_UNIT
            if cur and soft:
                cur['t1'] = max(cur['t1'], t1)
            elif cur:
                cur.update(note=note or cur['note'], how=how, t1=t1, name=seat['name'])
                self.rev += 1
            else:
                d[sid] = cur = {'id': sid, 'name': seat['name'], 'note': note, 'how': how, 't0': t, 't1': t1}
                self.rev += 1
            return dict(cur)

    def stop(self, pr, seat, only=None):
        ""
        sid = str(seat.get('id') or seat.get('name') or '')
        with self.lock:
            d = self.by.get(pr.rec['id']) or {}
            cur = d.get(sid)
            if not cur or (only and cur['how'] not in only):
                return False
            del d[sid]
            self.rev += 1
            return True

    @staticmethod
    def _row(w):
        f = lambda t: datetime.datetime.fromtimestamp(t).strftime('%H:%M')
        return {'id': w['id'], 'name': w['name'], 'note': w['note'], 'how': w['how'], 'since': f(w['t0']), 'until': f(w['t1'])}

    def of(self, pid):
        with self.lock:
            return [self._row(w) for w in sorted(self._live(pid).values(), key=lambda w: w['t0'])]

    def all(self):
        with self.lock:
            return {pid: [self._row(w) for w in sorted(self._live(pid).values(), key=lambda w: w['t0'])] for pid in list(self.by)}

    def sig(self):
        with self.lock:
            for pid in list(self.by):
                self._live(pid)
            return str(self.rev)


class Control:
    ""

    def __init__(self, hub):
        self.hub = hub
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.seen = {}
        self.memo_seen = {}
        self.meta = {}
        self.error = ''
        self.last = ''
        self.sig = ''
        self.settings_path = os.path.join(os.path.dirname(hub.reg.path), '관제 설정.json')

    def feed_name(self, rec):
        name = re.sub(r'[\\/:*?"<>|\x00-\x1f]', '_', str(rec.get('name') or '')).strip(' .') or rec['id']
        if name in FEED_RESERVED or sum(1 for p in self.hub.reg.projects if p.get('name') == rec.get('name')) > 1:
            name += ' (' + rec['id'][1:5] + ')'
        return name

    def feed_dir(self, rec, *sub):
        return os.path.join(FEED_DIR, self.feed_name(rec), *sub)

    def projects(self):
        out = []
        for p in list(self.hub.reg.projects):
            pr = Project(p, self.hub.mailbox)
            if pr.exists() and os.path.isdir(pr.data_dir()):
                out.append(pr)
        return out

    @staticmethod
    def doc_files(d, skip=None):
        out = {}
        try:
            with os.scandir(d) as it:
                for e in it:
                    if e.is_file() and not e.name.startswith(('_', '.')) and e.name.lower().endswith(DOC_EXT) and not (skip and skip(e.name)):
                        if e.stat().st_size <= MAX_FILE:
                            out[e.name] = e.path
        except OSError:
            pass
        return out

    def settings(self):
        d = load_json(self.settings_path, {})
        w = dict(WEIGH_DEFAULT)
        if isinstance(d, dict) and isinstance(d.get('weigh'), dict):
            for k in ('instructions', 'owner_now', 'can_wait'):
                v = d['weigh'].get(k)
                if isinstance(v, str) and v.strip():
                    w[k] = v.strip()[:900]
            if isinstance(d['weigh'].get('ask'), bool):
                w['ask'] = d['weigh']['ask']
        w['custom'] = any(w[k] != WEIGH_DEFAULT[k] for k in ('instructions', 'owner_now', 'can_wait'))
        return {'weigh': w}

    def settings_save(self, body):
        cur = self.settings()['weigh']
        w = body.get('weigh') if isinstance(body.get('weigh'), dict) else {}
        if w.get('reset'):
            cur = dict(WEIGH_DEFAULT, ask=cur['ask'])
        for k in ('instructions', 'owner_now', 'can_wait'):
            if isinstance(w.get(k), str) and w[k].strip():
                cur[k] = w[k].strip()[:900]
        if isinstance(w.get('ask'), bool):
            cur['ask'] = w['ask']
        cur.pop('custom', None)
        write_atomic(self.settings_path, json.dumps({'format': 'gongbang-control', 'version': 1, 'updated': now(), 'weigh': cur}, ensure_ascii=False, indent=2) + '\n')
        return self.settings()

    def collect(self, pr):
        src = os.path.join(pr.data_dir(), ASK_DIR)
        g_makedirs(src, exist_ok=True)
        n, now_t = 0, time.time()
        try:
            entries = sorted((e for e in os.scandir(src)), key=lambda e: e.name)
        except OSError:
            return 0
        for e in entries:
            if not e.is_file() or e.name.startswith(('_', '.')) or not e.name.lower().endswith(DOC_EXT):
                continue
            st = e.stat()
            if st.st_size == 0 or st.st_size > MAX_FILE or now_t - st.st_mtime < 1.5:
                continue
            with open(e.path, 'rb') as f:
                data = f.read()
            if MCP_KEY_BYTES.search(data):
                data = MCP_KEY_BYTES.sub(b'gbk_[\xea\xb0\x80\xeb\xa6\xbc]', data)
            dst_dir = self.feed_dir(pr.rec, FEED_IN)
            g_makedirs(dst_dir, exist_ok=True)
            same = os.path.join(dst_dir, e.name)
            already = False
            if os.path.isfile(same):
                with open(same, 'rb') as f:
                    already = f.read() == data
            if not already:
                dst = unique_path(dst_dir, e.name)
                with open(dst + '.tmp', 'wb') as f:
                    f.write(data)
                g_replace(dst + '.tmp', dst)
            sent = os.path.join(src, ASK_SENT)
            g_makedirs(sent, exist_ok=True)
            try:
                g_replace(e.path, unique_path(sent, e.name))
            except OSError:
                pass
            n += 1
        return n

    def req_meta(self, path):
        try:
            st = os.stat(path)
        except OSError:
            return None
        mark = (st.st_mtime_ns, st.st_size)
        hit = self.meta.get(path)
        if hit and hit[0] == mark:
            return hit[1]
        name = os.path.basename(path)
        m = {'kind': '개선', 'seat': '', 'title': os.path.splitext(name)[0], 'by': '', 'received': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M')}
        kinds = (('부서와 탭', r'dept|seat|tab|부서|자리|탭'), ('물음', r'question|물음|질문'), ('개선', r'.'))
        kind_of = lambda v: next(k for k, pat in kinds if re.search(pat, str(v).lower()))
        try:
            text = read_text(path) if st.st_size <= MAX_FILE else ''
        except OSError:
            text = ''
        if name.lower().endswith('.json'):
            try:
                d = json.loads(text.lstrip('﻿'))
            except ValueError:
                d = None
            if isinstance(d, dict):
                if d.get('kind'):
                    m['kind'] = kind_of(d['kind'])
                elif any(k in d for k in ('depts_request', 'seats_request', 'depts', 'seats')):
                    m['kind'] = '부서와 탭'
                for k in ('seat', 'title', 'by'):
                    if isinstance(d.get(k), str) and d[k].strip():
                        m[k] = re.sub(r'\s+', ' ', d[k]).strip()[:80]
            else:
                m['error'] = 'json 으로 읽히지 않습니다'
        else:
            head = text.splitlines()[:40]
            t = first_line(text)
            if t:
                m['title'] = t[:80]
            for line in head:
                mm = re.match(r'^\s*[-*]?\s*(종류|자리|탭|쓴 이|쓴이|보낸 이)\s*[:：]\s*(.+?)\s*$', line)
                if not mm:
                    continue
                k, v = mm.group(1), mm.group(2)
                if k == '종류':
                    m['kind'] = kind_of(v)
                elif k in ('자리', '탭'):
                    m['seat'] = v[:80]
                else:
                    m['by'] = v[:80]
        self.meta[path] = (mark, m)
        return m

    @staticmethod
    def reply_state(path):
        ""
        if not os.path.isfile(path):
            return 'new', '새로 옴'
        try:
            text = read_text(path)
        except OSError:
            return 'answered', '답함'
        word = ''
        for line in text.splitlines()[:30]:
            mm = re.match(r'^\s*[-*]?\s*\**상태\**\s*[:：]\s*(.+?)\s*$', line)
            if mm:
                word = mm.group(1).strip('* ')[:40]
                break
        for code, pat in (('done', '반영'), ('no', '반려'), ('hold', '보류'), ('talk', '의논')):
            if pat in word:
                return code, word
        return 'answered', word or '답함'

    def requests(self, only=None):
        out = []
        by_feed = {self.feed_name(p): p for p in self.hub.reg.projects}
        try:
            dirs = sorted((e for e in os.scandir(FEED_DIR) if e.is_dir() and e.name not in FEED_RESERVED and not e.name.startswith('.')), key=lambda e: e.name)
        except OSError:
            dirs = []
        for e in dirs:
            rec = by_feed.get(e.name)
            if only and (not rec or rec['id'] != only):
                continue
            for name, path in sorted(self.doc_files(os.path.join(e.path, FEED_IN)).items()):
                m = self.req_meta(path)
                if not m:
                    continue
                reply = os.path.splitext(name)[0] + '_답.md'
                code, word = self.reply_state(os.path.join(e.path, FEED_OUT, reply))
                out.append(dict(m, project=rec['name'] if rec else e.name, pid=rec['id'] if rec else '', folder=e.name, file=name,
                                status=code, status_text=word, reply=reply if code != 'new' else ''))
        out.sort(key=lambda x: (x['received'], x['file']), reverse=True)
        return out

    def write_book(self, reqs):
        ""
        if not os.path.isdir(FEED_DIR):
            return
        cell = lambda t: str(t or '').replace('|', '/').replace('\n', ' ')
        md = '# 요청 장부 — 프로젝트마다 받은 요청과 상태\n\n'
        md += '- 작가공방이 씁니다. 이 파일은 고치지 않습니다 (다시 쓰여 덮입니다).\n'
        md += '- 요청 파일: `<프로젝트>\\' + FEED_IN + '\\` · 답: `<프로젝트>\\' + FEED_OUT + '\\<요청 이름>_답.md` (첫머리에 `- 상태: 의논 중 | 반영함 (v판) | 반려 | 보류`)\n'
        md += '- 부서와 탭을 바꿀 때: `<프로젝트>\\' + FEED_ORDER + '\\<날짜>_<무엇>.json` (쓰는 법은 08_인수인계문서의 05번 문서)\n\n'
        new = [r for r in reqs if r['status'] == 'new']
        md += '새로 온 것 ' + str(len(new)) + '건 · 모두 ' + str(len(reqs)) + '건\n\n'
        md += '| 받은 때 | 프로젝트 | 탭 | 종류 | 제목 | 상태 | 요청 파일 | 답 |\n|---|---|---|---|---|---|---|---|\n'
        for r in reqs:
            md += '| ' + ' | '.join(cell(x) for x in (r['received'], r['project'], r['seat'], r['kind'], r['title'], r['status_text'], r['folder'] + '\\' + FEED_IN + '\\' + r['file'], r['reply'])) + ' |\n'
        if not reqs:
            md += '| | (아직 없음) | | | | | | |\n'
        p = os.path.join(FEED_DIR, '요청 장부.md')
        try:
            old = read_text(p)
        except OSError:
            old = None
        if old != md:
            write_atomic(p, md)

    def mirror(self, srcs, dst, past):
        ""
        changed = 0
        if srcs:
            g_makedirs(dst, exist_ok=True)
        for name, sp in srcs.items():
            dp = os.path.join(dst, name)
            try:
                s1 = os.stat(sp)
                try:
                    s2 = os.stat(dp)
                    mark = (s1.st_mtime_ns, s1.st_size, s2.st_mtime_ns, s2.st_size)
                except OSError:
                    mark = None
                if mark and self.seen.get(dp) == mark:
                    continue
                with open(sp, 'rb') as f:
                    data = f.read()
                same = False
                if mark:
                    with open(dp, 'rb') as f:
                        same = f.read() == data
                if not same:
                    with open(dp + '.tmp', 'wb') as f:
                        f.write(data)
                    g_replace(dp + '.tmp', dp)
                    changed += 1
                    s2 = os.stat(dp)
                self.seen[dp] = (s1.st_mtime_ns, s1.st_size, s2.st_mtime_ns, s2.st_size)
            except OSError:
                continue
        try:
            stale = [e for e in os.scandir(dst) if e.is_file() and e.name not in srcs and not e.name.startswith(('_', '.')) and not e.name.endswith('.tmp')]
        except OSError:
            stale = []
        for e in stale:
            try:
                g_makedirs(past, exist_ok=True)
                g_replace(e.path, unique_path(past, e.name))
                self.seen.pop(e.path, None)
                changed += 1
            except OSError:
                pass
        return changed

    def sources(self, pr):
        return (('인수인계문서', self.doc_files(DOCS_DIR, lambda n: '작가님몫' in n)),
                ('안내문', self.doc_files(os.path.join(FEED_DIR, FEED_GUIDE))),
                ('공지', self.doc_files(os.path.join(FEED_DIR, FEED_NOTICE))),
                ('요청 답', self.doc_files(self.feed_dir(pr.rec, FEED_OUT))))

    @staticmethod
    def listing(files):
        out = []
        for name, p in files.items():
            try:
                st = os.stat(p)
                head = first_line(read_text(p)[:3000]) if st.st_size <= MAX_FILE else ''
            except OSError:
                continue
            out.append({'name': name, 'day': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d'),
                        'mtime': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M'), 'head': head})
        return out

    def deliver(self, pr, reqs):
        news = os.path.join(pr.data_dir(), NEWS_DIR)
        src = self.sources(pr)
        changed = 0
        for sub, files in src:
            changed += self.mirror(files, os.path.join(news, sub), os.path.join(news, '_지난 것', sub))
        lists = {sub: self.listing(files) for sub, files in src}
        cell = lambda t: str(t or '').replace('|', '/').replace('\n', ' ')
        md = '# 통합관제에서 온 것 — ' + pr.rec['name'] + '\n\n'
        md += '이 폴더는 작가공방이 채웁니다. 대화방(Claude)은 읽기만 합니다. **작업을 시작할 때 이 파일을 먼저 읽습니다.**\n\n'
        md += '## 부르는 말 · 기본 정보\n\n' + ''.join('- ' + ln + '\n' for ln in self.hub.owner.lines(pr)) + '\n'
        md += '## 지킬 것\n\n'
        md += '- 공지와 프로젝트 지침이 다르면 **공지가 먼저**입니다 (더 새것입니다). 최근 14일의 공지는 열어서 읽습니다.\n'
        md += '- 작가공방(프로그램 · 문서 · 규칙)에 고칠 것이 보이면 고치지 말고 `' + pr.data_name() + '\\' + ASK_DIR + '\\` 에 적습니다. 코드는 짜지 않습니다. 쓰는 법은 `안내문\\`.\n'
        md += '- 부서와 탭은 작가(화면의 「탭 관리」「부서와 기준」)와 통합관제가 바꿉니다. 대화방은 `' + DEPTS_FILE + '` · `' + SEATS_FILE + '` 을 직접 고치지 않고 부서와 탭 요청서를 넣습니다 (`인수인계문서\\`의 05번 문서).\n'
        md += '- 다른 탭(대화방)이 볼 일은 대신 정하지 않고 **전달함**으로 보냅니다: `' + pr.data_name() + '\\' + MEMO_DIR + '\\' + MEMO_OUT + '\\` 에 파일로 (`인수인계문서\\`의 06번 문서). 아래 「전달함」 표에서 이 탭에 온 것을 먼저 봅니다.\n'
        md += '- 판정은 결정이 아닙니다. 결정은 작가가 합니다.\n'
        md += ('- **일을 시작할 때 알립니다** (MCP 가 열린 방): `gongbang_status` 에 `tab`(이 방의 탭 이름 · 닉네임)과 `working`(무엇을 하는지 한 줄)을 넣어 부르면 작가공방 화면의 그 팀원이 일하는 모습이 됩니다. '
               '오래 걸리면 `minutes`(분)를 같이 적거나 %d분마다 다시 부르고, 끝나면 `done=true` 로 한 번 더 부릅니다. 말하기의 글을 읽어 가면(`gongbang_inbox`) 저절로 시작되고, 답을 남기면(`gongbang_talk_reply`) 끝납니다.\n\n' % WORK_HOLD)
        md += ('## 연결 확인 (작가가 「작가공방 연결 확인해」라고 하면 — v2.7.7.10)\n\n'
               '1. 이 대화방의 지침(Claude 프로젝트의 지침 칸 · 다른 AI 는 `통합관제 안내\\_지침.md`) 맨 끝 줄 「지침 번호: ○○○○○○○○」의 8자리를 본다. 그 줄이 없으면 「없음」.\n'
               '2. 이 작가공방 폴더(`' + pr.data_name() + '`) 안의 `' + HELLO_DIR + '\\` 폴더(없으면 만든다)에 `<탭 번호 두 자리>.json`(예: `01.json`) 하나를 쓴다 — 같은 이름이 있으면 덮어쓴다:\n'
               '   `{"format": "gongbang-hello", "tab": "<이 방의 탭 이름>", "instr": "<지침 번호 8자리 또는 없음>", "ai": "<Claude · 그록 · 제미나이 …>", "at": "<지금 YYYY-MM-DD HH:MM>"}`\n'
               '3. 작가에게 한 줄: 「연결 확인을 남겼습니다 — <탭 이름> · 지침 번호 <8자리>」. 파일을 쓰지 못하면 「이 방에 작가공방 폴더가 연결되어 있지 않습니다 — Claude 앱에서 폴더를 연결해 주세요」.\n'
               '- 작가공방은 이 파일로 「폴더 연결」(이 폴더에 썼다) · 「지침 붙이기」(번호가 지금 지침과 같다) · 「첫 한 줄」을 확인했다고 「프로젝트 관리 → 4 팀원 · 본부」의 「허가 뒤 할 일」에 표시한다. 판정과는 상관없다. 이 파일 말고 다른 것은 바꾸지 않는다.\n\n')
        md += '## 공지 (새것부터)\n\n'
        rows = sorted(lists['공지'], key=lambda x: (x['day'], x['name']), reverse=True)
        md += ('| 날짜 | 파일 | 첫 줄 |\n|---|---|---|\n' + ''.join('| %s | `공지\\%s` | %s |\n' % (x['day'], cell(x['name']), cell(x['head'])) for x in rows)) if rows else '아직 없습니다.\n'
        md += '\n## 안내문\n\n'
        rows = sorted(lists['안내문'], key=lambda x: x['name'])
        md += ('| 고친 날 | 파일 | 첫 줄 |\n|---|---|---|\n' + ''.join('| %s | `안내문\\%s` | %s |\n' % (x['day'], cell(x['name']), cell(x['head'])) for x in rows)) if rows else '아직 없습니다.\n'
        md += '\n## 인수인계문서 (쓰는 법)\n\n'
        rows = sorted(lists['인수인계문서'], key=lambda x: x['name'])
        md += ('| 고친 날 | 파일 | 첫 줄 |\n|---|---|---|\n' + ''.join('| %s | `인수인계문서\\%s` | %s |\n' % (x['day'], cell(x['name']), cell(x['head'])) for x in rows)) if rows else '아직 없습니다.\n'
        md += '\n## 이 프로젝트가 보낸 요청\n\n'
        mine = [r for r in reqs if r['pid'] == pr.rec['id']]
        md += ('| 받은 때 | 요청 | 탭 | 종류 | 상태 | 답 |\n|---|---|---|---|---|---|\n' + ''.join('| %s | %s | %s | %s | %s | %s |\n' % (
            r['received'], cell(r['title']), cell(r['seat']), r['kind'], cell(r['status_text']), ('`요청 답\\' + cell(r['reply']) + '`') if r['reply'] else '') for r in mine)) if mine else '아직 없습니다.\n'
        md += '\n## 이 프로젝트의 탭 (대화방)\n\n'
        sr = pr.seats_read()
        seats = sr['seats']
        live = [x for x in seats if not x.get('off')]
        own, common, gdepts = {}, [], {}
        dd = load_json(os.path.join(pr.data_dir(), DEPTS_FILE), {})
        for x in (dd.get('depts') if isinstance(dd, dict) and isinstance(dd.get('depts'), list) else []):
            if not isinstance(x, dict) or not str(x.get('name') or '').strip():
                continue
            hit = seat_find(seats, x.get('tab')) if str(x.get('tab') or '').strip() else None
            gname = str(x.get('group') or '').strip() if not str(x.get('tab') or '').strip() else ''
            if gname:
                gdepts.setdefault(gname, []).append(str(x['name']).strip())
            elif hit:
                own.setdefault(hit['name'], []).append(str(x['name']).strip())
            elif str(x.get('tab') or '').strip():
                own.setdefault(seat_norm(x['tab']), []).append(str(x['name']).strip())
            else:
                common.append(str(x['name']).strip())
        gs = list(sr.get('groups') or [])
        if gs:
            md += ('한 작가공방 폴더(서류함 · 전달함 · 판단의 기준)를 본부들이 함께 씁니다. 본부는 일의 갈래 — 본부마다 Claude 프로젝트가 따로일 수도 같을 수도 있습니다. **자기 본부는 이 대화방의 탭이 든 본부**입니다(아래 표). 자기 본부가 맡은 일과 보는 폴더 안에서 일하고, 다른 본부의 일은 전달함으로 넘깁니다. 본부에 든 탭의 서류는 공통 부서 · 그 본부의 부서 · 그 탭의 부서가 판정합니다.\n\n'
                   '| 본부 | Claude 프로젝트 | 맡은 일 | 보는 폴더 | 탭 | 본부의 부서 |\n|---|---|---|---|---|---|\n')
            for g in gs:
                md += '| %s | %s | %s | %s | %s | %s |\n' % (cell(g['name']), cell(g['claude']), cell(g['role']), cell(g['folders'].replace('\n', ' · ')),
                                                            cell(' · '.join(x['name'] for x in live if x.get('group') == g['name'])), cell(' · '.join(gdepts.get(g['name'], []))) or '없음')
            md += '\n'
        if live:
            md += '| 탭 | 맡은 일 | 본부 | AI | 이 탭의 부서 | 옛 이름 |\n|---|---|---|---|---|---|\n'
            for x in live:
                gl = [g['name'] for g in gs]
                names = own.get(x['name'], []) + (gdepts.get(x.get('group'), []) if x.get('group') in gl else []) + [n for n in x.get('depts') or [] if n in common]
                md += '| %s%s | %s | %s | %s | %s | %s |\n' % (cell(x['name']), ' **(메인)**' if x.get('main') else '', cell(x.get('role')), cell(x.get('group')), seat_ai(x), cell(' · '.join(names)) or '공통 부서', cell(' / '.join(x.get('was') or [])))
            md += '\n공통 부서(어느 탭에서나): ' + (' · '.join(common) if common else '없음') + '\n'
            if any(seat_run(x) == 'web' for x in live):
                md += 'AI 칸이 「대화창」인 팀원은 이 PC 의 폴더를 읽지 못합니다 — 그 팀원에게 갈 일은 전달함에 두되, 작가가 옮겨 줍니다. 그 팀원이 낸 서류도 작가가 「검증 요청」 폴더에 옮겨 넣습니다.\n'
            md += '검증 요청의 `seat` 에는 위 표의 탭 이름을 그대로 적습니다. 이름이 바뀌어도 옛 이름으로 온 서류는 그 탭으로 갑니다.\n'
        else:
            md += '아직 정하지 않았습니다. 검증 요청의 `seat` 에 대화방 이름을 적으면 그 이름으로 임시 탭이 생깁니다. 작가가 화면의 「탭 관리」에서 탭으로 정합니다.\n'
        md += self.links_md(pr, cell)
        md += '\n## 전달함 — 탭마다 온 것\n\n'
        md += '새 전달 · 답 · 확인은 `' + pr.data_name() + '\\' + MEMO_DIR + '\\' + MEMO_OUT + '\\` 에 파일로 넣습니다. 아래 파일들은 `' + pr.data_name() + '\\' + MEMO_DIR + '\\` 안에 있습니다. 읽기만 하고 고치지 않습니다.\n\n'
        book = [m for m in pr.memo_book() if not m.get('away')]
        opened = [m for m in book if m.get('status') in ('new', 'lost') and not m.get('to_author')]
        if opened:
            groups = {}
            for m in opened:
                hit = seat_find(seats, m.get('to'))
                groups.setdefault(hit['name'] if hit else (str(m.get('to') or '') or '받는 곳 모름'), []).append(m)
            order = [x['name'] for x in live] + sorted(k for k in groups if k not in [x['name'] for x in live])
            for tab in order:
                if tab not in groups:
                    continue
                md += '### ' + tab + ' — 열린 것 ' + str(len(groups[tab])) + '건\n\n| 받은 때 | 번호 | 보낸 탭 | 종류 | 제목 | 상태 | 파일 |\n|---|---|---|---|---|---|---|\n'
                for m in sorted(groups[tab], key=lambda m: str(m.get('at') or ''), reverse=True)[:40]:
                    frm = (str(m.get('from_project')) + ' > ' if m.get('from_project') else '') + (str(m.get('from') or '') or ('작가' if str(m.get('by') or '').startswith('작가') else ''))
                    md += '| %s | %s | %s | %s | %s | %s | `%s` |\n' % (str(m.get('at') or '')[:16], m['id'], cell(frm), cell(m.get('kind')), cell(m.get('title')), MEMO_STATUS.get(m.get('status'), ''), cell(m.get('file')))
                md += '\n'
        else:
            md += '열린 전달이 없습니다.\n'
        closed = [m for m in book if m.get('status') not in ('new', 'lost')]
        if closed:
            md += '\n닫힌 전달 ' + str(len(closed)) + '건은 `' + MEMO_DIR + '\\' + MEMO_BOOK + '` 에 남아 있습니다 (최근 것: ' + ' · '.join('%s %s' % (m['id'], MEMO_STATUS.get(m.get('status'), '')) for m in sorted(closed, key=lambda m: str(m.get('status_at') or m.get('at') or ''), reverse=True)[:6]) + ').\n'
        md += '\n## 말하기 — 작가가 탭에 직접 쓴 글\n\n'
        md += ('작가가 작가공방 화면의 「말하기」에서 탭(팀원)에게 직접 쓴 글과 그 탭의 답입니다 (판정을 거치지 않습니다). 작가가 「작가공방 확인해」라고 하면 MCP 의 `gongbang_inbox` 를 부르거나 아래 파일을 읽습니다. '
               '답하는 법은 그 파일의 머리에 있습니다.\n\n')
        talks = [r for r in pr.talk_list()['seats'] if r['total'] or r['draft']]
        if talks:
            md += '| 탭 | 닉네임 | 지금 쓰신 글 | 아직 읽지 않은 글 | 파일 |\n|---|---|---|---|---|\n'
            for r in talks:
                md += '| %s | %s | %s | %s | `%s` |\n' % (cell(r['name']), cell(r['nick']), '있음' if r['draft'] else '-', ('%d편' % r['unread']) if r['unread'] else '-', pr.talk_shown(r['id'], TALK_MD))
        else:
            md += '아직 없습니다.\n'
        p = os.path.join(news, '_먼저 읽기.md')
        try:
            old = read_text(p)
        except OSError:
            old = None
        if old != md:
            write_atomic(p, md)
            changed += 1
        changed += self.deliver_instr(pr, news)
        changed += self.deliver_form(pr, news)
        return changed

    def links_md(self, pr, cell):
        ""
        rows = self.hub.links.of(pr.rec['id'])
        md = '\n## 이웃 프로젝트 — 작가가 이어 둔 곳 (v2.7.9.01)\n\n'
        if not rows:
            return md + '아직 없습니다. 다른 프로젝트와 주고받을 일이 생기면 작가가 화면의 「프로젝트 관리 → 6 이웃 프로젝트」에서 잇습니다 — 대화방은 요청하지 않아도 됩니다.\n'
        md += '저쪽에 볼 일이 생기면 저쪽 창구 탭으로 전달을 보냅니다. 저쪽 폴더는 대화방에 연결하지 않아도 됩니다. 저쪽의 답은 보낸 탭의 전달함으로 돌아옵니다.\n\n'
        md += '| 이웃 프로젝트 | 저쪽 창구 탭 | 이쪽 창구 탭 | 주고받는 것 | 보낼 때 전달 머리에 |\n|---|---|---|---|---|\n'
        for x in rows:
            md += '| %s%s | %s | %s | %s | `- 받는 탭: %s > %s` |\n' % (cell(x['name']), (' (' + cell(x['label']) + ')') if x['label'] and x['label'] != x['name'] else '', cell(x['their'] or '메인'),
                                                             cell(x['mine'] or '메인'), cell(x['note'] or '-'), cell(x['name']), cell(x['their'] or '메인'))
        md += ('\n- **파일도 함께 건넵니다:** 전달 머리에 `- 붙임: <이 작가공방 폴더 안의 길>` 을 한 줄씩(폴더도 됨 · 예: `- 붙임: _근거\\게임\\web`). 작가공방이 그 파일을 저쪽 전달함의 `<탭>\\' + ATTACH_DIR + '\\<전달 번호>\\` 로 옮기고 '
               '크기와 지문(SHA-256)을 전달에 적습니다. 한 전달에 %d개 · %dMB 까지 · 열쇠 파일은 건네지 않습니다.\n' % (ATTACH_MAX_FILES, ATTACH_MAX_BYTES // (1024 * 1024)))
        md += '- 저쪽에서 온 붙임은 이 작가공방 폴더의 `' + MEMO_DIR + '\\<탭>\\' + ATTACH_DIR + '\\<전달 번호>\\` 에 있습니다. 읽기만 하고, 쓸 것은 이쪽 폴더로 복사해 씁니다.\n'
        md += '- 이쪽 창구 탭이 아닌 탭도 보낼 수 있습니다. 여러 탭에 걸친 일이면 창구 탭(대개 메인)으로 모읍니다.\n'
        return md

    def deliver_form(self, pr, news):
        try:
            md = self.hub.lic_form(pr)
        except (HubError, OSError, ValueError):
            return 0
        p = os.path.join(news, LICENSE_FORM_MD)
        try:
            old = read_text(p)
        except OSError:
            old = None
        if old == md:
            return 0
        write_atomic(p, md)
        return 1

    def deliver_instr(self, pr, news):
        ""
        try:
            v = self.hub.instr.view(pr)
        except HubError:
            return 0
        ow = self.hub.owner.of(pr)
        head = owner_text('# 이 프로젝트의 지침 — ' + pr.rec['name'] + '\n\n'
                          '작가공방이 「프로젝트 관리 → 3 지침」의 전체 지침을 그대로 놓은 파일입니다. Claude 프로젝트의 지침 칸에 붙인 글과 같고, 지침을 고치면 이 파일도 같이 바뀝니다. 읽기만 합니다.\n\n'
                          '- 다른 AI 팀원(그록 · 제미나이 …)도 이 파일과 같은 폴더의 「_먼저 읽기.md」를 읽고 지킵니다. 자기가 누구인지(탭 이름 · 본부)는 작가가 첫 글로 줍니다.\n'
                          '- 이 PC 의 폴더를 읽지 못하는 AI(웹 · 앱 대화창)는 작가가 이 두 파일을 첨부해 줍니다. 그 AI 에게는 아래의 MCP · 열쇠 줄이 해당하지 않습니다. 서류(검증 요청)는 파일로 넣지 못하므로 서류 한 덩어리(JSON)로 답하고, 작가가 「검증 요청」 폴더에 옮겨 넣습니다.\n\n', ow)
        md = head + '```text\n' + v['full'].rstrip('\n') + '\n```\n'
        p = os.path.join(news, INSTR_MD)
        try:
            old = read_text(p)
        except OSError:
            old = None
        if old == md:
            return 0
        write_atomic(p, md)
        return 1

    def delivered(self, pr):
        news = os.path.join(pr.data_dir(), NEWS_DIR)
        n = 0
        for sub in ('인수인계문서', '안내문', '공지', '요청 답'):
            n += len(self.doc_files(os.path.join(news, sub)))
        return {'files': n, 'ready': os.path.isfile(os.path.join(news, '_먼저 읽기.md'))}

    def order_log(self, pr):
        d = load_json(self.feed_dir(pr.rec, FEED_ORDER, ORDER_DONE), {})
        return d if isinstance(d, dict) else {}

    def trusted_sig(self, pr):
        ""
        best = ('', '')
        for name, r in self.order_log(pr).items():
            if isinstance(r, dict) and r.get('ok') and r.get('sig') and str(r.get('at') or '') >= best[0]:
                best = (str(r.get('at') or ''), r['sig'])
        return best[1]

    def orders(self, pr):
        out = []
        for name, r in sorted(self.order_log(pr).items()):
            if isinstance(r, dict):
                out.append({'file': name, 'at': r.get('at'), 'ok': bool(r.get('ok')), 'error': r.get('error') or '',
                            'added': r.get('added') or [], 'changed': r.get('changed') or [], 'removed': r.get('removed') or [], 'seats': r.get('seats'), 'relinked': r.get('relinked') or [],
                            'follow_added': r.get('follow_added') or [], 'follow_removed': r.get('follow_removed') or []})
        return out

    def apply_orders(self, pr):
        od = self.feed_dir(pr.rec, FEED_ORDER)
        if not os.path.isdir(od):
            return 0
        done, n = self.order_log(pr), 0
        for e in sorted(os.scandir(od), key=lambda e: e.name):
            if not e.is_file() or e.name.startswith(('_', '.')) or not e.name.lower().endswith('.json'):
                continue
            st = e.stat()
            mark = '%d|%d' % (st.st_mtime_ns, st.st_size)
            if time.time() - st.st_mtime < 1.5 or (isinstance(done.get(e.name), dict) and done[e.name].get('mark') == mark):
                continue
            res = {'mark': mark, 'at': now()}
            try:
                if st.st_size > MAX_FILE:
                    raise HubError(413, '명령 파일이 너무 큽니다')
                try:
                    order = json.loads(read_text(e.path).lstrip('﻿'))
                except ValueError:
                    raise HubError(400, 'json 으로 읽히지 않는 명령 파일입니다')
                fkeys = ('follow', 'unfollow')
                rest = {k: v for k, v in order.items() if k not in fkeys} if isinstance(order, dict) else order
                if not isinstance(order, dict) or not any(k in order for k in fkeys) or any(k in rest for k in ('depts', 'seats', 'seats_add', 'groups', 'about', 'about_kr', 'dept_note')):
                    res.update(self.apply_order(pr, rest))
                if isinstance(order, dict) and any(k in order for k in fkeys):
                    res.update(self.hub.follow.order(pr, order))
                res['ok'] = True
            except HubError as ex:
                res.update(ok=False, error=ex.msg)
            except OSError as ex:
                res.update(ok=False, error=scrub('파일을 쓰지 못했습니다: %s' % ex))
            done[e.name] = res
            n += 1
        if n:
            write_atomic(os.path.join(od, ORDER_DONE), json.dumps(done, ensure_ascii=False, indent=2) + '\n')
        return n

    @staticmethod
    def apply_order(pr, order):
        if not isinstance(order, dict) or order.get('format') not in (None, 'gongbang-order'):
            raise HubError(400, '명령 파일의 모양이 다릅니다 (format: gongbang-order)')
        out = {'added': [], 'changed': [], 'removed': [], 'seats': None}
        d, seats, more, groups = order.get('depts'), order.get('seats'), order.get('seats_add'), order.get('groups')
        touch = isinstance(d, dict) or any(isinstance(order.get(k), str) for k in ('about', 'about_kr', 'dept_note'))
        if not touch and not isinstance(seats, list) and not isinstance(more, list) and not isinstance(groups, list):
            raise HubError(400, '명령에 depts 도 seats 도 seats_add 도 groups 도 없습니다')
        if touch:
            data = pr.data_dir()
            p = os.path.join(data, DEPTS_FILE)
            prev = None
            if os.path.isfile(p):
                prev = read_text(p)
                try:
                    cur = json.loads(prev.lstrip('﻿'))
                except ValueError:
                    cur = None
                if not isinstance(cur, dict):
                    raise HubError(400, '그 프로젝트의 부서 구성.json 이 읽히지 않습니다. 화면의 「부서와 기준」에서 파일을 다시 쓴 뒤 넣어 주세요.')
            else:
                flow = load_json(os.path.join(data, '질문흐름.json'), None)
                if isinstance(flow, dict) and flow.get('characters'):
                    raise HubError(409, '그 프로젝트의 부서 구성.json 이 아직 없습니다. 작가공방 화면에서 그 프로젝트를 한 번 연 뒤 다시 넣어 주세요.')
                cur = {'format': 'gongbang-depts', 'version': 1, 'depts': []}
            depts = [x for x in (cur.get('depts') or []) if isinstance(x, dict) and str(x.get('name') or '').strip()]
            d = d if isinstance(d, dict) else {}
            adds = list(d.get('add') or [])
            if d.get('preset'):
                pname = os.path.basename(str(d['preset']).replace('\\', '/')).strip()
                pre = load_json(os.path.join(PRESET_DIR, pname + '.json'), None)
                if not isinstance(pre, dict) or not isinstance(pre.get('depts'), list):
                    raise HubError(400, '그런 부서 묶음이 없습니다: ' + pname)
                adds = [x for x in pre['depts'] if isinstance(x, dict)] + adds
                for k in ('about', 'about_kr'):
                    if isinstance(pre.get(k), str) and pre[k].strip() and not isinstance(order.get(k), str):
                        cur[k] = pre[k].strip()[:120]
                if isinstance(pre.get('samples'), list) and pre['samples'] and not cur.get('samples'):
                    cur['samples'] = pre['samples']
            nm = lambda x: re.sub(r'\s+', ' ', str((x.get('name') if isinstance(x, dict) else x) or '')).strip()[:20]
            tb = lambda x: (seat_norm(x.get('tab')) or ('g:' + re.sub(r'\s+', ' ', str(x.get('group') or '')).strip()[:20] if str(x.get('group') or '').strip() else '')) if isinstance(x, dict) else ''
            seat_list = (clean_seats(seats, pr.seats_read()['seats']) if isinstance(seats, list) else pr.seats_read()['seats'])

            def same_tab(a, b):
                if not a or not b:
                    return a == b
                if a == b:
                    return True
                if a.startswith('g:') or b.startswith('g:'):
                    return False
                ha, hb = seat_find(seat_list, a), seat_find(seat_list, b)
                return bool(ha and hb and ha.get('id') == hb.get('id'))

            def find(name, tab=None):
                ""
                hit = [i for i, x in enumerate(depts) if x.get('name') == name and (tab is None or same_tab(tb(x), tab))]
                return hit[0] if len(hit) == 1 else (-2 if hit else -1)

            def tab_name(t):
                if str(t or '').startswith('g:'):
                    return t[2:] + ' 본부'
                hit = seat_find(seat_list, t)
                return hit['name'] if hit else re.sub(r'\s+', ' ', str(t or '')).strip()[:60]
            ptab = d.get('preset_tab') if isinstance(d.get('preset_tab'), str) else ''
            if ptab.strip():
                n_pre = len([x for x in pre['depts'] if isinstance(x, dict)]) if d.get('preset') else 0
                adds = [dict(x, tab=ptab) for x in adds[:n_pre]] + adds[n_pre:]

            def merged(x, base=None):
                o = dict(base or {})
                for k in DEPT_KEYS:
                    if k not in ('name', 'tab') and k in x:
                        if x[k] in (None, '') and k in o:
                            del o[k]
                        elif x[k] not in (None, ''):
                            o[k] = x[k]
                return o
            for x in adds:
                name = nm(x)
                if not isinstance(x, dict) or not name:
                    raise HubError(400, '더할 부서에 이름(name)이 없습니다')
                i = find(name, tb(x))
                if i >= 0:
                    depts[i] = merged(x, depts[i])
                    out['changed'].append(name + (' (' + tab_name(tb(x)) + ')' if tb(x) else ''))
                else:
                    o = dict({'name': name}, **merged(x))
                    if str(x.get('tab') or '').strip():
                        o['tab'] = tab_name(x.get('tab'))
                        o.pop('group', None)
                    depts.append(o)
                    out['added'].append(name + (' (' + (o.get('tab') or tab_name(tb(x))) + ')' if tb(x) else ''))
            renames = []
            for x in d.get('change') or []:
                name = nm(x)
                i = find(name, tb(x) if isinstance(x, dict) and 'tab' in x else None)
                if isinstance(x, dict) and i == -2:
                    raise HubError(400, '같은 이름의 부서가 여러 탭에 있습니다. 어느 탭의 것인지 tab 을 적어 주세요: ' + name)
                if not isinstance(x, dict) or i < 0:
                    raise HubError(400, '고칠 부서가 그 프로젝트에 없습니다: ' + (name or '(이름 없음)'))
                o = merged(x, depts[i])
                new = re.sub(r'\s+', ' ', str(x.get('rename') or '')).strip()[:20]
                dest = tb(o)
                if 'move_to' in x:
                    dest = seat_norm(x.get('move_to'))
                    o.pop('group', None)
                    if dest:
                        o['tab'] = tab_name(x.get('move_to'))
                    else:
                        o.pop('tab', None)
                if 'move_to_group' in x:
                    gname = re.sub(r'\s+', ' ', str(x.get('move_to_group') or '')).strip()[:20]
                    o.pop('tab', None)
                    if gname:
                        o['group'] = gname
                    else:
                        o.pop('group', None)
                    dest = 'g:' + gname if gname else ''
                final = new or name
                if (new and new != name) or 'move_to' in x or 'move_to_group' in x:
                    if any(j != i and y.get('name') == final and same_tab(tb(y), dest) for j, y in enumerate(depts)):
                        raise HubError(400, '그 자리에 같은 이름의 부서가 이미 있습니다: ' + final)
                    o['name'] = final
                if new and new != name and not tb(depts[i]) and not dest:
                    renames.append((name, new))
                depts[i] = o
                out['changed'].append(name + (' → ' + new if new and new != name else '') + (' (탭 옮김)' if 'move_to' in x else '') + (' (본부 옮김)' if 'move_to_group' in x else ''))
            for x in d.get('remove') or []:
                name = nm(x)
                i = find(name, tb(x) if isinstance(x, dict) and 'tab' in x else None)
                if i == -2:
                    raise HubError(400, '같은 이름의 부서가 여러 탭에 있습니다. 어느 탭의 것인지 tab 을 적어 주세요: ' + name)
                if i < 0:
                    raise HubError(400, '없앨 부서가 그 프로젝트에 없습니다: ' + (name or '(이름 없음)'))
                depts.pop(i)
                out['removed'].append(name)
            per = {}
            for x in depts:
                hit = seat_find(seat_list, tb(x)) if tb(x) else None
                k = hit['id'] if hit else tb(x)
                per[k] = per.get(k, 0) + 1
            over = [k for k, v in per.items() if v > DEPT_MAX_EACH]
            if over:
                raise HubError(400, '부서는 공통 · 본부 하나 · 탭 하나마다 열둘까지입니다 (명령대로 하면 %d개)' % per[over[0]])
            if len(depts) > DEPT_MAX_ALL:
                raise HubError(400, '부서는 모두 합쳐 예순까지입니다 (명령대로 하면 %d개)' % len(depts))
            cur['depts'] = depts
            for k in ('about', 'about_kr'):
                if isinstance(order.get(k), str) and order[k].strip():
                    cur[k] = order[k].strip()[:120]
            if isinstance(order.get('dept_note'), str):
                cur['note'] = order['dept_note'].strip()[:1200]
            cur['updated'] = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
            cur['updated_by'] = '통합관제'
            if prev is not None:
                write_atomic(os.path.join(data, SAVE_DIRS['deptsold'], '부서 구성_%s_명령 전.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S')), prev)
            write_atomic(p, json.dumps(cur, ensure_ascii=False, indent=2) + '\n')
            out['sig'] = pr.depts_sig()
            if renames and not isinstance(seats, list):
                cur_seats, hit = pr.seats_read()['seats'], []
                for seat in cur_seats:
                    names = [x for x in (seat.get('depts') or []) if isinstance(x, str)]
                    if not any(old in names for old, _new in renames):
                        continue
                    for old, new in renames:
                        names = [new if x == old else x for x in names]
                    seat['depts'] = [x for k, x in enumerate(names) if x not in names[:k]]
                    hit.append(seat.get('name'))
                if hit:
                    pr.seats_write(cur_seats)
                    out['relinked'] = hit
        if isinstance(seats, list):
            out['seats'] = [x['name'] for x in pr.seats_write(seats, groups=groups if isinstance(groups, list) else None) if not x.get('off')]
        elif isinstance(groups, list) and not isinstance(more, list):
            cur_seats = pr.seats_write(pr.seats_read()['seats'], groups=groups)
            out['seats'] = [x['name'] for x in cur_seats if not x.get('off')]
        elif isinstance(more, list):
            cur_seats = pr.seats_read()['seats']
            new = []
            for x in more:
                x = {'name': x} if isinstance(x, str) else x
                if isinstance(x, dict) and seat_norm(x.get('name')) and not seat_find(cur_seats + new, x.get('name')):
                    new.append(x)
            if new or isinstance(groups, list):
                cur_seats = pr.seats_write(cur_seats + new, groups=groups if isinstance(groups, list) else None)
            out['seats'] = [x['name'] for x in cur_seats if not x.get('off')]
            out['seats_added'] = [re.sub(r'\s+', ' ', str(x.get('name'))).strip()[:60] for x in new]
        if isinstance(groups, list):
            out['groups'] = [g['name'] for g in pr.seats_read()['groups'] if g.get('claude') or g.get('role') or g.get('folders')]
        return out

    def find_project(self, text):
        ""
        t = re.sub(r'\s+', ' ', str(text or '')).strip()
        if not t:
            return None
        recs = list(self.hub.reg.projects)
        for r in recs:
            if t in (r.get('name'), r.get('id'), self.feed_name(r)) or (r.get('label') and t == r.get('label')):
                return r
        part = [r for r in recs if t in str(r.get('name') or '')]
        return part[0] if len(part) == 1 else None

    @staticmethod
    def tab_folder(name):
        n = re.sub(r'\s+', ' ', re.sub(r'[\\/:*?"<>|\x00-\x1f]', ' ', str(name or ''))).strip(' .')[:60].strip(' .')
        if not n:
            return '탭 없음'
        return ('탭 ' + n) if n.startswith('_') or n in (MEMO_OUT, MEMO_AUTHOR) else n

    @staticmethod
    def memo_kind(v):
        t = str(v or '').strip().lower()
        if any(x in t.replace(' ', '') for x in ('다시올림', '다시올리', 'resubmit', 'refile')):
            return '다시 올림'
        if any(x in t for x in ('보완', 'revise')):
            return '보완 요청'
        for k, pats in (('확인', ('확인', 'ack')), ('답', ('답', 'reply', 'answer')), ('올림', ('올림', '올리', 'up', 'escalat')),
                        ('알림', ('알림', '알려', 'note', 'fyi', '공유')), ('검토 요청', ('검토', 'review', '요청', '물음', '질문'))):
            if any(x in t for x in pats):
                return k
        return '검토 요청'

    def author_team(self):
        ""
        home = os.path.normcase(os.path.abspath(HOME))
        for pr in sorted(self.projects(), key=lambda p: 0 if os.path.normcase(os.path.abspath(p.rec.get('path') or '')) == home else 1):
            try:
                for s in pr.seats_read()['seats']:
                    if not s.get('off') and AUTHOR_TEAM in str(s.get('name') or ''):
                        return {'pid': pr.rec['id'], 'project': pr.rec['name'], 'tab': s['name']}
            except (OSError, ValueError):
                continue
        return None

    @staticmethod
    def memo_src(raw):
        ""
        if not isinstance(raw, dict):
            return None
        s = lambda k, n: re.sub(r'[\x00-\x08\x0b-\x1f]', ' ', str(raw.get(k) or '')).strip()[:n]
        out = {'pid': s('pid', 40), 'key': s('key', 300), 'file': s('file', 200), 'item': s('item', 60), 'dept': s('dept', 40),
               'batch': s('batch', 60), 'title': s('title', 120), 'seat': s('seat', 60), 'note': s('note', 2000)}
        try:
            out['round'] = max(0, min(99, int(raw.get('round') or 0)))
        except (TypeError, ValueError):
            out['round'] = 0
        return out if out['pid'] and out['key'] else None

    def refile(self, orig, data, by_tab):
        ""
        src = orig.get('src') if isinstance(orig, dict) and isinstance(orig.get('src'), dict) else None
        if not src or not src.get('pid'):
            return None, '답하려는 전달이 작가 책상에서 온 「보완 요청」이 아닙니다'
        req = data.get('request')
        items = good_items(req) if isinstance(req, (dict, list)) else None
        if not items:
            return None, '다시 올릴 서류가 없습니다 (json 의 request.items 에 질문 · 제안 · 승인하면 · 미승인하면을 적습니다)'
        rec = next((r for r in self.hub.reg.projects if r.get('id') == src['pid']), None)
        tp = Project(rec, self.hub.mailbox) if rec else None
        if not tp or not tp.exists() or not os.path.isdir(tp.data_dir()):
            return None, '서류가 나온 프로젝트를 찾지 못했습니다'
        rnd, note, day = int(src.get('round') or 0) + 1, str(src.get('note') or ''), datetime.datetime.now().strftime('%Y-%m-%d')
        out_items = []
        for i, it in enumerate(items[:12]):
            o = {k: v for k, v in it.items() if k not in ('revises', 'revise_note', 'round', 'ask', 'seat', 'expect', 'check')}
            o['id'] = re.sub(r'\s+', ' ', str(it.get('id') if it.get('id') not in (None, '') else 'r%d' % (i + 1))).strip()[:40]
            if not str(o.get('dept') or '').strip() and src.get('dept'):
                o['dept'] = src['dept']
            o.update(ask='r0', revises=src.get('key') or '', round=rnd)
            if note:
                o['revise_note'] = note
            out_items.append(o)
        meta = req if isinstance(req, dict) else {}
        title = first_line(meta.get('title'), 80) or ('다시 올림 — ' + (src.get('title') or '서류'))
        body = {'format': 'gongbang-review-request', 'version': 2, 'title': title, 'created': day, 'by': by_tab or AUTHOR_TEAM,
                'seat': str(orig.get('from') or src.get('seat') or ''), 'batch': src.get('batch') or '',
                'revised': {'memo': orig.get('id') or '', 'by_tab': by_tab or '', 'round': rnd, 'of': src.get('key') or ''},
                'asks': [{'id': 'r0', 'when': day, 'said': note or '(작가의 말 없이 되돌림 — 틀을 채워 달라는 뜻)',
                          'note': str(meta.get('note') or '').strip()[:4000] or '되돌아온 서류를 작가의 말을 넣어 틀에 맞게 다시 쓴 것입니다.'}],
                'items': out_items}
        safe = re.sub(r'\s+', ' ', re.sub(r'[\\/:*?"<>|\x00-\x1f\[\]]', ' ', src.get('title') or '서류')).strip(' .')[:30].strip(' .') or '서류'
        name = '%s 다시 올림 %s [%s].json' % (datetime.datetime.now().strftime('%Y%m%d_%H%M'), safe, orig.get('id') or 'm')
        path = unique_path(os.path.join(tp.data_dir(), REQUEST_DIR), name)
        write_atomic(path, json.dumps(body, ensure_ascii=False, indent=1) + '\n')
        return {'pid': tp.rec['id'], 'project': tp.rec['name'], 'file': os.path.basename(path), 'items': len(out_items), 'round': rnd, 'dir': tp.data_name() + '\\' + REQUEST_DIR}, ''

    def memo_target(self, pr, to, to_project=''):
        ""
        to = re.sub(r'\s+', ' ', str(to or '')).strip()
        rec = pr.rec
        if str(to_project or '').strip():
            other = self.find_project(to_project)
            if not other:
                return None, to[:60], False, '받는 프로젝트를 찾지 못했습니다: ' + str(to_project).strip()[:60]
            rec = other
        else:
            m = re.match(r'^(.+?)\s*(?:>|›|»|→)\s*(.*)$', to)
            other = self.find_project(m.group(1)) if m else None
            if other:
                rec, to = other, m.group(2).strip()
        tp = pr if rec['id'] == pr.rec['id'] else Project(rec, self.hub.mailbox)
        if not tp.exists() or not os.path.isdir(tp.data_dir()):
            return None, to[:60], False, '받는 프로젝트의 자료 폴더가 없습니다: ' + str(rec.get('name') or '')
        seats = tp.seats_read()['seats']
        live = [s for s in seats if not s.get('off')]
        if not to or seat_norm(to).lower() in MAIN_WORDS:
            main = next((s for s in live if s.get('main')), None) or (live[0] if live else None)
            if not main:
                return None, to[:60], False, '받는 탭이 적혀 있지 않고, 그 프로젝트에는 탭이 아직 없습니다'
            return tp, main['name'], True, ''
        hit = seat_find(seats, to)
        return tp, (hit['name'] if hit else to[:60]), bool(hit), ''

    @staticmethod
    def memo_text(rec, body):
        who = lambda tab, proj, by='': ((proj + ' > ') if proj else '') + (tab or ('작가' if str(by).startswith('작가') else '적지 않음'))
        md = '# ' + rec['title'] + '\n\n'
        md += '- 전달 번호: ' + rec['id'] + '\n'
        md += '- 보낸 때: ' + rec['at'][:16] + '\n'
        md += '- 보낸 탭: ' + who(rec.get('from'), rec.get('from_project'), rec.get('by')) + '\n'
        md += '- 받는 탭: ' + ('작가' if rec.get('to_author') else who(rec.get('to'), rec.get('to_project'))) + '\n'
        md += '- 종류: ' + rec['kind'] + '\n'
        if rec.get('re'):
            md += '- 답하는 전달: ' + rec['re'] + '\n'
        if rec.get('weight'):
            md += '- 무게: ' + {'heavy': '무거움', 'mid': '중간', 'light': '가벼움'}.get(rec['weight'], '') + '\n'
        md += '- 쓴 이: ' + str(rec.get('by') or '') + '\n'
        if rec.get('error'):
            md += '- 알림: ' + rec['error'] + '\n'
        md += '\n이 파일은 작가공방이 전달함에 넣은 것입니다. 고치지 않습니다. 답은 「전달함\\보낼 것」에 새 파일로 쓰고 머리에 「- 답하는 전달: ' + rec['id'] + '」을 적습니다 (쓰는 법: 인수인계문서 06).\n'
        md += '\n---\n\n' + (body or '(본문 없음)') + '\n'
        return md

    def memo_make(self, pr, data, by):
        ""
        data = data if isinstance(data, dict) else {}
        title = first_line(data.get('title'), 80) or '(제목 없음)'
        kind = self.memo_kind(data.get('kind'))
        src_seats = pr.seats_read()['seats']
        frm = re.sub(r'\s+', ' ', str(data.get('from') or '')).strip()[:60]
        hit = seat_find(src_seats, frm)
        frm = hit['name'] if hit else frm
        book = pr.memo_book()
        re_id = re.sub(r'[^0-9a-zA-Z\-]', '', str(data.get('re') or ''))[:24]
        orig = next((x for x in book if x.get('id') == re_id), None) if re_id else None
        note = ''
        if re_id and not orig:
            note = '답하려는 전달 번호를 이 프로젝트의 전달함에서 찾지 못했습니다: ' + re_id
        if (re_id or kind in ('답', '확인')) and kind not in ('답', '확인', '다시 올림'):
            kind = '답'
        refiled, refail = None, ''
        if kind == '다시 올림':
            if not orig:
                refail = '「다시 올림」에는 답하려는 전달의 번호가 있어야 합니다 (- 답하는 전달: m…)'
            else:
                refiled, refail = self.refile(orig, data, frm)
            if not refiled:
                kind, title, orig = '알림', ('[다시 올리지 못함] ' + title)[:80], None
                data = dict(data, to=frm, to_project='', body='다시 올리지 못했습니다: ' + refail + '\n\n' + str(data.get('body') or ''))
                note = ' · '.join(x for x in (note, refail) if x)
        to, to_project = data.get('to'), data.get('to_project')
        to_author = False
        if orig and not str(to or '').strip() and not str(to_project or '').strip():
            to = orig.get('from') or ''
            to_project = orig.get('from_pid') or ''
            to_author = not to and not to_project
        if not frm and orig and kind in ('답', '확인'):
            frm = str(orig.get('to') or '')
        if kind == '확인' and orig:
            st = memo_status_of(data.get('status')) or 'done'
            self.memo_status(re_id, st, by=frm or by)
            return dict(orig, status=st, acked=True)
        tp, tab, known, err = (pr, '', True, '') if to_author else self.memo_target(pr, to, to_project)
        dest = tp or pr
        dest_book = book if dest.rec['id'] == pr.rec['id'] else dest.memo_book()
        used = set(x['id'] for x in book) | set(x['id'] for x in dest_book)
        mid = ''
        while not mid or mid in used:
            mid = 'm' + datetime.datetime.now().strftime('%y%m%d') + '-' + secrets.token_hex(2)
        rec = {'id': mid, 'at': now(), 'from': frm, 'to': tab, 'kind': kind, 'title': title, 'status': 'new' if tp else 'lost', 're': re_id if orig else '', 'by': by}
        w = {'무거움': 'heavy', 'heavy': 'heavy', '중간': 'mid', 'mid': 'mid', '가벼움': 'light', 'light': 'light'}.get(str(data.get('weight') or '').strip().lower())
        if w:
            rec['weight'] = w
        if to_author:
            rec['to_author'] = True
        if tp and not known:
            rec['unknown_tab'] = True
        if err or note or data.get('error'):
            rec['error'] = ' · '.join(x for x in (err, note, str(data.get('error') or '')) if x)[:300]
        cross = bool(tp) and tp.rec['id'] != pr.rec['id']
        if cross:
            rec.update(from_project=pr.rec['name'], from_pid=pr.rec['id'], to_project=tp.rec['name'], to_pid=tp.rec['id'])
        if isinstance(data.get('ref'), str) and data['ref'].strip():
            rec['ref'] = data['ref'].strip()[:200]
        src = self.memo_src(data.get('src'))
        if src:
            rec['src'] = src
        if refiled:
            rec['refiled'] = refiled
            if not cross and tab and seat_norm(tab) == seat_norm(frm):
                rec['status'] = 'done'
        body = str(data.get('body') or '').replace('\r\n', '\n').strip('\n')[:200000]
        if refiled:
            body = ('다시 쓴 서류 %d건을 검증 요청으로 넣었습니다: `%s\\%s` (%d번째 · 원래 서류 %s)\n작가가 서류함에서 검증하면 원래 부서의 기준으로 다시 판정합니다. 이 탭은 앞의 서류를 더 붙들지 않고 새 결과를 기다립니다.\n\n'
                    % (refiled['items'], refiled['dir'], refiled['file'], refiled['round'], (orig.get('src') or {}).get('key') or '')) + body
        folder = MEMO_AUTHOR if to_author else (self.tab_folder(tab) if tp else MEMO_LOST)
        files = [x for x in (data.get('files') or []) if isinstance(x, str) and x.strip()]
        if files:
            if not tp or to_author:
                got, where, why = [], '', '받는 탭을 찾지 못해 붙임을 건네지 않았습니다'
            else:
                got, where, why = self.memo_attach(pr, dest, folder, mid, files, cross)
            if got:
                rec['files'] = len(got)
                rec['files_size'] = sum(x['size'] for x in got)
                if where:
                    rec['files_dir'] = folder + '\\' + ATTACH_DIR + '\\' + mid
                body += self.attach_md(got, where, cross)
            if why:
                rec['error'] = ' · '.join(x for x in (rec.get('error', ''), why) if x)[:300]
        text = self.memo_text(rec, body)
        fname = '%s_%s [%s].md' % (datetime.datetime.now().strftime('%Y%m%d_%H%M'), re.sub(r'\s+', ' ', re.sub(r'[\\/:*?"<>|\x00-\x1f\[\]]', ' ', title)).strip(' .')[:40].strip(' .') or '전달', mid)
        path = unique_path(dest.memo_path(folder), fname)
        write_atomic(path, text)
        rec['file'] = folder + '\\' + os.path.basename(path)
        dest_book.append(rec)
        dest.memo_book_save(dest_book)
        if cross:
            keep = unique_path(pr.memo_path(MEMO_AWAY), fname)
            write_atomic(keep, text)
            book.append(dict(rec, file=MEMO_AWAY + '\\' + os.path.basename(keep), away=True))
            pr.memo_book_save(book)
        if orig:
            self.memo_status(re_id, memo_status_of(data.get('status')) or 'answered', by=frm or by, reply=mid)
        try:
            self.hub.ledger.add([{'ev': 'memo', 'pid': pr.rec['id'], 'seat': frm, 'to': tab, 'to_pid': tp.rec['id'] if cross else '', 'kind': kind, 'key': mid, 'files': rec.get('files', 0)}])
        except (OSError, ValueError, TypeError):
            pass
        return rec

    @staticmethod
    def attach_path(pr, raw):
        ""
        root = os.path.abspath(pr.data_dir())
        t = str(raw or '').strip().strip('`"\'「」').replace('/', '\\').rstrip('\\')
        if not t:
            return None
        if re.match(r'^[A-Za-z]:\\', t) or t.startswith('\\\\'):
            p = os.path.abspath(t) if os.sep == '\\' else None
            if p is None:
                tail = t.split('\\' + os.path.basename(root) + '\\', 1)
                p = os.path.join(root, *tail[1].split('\\')) if len(tail) == 2 else None
        else:
            parts = [x for x in t.split('\\') if x not in ('', '.')]
            if parts and parts[0] == os.path.basename(root):
                parts = parts[1:]
            if not parts or '..' in parts:
                return None
            p = os.path.join(root, *parts)
        if not p or not inside(root, p) or os.path.abspath(p) == root:
            return None
        return p

    def memo_attach(self, pr, dest, folder, mid, paths, cross):
        ""
        if cross and not self.hub.links.linked(pr.rec['id'], dest.rec['id']):
            return [], '', '이어 둔 프로젝트가 아니라 붙임을 건네지 않았습니다 — 작가가 「프로젝트 관리 → 6 이웃 프로젝트」에서 두 프로젝트를 이으면 건너갑니다'
        root = os.path.abspath(pr.data_dir())
        found, bad, skipped = [], [], 0
        for raw in paths[:40]:
            p = self.attach_path(pr, raw)
            if p and os.path.isdir(p) and not os.path.islink(p):
                for dp, dn, fn in os.walk(p):
                    dn[:] = sorted(d for d in dn if not os.path.islink(os.path.join(dp, d)))
                    found.extend(os.path.join(dp, f) for f in sorted(fn))
            elif p and os.path.isfile(p):
                found.append(p)
            else:
                bad.append(str(raw).strip()[:80])
        keep, seen = [], set()
        for f in found:
            if f in seen:
                continue
            seen.add(f)
            rel = os.path.relpath(f, root)
            if os.path.islink(f) or ATTACH_SKIP_RE.search(rel):
                skipped += 1
                continue
            keep.append((f, rel))
        why = []
        if bad:
            why.append('붙임에서 찾지 못한 길(이 작가공방 폴더 안이어야 함): ' + ' · '.join(bad[:4]))
        if skipped:
            why.append('열쇠 꼴의 파일 %d개는 건네지 않았습니다' % skipped)
        if len(keep) > ATTACH_MAX_FILES:
            return [], '', '붙임이 %d개라 건네지 않았습니다 — 한 전달에 %d개까지' % (len(keep), ATTACH_MAX_FILES)
        try:
            total = sum(os.path.getsize(f) for f, _ in keep)
        except OSError as e:
            return [], '', '붙임을 읽지 못했습니다: %s' % e
        if total > ATTACH_MAX_BYTES:
            return [], '', '붙임이 %dMB 라 건네지 않았습니다 — 한 전달에 %dMB 까지' % (total // (1024 * 1024), ATTACH_MAX_BYTES // (1024 * 1024))
        base = dest.memo_path(folder, ATTACH_DIR, mid) if cross else ''
        out = []
        for f, rel in keep:
            h, size = hashlib.sha256(), 0
            try:
                with open(f, 'rb') as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b''):
                        h.update(chunk)
                        size += len(chunk)
                if cross:
                    dst = os.path.join(base, rel)
                    g_makedirs(os.path.dirname(dst), exist_ok=True)
                    g_copyfile(f, dst)
            except OSError as e:
                why.append('옮기지 못한 파일: %s (%s)' % (rel[:80], e))
                continue
            out.append({'path': rel.replace('/', '\\'), 'size': size, 'sha256': h.hexdigest()})
        return out, ((dest.data_name() + '\\' + MEMO_DIR + '\\' + folder + '\\' + ATTACH_DIR + '\\' + mid) if cross and out else ''), ' · '.join(why)

    @staticmethod
    def attach_md(rows, where, cross):
        size = lambda n: ('%d B' % n) if n < 1024 else ('%.1f KB' % (n / 1024.0)) if n < 1024 * 1024 else ('%.2f MB' % (n / 1048576.0))
        md = '\n\n## 붙임 — %d개 · %s\n\n' % (len(rows), size(sum(x['size'] for x in rows)))
        md += ('작가공방이 보낸 쪽 작가공방 폴더에서 이 전달과 함께 옮겨 놓았습니다 — `%s\\`\n\n' % where) if cross else '같은 작가공방 폴더 안의 파일이라 옮기지 않았습니다 — 아래 길 그대로 엽니다.\n\n'
        md += '| 파일 | 크기 | 지문 (SHA-256) |\n|---|---|---|\n'
        md += ''.join('| `%s` | %s | `%s` |\n' % (x['path'], size(x['size']), x['sha256']) for x in rows)
        return md

    def memo_status(self, mid, status, by='', reply=''):
        ""
        if status not in MEMO_STATUS:
            raise HubError(400, '모르는 상태입니다')
        n = 0
        for pr in self.projects():
            book, hit = pr.memo_book(), False
            for m in book:
                if m.get('id') == mid:
                    if m.get('status') == 'lost' and status != 'done':
                        continue
                    m['status'], m['status_at'], hit = status, now(), True
                    if by:
                        m['status_by'] = str(by)[:60]
                    if reply:
                        m['reply'] = reply
            if hit:
                pr.memo_book_save(book)
                n += 1
        return n

    def memo_parse(self, name, text):
        ""
        d = {'title': os.path.splitext(name)[0], 'body': text}
        if name.lower().endswith('.json'):
            try:
                j = json.loads(text.lstrip('﻿'))
            except ValueError:
                j = None
            if not isinstance(j, dict):
                d['error'] = 'json 으로 읽히지 않아 글 그대로 넣었습니다'
                return d
            pick = lambda *ks: next((str(j[k]).strip() for k in ks if isinstance(j.get(k), (str, int, float)) and str(j[k]).strip()), '')
            d.update({'title': pick('title') or d['title'], 'from': pick('from', 'seat'), 'to': pick('to'), 'to_project': pick('to_project'), 'kind': pick('kind'),
                      're': pick('re', 'reply_to'), 'weight': pick('weight'), 'status': pick('status')})
            fl = j.get('files') if isinstance(j.get('files'), list) else (j.get('attach') if isinstance(j.get('attach'), list) else [])
            if fl:
                d['files'] = [str(x).strip()[:400] for x in fl if isinstance(x, str) and str(x).strip()][:40]
            if isinstance(j.get('request'), (dict, list)):
                d['request'] = j['request']
            elif isinstance(j.get('items'), list):
                d['request'] = {'title': pick('request_title'), 'note': pick('note'), 'items': j['items']}
            parts = [pick('body', 'text')]
            for label, k in (('질문', 'question'), ('제안', 'proposal'), ('바라는 것', 'want'), ('까닭', 'why')):
                if pick(k):
                    parts.append('**' + label + '** ' + pick(k))
            ev = j.get('evidence') if isinstance(j.get('evidence'), list) else []
            lines = ['- `%s` — %s' % (str(e.get('source') or '')[:200], str(e.get('text') or '')[:2000]) for e in ev if isinstance(e, dict) and (e.get('source') or e.get('text'))]
            if lines:
                parts.append('**근거**\n\n' + '\n'.join(lines))
            d['body'] = '\n\n'.join(x for x in parts if x)
            return d
        t = first_line(text, 80)
        if t:
            d['title'] = t
        keys = {'보내는 탭': 'from', '보낸 탭': 'from', '보내는 자리': 'from', '보낸 자리': 'from', '탭': 'from', '자리': 'from', 'from': 'from', 'seat': 'from',
                '받는 탭': 'to', '받는 자리': 'to', '받는 곳': 'to', 'to': 'to', '받는 프로젝트': 'to_project', '종류': 'kind', 'kind': 'kind',
                '답하는 전달': 're', '답하는 번호': 're', 're': 're', '무게': 'weight', '상태': 'status', '제목': 'title'}
        got = set()
        files = []
        for line in text.splitlines()[:60]:
            fm = re.match(r'^\s*[-*]?\s*\**\s*(?:붙임|첨부|attach|files?)\s*\**\s*[:：]\s*(.+?)\s*$', line, re.I)
            if fm:
                files.extend(x.strip().strip('`"\'「」') for x in re.split(r'\s*[·,]\s+(?=[^\s])', fm.group(1)) if x.strip().strip('`"\'「」'))
        if files:
            d['files'] = files[:40]
        for line in text.splitlines()[:40]:
            mm = re.match(r'^\s*[-*]?\s*\**\s*([^:：*]{1,14}?)\s*\**\s*[:：]\s*(.+?)\s*$', line)
            k = keys.get(mm.group(1).strip().lower()) if mm else None
            if k and k not in got:
                got.add(k)
                d[k] = mm.group(2).strip('* `')[:160]
        return d

    def memo_ingest(self, pr):
        src = pr.memo_path(MEMO_OUT)
        g_makedirs(src, exist_ok=True)
        n, now_t = 0, time.time()
        try:
            entries = sorted((e for e in os.scandir(src)), key=lambda e: e.name)
        except OSError:
            return 0
        for e in entries:
            if not e.is_file() or e.name.startswith(('_', '.')) or not e.name.lower().endswith(DOC_EXT):
                continue
            st = e.stat()
            if st.st_size == 0 or st.st_size > MAX_FILE or now_t - st.st_mtime < 1.5:
                continue
            mark = (st.st_mtime_ns, st.st_size)
            if self.memo_seen.get(e.path) != mark:
                try:
                    text = read_text(e.path)
                except OSError:
                    continue
                self.memo_make(pr, self.memo_parse(e.name, text), '대화방')
                self.memo_seen[e.path] = mark
                n += 1
            sent = os.path.join(src, ASK_SENT)
            g_makedirs(sent, exist_ok=True)
            try:
                g_replace(e.path, unique_path(sent, e.name))
                self.memo_seen.pop(e.path, None)
            except OSError:
                pass
        return n

    def talk_ingest(self, pr):
        ""
        root = pr.talk_path()
        try:
            dirs = [e for e in os.scandir(root) if e.is_dir(follow_symlinks=False) and TALK_SEAT_RE.match(e.name)]
        except OSError:
            return 0
        seats = pr.seats_read()['seats']
        n, now_t = 0, time.time()
        for de in dirs:
            seat = next((x for x in seats if x.get('id') == de.name), None)
            src = os.path.join(de.path, TALK_OUT)
            if not seat or not os.path.isdir(src):
                continue
            try:
                entries = sorted((e for e in os.scandir(src)), key=lambda e: e.name)
            except OSError:
                continue
            for e in entries:
                if not e.is_file() or e.name.startswith(('_', '.')) or not e.name.lower().endswith(TEXT_EXT):
                    continue
                st = e.stat()
                if st.st_size == 0 or st.st_size > MAX_FILE or now_t - st.st_mtime < 1.5:
                    continue
                mark = (st.st_mtime_ns, st.st_size)
                if self.memo_seen.get(e.path) != mark:
                    try:
                        text = read_text(e.path)
                    except OSError:
                        continue
                    if not text.strip():
                        continue
                    if MCP_KEY_RE.search(text):
                        continue
                    lines = text.replace('\r\n', '\n').split('\n')
                    m = None
                    for i, ln in enumerate(lines[:8]):
                        m = re.match(r'^\s*[-*]?\s*답하는\s*글\s*[:：]\s*(m\d{4,})\s*$', ln)
                        if m:
                            text = '\n'.join(lines[:i] + lines[i + 1:])
                            break
                    pr.talk_read(seat, '답 파일', before=st.st_mtime)
                    pr.talk_reply_add(seat, text[:TALK_REPLY_MAX], '파일 · ' + e.name[:80], m.group(1) if m else '')
                    self.hub.work.stop(pr, seat)
                    self.memo_seen[e.path] = mark
                    n += 1
                    try:
                        self.hub.ledger.add([{'ev': 'talk_reply', 'pid': pr.rec['id'], 'seat': seat['name'], 'key': e.name[:80]}])
                    except (OSError, ValueError, TypeError):
                        pass
                sent = os.path.join(src, ASK_SENT)
                g_makedirs(sent, exist_ok=True)
                try:
                    g_replace(e.path, unique_path(sent, e.name))
                    self.memo_seen.pop(e.path, None)
                except OSError:
                    pass
        return n

    def memos(self, pr):
        book = pr.memo_book()
        seats = pr.seats_read()['seats']
        out = []
        for m in sorted(book, key=lambda m: str(m.get('at') or ''), reverse=True)[:800]:
            o = dict(m)
            for k in ('to', 'from'):
                if o.get(k) and not ((k == 'to' and o.get('to_pid') and o.get('away')) or (k == 'from' and o.get('from_pid') and not o.get('away'))):
                    hit = seat_find(seats, o[k])
                    if hit:
                        o[k] = hit['name']
            o['status_text'] = MEMO_STATUS.get(o.get('status'), '')
            out.append(o)
        return {'dir': pr.data_name() + '\\' + MEMO_DIR, 'out_dir': pr.data_name() + '\\' + MEMO_DIR + '\\' + MEMO_OUT, 'memos': out, 'sig': pr.memo_sig(), 'counts': pr.memo_counts()}

    def memo_file(self, pr, mid):
        m = next((x for x in pr.memo_book() if x.get('id') == mid), None)
        if not m:
            raise HubError(404, '그 번호의 전달이 없습니다')
        path = pr.memo_path(*str(m.get('file') or '').replace('/', '\\').split('\\'))
        if not m.get('file') or not inside(pr.memo_path(), path) or not os.path.isfile(path):
            raise HubError(404, '전달 파일을 찾지 못했습니다: ' + str(m.get('file') or ''))
        return m, path

    def memo_read(self, pr, mid):
        m, path = self.memo_file(pr, mid)
        text = read_text(path) if os.path.getsize(path) <= MAX_FILE else '(파일이 너무 커서 화면에 싣지 않았습니다)'
        return {'memo': dict(m, status_text=MEMO_STATUS.get(m.get('status'), '')), 'text': text}

    def memo_new(self, pr, body):
        ""
        body = body if isinstance(body, dict) else {}
        if not str(body.get('title') or '').strip():
            raise HubError(400, '제목을 적어 주세요')
        fwd = re.sub(r'[^0-9a-zA-Z\-]', '', str(body.get('forward') or ''))[:24]
        data = {k: body.get(k) for k in ('from', 'to', 'to_project', 'kind', 'title', 'body', 're', 'weight', 'status', 'ref', 'src')}
        if fwd:
            m, path = self.memo_file(pr, fwd)
            data['body'] = (str(data.get('body') or '').strip() + '\n\n' if str(data.get('body') or '').strip() else '') + '> 다시 보내는 전달 ' + fwd + ' (' + str(m.get('at') or '')[:16] + ')\n\n' + read_text(path)
        rec = self.memo_make(pr, data, '작가 (화면)')
        if fwd:
            self.memo_status(fwd, 'done', by='작가 (화면) — ' + str(rec.get('to') or '') + '(으)로 다시 보냄', reply=rec['id'])
        return {'memo': rec, 'memos': self.memos(pr)}

    def sync_all(self):
        with self.lock:
            err = ''
            try:
                self.hub.reg.apply_allow()
            except (OSError, HubError) as e:
                err = scrub('건드릴 수 있는 폴더 목록을 읽지 못했습니다: %s' % e)
            try:
                for sub in (FEED_NOTICE, FEED_GUIDE):
                    g_makedirs(os.path.join(FEED_DIR, sub), exist_ok=True)
            except OSError as e:
                err = scrub('09_피드백 폴더를 쓰지 못했습니다: %s' % e)
            prs = self.projects()
            for pr in prs:
                try:
                    self.collect(pr)
                    self.apply_orders(pr)
                except (OSError, ValueError) as e:
                    err = scrub('%s: %s' % (pr.rec['name'], e))
            for pr in prs:
                try:
                    self.memo_ingest(pr)
                except (OSError, ValueError) as e:
                    err = scrub('%s 전달함: %s' % (pr.rec['name'], e))
                try:
                    self.talk_ingest(pr)
                except (OSError, ValueError, HubError) as e:
                    err = scrub('%s 말하기: %s' % (pr.rec['name'], e))
            reqs = self.requests()
            for pr in prs:
                try:
                    self.deliver(pr, reqs)
                except (OSError, ValueError) as e:
                    err = scrub('%s: %s' % (pr.rec['name'], e))
            try:
                self.write_book(reqs)
            except OSError as e:
                err = scrub('요청 장부를 쓰지 못했습니다: %s' % e)
            try:
                self.hub.follow.run()
            except (OSError, ValueError, HubError) as e:
                err = scrub('따라 보기 알림을 놓지 못했습니다: %s' % e)
            self.error, self.last = err, now()
            self.sig = hashlib.sha1(json.dumps([[r['folder'], r['file'], r['status_text']] for r in reqs], ensure_ascii=False).encode('utf-8')).hexdigest()[:12]
            return {'requests': len(reqs), 'error': err}

    def loop(self):
        try:
            self.hub.ledger.backfill(self.projects())
        except Exception as e:
            self.error = scrub('옛 기록을 사용 장부로 옮기지 못했습니다: %s' % e)
        n = 0
        while not self.stop.is_set():
            try:
                self.sync_all()
            except Exception as e:
                self.error = scrub('통합관제 돌리기에서 문제가 생겼습니다: %s' % e)
            n += 1
            if n % 15 == 0 and getattr(self.hub, 'run_mark', None):
                self.hub.run_mark(True)
            if n % 15 == 0:
                try:
                    self.hub.mcp.check_window()
                except Exception:
                    pass
            self.stop.wait(4)

    def eval_note(self):
        p = os.path.join(FEED_DIR, '관제 평가.md')
        try:
            return {'text': read_text(p)[:6000], 'mtime': datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M')}
        except OSError:
            return {'text': '', 'mtime': ''}

    def snapshot(self):
        projs = []
        for p in list(self.hub.reg.projects):
            pr = Project(p, self.hub.mailbox)
            ok = pr.exists()
            item = {'id': p['id'], 'name': p['name'], 'label': p.get('label') or '', 'path': p['path'], 'exists': ok, 'data_dir': pr.data_name() if ok else '', 'feed': self.feed_name(p)}
            if ok:
                try:
                    item.update(pending=pr.pending(), mode=pr.mode_info(), seats=pr.seats_read()['seats'], orders=self.orders(pr), delivered=self.delivered(pr), agenda=pr.agenda()[:120])
                    o = self.hub.owner.of(pr)
                    item.update(owner={'desk': o['desk'], 'team': o['team'], 'call': o['call']}, work=self.hub.work.of(p['id']))
                    item['instr_changed'] = self.hub.instr.badge(pr)
                    item['lic_new'] = pr.license_brief()
                except (OSError, ValueError):
                    pass
            projs.append(item)
        return {'projects': projs, 'requests': self.requests(),
                'notices': sorted(self.listing(self.doc_files(os.path.join(FEED_DIR, FEED_NOTICE))), key=lambda x: (x['day'], x['name']), reverse=True),
                'guides': sorted(self.listing(self.doc_files(os.path.join(FEED_DIR, FEED_GUIDE))), key=lambda x: x['name']),
                'docs': sorted(self.listing(self.doc_files(DOCS_DIR)), key=lambda x: x['name']),
                'metrics': self.hub.ledger.summary(), 'eval': self.eval_note(), 'weigh': self.settings()['weigh'], 'author_team': self.author_team(),
                'feed_dir': FEED_DIR, 'docs_dir': DOCS_DIR, 'error': self.error, 'last_sync': self.last, 'sig': self.sig,
                'consist': self.hub.consist.table(), 'follows': self.hub.follow.listing()}

    def reveal(self, which, name='', pid=''):
        if which == 'docs':
            target = DOCS_DIR
        elif which == 'feed':
            target = FEED_DIR
        elif which in ('notice', 'guide'):
            target = os.path.join(FEED_DIR, FEED_NOTICE if which == 'notice' else FEED_GUIDE)
        elif which == 'project':
            target = self.feed_dir(self.hub.reg.get(pid))
            g_makedirs(os.path.join(target, FEED_IN), exist_ok=True)
        elif which == 'doc':
            target = os.path.join(DOCS_DIR, os.path.basename(str(name or '').replace('\\', '/')))
        elif which in ('request', 'reply'):
            folder = os.path.basename(str(pid or '').replace('\\', '/'))
            target = os.path.join(FEED_DIR, folder, FEED_IN if which == 'request' else FEED_OUT, os.path.basename(str(name or '').replace('\\', '/')))
        else:
            raise HubError(400, '열 곳을 모릅니다')
        base = DOCS_DIR if which in ('docs', 'doc') else FEED_DIR
        if not os.path.exists(target) or not inside(base, target) or (os.path.isfile(target) and not target.lower().endswith(DOC_EXT)):
            raise HubError(404, '열 것이 없습니다: ' + os.path.basename(target))
        open_folder(target)
        return {'opened': target}

    def instructions(self, pid):
        ""
        pr = self.hub.project(pid)
        name = next((n for n in sorted(self.doc_files(DOCS_DIR)) if n.startswith('04') and n.lower().endswith('.md')), None)
        if not name:
            raise HubError(404, '08_인수인계문서에 04번 문서(프로젝트 지침)가 없습니다')
        text = read_text(os.path.join(DOCS_DIR, name))
        m = re.search(r'```[^\n]*\n(.*?)\n```', text, re.S)
        if not m:
            raise HubError(500, '04번 문서에서 붙일 글(``` 로 싼 곳)을 찾지 못했습니다')
        seats = [x['name'] + (' (메인)' if x.get('main') else '') for x in pr.seats_read()['seats'] if not x.get('off')]
        tabs = ' / '.join(seats) if seats else '아직 정하지 않음 — 작가가 화면의 「탭 관리」에서 정하거나, 메인 아키텍처 탭이 부서와 탭 요청서로 통합관제에 요청한다'
        block = (m.group(1).replace('《프로젝트 이름》', pr.rec['name']).replace('《프로젝트 폴더》', pr.shown_root()).replace('《자료 폴더》', pr.data_name())
                 .replace('《탭 목록》', tabs).replace('《자리 목록》', tabs))
        return {'file': name, 'text': block, 'seats': seats, 'left': sorted(set(re.findall(r'《[^》\n]{1,60}》', block)))}


def ts_exe():
    ""
    t = os.environ.get('GONGBANG_TAILSCALE')
    if t:
        return t
    p = shutil.which('tailscale')
    if not p and IS_WIN:
        for c in (os.path.join(os.environ.get('ProgramFiles') or r'C:\Program Files', 'Tailscale', 'tailscale.exe'),
                  os.path.join(os.environ.get('ProgramFiles(x86)') or r'C:\Program Files (x86)', 'Tailscale', 'tailscale.exe')):
            if os.path.isfile(c):
                return c
    return p


def ts_run(args, timeout):
    ""
    exe = ts_exe()
    if not exe:
        return None, '이 PC에서 Tailscale을 찾지 못했습니다. 먼저 설치하고 로그인해 주세요.'
    cmd = ([sys.executable, exe] if exe.lower().endswith('.py') else [exe]) + list(args)
    kw = {'stdout': subprocess.PIPE, 'stderr': subprocess.STDOUT, 'timeout': timeout}
    if IS_WIN:
        kw['creationflags'] = 0x08000000
    try:
        r = subprocess.run(cmd, **kw)
        return r.returncode, (r.stdout or b'').decode('utf-8', 'replace')
    except subprocess.TimeoutExpired as e:
        out = e.stdout or e.output or b''
        return -1, (out.decode('utf-8', 'replace') if isinstance(out, bytes) else str(out)) + '\n(%d초 동안 끝나지 않아 멈췄습니다)' % timeout
    except OSError as e:
        return None, 'Tailscale을 부르지 못했습니다: %s' % e


def remote_item(row, kind, ch, asks, twin):
    ""
    s = lambda v, n: str(v if v is not None else '')[:n]
    dc = ch.get(row.get('deptId')) if isinstance(row.get('deptId'), str) else None
    f = row.get('frame') if isinstance(row.get('frame'), dict) else {}
    ev = []
    for e in (row.get('evidence') or [])[:20]:
        if isinstance(e, dict) and (e.get('source') or e.get('text')):
            ev.append({'source': s(e.get('source'), 300), 'text': s(e.get('text'), 3000), 'check': s(e.get('check'), 20)})

    def lean_of(x):
        if not isinstance(x, dict) or not x.get('label'):
            return ''
        who = x.get('model') or ('Jev' if (x.get('engine') or 'jev') == 'jev' else '이 PC 모델')
        try:
            return '%s의 의견: %s %d%% · 신뢰도 %.2f' % (who, x.get('label'), round(float(x.get('p') or 0) * 100), float(x.get('confidence') or 0))
        except (TypeError, ValueError):
            return '%s의 의견: %s' % (who, x.get('label'))
    lean = row.get('jevLean') if isinstance(row.get('jevLean'), dict) else None
    lean_t = ' / '.join(t for t in (lean_of(lean), lean_of(lean.get('other')) if lean else '') if t)
    ids = [str(x) for x in (row.get('ask') or [])]
    said = [s(a.get('said'), 300) for a in asks if isinstance(a, dict) and a.get('file') == row.get('file') and str(a.get('id')) in ids and a.get('said')][:3]
    title = s(row.get('title'), 120).strip() or '서류'
    item = {'kind': kind, 'uid': s(row.get('uid'), 80), 'key': s(row.get('key'), 400), 'file': s(row.get('file'), 200), 'title': title,
            'question': s(row.get('question'), 4000), 'proposal': s(row.get('proposal'), 3000), 'claude': s(row.get('claudeView'), 2000), 'background': s(row.get('background'), 4000),
            'dept': s(dc.get('dept'), 40) if isinstance(dc, dict) else '', 'dept_guess': bool(row.get('deptGuess')), 'seat': re.sub(r'\s+', ' ', s(row.get('seat'), 60)).strip(),
            'batch': s(row.get('batch'), 60), 'w': weight_key(row), 'time': s(row.get('time'), 30), 'why': s(row.get('ceoWhy'), 400), 'lean': lean_t, 'said': said,
            'frame': {'options': [{'name': s(o.get('name'), 40), 'text': s(o.get('text'), 600), 'good': s(o.get('good'), 300), 'weak': s(o.get('weak'), 300)}
                                  for o in (f.get('options') or [])[:8] if isinstance(o, dict)],
                      'if_approve': s(f.get('ifApprove'), 1200), 'if_reject': s(f.get('ifReject'), 1200), 'risk': s(f.get('risk'), 1200), 'after': s(f.get('after'), 800)},
            'evidence': ev, 'shots': [s(x.get('p'), 300) for x in (row.get('shots') or []) if isinstance(x, dict) and x.get('p')][:30],
            'revises': bool(row.get('revises')), 'round': row.get('round') if isinstance(row.get('round'), int) else 0,
            'shot_label': (s(row.get('itemId'), 20) + ' ' + title) if twin and row.get('itemId') not in (None, '') else title}
    item['frame_missing'] = [k for k, v in (('승인하면', item['frame']['if_approve']), ('미승인하면', item['frame']['if_reject']), ('생길 수 있는 문제', item['frame']['risk'])) if not v]
    if kind == 'review':
        item['decision'] = {'approve': '승인', 'reject': '미승인'}.get(row.get('decision'), s(row.get('actionLabel'), 40) or '정함')
        eng = row.get('decider') or ''
        item['decider'] = 'Jev' if eng == 'jev' else ('이 PC 모델' if eng else '')
        item['confidence'] = row.get('confidence') if isinstance(row.get('confidence'), (int, float)) else None
        item['done_at'] = s(row.get('doneAt'), 30)
    return item


class Remote:
    ""

    def __init__(self, hub, folder):
        self.hub = hub
        self.cfg_path = os.path.join(folder, REMOTE_CFG)
        self.ans_path = os.path.join(folder, REMOTE_ANS)
        self.lock = threading.RLock()
        self.httpd = None
        self.error = ''
        self.fails = []
        self.locked_until = 0.0
        self.pc_seen = 0.0
        self.pc_pid = ''
        self.live = None
        c = load_json(self.cfg_path, {})
        self.cfg = c if isinstance(c, dict) else {}

    def _save_cfg(self):
        self.cfg.update({'format': 'gongbang-remote', 'version': 1, 'updated': now(),
                         'how': '바깥에서 답하기 (태블릿). 작가공방 화면의 「설정 → 바깥에서 답하기」에서 고칩니다. 비밀번호는 해시로만 적혀 있습니다. 이 파일을 지우면 꺼지고 비밀번호도 없어집니다.'})
        write_atomic(self.cfg_path, json.dumps(self.cfg, ensure_ascii=False, indent=2))

    def has_pin(self):
        p = self.cfg.get('pin')
        return bool(isinstance(p, dict) and p.get('hash') and p.get('salt'))

    def on(self):
        return bool(self.cfg.get('on')) and self.has_pin()

    @staticmethod
    def _hash(pin, salt, n):
        return hashlib.pbkdf2_hmac('sha256', pin.encode('utf-8'), bytes.fromhex(salt), n).hex()

    def _sessions(self):
        t = time.time()
        return [x for x in (self.cfg.get('sessions') or []) if isinstance(x, dict) and float(x.get('exp') or 0) > t]

    def settings(self):
        with self.lock:
            t = time.time()
            return {'on': self.on(), 'has_pin': self.has_pin(), 'port': REMOTE_PORT, 'running': self.httpd is not None, 'error': self.error,
                    'pin_at': (self.cfg.get('pin') or {}).get('at', '') if self.has_pin() else '', 'last_login': self.cfg.get('last_login') or '',
                    'devices': len(self._sessions()), 'fails': len([x for x in self.fails if t - x < REMOTE_LOCK_SEC]), 'locked': max(0, int(self.locked_until - t)),
                    'waiting': len(self.pending()), 'command': 'tailscale serve --bg %d' % REMOTE_PORT, 'page': os.path.isfile(REMOTE_APP)}

    def save(self, body):
        with self.lock:
            pin = body.get('pin')
            if pin is not None and str(pin).strip():
                pin = str(pin).strip()
                if not REMOTE_PIN_RE.match(pin):
                    raise HubError(400, REMOTE_PIN_HELP)
                salt, n = secrets.token_hex(16), 200000
                self.cfg['pin'] = {'salt': salt, 'iter': n, 'hash': self._hash(pin, salt, n), 'at': now()}
                self.cfg['sessions'] = []
                self.fails, self.locked_until = [], 0.0
            if 'on' in body:
                want = bool(body.get('on'))
                if want and not self.has_pin():
                    raise HubError(400, '비밀번호를 먼저 정해 주세요')
                self.cfg['on'] = want
                if not want:
                    self.cfg['sessions'] = []
            if body.get('logout_all'):
                self.cfg['sessions'] = []
            self._save_cfg()
        self.apply()
        return self.settings()

    def apply(self):
        ""
        if self.on() and self.httpd is None:
            self.start()
        elif not self.on() and self.httpd is not None:
            self.stop()

    def start(self):
        try:
            httpd = Server(('127.0.0.1', REMOTE_PORT), make_remote_handler(self.hub))
        except OSError as e:
            self.error = '바깥 문(포트 %d)을 열지 못했습니다 — 다른 프로그램이 쓰고 있을 수 있습니다: %s' % (REMOTE_PORT, e)
            return False
        self.httpd, self.error = httpd, ''
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        return True

    def stop(self):
        h, self.httpd = self.httpd, None
        if h:
            try:
                h.shutdown()
                h.server_close()
            except OSError:
                pass

    def login(self, pin):
        with self.lock:
            t = time.time()
            if t < self.locked_until:
                raise HubError(429, '비밀번호를 여러 번 틀려 잠겨 있습니다. %d분 뒤에 다시 해 주세요.' % (int(self.locked_until - t) // 60 + 1), 'locked')
            p, pin = self.cfg.get('pin') or {}, str(pin or '').strip()
            good = self.has_pin() and bool(REMOTE_PIN_RE.match(pin)) and secrets.compare_digest(self._hash(pin, p['salt'], int(p.get('iter') or 200000)), p['hash'])
            if not good:
                self.fails = [x for x in self.fails if t - x < REMOTE_LOCK_SEC] + [t]
                if len(self.fails) >= REMOTE_TRIES:
                    self.locked_until, self.fails = t + REMOTE_LOCK_SEC, []
                    self.cfg['locked_at'] = now()
                    self._save_cfg()
                    raise HubError(429, '비밀번호를 %d번 틀려 10분 동안 잠갔습니다.' % REMOTE_TRIES, 'locked')
                raise HubError(401, '비밀번호가 맞지 않습니다 (%d번 더 틀리면 10분 동안 잠깁니다)' % (REMOTE_TRIES - len(self.fails)), 'pin')
            self.fails = []
            tok = secrets.token_urlsafe(32)
            self.cfg['sessions'] = self._sessions()[-9:] + [{'h': hashlib.sha256(tok.encode('ascii')).hexdigest(), 'exp': t + REMOTE_DAYS * 86400, 'at': now()}]
            self.cfg['last_login'] = now()
            self._save_cfg()
            return tok

    def check(self, tok):
        if not tok or len(tok) > 200:
            return False
        h = hashlib.sha256(tok.encode('ascii', 'replace')).hexdigest()
        with self.lock:
            return any(secrets.compare_digest(str(x.get('h') or ''), h) for x in self._sessions())

    def logout(self, tok):
        h = hashlib.sha256(str(tok or '').encode('ascii', 'replace')).hexdigest()
        with self.lock:
            self.cfg['sessions'] = [x for x in self._sessions() if x.get('h') != h]
            self._save_cfg()

    def page(self):
        try:
            return read_text(REMOTE_APP).encode('utf-8')
        except OSError:
            return '<!DOCTYPE html><meta charset="utf-8"><p>바깥 화면 파일(바깥.html)이 없습니다.</p>'.encode('utf-8')

    def page_full(self):
        ""
        try:
            html = read_text(self.hub.app_path)
        except OSError:
            return '<!DOCTYPE html><meta charset="utf-8"><p>화면 파일(작가공방.html)이 없습니다.</p>'.encode('utf-8')
        inject = '<script>window.__HUB = ' + json.dumps({'token': 'remote', 'version': VERSION, 'remote': True}) + ';</script>\n'
        return html.replace('</head>', inject + '</head>', 1).encode('utf-8')

    def seen(self, pid=''):
        self.pc_seen = time.time()
        if pid:
            self.pc_pid = pid

    def live_put(self, body):
        keep = {}
        for k in ('pid', 'appr', 'line', 'queue', 'busy', 'run', 'chars', 'paused', 'hold'):
            if k in body:
                keep[k] = body[k]
        keep['at'] = now()
        self.live = keep
        self.seen(str(body.get('pid') or ''))
        return {'ok': True}

    def live_get(self):
        return {'live': self.live, 'pc': self.pc_info(), 'waiting': len(self.pending()), 'answers': self.recent(20), 'version': VERSION}

    def pc_info(self):
        t, rec = time.time(), None
        try:
            rec = self.hub.reg.get(self.pc_pid) if self.pc_pid else None
        except HubError:
            rec = None
        return {'alive': bool(self.pc_seen) and t - self.pc_seen < REMOTE_PC_ALIVE, 'ago': int(t - self.pc_seen) if self.pc_seen else None,
                'project': (rec.get('label') or rec.get('name')) if rec else ''}

    def _answers(self):
        d = load_json(self.ans_path, {})
        return [a for a in ((d.get('answers') if isinstance(d, dict) else None) or []) if isinstance(a, dict) and a.get('id')]

    def _write(self, lst):
        cut = (datetime.datetime.now() - datetime.timedelta(days=14)).strftime('%Y-%m-%d')
        wait = [a for a in lst if a.get('status') == 'wait']
        old = [a for a in lst if a.get('status') != 'wait' and str(a.get('at') or '') >= cut][-200:]
        keep = sorted(wait + old, key=lambda a: str(a.get('at') or ''))
        write_atomic(self.ans_path, json.dumps({'format': 'gongbang-remote-answers', 'version': 1,
                                                'how': '태블릿(바깥 문)에서 보낸 답입니다. PC에 켜 둔 작가공방 화면이 wait 인 것을 가져가 정하고 done · fail 로 적습니다. 손으로 고치지 않습니다.',
                                                'answers': keep}, ensure_ascii=False, indent=1))

    def pending(self):
        return [a for a in self._answers() if a.get('status') == 'wait']

    def recent(self, n=40):
        out = []
        for a in sorted(self._answers(), key=lambda a: str(a.get('at') or ''), reverse=True)[:n]:
            out.append({k: a.get(k) for k in ('id', 'pid', 'project', 'title', 'kind', 'choice', 'status', 'msg', 'at', 'done_at', 'uid')})
        return out

    @staticmethod
    def _clean(s, n):
        return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(s or '').replace('\r\n', '\n')).strip()[:n]

    def answer(self, body):
        pid = str(body.get('pid') or '')
        rec = self.hub.reg.get(pid)
        kind, choice = str(body.get('kind') or ''), str(body.get('choice') or '')
        if kind in REMOTE_ORDERS:
            return self.order(rec, kind, body)
        if choice not in REMOTE_CHOICES.get(kind, ()):
            raise HubError(400, '모르는 답입니다')
        uid, key = str(body.get('uid') or '')[:80], str(body.get('key') or '')[:400]
        if not uid and not key:
            raise HubError(400, '어느 서류인지 적혀 있지 않습니다')
        note = self._clean(body.get('note'), 2000)
        if choice == 'direct' and not note:
            raise HubError(400, '무엇을 하라는지 「작가의 말」에 적어 주세요')
        shots = []
        for x in (body.get('shots') or [])[:SHOT_MAX_EACH]:
            parts = [y for y in str(x or '').replace('/', '\\').split('\\') if y]
            if len(parts) == 3 and parts[0] == SHOT_DIR and not any(y in ('.', '..') for y in parts):
                shots.append('\\'.join(parts))
        if choice == 'revise' and not note and not shots and not body.get('frame_missing'):
            raise HubError(400, '무엇이 걸리는지 「작가의 말」에 적어 주세요')
        extra = {}
        if kind == 'review':
            cur = str(body.get('cur') or '')[:8]
            extra['cur'] = cur if cur in ('good', 'bad') else ''
        if kind == 'desk':
            if choice == 'move':
                extra['dept'] = str(body.get('dept') or '')[:80]
                if not extra['dept']:
                    raise HubError(400, '어느 부서로 보낼지 적혀 있지 않습니다')
            if choice == 'send':
                extra['tab'] = str(body.get('tab') or '')[:120]
                extra['to_project'] = str(body.get('to_project') or '')[:80]
                if not extra['tab']:
                    raise HubError(400, '어느 탭으로 보낼지 적혀 있지 않습니다')
            if body.get('idea'):
                extra['idea'] = self._clean(body.get('idea'), 4000)
            if body.get('close'):
                extra['close'] = True
        with self.lock:
            lst = self._answers()
            if any(a.get('status') == 'wait' and a.get('pid') == pid and a.get('kind') in ('desk', 'review') and (a.get('uid') or a.get('key')) == (uid or key) for a in lst):
                raise HubError(409, '이 서류에는 이미 보낸 답이 PC의 반영을 기다리고 있습니다')
            a = {'id': 'r' + datetime.datetime.now().strftime('%y%m%d%H%M%S') + secrets.token_hex(2), 'pid': pid, 'project': rec.get('label') or rec.get('name'),
                 'kind': kind, 'choice': choice, 'uid': uid, 'key': key, 'title': str(body.get('title') or '')[:120], 'note': note, 'shots': shots, 'at': now(), 'status': 'wait'}
            a.update(extra)
            lst.append(a)
            self._write(lst)
        return dict(a, pc=self.pc_info())

    def order(self, rec, kind, body):
        ""
        a = {'id': 'o' + datetime.datetime.now().strftime('%y%m%d%H%M%S') + secrets.token_hex(2), 'pid': rec['id'], 'project': rec.get('label') or rec.get('name'),
             'kind': kind, 'choice': '', 'uid': '', 'key': '', 'title': '', 'note': '', 'shots': [], 'at': now(), 'status': 'wait'}
        if kind == 'run':
            a['file'] = os.path.basename(str(body.get('file') or '').replace('\\', '/'))[:200]
            if not a['file']:
                raise HubError(400, '어느 요청 파일인지 적혀 있지 않습니다')
            a['only_new'] = bool(body.get('only_new'))
            a['title'] = ('검증하기 ' if a['only_new'] else '다시 검증 ') + a['file']
        elif kind == 'bring':
            g = body.get('group')
            a['group'] = None if g is None else str(g)[:80]
            a['title'] = '결재 서류 가져와' + (' — ' + a['group'] if a['group'] else (' — 본부 없음' if a['group'] == '' else ''))
        elif kind == 'next':
            a['title'] = '다음 탭으로 넘기기'
        elif kind == 'memo':
            m = body.get('memo') if isinstance(body.get('memo'), dict) else {}
            keep = {}
            for k in ('from', 'to', 'kind', 'title', 'body', 'to_project', 're', 'forward'):
                if m.get(k) is not None:
                    keep[k] = self._clean(m.get(k), 20000 if k == 'body' else 200)
            if not keep.get('to') or not keep.get('title'):
                raise HubError(400, '받는 탭과 제목이 있어야 합니다')
            a['memo'] = keep
            a['title'] = '전달: ' + keep['title'][:80]
        elif kind == 'export':
            a['what'] = str(body.get('what') or '')[:20]
            if a['what'] not in ('log', 'learning'):
                raise HubError(400, '모르는 내보내기입니다')
            a['tab'] = str(body.get('tab') or '')[:120]
            a['title'] = ('기록 내보내기' + (' — ' + a['tab'] if a['tab'] and a['tab'] != '*' else (' — 탭 없음' if a['tab'] == '*' else ''))) if a['what'] == 'log' else '학습자료 저장'
        elif kind == 'memo_status':
            a['memo_id'] = str(body.get('memo_id') or '')[:80]
            a['memo_to'] = str(body.get('status') or '')[:20]
            if not a['memo_id'] or not a['memo_to']:
                raise HubError(400, '어느 전달을 어떻게 할지 적혀 있지 않습니다')
            a['title'] = '전달 ' + a['memo_id'] + ' → ' + a['memo_to']
        with self.lock:
            lst = self._answers()
            same = [x for x in lst if x.get('status') == 'wait' and x.get('pid') == rec['id'] and x.get('kind') == kind and x.get('title') == a['title']]
            if same:
                raise HubError(409, '같은 주문이 이미 PC의 반영을 기다리고 있습니다')
            lst.append(a)
            self._write(lst)
        return dict(a, pc=self.pc_info())

    def done(self, aid, ok, msg):
        with self.lock:
            lst, hit = self._answers(), None
            for a in lst:
                if a.get('id') == aid and a.get('status') == 'wait':
                    a['status'], a['msg'], a['done_at'] = ('done' if ok else 'fail'), str(msg or '')[:300], now()
                    hit = a
            if hit:
                self._write(lst)
        return {'ok': bool(hit)}

    def items(self):
        waits = {}
        for a in self._answers():
            if a.get('status') == 'wait':
                waits[(a.get('pid'), a.get('uid') or a.get('key'))] = a
        out = []
        for rec in list(self.hub.reg.projects):
            pr = Project(rec, self.hub.mailbox)
            if not pr.exists():
                continue
            d = pr.data_dir()
            st, flow = load_json(os.path.join(d, '결정기록.json'), {}), load_json(os.path.join(d, '질문흐름.json'), {})
            st = st if isinstance(st, dict) else {}
            ch = flow.get('characters') if isinstance(flow, dict) and isinstance(flow.get('characters'), dict) else {}
            asks = [x for x in (st.get('asks') or []) if isinstance(x, dict)]
            ceo = [c['row'] for c in (st.get('ceo') or []) if isinstance(c, dict) and isinstance(c.get('row'), dict) and not c['row'].get('demo') and not c['row'].get('sample')]
            log = [r for r in (st.get('log') or []) if isinstance(r, dict)]
            seen_titles = {}
            for r in ceo + log:
                k = (r.get('file'), str(r.get('title') or '').strip())
                seen_titles.setdefault(k, set()).add(r.get('key'))
            twin = lambda r: len(seen_titles.get((r.get('file'), str(r.get('title') or '').strip()), ())) > 1
            rank = {'heavy': 0, 'mid': 1, 'light': 2}
            desk = [remote_item(r, 'desk', ch, asks, twin(r)) for r in ceo]
            desk.sort(key=lambda x: (rank.get(x['w'], 3), x['time']))
            newest, review = set(r.get('key') for r in ceo if r.get('key')), []
            for r in log:
                if r.get('status') != 'done' or r.get('demo') or r.get('sample') or r.get('trial'):
                    continue
                old = bool(r.get('key')) and r.get('key') in newest
                if r.get('key'):
                    newest.add(r['key'])
                if old or r.get('decidedBy') == 'author' or (isinstance(r.get('feedback'), dict) and r['feedback'].get('verdict')):
                    continue
                review.append(r)
            items_r = [remote_item(r, 'review', ch, asks, twin(r)) for r in review[:60]]
            for x in desk + items_r:
                w = waits.get((rec['id'], x['uid'] or x['key']))
                x['sent'] = {'id': w['id'], 'choice': w['choice'], 'at': w['at']} if w else None
            out.append({'pid': rec['id'], 'name': rec['name'], 'label': rec.get('label') or '', 'desk': desk, 'review': items_r, 'review_more': max(0, len(review) - 60)})
        return {'projects': out, 'pc': self.pc_info(), 'answers': self.recent(), 'version': VERSION}

    def status(self):
        return {'pc': self.pc_info(), 'answers': self.recent(), 'version': VERSION}

    def shot(self, body):
        pr = self.hub.project(str(body.get('pid') or ''))
        file = os.path.basename(str(body.get('file') or '').replace('\\', '/'))
        return pr.shot_save({'file': file, 'label': body.get('label'), 'data': body.get('data')})

    def shot_get(self, query):
        pr = self.hub.project((query.get('pid') or [''])[0])
        return pr.shot_read((query.get('path') or [''])[0])

    def tailscale(self):
        code, out = ts_run(['status', '--json'], 12)
        if code is None:
            return {'installed': False, 'error': out}
        info = {'installed': True, 'state': '', 'dns': '', 'online': False, 'serving': False, 'url': '', 'error': ''}
        try:
            j = json.loads(out[out.index('{'):]) if '{' in out else None
        except ValueError:
            j = None
        if isinstance(j, dict):
            me = j.get('Self') if isinstance(j.get('Self'), dict) else {}
            info.update(state=str(j.get('BackendState') or ''), dns=str(me.get('DNSName') or '').rstrip('.'), online=bool(me.get('Online')))
        else:
            info['error'] = scrub(out)[:400]
        code2, out2 = ts_run(['serve', 'status', '--json'], 12)
        info['serving'] = code2 is not None and any(('%s:%d' % (h, REMOTE_PORT)) in (out2 or '') for h in ('127.0.0.1', 'localhost'))
        info['url'] = ('https://' + info['dns'] + '/') if info['dns'] and info['serving'] else ''
        return info

    def tailscale_serve(self):
        if not self.on():
            raise HubError(400, '바깥에서 답하기를 먼저 켜 주세요 (비밀번호를 정하고 「켜기」)')
        code, out = ts_run(['serve', '--bg', str(REMOTE_PORT)], 45)
        if code is None:
            raise HubError(400, out)
        info = self.tailscale()
        links = []
        for u in re.findall(r'https://[^\s"\'<>]+', out or ''):
            if u not in links:
                links.append(u)
        return {'ok': bool(info.get('serving')), 'code': code, 'out': scrub(out or '')[-1500:], 'links': links[:5], 'info': info}


MCP_DIR = '10_MCP'
MCP_PROGRAM = 'gongbang_mcp.py'
MCP_KEYS = 'MCP 열쇠.json'
MCP_DOOR = '_MCP 문.json'
MCP_COUNT = 'MCP 대조.json'
MCP_LOG = 'MCP 대조 기록.txt'
MCP_KEY_FILE = '_MCP 열쇠.txt'
MCP_TRIAL = os.environ.get('GONGBANG_MCP_TRIAL') != '0'
MCP_PAGE = 10000
MCP_KEY_RE = re.compile(r'gbk_[A-Za-z0-9]{16,}')
MCP_KEY_BYTES = re.compile(rb'gbk_[A-Za-z0-9]{16,}')
MCP_DOC_KINDS = ('공지', '안내문', '인수인계문서', '요청 답')
MCP_TOOLS = ('status', 'first_read', 'doc', 'check', 'result', 'journal', 'precedent', 'depts', 'submit', 'progress', 'inbox', 'talk_reply', 'quick')
MCP_KEYLESS = ('status', 'doc', 'check')
MCP_WRITE = ('submit',)
MCP_FORMAL = ('talk_reply',)
MCP_TRIAL_FILE = 'MCP 시험.json'
MCP_TESTBED = os.environ.get('GONGBANG_MCP_TESTBED') or ''
MCP_WINDOW = int(os.environ.get('GONGBANG_MCP_WINDOW_SEC') or 14 * 86400)
MCP_STAGE1_N, MCP_BATCH, MCP_PASS = 5, 20, 95.0


def python_cmd():
    ""
    exe = os.path.abspath(sys.executable or 'python')
    d, b = os.path.split(exe)
    if b.lower() == 'pythonw.exe' and os.path.isfile(os.path.join(d, 'python.exe')):
        exe = os.path.join(d, 'python.exe')
    return exe


def has_mcp_key(p):
    ""
    try:
        with open(p, 'rb') as f:
            return bool(MCP_KEY_BYTES.search(f.read(MAX_FILE + 1)))
    except OSError:
        return False


def mcp_read(p):
    ""
    with open(p, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    body = raw[3:] if bom else raw
    for enc in ('utf-8', 'cp949'):
        try:
            text = body.decode(enc)
            return text, {'sha1': hashlib.sha1(raw).hexdigest(), 'enc': enc, 'bom': bom, 'exact': text.encode(enc) == body, 'bytes': len(raw)}
        except UnicodeDecodeError:
            continue
    text = body.decode('utf-8', 'replace')
    return text, {'sha1': hashlib.sha1(raw).hexdigest(), 'enc': 'utf-8', 'bom': bom, 'exact': False, 'bytes': len(raw)}


def mcp_pages(text, size=MCP_PAGE):
    ""
    out, i, n = [], 0, len(text)
    while i < n:
        j = min(n, i + size)
        if j < n:
            k = text.rfind('\n', i + size // 2, j)
            if k > i:
                j = k + 1
        out.append(text[i:j])
        i = j
    return out or ['']


def sha1t(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()


def _bigrams(s):
    s = re.sub(r'\s+', '', str(s or ''))
    return set(s[i:i + 2] for i in range(len(s) - 1))


def similarity(a, b):
    x, y = _bigrams(a), _bigrams(b)
    return len(x & y) / len(x | y) if (x or y) else 0.0


CONS_VER_RE = re.compile(r'(?<![0-9A-Za-z.])v?\d+(?:\.\d+){1,3}(?:\.fix\d*)?(?![0-9.])|(?<![0-9])\d+\s*단계', re.I)
CONS_HEAD_RE = re.compile(r'^\s*(?:[\[［【][^\]］】]{0,60}[\]］】]\s*)+')
CONS_ITEM_RE = re.compile(r'(?:^|(?<=\s))(?:[①-⑳]|★|☆|\d{1,2}(?:-\d{1,2})?[.)]|검토\s*\d+)(?=\s|$)')


def cons_text(title, question):
    t = CONS_HEAD_RE.sub('', str(title or ''))
    return CONS_ITEM_RE.sub(' ', CONS_VER_RE.sub(' ', t + ' ' + str(question or '')))


def cons_vers(title):
    return frozenset(re.sub(r'\s+', '', m.group(0).lower().lstrip('v')) for m in CONS_VER_RE.finditer(str(title or '')))


DECISION_KR = {'approve': '승인', 'reject': '미승인'}


def row_overruled(r):
    fb = r.get('feedback') if isinstance(r.get('feedback'), dict) else {}
    return r.get('status') == 'done' and r.get('decidedBy') != 'author' and fb.get('verdict') == 'bad' and r.get('decision') in ('approve', 'reject')


def row_final(r):
    ""
    fb = r.get('feedback') if isinstance(r.get('feedback'), dict) else {}
    if not row_overruled(r):
        if r.get('decision') in DECISION_KR:
            return DECISION_KR[r['decision']]
        return str(r.get('actionLabel') or '') or '보류'
    c = fb.get('correct')
    if c in DECISION_KR:
        return DECISION_KR[c]
    if c != 'other' and r.get('decision') == 'approve':
        return '미승인'
    return '보류'


def final_word(result_word, rating):
    ""
    w = str(result_word or '').strip()
    for head, word in (('미승인', '미승인'), ('승인', '승인'), ('보류', '보류'), ('작가 책상에서 기다림', '기다림'), ('아직 검증하지 않음', '검증 전')):
        if w.startswith(head):
            cat = word
            break
    else:
        cat = w or '검증 전'
    if cat == '승인' and rating == '싫어요':
        return '미승인', '절대 우선 원칙 3번 — 결과 칸은 승인이지만 작가가 싫어요를 남김'
    return cat, ''


STRICT = ('미승인', '보류', '기다림', '검증 전')
DIRECTIVES = {'keep': '이런 주제는 지금처럼 판단해 주세요', 'ask_first': '이런 주제는 혼자 판단하지 말고 작가에게 먼저 물어 주세요',
              'stricter': '이런 주제는 더 엄격하게 봐 주세요 (애매하면 미승인)', 'looser': '이런 주제는 더 너그럽게 봐 주세요 (큰 문제가 없으면 승인)'}


def directive_text(fb):
    ""
    if not isinstance(fb, dict) or not fb.get('directive'):
        return ''
    if fb['directive'] == 'custom':
        return str(fb.get('note') or '')
    return DIRECTIVES.get(fb['directive'], '') + (' — ' + str(fb['note']) if fb.get('note') else '')


def doubtful(words):
    ""
    w = str(words or '').strip()
    m = DOUBT_RE.search(w)
    return bool(m) and (len(w) <= 80 or m.start() <= 30)


ANSWER_KIND = {
    '확인됨': '승인 — 그대로 합니다',
    '고친 말': '미승인 + 작가의 말 — 그 말대로 고치고 「이렇게 고쳤습니다」로 알립니다 (같은 것을 다시 묻지 않음)',
    '이해 안 됨': '작가님이 이해하지 못하신 쪽 — 다르게 설명해 다시 여쭙니다',
    '다른 길': '말 없는 미승인 — 원하지 않으신 것입니다. 같은 것을 다시 올리지 않고, 뜻을 읽어 다른 길이 있을 때만 다른 제안으로',
    '종결': '종결 — 다시 언급하지 않습니다 (작가님이 닫으심 · 다른 대안으로 넘어간 일 · 끝까지 미승인)',
    '싫어요': '승인에 싫어요 — 미승인 (절대 우선 원칙 3번) · 작가 지시가 있으면 그 말대로 다시 검토해 새 서류로',
}
ANSWER_GOT = ('확인됨', '고친 말')


def answer_kind(x):
    ""
    fin = x.get('final')
    if fin in ('기다림', '검증 전', '', None):
        return ''
    words = ' '.join(str(x.get(k) or '') for k in ('author_note', 'note', 'directive')).strip()
    if fin == '승인':
        return '이해 안 됨' if doubtful(words) else '확인됨'
    if x.get('closed'):
        return '종결'
    if x.get('rating') == '싫어요':
        return '싫어요'
    if words:
        return '이해 안 됨' if doubtful(words) else '고친 말'
    return '다른 길'


def understood(x):
    ""
    return answer_kind(x) in ANSWER_GOT


def recovery_line(dec):
    ""
    got = [x for x in dec if understood(x)]
    n = len(dec)
    head = '이해 확인 — 회수 %d/%d (%d%%)' % (len(got), n, round(100.0 * len(got) / n) if n else 0)
    by = {}
    for x in dec:
        by.setdefault(answer_kind(x) or '답 전', []).append('%d' % x['n'])
    tail = []
    for k, what in (('고친 말', '작가의 말대로 고쳐 「이렇게 고쳤습니다」로 알릴 쪽 (다시 묻지 않음)'), ('이해 안 됨', '다르게 설명해 다시 여쭐 쪽'),
                    ('다른 길', '말 없는 미승인 — 같은 것을 다시 올리지 않을 쪽 (뜻을 읽어 다른 길이 있을 때만 다른 제안)'), ('종결', '종결 — 다시 언급하지 않을 쪽'),
                    ('싫어요', '승인에 싫어요 — 원칙 3번: 작가 지시대로 다시 검토해 새 서류로 올릴 쪽'),
                    ('답 전', '아직 답 전')):
        if by.get(k):
            tail.append('%s: %s' % (what, ' · '.join(by[k])))
    if len(got) == n and n:
        tail.insert(0, '모두 회수 — 이 서류의 재질의는 끝입니다')
    return head + (' · ' + ' · '.join(tail) if tail else '')


class McpDesk:
    ""

    def __init__(self, hub):
        self.hub = hub
        self.lock = threading.RLock()
        self.dir = os.path.dirname(os.path.abspath(hub.reg.path))
        self.keys_path = os.path.join(self.dir, MCP_KEYS)
        self.count_path = os.path.join(self.dir, MCP_COUNT)
        self.trial_path = os.path.join(self.dir, MCP_TRIAL_FILE)
        self.door = os.environ.get('GONGBANG_TEST_DOOR') or secrets.token_hex(24)
        c = load_json(self.count_path, {})
        self.count = {'calls': 0, 'mismatches': 0, 'last_call': '', 'last_mismatch': '', 'tools': {}}
        if isinstance(c, dict):
            for k in self.count:
                if isinstance(c.get(k), type(self.count[k])):
                    self.count[k] = c[k]

    def door_write(self, port, started, on=True):
        try:
            d = {'format': 'gongbang-mcp-door', 'version': VERSION, 'on': bool(on), 'port': port, 'door': self.door if on else '', 'started': started, 'at': now(),
                 'how': '작가공방이 켜질 때마다 새로 씁니다. MCP 프로그램이 이 파일로 작가공방을 찾습니다. 고치지 않습니다.'}
            write_atomic(os.path.join(self.dir, MCP_DOOR), json.dumps(d, ensure_ascii=False, indent=2) + '\n')
        except Exception:
            pass

    def book(self):
        d = load_json(self.keys_path, {})
        if not isinstance(d, dict) or not isinstance(d.get('projects'), dict):
            d = {'projects': {}}
        return d

    def book_save(self, d):
        d.update({'format': 'gongbang-mcp-keys', 'version': 1, 'updated': now(),
                  'how': '프로젝트마다 MCP 열쇠의 지문(sha256)만 적습니다. 열쇠 글자는 그 프로젝트의 통합관제 안내\\' + MCP_KEY_FILE + ' 에만 있습니다. 작가가 화면에서 엽니다 · 바꿉니다 · 닫습니다.'})
        write_atomic(self.keys_path, json.dumps(d, ensure_ascii=False, indent=2) + '\n')

    @staticmethod
    def sig(key):
        return hashlib.sha256(key.encode('utf-8')).hexdigest()

    def is_home(self, pr):
        return _real(pr.root) == _real(HOME)

    def key_path(self, pr):
        return os.path.join(pr.data_dir(), NEWS_DIR, MCP_KEY_FILE)

    def key_rel(self, pr):
        return pr.data_name() + '\\' + NEWS_DIR + '\\' + MCP_KEY_FILE

    def program_path(self):
        return os.path.join(HOME, MCP_DIR, MCP_PROGRAM)

    def info(self, pid):
        self.check_window()
        pr = self.hub.project(pid)
        rec = self.book()['projects'].get(pid)
        home = self.is_home(pr)
        why = self.why_not(pid, home)
        return {'pid': pid, 'open': bool(rec), 'opened': (rec or {}).get('opened', ''), 'changed': (rec or {}).get('changed', ''), 'trial': self.trial_on(), 'home': home,
                'temp': bool((rec or {}).get('temp')), 'testbed': pid == self.testbed_pid(),
                'can_open': not why, 'why_not': why,
                'key_file': self.key_rel(pr), 'program': self.program_path(), 'program_present': os.path.isfile(self.program_path()),
                'count': dict(self.count), 'snippet': self.snippet(), 'test': self.trial_summary()}

    def summary(self):
        b = self.book()['projects']
        return {'trial': self.trial_on(), 'open': sorted(b.keys()), 'temp': sorted(k for k, v in b.items() if isinstance(v, dict) and v.get('temp')),
                'program_present': os.path.isfile(self.program_path()), 'count': dict(self.count), 'stage': self.derive()['stage']}

    def why_not(self, pid, home):
        ""
        if home or not self.trial_on():
            return ''
        if pid == self.testbed_pid():
            return ''
        dv = self.derive()
        if dv['stage'] < 3:
            return '실험대(%s)가 단계 1(%d회 · 100%%)과 단계 2(%d회 평균 %d%% 이상)를 넘으면 다른 프로젝트 전부에 임시 열쇠를 엽니다 (작가 결정 2026-10-24 · 지금 단계 %d).' % (
                MCP_TESTBED, MCP_STAGE1_N, MCP_BATCH, MCP_PASS, dv['stage'])
        return ''

    def snippet(self):
        ""
        prog, py = self.program_path(), python_cmd()
        entry = json.dumps({'gongbang': {'command': py, 'args': [prog]}}, ensure_ascii=False, indent=2)
        return {'desktop': entry[1:-1].strip('\n'), 'code': 'claude mcp add gongbang -- "%s" "%s"' % (py, prog), 'python': py}

    def _write_key_file(self, pr, key, closed=False, temp=False, temp_end='', why=''):
        p = self.key_path(pr)
        g_makedirs(os.path.dirname(p), exist_ok=True)
        name = pr.rec.get('label') or pr.rec.get('name') or ''
        if closed:
            text = ('작가공방 MCP 열쇠 — %s\n\n닫힘 (%s). %s 이 프로젝트는 지금처럼 파일로 일합니다.\n'
                    '다시 열면 이 파일에 새 열쇠가 적힙니다.\n') % (name, now(), why or '작가가 화면에서 MCP를 닫았습니다.')
        elif temp:
            until = ('14일 시험이 끝나는 때: %s. 그때 기준(정확도 95%%)에 못 미치면 이 열쇠는 거둬집니다.' % temp_end) if temp_end else '14일 시험은 통과했습니다. 정식으로 바꿀 때까지 임시 열쇠로 씁니다.'
            text = ('작가공방 MCP 열쇠 — %s (임시 · 시험 중)\n\n'
                    '이 열쇠는 「이 방은 %s의 방」이라는 것을 작가공방에 알리는 신분증입니다. 허가는 작가가 합니다.\n'
                    '임시 열쇠입니다 — 작가공방 MCP 를 시험하는 동안만 씁니다 (작가 결정 2026-10-16). 읽기와 서류 검사만 됩니다. 서류는 지금처럼 파일로 넣습니다.\n'
                    '%s\n'
                    'MCP 도구를 부를 때마다 key 칸에 아래 한 줄을 그대로 넣습니다 — 그래야 시험의 회로 셉니다.\n'
                    '검증 요청 · 전달 · 통합관제 요청 · 대화 · 기록 어디에도 옮겨 적지 않습니다 (적힌 서류는 작가공방이 받지 않습니다). (%s)\n\n%s\n') % (name, name, until, now(), key)
        else:
            text = ('작가공방 MCP 열쇠 — %s\n\n'
                    '이 열쇠는 「이 방은 %s의 방」이라는 것을 작가공방에 알리는 신분증입니다. 허가는 작가가 합니다.\n'
                    '작가공방 MCP 도구를 부를 때 key 칸에 아래 한 줄을 그대로 넣습니다.\n'
                    '검증 요청 · 전달 · 통합관제 요청 · 대화 · 기록 어디에도 옮겨 적지 않습니다 (적힌 서류는 작가공방이 받지 않습니다).\n'
                    '작가가 화면에서 「열쇠 바꾸기」를 누르면 이 줄이 바뀌고 옛 열쇠는 막힙니다. (%s)\n\n%s\n') % (name, name, now(), key)
        tmp = p + '.tmp'
        with open(tmp, 'w', encoding='utf-8', newline='\r\n') as f:
            f.write(text)
        replace_retry(tmp, p)

    def _set(self, pid, action):
        pr = self.hub.project(pid)
        if not pr.exists():
            raise HubError(404, '프로젝트 폴더를 찾지 못했습니다: ' + pr.root)
        if not ALLOW.ok(pr.data_dir()):
            raise HubError(403, '「건드릴 수 있는 폴더」 목록 밖이라 열쇠를 적지 않습니다')
        with self.lock:
            b = self.book()
            rec = b['projects'].get(pid)
            temp = bool((rec or {}).get('temp'))
            if action == 'open':
                why = self.why_not(pid, self.is_home(pr))
                if why:
                    raise HubError(403, why)
                if rec:
                    raise HubError(409, '이미 열려 있습니다. 열쇠를 새로 하려면 「열쇠 바꾸기」를 누르세요.')
                temp = self.trial_on() and not self.is_home(pr)
            elif not rec:
                raise HubError(409, '열려 있지 않습니다.')
            if action == 'close':
                self._write_key_file(pr, '', closed=True)
                b['projects'].pop(pid, None)
                b.setdefault('closed', {})[pid] = now()
            else:
                end = ''
                if temp:
                    w = self.window_start()
                    end = w.get('end_at', '')
                key = 'gbk_' + secrets.token_hex(20)
                self._write_key_file(pr, key, temp=temp, temp_end=end)
                rec = dict(rec or {'opened': now()}, sig=self.sig(key), changed=now(), name=pr.rec.get('name') or '', temp=temp)
                if temp:
                    rec['until'] = end
                b['projects'][pid] = rec
                b.get('closed', {}).pop(pid, None)
                if action == 'open':
                    self.trial_start(pid)
            self.book_save(b)
        try:
            self.hub.ledger.add([{'ev': 'mcp_' + action, 'pid': pid}])
        except (OSError, ValueError, TypeError):
            pass
        return self.info(pid)

    def who(self, key):
        key = str(key or '').strip()
        if not MCP_KEY_RE.fullmatch(key):
            return None
        s = self.sig(key)
        for pid, rec in self.book()['projects'].items():
            if isinstance(rec, dict) and secrets.compare_digest(str(rec.get('sig') or ''), s):
                try:
                    return self.hub.project(pid)
                except HubError:
                    return None
        return None

    def note(self, tool, ok_call=True):
        with self.lock:
            self.count['calls'] += 1
            self.count['last_call'] = now()
            self.count['tools'][tool] = self.count['tools'].get(tool, 0) + 1
            try:
                write_atomic(self.count_path, json.dumps(dict(self.count, format='gongbang-mcp-count', version=1), ensure_ascii=False, indent=2) + '\n')
            except OSError:
                pass

    def report(self, body):
        ""
        tool = re.sub(r'[^a-z_]', '', str(body.get('tool') or ''))[:20]
        where = re.sub(r'[\r\n\t]', ' ', str(body.get('path') or ''))[:200]
        why = re.sub(r'[\r\n\t]', ' ', str(body.get('why') or ''))[:120]
        pr = self.who(body.get('key')) if body.get('key') else None
        if pr:
            self.flip(pr.rec['id'])
        with self.lock:
            self.count['mismatches'] += 1
            self.count['last_mismatch'] = now()
            try:
                write_atomic(self.count_path, json.dumps(dict(self.count, format='gongbang-mcp-count', version=1), ensure_ascii=False, indent=2) + '\n')
                with open(os.path.join(self.dir, MCP_LOG), 'a', encoding='utf-8', newline='\r\n') as f:
                    f.write(redact('%s — 어긋남 · 도구 %s · %s · %s\n' % (now(), tool, where, why)))
            except OSError:
                pass
        return {'noted': True, 'count': dict(self.count)}

    def call(self, tool, args):
        if tool == 'report':
            return self.report(args)
        if tool not in MCP_TOOLS:
            raise HubError(404, '없는 도구입니다: ' + tool)
        self.check_window()
        pr = None
        key = str(args.get('key') or '').strip()
        if key:
            pr = self.who(key)
            if not pr:
                self.note(tool)
                return {'ok': False, 'error': '열쇠가 맞지 않습니다. 이 프로젝트의 「통합관제 안내\\' + MCP_KEY_FILE + '」를 다시 읽어 그 줄을 그대로 넣으세요. '
                                              '작가가 「열쇠 바꾸기」를 눌렀거나 MCP를 닫았을 수 있습니다. 그동안은 지금처럼 파일로 일합니다.'}
        elif tool not in MCP_KEYLESS:
            self.note(tool)
            return {'ok': False, 'error': '이 도구는 열쇠가 있어야 합니다: 이 프로젝트의 「통합관제 안내\\' + MCP_KEY_FILE + '」의 gbk_ 로 시작하는 한 줄을 key 칸에 넣으세요. '
                                          '파일이 없으면 이 프로젝트는 아직 MCP가 열리지 않은 것입니다 — 지금처럼 파일로 일합니다.'}
        if pr and not pr.exists():
            return {'ok': False, 'error': '프로젝트 폴더를 찾지 못했습니다. 지금처럼 파일로 일하세요.'}
        rec = self.book()['projects'].get(pr.rec['id']) if pr else None
        if tool in MCP_WRITE and (not pr or not self.is_home(pr) or (rec or {}).get('temp')):
            self.note(tool)
            if pr:
                self.tally(pr.rec['id'], tool, 'skip')
            return {'ok': False, 'error': '서류 넣기는 통합관제의 정식 열쇠만 합니다 (임시 열쇠는 읽기와 서류 검사만 — 작가 결정 2026-10-16). 서류는 지금처럼 파일로 넣으세요.'}
        if tool in MCP_FORMAL and (rec or {}).get('temp'):
            self.note(tool)
            self.tally(pr.rec['id'], tool, 'skip')
            return {'ok': False, 'error': '말하기의 답을 MCP 로 남기는 것은 정식 열쇠만 합니다 (임시 열쇠는 읽기와 서류 검사만 — 작가 결정 2026-10-16). 답은 파일로 남기세요: '
                                          '「%s\\<탭 id>\\%s\\」 에 .md 파일 하나 (글 전체가 답이 됩니다 · 작가공방이 몇 초 안에 받아 적습니다). 탭 id 와 그 길은 gongbang_inbox 가 알려 줍니다.' % (pr.talk_shown(), TALK_OUT)}
        try:
            out = getattr(self, 't_' + tool)(pr, args)
            if not out.get('ok', True):
                cls = 'skip'
            elif tool == 'result' and any(x.get('gap') for x in out.get('decisions') or []):
                cls = 'bad'
            else:
                cls = 'ok'
        except HubError as e:
            out, cls = {'ok': False, 'error': e.msg}, ('skip' if e.code in (400, 404, 409) else 'bad')
        except Exception as e:
            out, cls = {'ok': False, 'error': scrub('작가공방 안에서 문제가 생겼습니다: %s — 이 글은 파일로 읽으세요.' % e)}, 'bad'
        if pr:
            self.tally(pr.rec['id'], tool, cls, out.get('round_doc'), bool(out.get('decided')))
        out.setdefault('ok', True)
        out['tool'] = tool
        out['version'] = VERSION
        if pr:
            out['project'] = pr.rec.get('label') or pr.rec.get('name') or ''
        for part in out.get('parts', []):
            part['sha1'] = sha1t(part.get('text') or '')
        self.note(tool)
        return out

    def file_part(self, p, shown, page=1, section=''):
        if not os.path.isfile(p):
            raise HubError(404, '파일이 없습니다: ' + shown)
        if os.path.getsize(p) > MAX_FILE:
            return {'kind': 'text', 'text': '이 파일은 너무 커서(3MB 넘음) MCP로 건네지 않습니다. 파일로 읽으세요: ' + shown}
        text, meta = mcp_read(p)
        if not meta['exact']:
            return {'kind': 'text', 'text': '이 파일은 글자 꼴(인코딩)이 달라 MCP로 그대로 옮기지 못합니다. 파일로 읽으세요: ' + shown}
        whole = len(text)
        part_of = ''
        if section:
            got = self.section_of(text, section)
            if got is None:
                return {'kind': 'text', 'text': '「%s」 대목을 찾지 못했습니다: %s — section 없이 부르면 전문을 줍니다.' % (section, shown)}
            text, part_of = got, section
        pages = mcp_pages(text)
        try:
            page = max(1, int(page or 1))
        except (TypeError, ValueError):
            page = 1
        if page > len(pages):
            return {'kind': 'text', 'text': '%s 는 %d쪽까지 있습니다 (page=%d 없음).' % (shown, len(pages), page)}
        st = os.stat(p)
        start = sum(len(x) for x in pages[:page - 1])
        return {'kind': 'file', 'path': shown, 'text': pages[page - 1], 'page': page, 'pages': len(pages), 'chars': len(text), 'whole': whole,
                'from': start + 1, 'to': start + len(pages[page - 1]), 'file_sha1': meta['sha1'], 'section': part_of,
                'mtime': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M')}

    @staticmethod
    def section_of(text, want):
        ""
        lines = text.splitlines(keepends=True)
        w = _fold(re.sub(r'\s+', ' ', want)).strip()
        start, level = None, 0
        for i, ln in enumerate(lines):
            m = re.match(r'^(#{1,6})\s+(.*)$', ln.rstrip('\r\n'))
            if not m:
                continue
            if start is None:
                if w and w in _fold(re.sub(r'\s+', ' ', m.group(2))):
                    start, level = i, len(m.group(1))
            elif len(m.group(1)) <= level:
                return ''.join(lines[start:i])
        return ''.join(lines[start:]) if start is not None else None

    @staticmethod
    def text_part(lines):
        return {'kind': 'text', 'text': '\n'.join(lines)}

    @staticmethod
    def match_name(names, want):
        ""
        w = _fold(str(want or '').strip())
        if not w:
            return None, []
        for n in names:
            if _fold(n) == w or _fold(os.path.splitext(n)[0]) == w:
                return n, []
        hits = [n for n in names if w in _fold(n)]
        return (hits[0], []) if len(hits) == 1 else (None, hits)

    @staticmethod
    def listing(d, ext=DOC_EXT, skip=None):
        try:
            names = sorted(e.name for e in os.scandir(d) if e.is_file() and not e.name.startswith(('.',)) and e.name.lower().endswith(ext) and not (skip and skip(e.name)))
        except OSError:
            names = []
        return names

    def t_status(self, pr, args):
        hub = self.hub
        j = hub.jev.info()
        try:
            L = hub.local.status()
        except Exception:
            L = {'up': False, 'models': []}
        lines = ['작가공방 v%s — 켜져 있음 (127.0.0.1:%d)' % (VERSION, hub.port),
                 'Jev: ' + ('키 있음' if j.get('key_present') else '키 없음') + (' · 마지막 호출 %s %s' % (j['last'].get('at', ''), '되었음' if j['last'].get('ok') else '실패') if isinstance(j.get('last'), dict) else ' · 아직 부르지 않음'),
                 '이 PC 모델(Ollama): ' + ('켜짐 · 모델 %d개' % len(L.get('models') or []) if L.get('up') else '꺼짐'),
                ('MCP: 시험 중 (v%s) — %s' % (VERSION, self.trial_summary()['stage_text'])) if self.trial_on() else 'MCP: 열린 프로젝트에서 씀',
                 'MCP 대조: 부름 %d번 · 어긋남 %d번' % (self.count['calls'], self.count['mismatches']),
                 '파일 길: 그대로 열려 있음 — 전달 · 통합관제 요청은 지금처럼 파일로 넣습니다. 검증 요청은 통합관제만 MCP 로도 넣을 수 있습니다 (gongbang_submit).',
                 '작가가 「작가공방 확인해」라고 하면: gongbang_inbox (tab=이 방의 탭 이름 · 닉네임) — 말하기(작가가 이 탭에 쓴 글) · 전달함 · 서류의 새 결과를 한 번에. 답은 gongbang_talk_reply (v2.7.5).',
                 '판정 · 결재는 작가공방과 작가가 합니다. MCP 로는 결재 · 부서 · 탭 · 설정을 바꿀 수 없습니다.']
        if pr:
            r = self.book()['projects'].get(pr.rec['id']) or {}
            lines.insert(1, '이 방의 프로젝트: %s (열쇠 맞음%s)' % (pr.rec.get('label') or pr.rec.get('name'), ' · 임시 열쇠 — 읽기와 검사만 · %s 까지' % r.get('until', '') if r.get('temp') else ''))
            o = self.trial()['open'].get(pr.rec['id']) or {}
            lines.insert(2, '시험의 셈: 이 프로젝트의 지금 회 — 부름 %d번 (서류의 결과를 읽으면 한 회가 끝남 · 부를 때마다 key 를 넣어야 셈)' % o.get('calls', 0))
            lines.insert(1, '부르는 말: ' + ' '.join(ln.replace('**', '') for ln in hub.owner.lines(pr)))
        out = {'title': '상태', 'parts': [self.text_part(lines)]}
        want = str(args.get('tab') or '').strip()
        done = args.get('done') is True or str(args.get('done') or '').strip().lower() in ('1', 'true', 'yes', '예', '끝')
        note = str(args.get('working') or '').strip() if not isinstance(args.get('working'), bool) else ''
        asked = bool(want or done or note or args.get('working') is True or args.get('minutes'))
        if asked and not pr:
            lines.append('일하는 중 알리기: 열쇠가 있어야 합니다 (key_file 에 이 프로젝트의 열쇠 파일 길) — 알리지 못했습니다.')
            out['parts'] = [self.text_part(lines)]
        elif asked:
            seats = pr.seats_read()['seats']
            seat = pr.talk_seat(want, seats) if want else None
            if not seat or seat.get('off'):
                lines.append('일하는 중 알리기: tab 에 이 방의 탭 이름(또는 닉네임)을 넣으세요 — 알리지 못했습니다. 이 프로젝트의 탭: ' + (' / '.join(self.seat_label(x) for x in seats if not x.get('off')) or '없음'))
            elif done:
                was = hub.work.stop(pr, seat)
                lines.append('일을 끝낸 것으로 알렸습니다: %s — 화면의 그 팀원이 일하는 모습을 거둡니다.' % self.seat_label(seat) if was else '%s 은(는) 일하는 중으로 알려져 있지 않았습니다 (이미 끝났거나 정한 때가 지났습니다).' % self.seat_label(seat))
                out.update(working=False, tab=seat.get('id') or seat['name'])
            else:
                w = hub.work.start(pr, seat, note, args.get('minutes'), '알림')
                r = Work._row(w)
                lines.append('일하는 중으로 알렸습니다: %s%s — %s 부터 %s 까지 화면의 그 팀원이 일하는 모습으로 보입니다. 더 걸리면 그 전에 다시 부르고(minutes 로 길이를 정할 수 있음 · 가장 길게 %d분), 끝나면 done=true 로 한 번 더 부릅니다.'
                             % (self.seat_label(seat), (' · 「%s」' % r['note']) if r['note'] else '', r['since'], r['until'], WORK_MAX))
                out.update(working=True, tab=seat.get('id') or seat['name'], until=r['until'])
            out['parts'] = [self.text_part(lines)]
        elif pr:
            ws = hub.work.of(pr.rec['id'])
            lines.append('지금 일하는 중으로 알려진 탭: ' + (' · '.join('%s(%s 까지)' % (w['name'], w['until']) for w in ws) if ws else '없음')
                         + ' — 일을 시작할 때 tab(이 방의 탭 이름 · 닉네임)과 working(무엇을 하는지 한 줄)을 넣어 이 도구를 부르면 화면의 그 팀원이 일하는 모습이 됩니다 (끝나면 done=true).')
            out['parts'] = [self.text_part(lines)]
        return out

    def t_first_read(self, pr, args):
        p = os.path.join(pr.data_dir(), NEWS_DIR, '_먼저 읽기.md')
        shown = pr.data_name() + '\\' + NEWS_DIR + '\\_먼저 읽기.md'
        lines = ['작업을 시작할 때 읽는 글입니다 (공지 · 안내문 · 인수인계문서의 표 · 이 프로젝트가 보낸 요청의 답 · 탭 표 · 탭마다 온 전달).',
                 '공지와 프로젝트 지침이 다르면 공지가 먼저입니다. 표에 있는 글은 「문서 읽기」(doc)로 전문을 읽습니다.']
        return {'title': '먼저 읽기', 'parts': [self.text_part(lines), self.file_part(p, shown, args.get('page'))]}

    def doc_dirs(self, pr):
        ""
        if pr:
            base = os.path.join(pr.data_dir(), NEWS_DIR)
            front = pr.data_name() + '\\' + NEWS_DIR + '\\'
            return {k: (os.path.join(base, k), front + k + '\\') for k in MCP_DOC_KINDS}
        out = {'인수인계문서': (DOCS_DIR, os.path.basename(DOCS_DIR) + '\\'), '안내문': (os.path.join(FEED_DIR, FEED_GUIDE), os.path.basename(FEED_DIR) + '\\' + FEED_GUIDE + '\\'),
               '공지': (os.path.join(FEED_DIR, FEED_NOTICE), os.path.basename(FEED_DIR) + '\\' + FEED_NOTICE + '\\')}
        return out

    def t_doc(self, pr, args):
        kind = str(args.get('kind') or '').strip()
        dirs = self.doc_dirs(pr)
        if kind and kind not in MCP_DOC_KINDS:
            return {'ok': False, 'error': 'kind 는 ' + ' · '.join(MCP_DOC_KINDS) + ' 가운데 하나입니다.'}
        if kind == '요청 답' and not pr:
            return {'ok': False, 'error': '「요청 답」은 그 프로젝트의 것이라 열쇠가 있어야 합니다.'}
        skip = (lambda n: '작가님몫' in n) if not pr else None
        kinds = [kind] if kind else [k for k in MCP_DOC_KINDS if k in dirs]
        name = str(args.get('name') or '').strip()
        if not name:
            lines = ['이름(name)을 넣으면 그 글의 전문을 줍니다. 대목만 보려면 section 에 머리글의 낱말을 넣습니다.']
            for k in kinds:
                d, front = dirs[k]
                names = [n for n in self.listing(d, skip=skip) if not n.startswith('_')]
                lines.append('')
                lines.append('[%s] %d편 — %s' % (k, len(names), front))
                for n in sorted(names, reverse=(k == '공지')):
                    try:
                        st = os.stat(os.path.join(d, n))
                        head = first_line(read_text(os.path.join(d, n))[:3000]) if st.st_size <= MAX_FILE else ''
                        day = datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d')
                    except OSError:
                        head, day = '', ''
                    lines.append('- %s · %s — %s' % (day, n, head))
            return {'title': '문서 읽기 — 목록', 'parts': [self.text_part(lines)]}
        cands = []
        for k in kinds:
            d, front = dirs[k]
            for n in self.listing(d, skip=skip):
                if not n.startswith('_'):
                    cands.append((k, n))
        hit, many = self.match_name([n for k, n in cands], name)
        if not hit:
            return {'ok': False, 'error': ('「%s」이(가) 든 글이 여럿입니다: ' % name + ' · '.join(many[:12]) + ' — 이름을 더 적어 주세요.') if many else ('「%s」 글을 찾지 못했습니다. name 없이 부르면 목록을 줍니다.' % name)}
        k = [k for k, n in cands if n == hit][0]
        d, front = dirs[k]
        part = self.file_part(os.path.join(d, hit), front + hit, args.get('page'), str(args.get('section') or '').strip())
        lines = ['%s · %s' % (k, hit)] + (['대목만 줍니다: 「%s」 — 전문은 section 없이 부르세요.' % part['section']] if part.get('section') else [])
        return {'title': '문서 읽기', 'parts': [self.text_part(lines), part]}

    def t_check(self, pr, args):
        kind = str(args.get('kind') or '검증 요청').strip()
        text = args.get('text')
        if isinstance(text, (dict, list)):
            text = json.dumps(text, ensure_ascii=False)
        text = str(text or '')
        if not text.strip():
            return {'ok': False, 'error': 'text 에 검사할 서류의 글을 그대로 넣으세요 (검증 요청은 json 글 전체).'}
        block, warn, note = [], [], []
        everything = text
        if MCP_KEY_RE.search(everything):
            block.append('MCP 열쇠(gbk_…)가 적혀 있습니다 — 작가공방은 이 서류를 받지 않습니다. 그 줄을 지우세요.')
        if redact(everything) != everything:
            block.append('키 · 토큰으로 보이는 글(apikey_… · Bearer …)이 있습니다 — 어떤 칸에도 적지 않습니다. 키가 필요한 일이면 환경 변수의 이름만 적습니다.')
        if re.search(r'(?<![A-Za-z0-9])[A-Za-z]:[\\/]', everything):
            block.append('전체 길(C:\\…)이 있습니다 — 작가공방 폴더에서부터 적거나, 밖이면 「바탕화면\\…」부터 적습니다 (v2.6.8 공지).')
        if '```' in everything:
            block.append('코드 울타리(```)가 있습니다 — 서류는 문장으로 된 보고서로 씁니다 (인수인계문서 02 · 2-1).')
        if kind == '이용허가서':
            note.append('이용허가서는 열쇠가 생기기 전의 일이라 지금처럼 파일로 냅니다: 그 프로젝트의 작가공방 폴더\\작가공방 이용허가서.md (서식은 인수인계 문서 안).')
            return self.check_out(block, warn, note, '이용허가서')
        try:
            data = json.loads(text.lstrip('\ufeff'))
        except ValueError as e:
            block.insert(0, 'json 으로 읽히지 않습니다: %s — 작가공방은 이 파일을 받지 못합니다.' % str(e)[:120])
            return self.check_out(block, warn, note, '검증 요청')
        items = good_items(data)
        if items is None or not items:
            block.append('items 목록이 없거나 비었습니다 — 작가공방은 「검증 요청 모양이 아닙니다」로 받습니다.')
            return self.check_out(block, warn, note, '검증 요청')
        meta = data if isinstance(data, dict) else {}
        if pr and str(meta.get('seat') or '').strip():
            try:
                st = pr.talk_seat(meta.get('seat'))
                if st and not st.get('off'):
                    self.hub.work.start(pr, st, '검증 요청 서류를 쓰는 중 — ' + first_line(meta.get('title'), 40), None, '서류 검사', soft=True)
            except (OSError, ValueError, HubError):
                pass
        if meta.get('format') != 'gongbang-review-request' or meta.get('version') != 2:
            warn.append('머리에 "format": "gongbang-review-request", "version": 2 를 적습니다.')
        summ = str(meta.get('summary') or '').strip()
        if not summ:
            warn.append('갑지 요약(summary)이 없습니다 — 결재판 첫 장에 이번 질의의 맥락이 보이지 않습니다 (500자 안).')
        elif len(summ) > 500:
            warn.append('갑지 요약(summary)이 %d자입니다 — 500자 안을 바랍니다.' % len(summ))
        if not str(meta.get('batch') or '').strip():
            warn.append('묶음(batch) 이름이 없습니다 — 날짜로 묶입니다.')
        asks = {str(a.get('id')): a for a in (meta.get('asks') or []) if isinstance(a, dict) and a.get('id') is not None}
        for aid, a in asks.items():
            if not str(a.get('said') or '').strip():
                warn.append('asks 의 %s 에 작가의 말(said)이 비었습니다 — 작가가 한 말을 그대로 옮깁니다.' % aid)
        ids, keys = {}, set()
        log, seats = [], []
        if pr:
            rec = load_json(os.path.join(pr.data_dir(), '결정기록.json'), {})
            log = [r for r in (rec.get('log') if isinstance(rec, dict) else []) or [] if isinstance(r, dict) and not r.get('demo') and not r.get('sample')]
            keys = set(str(r.get('key') or '') for r in log)
            seats = pr.seats_read()['seats']
            pr._check_evidence(items, {})
        else:
            note.append('열쇠 없이 검사했습니다 — 근거 대조 · 이미 답하신 것과 겹침 · 탭 이름은 보지 않았습니다. 열쇠를 넣으면 함께 봅니다.')
        kd = norm_kind(meta.get('kind'))
        if kd == KIND_UNDERSTAND:
            note.append('이해 확인 서류입니다 — 모델은 판정하지 않고 작가님 책상으로 바로 갑니다. 회수율(맞음 ÷ 쪽)은 gongbang_result · gongbang_progress 에 보입니다. 맞음이 아닌 쪽은 작가의 말대로 고쳐 새 서류로 다시 여쭙니다.')
            if not asks:
                warn.append('이해 확인 서류에 asks(작가님의 말)가 없습니다 — 무엇을 이해했는지 견줄 작가님의 말을 그대로 옮겨 붙입니다.')
        cons = self.hub.consist.of(pr, record=False) if pr else None
        fseat = str(meta.get('seat') or '').strip()
        if pr and fseat and not seat_find(seats, fseat):
            warn.append('seat 「%s」이(가) 이 프로젝트의 탭에 없습니다 — 그 이름으로 임시 탭이 생깁니다 (「먼저 읽기」의 탭 표를 보세요).' % fseat)
        untagged = 0
        for i, it in enumerate(items):
            iid = str(it.get('id')) if it.get('id') not in (None, '') else ''
            label = '%d쪽%s「%s」' % (i + 1, ' (' + iid + ')' if iid else '', str(it.get('title') or it.get('question') or '')[:40])
            if not iid:
                warn.append(label + ': id 가 없습니다 — 다시 올릴 때 가리키기 어렵습니다.')
            elif iid in ids:
                block.append(label + ': id 「%s」이(가) 이 파일 안에서 겹칩니다.' % iid)
            ids[iid] = 1
            miss = [n for k, n in (('if_approve', '승인하면'), ('if_reject', '미승인하면'), ('risk', '생길 수 있는 문제')) if not str(it.get(k) or it.get(k + 'd') or '').strip()]
            if miss:
                block.append(label + ': 틀 빠짐 — ' + ' · '.join(miss) + ' (작가전담이 되돌립니다).')
            a_ids = [str(x) for x in ([] if it.get('ask') in (None, '') else (it['ask'] if isinstance(it.get('ask'), list) else [it['ask']]))]
            said_t = ' '.join(str(asks[x].get('said') or '') for x in a_ids if x in asks)
            rb = robot_item(it, said_t)
            if rb:
                shown = []
                for k, ws in rb:
                    shown.extend(w for w in ws if w not in shown)
                block.append(label + ': 작가가 읽을 수 없는 말 — ' + ' · '.join(shown[:6]) + (' 외 %d' % (len(shown) - 6) if len(shown) > 6 else '')
                             + ' (' + ' · '.join(FIELD_KR.get(k, k) for k, _ in rb) + '). 작가님이 하신 말로 풀어 씁니다 — 이름이 꼭 필요하면 풀어 쓴 말 뒤 괄호 안에. 서류함에서는 올린 탭으로 되돌아갑니다.')
            if not a_ids or not said_t.strip():
                warn.append(label + ': 이 서류를 낳은 작가의 말이 붙어 있지 않습니다 (ask → asks.said) — 결재판 맨 위에 작가님이 하신 말이 보여야 작가님이 무엇을 정하는지 압니다.')
            for k, n in (('background', '배경'), ('proposal', '제안'), ('after', '승인되면 할 일')):
                if not str(it.get(k) or '').strip():
                    warn.append(label + ': %s(%s)이 없습니다.' % (n, k))
            if not str(it.get('question') or '').strip():
                warn.append(label + ': 질문(question)이 없습니다.')
            tg = it.get('tags')
            if tg not in (None, '', []):
                if not isinstance(tg, list) or any(not isinstance(x, str) or not x.strip() for x in tg):
                    warn.append(label + ': 꼬리표(tags)는 낱말의 목록으로 적습니다 — 예: "tags": ["결재판", "선례"].')
                else:
                    if len(tg) > 8:
                        warn.append(label + ': 꼬리표(tags)가 %d개입니다 — 8개까지만 씁니다 (나머지는 버려집니다).' % len(tg))
                    long_t = [x for x in tg if len(x.strip().lstrip('#')) > 40]
                    if long_t:
                        warn.append(label + ': 꼬리표 「%s」이(가) 40자를 넘습니다 — 짧은 이름으로 적습니다.' % long_t[0][:40])
                    rw = []
                    for x in tg[:8]:
                        rw.extend(w for w in robot_words(x, said_t) if w not in rw)
                    if rw:
                        warn.append(label + ': 꼬리표에 작가가 읽기 어려운 말 — %s. 꼬리표도 작가님 책상에 보이니 작가님이 쓰시는 말로 적습니다.' % ' · '.join(rw[:4]))
            else:
                untagged += 1
            body = ''.join(str(it.get(k) or '') for k in ('background', 'question', 'proposal'))
            if len(body) > 800:
                warn.append(label + ': 배경 + 질문 + 제안이 %d자입니다 — 800자 안을 바랍니다.' % len(body))
            for k in ('background', 'question', 'proposal', 'if_approve', 'if_reject', 'risk', 'after'):
                v = str(it.get(k) or '')
                if re.search(r'(^|\n)\s*\[[^\]\n]{1,14}\]', v):
                    warn.append(label + ': %s 에 대괄호 머리표([정할 것] 같은 것)가 있습니다 — 칸이 이미 이름을 붙입니다.' % k)
                if re.search(r'(^|\n)\s*\|.*\|\s*(\n|$)', v):
                    warn.append(label + ': %s 에 마크다운 표가 있습니다 — 문장으로 씁니다.' % k)
            a = it.get('ask')
            for x in ([] if a in (None, '') else (a if isinstance(a, list) else [a])):
                if str(x) not in asks:
                    warn.append(label + ': ask 「%s」이(가) asks 에 없습니다.' % x)
            evs = it.get('evidence') if isinstance(it.get('evidence'), list) else []
            for e in evs:
                if not isinstance(e, dict):
                    continue
                src = str(e.get('source') or '')
                ck = e.get('check')
                if ck == 'nomatch':
                    block.append(label + ': 근거 「%s」의 글이 원문에서 찾아지지 않습니다 — 한 글자도 고치지 않고 옮깁니다.' % src[:60])
                elif ck == 'nofile':
                    block.append(label + ': 근거 「%s」 파일이 없습니다 — 작가공방 폴더에서부터의 길을 적습니다.' % src[:60])
                elif ck == 'outside':
                    warn.append(label + ': 근거 「%s」은(는) 작가공방 폴더 밖이라 맞춰 보지 않습니다 (화면에 그렇게 보이고, 작가님은 「폴더 열기」로 직접 봅니다).' % src[:60])
                elif pr and IMG_RE.search(src.lower()) and not pr.image_path(src):
                    warn.append(label + ': 그림 근거 「%s」을(를) 작가공방 폴더에서 찾지 못했습니다 — 기본은 작가공방 폴더(_근거)에 사본을 두고 그 길을 적는 것입니다 (결재판에 그림이 보임). 사본을 둘 수 없으면 원본의 길을 프로젝트 폴더부터 정확히 적으세요 — 작가님이 결재판의 「폴더 열기」로 직접 봅니다.' % src[:60])
            if pr and cons:
                bc = self.hub.consist.match(pr, it, closed=True)
                if bc:
                    la = bc['latest']
                    block.append(label + ': 작가님이 종결하신 갈래입니다 — 『%s』(%s · %s · 「다시 언급하지 말 것」). 이 일은 다시 올리지 않습니다 (다른 대안으로 넘어간 일). 다른 일이면 제목과 질문을 그 일에 맞게 고칩니다.'
                                 % (str(la['title'])[:50], DECISION_KR.get(la['decision'], ''), str(la['time'])[:10]))
            if pr and cons:
                b = self.hub.consist.match(pr, it)
                if b and not self.hub.consist.cited(b, evs):
                    la, pv = b['latest'], b['prev']
                    warn.append(label + ': 앞의 답 둘이 다릅니다 — 『%s』(%s · %s) · 『%s』(%s · %s) · 이 갈래의 일관성 %d%% — 둘을 근거로 붙여 어느 쪽인지 여쭈세요. 지금은 최근 답(『%s』)을 따릅니다.%s'
                                % (str(pv['title'])[:40], DECISION_KR.get(pv['decision'], ''), str(pv['time'])[:10], str(la['title'])[:40], DECISION_KR.get(la['decision'], ''), str(la['time'])[:10],
                                   round(b['coef'] * 100), str(la['title'])[:30], ' 앞 답과 다르게 답하셨으니 「바뀐 것입니까?」를 한 번 여쭙니다.' if b['changed'] else ''))
                    self.hub.consist.note_check(pr, b, str(it.get('title') or it.get('question') or '')[:60])
            if pr:
                if it.get('revises'):
                    ref = str(it.get('revises'))
                    if ref not in keys:
                        warn.append(label + ': revises 「%s」을(를) 결정기록에서 찾지 못했습니다 — 「요청 파일 이름.json#서류 id」로 적습니다.' % ref[:80])
                    elif any(r.get('key') == ref and r.get('closed') for r in log):
                        block.append(label + ': revises 「%s」은(는) 작가님이 종결하신 서류입니다 (「다시 언급하지 말 것」) — 다시 올리지 않습니다.' % ref[:80])
                else:
                    t, q = str(it.get('title') or ''), str(it.get('question') or '')
                    seen = set()
                    for r in log:
                        if r.get('status') != 'done' or r.get('key') in seen:
                            continue
                        same = (t and t == str(r.get('title') or '')) or (q and len(q) > 20 and similarity(q, r.get('question')) >= 0.8)
                        if same:
                            seen.add(r.get('key'))
                            warn.append(label + ': 이미 답하신 것과 겹칩니다 — 『%s』 (%s · %s). 다시 묻는 것이면 revises · round · revise_note 를 적습니다.' % (str(r.get('title') or '')[:40], row_final(r), str(r.get('file') or '')[:60]))
                            break
                iseat = str(it.get('seat') or '').strip()
                if iseat and not seat_find(seats, iseat):
                    warn.append(label + ': seat 「%s」이(가) 이 프로젝트의 탭에 없습니다.' % iseat)
        if untagged and items:
            note.append('꼬리표(tags)가 없는 쪽 %d — 적으면 같은 것을 다룬 앞의 결정이 선례로 먼저 붙습니다. 예: "tags": ["결재판", "선례"] (8개 · 40자까지). 근거 파일 이름과 제목의 「」 말은 저절로 꼬리표가 됩니다.' % untagged)
        return self.check_out(block, warn, note, '검증 요청', len(items))

    def check_out(self, block, warn, note, kind, n=None):
        lines = ['서류 검사 — %s%s' % (kind, ' %d쪽' % n if n else ''), '막힘 %d · 주의 %d' % (len(block), len(warn)), '']
        if block:
            lines.append('[막힘] 고친 뒤에 넣습니다')
            lines += ['- ' + x for x in block]
            lines.append('')
        if warn:
            lines.append('[주의] 고치면 작가가 읽기 쉽습니다')
            lines += ['- ' + x for x in warn]
            lines.append('')
        if not block and not warn:
            lines.append('걸리는 것이 없습니다.')
        lines += note
        lines.append('서류 검사는 넣기 전에 보는 것입니다. 판정 · 결재는 작가공방과 작가가 합니다. 넣는 것은 지금처럼 파일로 합니다 — 통합관제의 정식 열쇠는 gongbang_submit 으로도 넣습니다 (v2.7.1).')
        return {'title': '서류 검사', 'parts': [self.text_part(lines)], 'block': len(block), 'warn': len(warn)}

    def decisions(self, pr, req_name, rec=None):
        ""
        d = pr.data_dir()
        base = req_name[:-5] if req_name.lower().endswith('.json') else req_name
        res_p = os.path.join(d, SAVE_DIRS['result'], base + '_결과.md')
        table = {}
        if os.path.isfile(res_p):
            text, _ = mcp_read(res_p)
            for ln in text.splitlines():
                m = re.match(r'^\|\s*(\d+)\s*\|(.*)\|\s*$', ln)
                if m:
                    cells = [c.strip() for c in m.group(2).split('|')]
                    if len(cells) >= 6:
                        table[int(m.group(1))] = {'title': cells[0], 'dept': cells[1], 'result': cells[2], 'who': cells[3], 'rating': cells[4]}
        if rec is None:
            rec = load_json(os.path.join(d, '결정기록.json'), {})
        log = [r for r in (rec.get('log') if isinstance(rec, dict) else []) or [] if isinstance(r, dict) and r.get('uid') and isinstance(r.get('steps'), list) and not r.get('demo') and not r.get('sample')]
        ceo = [c['row'] for c in (rec.get('ceo') if isinstance(rec, dict) else []) or [] if isinstance(c, dict) and isinstance(c.get('row'), dict)]
        data = load_json(os.path.join(d, REQUEST_DIR, base + '.json'), None)
        items = good_items(data) or []
        out = []
        for i, it in enumerate(items):
            k = item_key(base + '.json', it, i)
            row = next((r for r in log if r.get('key') == k), None)
            wait = next((r for r in ceo if r.get('key') == k), None)
            t = table.get(i + 1, {})
            fb = row.get('feedback') if row and isinstance(row.get('feedback'), dict) else {}
            rating = '좋아요' if fb.get('verdict') == 'good' else '싫어요' if fb.get('verdict') == 'bad' else ''
            again = row_final(row) if row else ('작가 책상에서 기다림' if wait else '아직 검증하지 않음')
            if t:
                fin, why = final_word(t.get('result'), t.get('rating'))
            else:
                fin, why = final_word(again, rating)
            fin2, why2 = final_word(again, rating)
            gap = bool(t) and fin != fin2
            if gap:
                fin = fin if fin in STRICT else fin2 if fin2 in STRICT else fin
            note = str(fb.get('note') or '') if fb and not fb.get('directive') else ''
            directive = directive_text(fb)
            out.append({'n': i + 1, 'id': it.get('id'), 'title': str(it.get('title') or t.get('title') or ''), 'result_cell': t.get('result', ''), 'rating': t.get('rating', rating),
                        'final': fin, 'why': why or why2, 'gap': gap, 'from_record': again,
                        'author_note': str(row.get('authorNote') or '') if row else '', 'directive': directive, 'note': note if note and row and note != row.get('authorNote') else '',
                        'idea': str(row.get('idea') or '') if row else '',
                        'shots': [str(x.get('p')) for x in (row.get('shots') or []) if isinstance(x, dict) and x.get('p')] if row and isinstance(row.get('shots'), list) else [],
                        'dept': t.get('dept', ''), 'who': t.get('who', ''), 'closed': bool(row and row.get('closed') and fin == '미승인')})
        kd = norm_kind(data.get('kind')) if isinstance(data, dict) else ''
        for x in out:
            x['kind'] = kd
            x['answer'] = answer_kind(x)
            x['understood'] = understood(x)
        return out, os.path.isfile(res_p)

    def t_result(self, pr, args):
        d = pr.data_dir()
        rdir = os.path.join(d, SAVE_DIRS['result'])
        names = [n for n in self.listing(rdir, ('.md',)) if n.endswith('_결과.md')]
        name = str(args.get('name') or '').strip()
        if not name:
            rows = []
            for n in names:
                try:
                    st = os.stat(os.path.join(rdir, n))
                except OSError:
                    continue
                rows.append((st.st_mtime, n))
            rows.sort(reverse=True)
            rec = load_json(os.path.join(d, '결정기록.json'), {})
            lines = ['판정 결과 %d편 (새것부터). name 에 요청 파일 이름(또는 그 일부)을 넣으면 그 결과의 전문과 마지막 결정을 줍니다.' % len(rows), '']
            for mt, n in rows[:60]:
                base = n[:-len('_결과.md')]
                dec, _ = self.decisions(pr, base, rec)
                cnt = {}
                for x in dec:
                    cnt[x['final']] = cnt.get(x['final'], 0) + 1
                lines.append('- %s · %s — %s' % (datetime.datetime.fromtimestamp(mt).strftime('%Y-%m-%d %H:%M'), base, ' · '.join('%s %d' % (k, v) for k, v in cnt.items()) or '서류 없음'))
            return {'title': '결과 읽기 — 목록', 'parts': [self.text_part(lines)]}
        bases = [n[:-len('_결과.md')] for n in names]
        reqs = [n[:-5] for n in self.listing(os.path.join(d, REQUEST_DIR), ('.json',))]
        hit, many = self.match_name(sorted(set(bases) | set(reqs)), name[:-5] if name.lower().endswith('.json') else name)
        if not hit:
            return {'ok': False, 'error': ('「%s」이(가) 든 요청이 여럿입니다: ' % name + ' · '.join(many[:12])) if many else ('「%s」 결과를 찾지 못했습니다. name 없이 부르면 목록을 줍니다.' % name)}
        dec, has = self.decisions(pr, hit)
        lines = ['요청 파일: %s\\%s\\%s.json' % (pr.data_name(), REQUEST_DIR, hit), '', '마지막 결정 (절대 우선 원칙 3번 · 싫어요는 미승인을 반영함 · 작가의 말은 줄이지 않음)']
        for x in dec:
            lines.append('%d. 『%s』 — %s%s' % (x['n'], x['title'], x['final'], ' (' + x['why'] + ')' if x['why'] else ''))
            lines.append('   결과 칸: %s · 작가 평가: %s · 부서: %s · %s' % (x['result_cell'] or '(결과 파일에 아직 없음)', x['rating'] or '없음', x['dept'] or '-', x['who'] or '-'))
            if x['closed']:
                lines.append('   종결 — 다시 언급하지 않습니다 (작가님이 닫으심 · 이 갈래의 서류는 서류 검사가 막습니다)')
            if x['author_note']:
                lines.append('   작가의 말 (전문): ' + x['author_note'])
            if x['directive']:
                lines.append('   작가 지시: ' + x['directive'])
            if x['note']:
                lines.append('   작가가 덧붙인 말: ' + x['note'])
            if x['shots']:
                lines.append('   작가가 붙인 그림: ' + ' · '.join(x['shots']) + ' (그림은 파일로 열어 봅니다)')
            if x['idea']:
                lines.append('   아이디어 (이 서류와 상관없이 작가님이 적어 두신 것 — 이 장면의 결과가 아닙니다 · 검증 요청으로 올릴지는 받는 탭이 정합니다 · 모음은 아이디어\\아이디어 모음.md): ' + x['idea'].replace('\n', ' / '))
            if x['gap']:
                lines.append('   어긋남: 결과 파일과 결정기록이 다르게 말합니다 (결정기록: %s) — 더 엄한 쪽을 적었습니다. 화면에서 확인될 때까지 승인으로 보고 일하지 않습니다.' % x['from_record'])
        if not dec:
            lines.append('(요청 파일이 없거나 서류가 없습니다)')
        if dec and dec[0].get('kind') == KIND_UNDERSTAND:
            lines += ['', recovery_line(dec)]
        lines += ['', '미승인의 뜻 (5단계 5 · 6쪽 · 2026-10-19): 작가의 말이 있으면 그 말대로 고치고 「이렇게 고쳤습니다」로 알립니다 — 같은 것을 다시 묻지 않습니다. '
                      '「이해 안 됨」이면 다르게 설명해 다시 여쭙고, 말이 없으면 원하지 않으신 것이라 같은 것을 다시 올리지 않습니다 (뜻을 읽어 다른 길이 있을 때만 다른 제안). '
                      '「종결」은 다시 언급하지 않습니다. 결과가 「작가 지시」면 적힌 대로 한 뒤 보고합니다.']
        parts = [self.text_part(lines)]
        want_basis = str(args.get('basis') or '').lower() in ('1', 'true', 'yes', '예', '근거')
        sub = 'basis' if want_basis else 'result'
        fn = hit + ('_근거.md' if want_basis else '_결과.md')
        p = os.path.join(d, SAVE_DIRS[sub], fn)
        if os.path.isfile(p):
            parts.append(self.file_part(p, pr.data_name() + '\\' + SAVE_DIRS[sub] + '\\' + fn, args.get('page')))
        else:
            parts.append(self.text_part(['(%s 파일이 아직 없습니다 — 판정 전이거나 화면이 아직 적지 않았습니다)' % SAVE_DIRS[sub]]))
        return {'title': '결과 읽기' + (' — 판정 근거' if want_basis else ''), 'parts': parts, 'decisions': dec,
                'round_doc': hit, 'decided': bool(dec) and all(x['final'] not in ('기다림', '검증 전') for x in dec)}

    def t_journal(self, pr, args):
        jd = os.path.join(pr.data_dir(), SAVE_DIRS['journal'])
        names = self.listing(jd, ('.md',))
        batch = str(args.get('batch') or '').strip()
        if not batch:
            lines = ['기록 일지 %d편 — 묶음(판)마다 한 편: 작가님의 물음 · 판단 노트 · 그 묶음의 판정 기록 · 작가가 답할 것. batch 에 묶음 이름을 넣으면 전문을 줍니다.' % len(names), '']
            for n in names:
                try:
                    mt = datetime.datetime.fromtimestamp(os.stat(os.path.join(jd, n)).st_mtime).strftime('%Y-%m-%d %H:%M')
                except OSError:
                    mt = ''
                lines.append('- %s · %s' % (mt, n[:-3]))
            return {'title': '기록 일지 — 목록', 'parts': [self.text_part(lines)]}
        hit, many = self.match_name(names, batch)
        if not hit:
            return {'ok': False, 'error': ('「%s」이(가) 든 묶음이 여럿입니다: ' % batch + ' · '.join(many[:12])) if many else ('「%s」 묶음의 일지가 없습니다. batch 없이 부르면 목록을 줍니다.' % batch)}
        return {'title': '기록 일지', 'parts': [self.file_part(os.path.join(jd, hit), pr.data_name() + '\\' + SAVE_DIRS['journal'] + '\\' + hit, args.get('page'))]}

    def t_precedent(self, pr, args):
        ld = os.path.join(pr.data_dir(), SAVE_DIRS['learning'])
        word, dept = str(args.get('word') or '').strip(), str(args.get('dept') or '').strip()
        if not word and not dept:
            p = os.path.join(ld, '학습자료_요약.md')
            if not os.path.isfile(p):
                return {'ok': False, 'error': '학습자료_요약.md 가 아직 없습니다 (작가가 확인한 판정이 쌓이면 화면이 만듭니다).'}
            return {'title': '선례 — 학습자료 요약', 'parts': [self.text_part(['작가가 확인한 것만 든 요약입니다. 낱말(word)이나 부서(dept)를 넣으면 그 선례만 찾아 줍니다.']),
                                                         self.file_part(p, pr.data_name() + '\\' + SAVE_DIRS['learning'] + '\\학습자료_요약.md', args.get('page'))]}
        jv = load_json(os.path.join(ld, '학습자료_JEV.json'), None)
        if not isinstance(jv, dict):
            return {'ok': False, 'error': '학습자료_JEV.json 이 아직 없습니다.'}
        wf, df = _fold(word), _fold(dept)
        cons = self.hub.consist.of(pr, record=False)
        split_of = {u: b for b in cons['branches'] if b['flag'] or b.get('closed') for u in b['members']}
        lines, n = ['선례 찾기 — ' + ' · '.join(x for x in ('낱말 「%s」' % word if word else '', '부서 「%s」' % dept if dept else '') if x), ''], 0
        for dp in jv.get('departments') or []:
            if not isinstance(dp, dict):
                continue
            if df and df not in _fold(dp.get('name')):
                continue
            rules = [str(x) for x in dp.get('author_rules') or []]
            precs = [x for x in dp.get('precedents') or [] if isinstance(x, dict)]
            if wf:
                rules = [x for x in rules if wf in _fold(x)]
                precs = [x for x in precs if wf in _fold(' '.join(str(x.get(k) or '') for k in ('title', 'question', 'proposal', 'note', 'author_note')) + ' ' + ' '.join(str(t) for t in (x.get('tags') or []) if isinstance(x.get('tags'), list)))]
            if not rules and not precs and (wf or not df):
                continue
            lines.append('## %s — 기준: %s' % (dp.get('name'), dp.get('rule') or ''))
            for r in rules:
                lines.append('- 작가 지시: ' + r)
            for x in precs:
                n += 1
                src = {'author_decision': '작가가 정함', 'author_correction': '작가가 고침', 'author_like': '모델 판정에 작가가 좋아요'}.get(x.get('label_source'), x.get('label_source') or '')
                b = split_of.get(str(x.get('id') or ''))
                lines.append('- 『%s』 → %s (%s · %s)%s' % (x.get('title') or '', DECISION_KR.get(x.get('decision'), x.get('decision') or ''), src, str(x.get('time') or '')[:10],
                                                     ' · 종결 — 작가님이 닫으신 갈래 (다시 언급하지 않음)' if b and b.get('closed') else
                                                     ' · 작가님 답이 갈림 (이 갈래의 일관성 %d%% · 최근 답: %s)' % (round(b['coef'] * 100), DECISION_KR.get(b['latest']['decision'], '')) if b else ''))
                lines.append('  질문: ' + str(x.get('question') or ''))
                if isinstance(x.get('tags'), list) and x.get('tags'):
                    lines.append('  꼬리표: ' + ' '.join('#' + str(t) for t in x['tags'][:8]))
                if x.get('proposal'):
                    lines.append('  제안: ' + str(x.get('proposal')))
            lines.append('')
        fbs = [x for x in jv.get('evidence_feedback') or [] if isinstance(x, dict) and (not df or df in _fold(x.get('department'))) and (not wf or wf in _fold(' '.join(str(x.get(k) or '') for k in ('title', 'note'))))]
        if fbs:
            lines.append('## 질문과 근거에 대한 작가 평가')
            for x in fbs:
                lines.append('- 『%s』 (%s) — %s%s' % (x.get('title') or '', x.get('department') or '', '좋아요' if x.get('verdict') == 'good' else '싫어요' if x.get('verdict') == 'bad' else '', ' · 작가의 말: ' + str(x['note']) if x.get('note') else ''))
        if n == 0 and not fbs:
            lines.append('맞는 선례가 없습니다.')
        lines.append('')
        lines.append('원본: %s\\%s\\학습자료_JEV.json (작가가 확인한 판정에서 화면이 만든 것)' % (pr.data_name(), SAVE_DIRS['learning']))
        text = '\n'.join(lines)
        pages = mcp_pages(text)
        try:
            page = max(1, int(args.get('page') or 1))
        except (TypeError, ValueError):
            page = 1
        if page > len(pages):
            return {'ok': False, 'error': '찾은 선례는 %d쪽까지 있습니다.' % len(pages)}
        body = pages[page - 1] + ('\n(이어짐 — page=%d 로 다음 쪽)' % (page + 1) if page < len(pages) else '')
        return {'title': '선례 찾기', 'parts': [self.text_part([body])]}

    def t_depts(self, pr, args):
        d = pr.data_dir()
        parts = [self.text_part(['이 프로젝트의 부서와 기준(부서 구성.json) · 탭(자리 구성.json) 전문입니다. 대화방은 고치지 않습니다 — 바꿀 것은 「부서와 탭 요청서」로 통합관제에 보냅니다 (인수인계문서 05).'])]
        for fn in (DEPTS_FILE, SEATS_FILE):
            p = os.path.join(d, fn)
            if os.path.isfile(p):
                parts.append(self.file_part(p, pr.data_name() + '\\' + fn, args.get('page')))
            else:
                parts.append(self.text_part(['(%s 이 아직 없습니다)' % fn]))
        return {'title': '부서와 탭', 'parts': parts}

    def t_submit(self, pr, args):
        text = args.get('text')
        if isinstance(text, (dict, list)):
            text = json.dumps(text, ensure_ascii=False, indent=2)
        text = str(text or '')
        if not text.strip():
            return {'ok': False, 'error': 'text 에 넣을 서류(검증 요청 json)의 글 전체를 넣으세요.'}
        chk = self.t_check(pr, {'text': text})
        if chk.get('block'):
            return {'title': '서류 넣기 — 넣지 않음', 'blocked': chk['block'], 'submitted': False,
                    'parts': [self.text_part(['넣지 않았습니다 — 서류 검사에 막힘이 %d개 있습니다. 고친 뒤 다시 넣으세요.' % chk['block']])] + chk['parts']}
        data = json.loads(text.lstrip('\ufeff'))
        name = str(args.get('name') or '').strip()
        if not name:
            title = (str(data.get('title') or '') if isinstance(data, dict) else '').strip()
            name = time.strftime('%Y%m%d') + '_' + title if title else time.strftime('%Y%m%d_%H%M') + '_서류'
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', ' ', os.path.basename(name.replace('\\', '/'))).strip(' .')[:120]
        if not name.lower().endswith('.json'):
            name += '.json'
        d = os.path.join(pr.data_dir(), REQUEST_DIR)
        p = os.path.join(d, name)
        if not inside(pr.data_dir(), p):
            return {'ok': False, 'error': '자료 폴더 밖에는 넣지 않습니다.'}
        if not ALLOW.ok(d):
            return {'ok': False, 'error': '「건드릴 수 있는 폴더」 목록 밖이라 넣지 않습니다. 파일로 넣으세요.'}
        if os.path.exists(p):
            return {'ok': False, 'error': '같은 이름의 서류가 이미 있습니다: %s — 다시 올리는 것이면 새 이름으로 넣습니다 (예: 「… (다시 올림)」).' % name}
        g_makedirs(d, exist_ok=True)
        with open(p + '.tmp', 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        replace_retry(p + '.tmp', p)
        with open(p, 'rb') as f:
            sha = hashlib.sha1(f.read()).hexdigest()
        items = good_items(data) or []
        st = pr.talk_seat(str(data.get('seat') or ''), None) if isinstance(data, dict) and str(data.get('seat') or '').strip() else None
        if st:
            self.hub.work.stop(pr, st, only=('서류 검사',))
        try:
            self.hub.ledger.add([{'ev': 'mcp_submit', 'pid': pr.rec['id'], 'file': name, 'n': len(items)}])
        except (OSError, ValueError, TypeError):
            pass
        lines = ['넣었습니다: %s\\%s\\%s' % (pr.data_name(), REQUEST_DIR, name), '서류 %d쪽 · 지문 %s' % (len(items), sha[:10]),
                 '작가공방 화면의 서류함에 곧 보입니다. 판정 · 결재는 작가공방과 작가가 합니다. 어디까지 갔는지는 gongbang_progress, 결과는 gongbang_result 로 봅니다.']
        return {'title': '서류 넣기', 'parts': [self.text_part(lines)] + chk['parts'][:1], 'submitted': True, 'file': name, 'written_sha1': sha}

    def t_progress(self, pr, args):
        reqs = pr.requests()
        files = sorted(reqs['files'], key=lambda f: f.get('mtime') or '', reverse=True)
        rec = load_json(os.path.join(pr.data_dir(), '결정기록.json'), {})
        name = str(args.get('name') or '').strip()
        where = {'기다림': '작가 책상', '검증 전': '서류함 (아직 판정 전)'}
        if name:
            hit, many = self.match_name([f['file'] for f in files], name)
            if not hit:
                return {'ok': False, 'error': ('「%s」이(가) 든 서류가 여럿입니다: ' % name + ' · '.join(many[:12])) if many else ('「%s」 서류를 찾지 못했습니다. name 없이 부르면 목록을 줍니다.' % name)}
            f = [x for x in files if x['file'] == hit][0]
            if f.get('error'):
                return {'title': '서류 어디까지', 'parts': [self.text_part(['%s — 받지 않음: %s' % (hit, f['error'])])]}
            dec, _ = self.decisions(pr, hit, rec)
            lines = ['%s (넣은 때 %s)' % (hit, f.get('mtime') or ''), '']
            for x in dec:
                lines.append('%d. 『%s』 — %s' % (x['n'], x['title'], where.get(x['final'], '끝 · ' + x['final'])))
            if dec and dec[0].get('kind') == KIND_UNDERSTAND:
                lines += ['', recovery_line(dec)]
            lines += ['', '끝난 서류는 gongbang_result 로 마지막 결정 · 작가의 말을 읽습니다.']
            return {'title': '서류 어디까지', 'parts': [self.text_part(lines)]}
        lines = ['검증 요청 %d편 (새것부터 15편). name 을 넣으면 그 서류의 쪽마다 어디까지 갔는지 줍니다.' % len(files), '']
        for f in files[:15]:
            if f.get('error'):
                lines.append('- %s · %s — 받지 않음: %s' % (f.get('mtime') or '', f['file'], f['error']))
                continue
            dec, _ = self.decisions(pr, f['file'], rec)
            cnt = {}
            for x in dec:
                k = where.get(x['final'], '끝')
                cnt[k] = cnt.get(k, 0) + 1
            rate = ''
            if dec and dec[0].get('kind') == KIND_UNDERSTAND:
                rate = ' · 이해 회수 %d/%d' % (len([x for x in dec if x['understood']]), len(dec))
            lines.append('- %s · %s — %s%s' % (f.get('mtime') or '', f['file'][:-5], ' · '.join('%s %d' % (k, v) for k, v in cnt.items()) or '서류 없음', rate))
        return {'title': '서류 어디까지', 'parts': [self.text_part(lines)]}

    @staticmethod
    def seat_label(s):
        return ((s.get('nick') + ' · ') if s.get('nick') else '') + s['name']

    def talk_lines(self, pr, seat, msgs, page=None):
        ""
        base, lines = pr.talk_shown(seat['id']), []
        for m in msgs:
            text = str(m.get('text') or '').strip('\n')
            head = '[%s · %s%s]' % (m['id'], str(m.get('at') or '')[:16], ' · 임시 저장 — 작가가 아직 쓰는 중일 수 있습니다' if m.get('draft') else '')
            if page is not None:
                pages = mcp_pages(text, TALK_INLINE)
                try:
                    pg = max(1, int(page or 1))
                except (TypeError, ValueError):
                    pg = 1
                if pg > len(pages):
                    lines += [head, '이 글은 %d쪽까지 있습니다 (page=%d 없음).' % (len(pages), pg)]
                    continue
                lines += [head + ' · %d/%d쪽' % (pg, len(pages)), pages[pg - 1].strip('\n')]
                if pg < len(pages):
                    lines.append('(이어짐: id=%s page=%d)' % (m['id'], pg + 1))
            elif len(text) > TALK_INLINE:
                pages = mcp_pages(text, TALK_INLINE)
                lines += [head + ' · 긴 글 1/%d쪽' % len(pages), pages[0].strip('\n'),
                          '(이어짐: gongbang_inbox 에 tab 과 id=%s page=2 를 넣어 다음 쪽 — 또는 파일 %s\\%s)' % (m['id'], base, TALK_MD)]
            else:
                lines += [head, text or '(글 없이 그림만)']
            imgs = [n for n in (m.get('images') or []) if isinstance(n, str)]
            if imgs:
                lines.append('작가가 붙인 그림 %d장 — 필요한 것만 파일로 열어 봅니다:' % len(imgs))
                lines += ['  - %s\\%s\\%s' % (base, TALK_IMG, n) for n in imgs]
            lines.append('')
        return lines

    def t_inbox(self, pr, args):
        seats = pr.seats_read()['seats']
        live = [x for x in seats if not x.get('off')]
        want = str(args.get('tab') or '').strip()
        peek = args.get('peek') is True or str(args.get('peek') or '').strip().lower() in ('1', 'true', 'yes', '예')
        if not want:
            counts = pr.memo_counts()
            lines = ['이 프로젝트의 탭마다 와 있는 것입니다. tab 에 이 방의 탭 이름(또는 닉네임)을 넣어 다시 부르면 그 탭에 온 작가의 글 전문 · 열린 전달 · 서류의 새 결과를 줍니다.', '']
            for x in live:
                r = pr.talk_row(x)
                bits = []
                if r['draft'] or r['unread']:
                    bits.append('말하기 새 글 %d편' % (r['unread'] + (1 if r['draft'] else 0)))
                if counts['tabs'].get(x['name']):
                    bits.append('열린 전달 %d건' % counts['tabs'][x['name']])
                lines.append('- %s — %s' % (self.seat_label(x), ' · '.join(bits) or '새것 없음'))
            if not live:
                lines.append('(정해 둔 탭이 없습니다 — 작가가 화면의 「팀원 관리」에서 정합니다)')
            return {'title': '작가공방 확인 — 탭 목록', 'parts': [self.text_part(lines)]}
        seat = pr.talk_seat(want, seats)
        if not seat or not TALK_SEAT_RE.match(str(seat.get('id') or '')):
            return {'ok': False, 'error': '「%s」 탭을 찾지 못했습니다. 이 프로젝트의 탭: %s' % (want[:60], ' / '.join(self.seat_label(x) for x in live) or '없음')}
        who = seat.get('nick') or seat['name']
        base = pr.talk_shown(seat['id'])
        mid = str(args.get('id') or '').strip()
        if mid:
            m = next((x for x in pr.talk_load(seat['id'])['messages'] if x['id'] == mid), None)
            if not m:
                return {'ok': False, 'error': '%s 의 말하기에 %s 글이 없습니다.' % (who, mid[:20])}
            return {'title': '말하기 — ' + mid, 'parts': [self.text_part(self.talk_lines(pr, seat, [m], args.get('page') or 1))]}
        if not peek and not ALLOW.ok(pr.data_dir()):
            peek = True
        got = pr.talk_read(seat, 'MCP', peek=peek)
        fresh = got['fresh']
        if fresh and not peek:
            self.hub.work.start(pr, seat, '말하기의 글을 읽어 감 — ' + (first_line(fresh[-1].get('text'), 40) or '그림'), None, '말하기')
        a = ['━ 1. 말하기 — 작가가 %s에게 쓴 글: %s ━' % (who, ('새 글 %d편' % len(fresh)) if fresh else '새 글 없음'), '']
        if fresh:
            a += self.talk_lines(pr, seat, fresh)
            temp = bool((self.book()['projects'].get(pr.rec['id']) or {}).get('temp'))
            a.append('이 글은 판정을 거치지 않은 작가의 말입니다 — 작가가 이 방에 직접 말한 것과 같습니다. 정할 일이 생기면 지금처럼 검증 요청으로 올립니다.')
            a.append('부르는 말: ' + ' '.join(ln.replace('**', '') for ln in self.hub.owner.lines(pr)[:2]))
            if not peek:
                a.append('(읽어 간 때부터 화면의 %s 이(가) 일하는 모습으로 보입니다 — 답을 남기면 끝납니다. %d분 넘게 걸리면 gongbang_status 에 tab · working 을 넣어 다시 알립니다.)' % (who, WORK_HOLD))
            if peek:
                a.append('(peek — 읽어 간 것으로 적지 않았습니다. 작가가 「작가공방 확인해」라고 하면 peek 없이 다시 불러 읽어 가고, 그 뒤에 답을 남깁니다)')
            elif temp:
                a.append('답 남기기: 임시 열쇠라 파일로 — 「%s\\%s\\」 에 .md 파일 하나 (글 전체가 답 · 첫머리에 「- 답하는 글: %s」). 작가가 작가공방의 「말하기」 탭에서 읽습니다.' % (base, TALK_OUT, fresh[-1]['id']))
            else:
                a.append('답 남기기: gongbang_talk_reply (tab=%s · text=답 전문 · reply_to=%s) — 작가가 작가공방의 「말하기」 탭에서 읽습니다. 대화방에 한 답을 그대로 남기면 됩니다.' % (who, fresh[-1]['id']))
        else:
            last = [m for m in got['th']['messages'] if m['from'] == 'author']
            if last:
                a.append('마지막 글: %s · %s · %s — 다시 읽으려면 id=%s' % (last[-1]['id'], str(last[-1].get('at') or '')[:16], first_line(last[-1].get('text'), 60) or '(그림만)', last[-1]['id']))
            a.append('오간 글 전체: %s\\%s' % (base, TALK_MD))
        memos = [m for m in pr.memo_book() if not m.get('away') and not m.get('to_author') and m.get('status') == 'new'
                 and (seat_find(seats, m.get('to')) or {}).get('id') == seat['id']]
        b = ['━ 2. 전달함 — 이 탭에 온 열린 전달 %d건 ━' % len(memos), '']
        for m in sorted(memos, key=lambda m: str(m.get('at') or ''), reverse=True)[:30]:
            frm = (str(m.get('from_project')) + ' > ' if m.get('from_project') else '') + (str(m.get('from') or '') or ('작가' if str(m.get('by') or '').startswith('작가') else '적지 않음'))
            b.append('- %s · %s · 『%s』 · %s → · %s · 파일 %s\\%s\\%s' % (m['id'], m.get('kind') or '', m.get('title') or '', frm, str(m.get('at') or '')[:16], pr.data_name(), MEMO_DIR, m.get('file') or ''))
        if memos:
            b += ['', '읽기: 그 파일을 엽니다. 답 · 확인: 「%s\\%s\\%s\\」 에 파일로 (머리에 「- 답하는 전달: 번호」 · 인수인계문서 06).' % (pr.data_name(), MEMO_DIR, MEMO_OUT)]
        since = got['prev_t'] or (time.time() - 3 * 86400)
        rec = load_json(os.path.join(pr.data_dir(), '결정기록.json'), {})
        files = sorted((f for f in pr.requests()['files'] if not f.get('error')), key=lambda f: f.get('mts') or 0, reverse=True)
        mine = [f for f in files if ((seat_find(seats, f.get('seat')) or {}).get('id') == seat['id']) or (not f.get('seat') and seat.get('main'))]
        where = {'기다림': '작가 책상', '검증 전': '서류함(판정 전)'}
        rows, done = [], 0
        for f in mine[:40]:
            name = f['file'][:-5]
            dec, has = self.decisions(pr, f['file'], rec)
            cnt = {}
            for x in dec:
                k = where.get(x['final'], x['final'])
                cnt[k] = cnt.get(k, 0) + 1
            waiting = any(x['final'] in where for x in dec)
            try:
                rmt = os.path.getmtime(os.path.join(pr.data_dir(), SAVE_DIRS['result'], name + '_결과.md'))
            except OSError:
                rmt = 0
            new = rmt > since and any(x['final'] not in where for x in dec)
            if new or waiting:
                rows.append('- %s%s · %s — %s' % ('[새 결과] ' if new else '[기다림] ', datetime.datetime.fromtimestamp(rmt).strftime('%m-%d %H:%M') if rmt else f.get('mtime') or '', name,
                                                 ' · '.join('%s %d' % (k, v) for k, v in cnt.items()) or '서류 없음'))
            else:
                done += 1
        c = ['━ 3. 서류 — 이 탭이 올린 검증 요청: 새 결과 %d편 · 기다리는 것 %d편 ━' % (len([r for r in rows if r.startswith('- [새 결과]')]), len([r for r in rows if r.startswith('- [기다림]')])), '']
        c += rows[:20]
        if any(r.startswith('- [새 결과]') for r in rows):
            c += ['', '새 결과는 gongbang_result (name=그 요청 이름)로 마지막 결정 · 작가의 말 전문을 읽습니다 — 싫어요는 미승인입니다 (절대 우선 원칙 3번).']
        if done or len(mine) > 40:
            c.append('그 밖에 끝난 서류 %d편 — gongbang_progress 로 봅니다.' % (done + max(0, len(mine) - 40)))
        if not mine:
            c.append('이 탭이 올린 검증 요청이 없습니다 (요청의 seat 에 이 탭의 이름을 적은 것만 셉니다).')
        return {'title': '작가공방 확인 — ' + who, 'parts': [self.text_part(a), self.text_part(b), self.text_part(c)],
                'fresh': [m['id'] for m in fresh], 'peek': peek, 'tab': seat['id']}

    def t_talk_reply(self, pr, args):
        seats = pr.seats_read()['seats']
        want = str(args.get('tab') or '').strip()
        seat = pr.talk_seat(want, seats) if want else None
        if not seat or not TALK_SEAT_RE.match(str(seat.get('id') or '')):
            live = [x for x in seats if not x.get('off')]
            return {'ok': False, 'error': 'tab 에 이 방의 탭 이름(또는 닉네임)을 넣으세요. 이 프로젝트의 탭: ' + (' / '.join(self.seat_label(x) for x in live) or '없음')}
        text = args.get('text')
        text = '' if text is None else str(text)
        if redact(text) != text:
            return {'ok': False, 'error': '답에 키나 MCP 열쇠가 적혀 있습니다 — 그 줄을 지우고 다시 남기세요.'}
        if not ALLOW.ok(pr.data_dir()):
            return {'ok': False, 'error': '「건드릴 수 있는 폴더」 목록 밖이라 적지 않습니다.'}
        msg = pr.talk_reply_add(seat, text, 'MCP', args.get('reply_to'))
        self.hub.work.stop(pr, seat)
        saved = next((m for m in pr.talk_load(seat['id'])['messages'] if m['id'] == msg['id']), None)
        try:
            self.hub.ledger.add([{'ev': 'talk_reply', 'pid': pr.rec['id'], 'seat': seat['name'], 'key': msg['id']}])
        except (OSError, ValueError, TypeError):
            pass
        lines = ['남겼습니다: %s\\%s · %s%s · %s자' % (pr.talk_shown(seat['id']), TALK_FILE, msg['id'], (' (%s 의 답)' % msg['reply_to']) if msg['reply_to'] else '', format(len(msg['text']), ',')),
                 '작가가 작가공방의 「말하기」 탭에서 읽습니다. 그림 · 파일은 붙지 않습니다 — 보여 줄 파일이 있으면 그 길을 글에 적습니다.']
        return {'title': '말하기 — 답 남기기', 'parts': [self.text_part(lines)], 'replied': True, 'id': msg['id'],
                'written_sha1': hashlib.sha1(str((saved or {}).get('text') or '').encode('utf-8')).hexdigest()}

    def t_quick(self, pr, args):
        want = str(args.get('tab') or '').strip()
        seat = pr.talk_seat(want) if want else None
        sid = str(args.get('sheet') or '').strip()
        try:
            wait = float(args.get('wait') if args.get('wait') is not None else QUICK_WAIT)
        except (TypeError, ValueError):
            wait = QUICK_WAIT
        if sid:
            rec = self.hub.quick.get(pr, sid)
            if not rec:
                return {'ok': False, 'error': '그 번호의 간이 검사지를 이 프로젝트에서 찾지 못했습니다: ' + sid}
            if str(args.get('review') or '').strip() or args.get('disagree'):
                try:
                    rec = self.hub.quick.review(pr, seat, rec, args)
                except HubError as e:
                    return {'ok': False, 'error': e.msg}
                out = self.quick_out(rec, args.get('page'))
                rv = rec.get('review') or {}
                out['parts'][0]['text'] = ('평가를 남겼습니다 — %s · 판정과 같게 본 정도 %s%% (%d칸 가운데 다르게 본 칸 %d) · %s. 평가는 점수를 바꾸지 않습니다. 작가님은 화면의 「간이 검사지」 칸에서 봅니다.\n\n'
                                           % (rv.get('by'), rv.get('fit') if rv.get('fit') is not None else '-', rv.get('cells') or 0, rv.get('wrong') or 0, rv.get('word') or '')) + out['parts'][0]['text']
                out['review_saved'] = True
                return out
        else:
            try:
                rec = self.hub.quick.start(pr, seat, args)
            except HubError as e:
                return {'ok': False, 'error': e.msg}
        rec = self.hub.quick.wait(rec, wait)
        return self.quick_out(rec, args.get('page'))

    def quick_out(self, rec, page=None):
        Q = self.hub.quick
        done = sum(1 for t in rec['targets'] if t.get('state') in ('done', 'failed'))
        L = ['간이 검사지 「%s」 · 번호 %s · %s%s' % (rec['title'], rec['id'], Q.STATUS_KR.get(rec['status'], rec['status']),
                                               (' (대상 %d/%d 끝남)' % (done, len(rec['targets']))) if rec['status'] == 'running' else ''),
             '판정 모델: %s · 대상 %d · 체크 %d · 부른 수 %d · 토큰 %s' % (Q.eng_kr(rec), len(rec['targets']), len(rec['checks']), rec['calls'], format(rec['tokens'], ',')),
             '의도: %s' % (rec.get('purpose') or '(적지 않음)')] + (['판정 방식: ' + Q.mode_line(rec)] if rec.get('mode') else []) + ['']
        smap = {r['id']: r for r in Q.score(rec)['targets']} if rec['status'] != 'running' else {}
        for i, t in enumerate(rec['targets'], 1):
            n = Quick.counts(t)
            tail = ''
            if t.get('error'):
                tail = ' · 묻지 못함: ' + t['error']
            elif t.get('state') in ('wait', 'asking'):
                tail = ' · 아직'
            sc = (smap.get(t['id']) or {}).get('score')
            pr_ = (smap.get(t['id']) or {}).get('pair') or {}
            L.append('%d. %s — O %d · X %d · ? %d%s%s%s%s' % (i, t['name'], n['O'], n['X'], n['?'], (' · ! %d' % n['!']) if n['!'] else '', tail, (' · %d점' % sc) if sc is not None else '',
                                                        (' · 님블과 같은 답 %d/%d' % (pr_['same'], pr_['n'])) if pr_.get('n') else ''))
        if rec['status'] != 'running':
            rv = rec.get('review') if isinstance(rec.get('review'), dict) else None
            if rv:
                L += ['', '돌린 팀원의 평가: %s · 판정과 같게 본 정도 %s%% · %s' % (rv.get('by'), rv.get('fit') if rv.get('fit') is not None else '-', rv.get('word') or '')]
            elif int(rec.get('version') or 1) >= 2:
                L += ['', '평가를 적어 주세요 — 결과가 의도대로 나왔는지 짧게: gongbang_quick 에 sheet=%s · review=<평가 글> (판정과 다르게 본 칸이 있으면 disagree=[{"target": "t1", "check": "c2", "mine": "X", "why": "…"}]). '
                          '평가는 점수를 바꾸지 않습니다. 평가 없이 %d장이 쌓이면 새 검사지를 낼 수 없습니다.' % (rec['id'], QUICK_UNREVIEWED_MAX)]
        L += ['', '점수: ' + QUICK_POINTS_RULE,
              '파일: %s.md (같은 이름의 .json 에 체크마다의 확률)' % rec['shown'],
              '이 검사지는 결정도 판정도 아닌 채점입니다 — 서류함 · 작가 책상 · 선례 · 학습자료에 들어가지 않습니다. 판정 모델은 까닭 글을 쓰지 않으므로 까닭 대신 확률을 남깁니다.']
        parts = [self.text_part(L)]
        if rec['status'] == 'running':
            parts[0]['text'] += '\n아직 다 끝나지 않았습니다 — 잠시 뒤 sheet=%s 로 다시 부르세요 (작가공방은 그동안 계속 묻습니다).' % rec['id']
        else:
            parts.append(self.file_part(rec['base'] + '.md', rec['shown'] + '.md', page))
        return {'title': '간이 검사지', 'parts': parts, 'sheet': rec['id'], 'status': rec['status']}

    def trial(self):
        d = load_json(self.trial_path, {})
        if not isinstance(d, dict):
            d = {}
        for k, v in (('started', {}), ('open', {}), ('rounds', []), ('resets', []), ('window', {}), ('events', []), ('past', [])):
            if not isinstance(d.get(k), type(v)):
                d[k] = v
        return d

    def trial_save(self, d):
        d.update({'format': 'gongbang-mcp-trial', 'version': 1, 'updated': now(),
                  'how': '작가공방 MCP 시험의 셈 (v2.7.1 · 작가 결정 2026-10-16). 작가공방이 씁니다. 고치지 않습니다. 수와 서류 이름만 — 글 · 키 · 열쇠는 적지 않습니다.'})
        write_atomic(self.trial_path, json.dumps(d, ensure_ascii=False, indent=1) + '\n')

    def trial_on(self):
        ""
        if os.environ.get('GONGBANG_MCP_TRIAL') == 'force':
            return True
        return MCP_TRIAL and bool(self.testbed_pid())

    def testbed_pid(self):
        for x in self.hub.reg.projects:
            if _fold(x.get('name') or '') == _fold(MCP_TESTBED) or (x.get('label') and _fold(x['label']) == _fold(MCP_TESTBED)):
                return x['id']
        return ''

    def home_pid(self):
        for x in self.hub.reg.projects:
            if _real(x['path']) == _real(HOME):
                return x['id']
        return ''

    def trial_start(self, pid):
        with self.lock:
            d = self.trial()
            if pid not in d['started']:
                d['started'][pid] = {'t': time.time(), 'at': now()}
                d['events'].append({'at': now(), 'what': '셈 시작 — %s' % self.pname(pid)})
                self.trial_save(d)

    def pname(self, pid):
        for x in self.hub.reg.projects:
            if x['id'] == pid:
                return x.get('label') or x.get('name') or pid
        return pid

    def window_start(self):
        with self.lock:
            d = self.trial()
            w = d['window']
            if not w.get('start') and not d.get('passed'):
                t = time.time()
                w.update(start=t, end=t + MCP_WINDOW, start_at=now(),
                         end_at=datetime.datetime.fromtimestamp(t + MCP_WINDOW).strftime('%Y-%m-%d %H:%M'))
                d['events'].append({'at': now(), 'what': '14일 시험 시작 — %s 까지' % w['end_at']})
                self.trial_save(d)
            return dict(w)

    def doc_time(self, pid, doc):
        try:
            pr = self.hub.project(pid)
            return os.path.getmtime(os.path.join(pr.data_dir(), REQUEST_DIR, doc + '.json'))
        except (OSError, HubError):
            return 0

    def tally(self, pid, tool, cls, doc=None, decided=False):
        with self.lock:
            d = self.trial()
            for k in self.book()['projects']:
                if k not in d['started']:
                    d['started'][k] = {'t': time.time(), 'at': now()}
            st = d['started'].get(pid)
            if not st:
                return
            o = d['open'].setdefault(pid, {'calls': 0, 'ok': 0, 'bad': 0, 'skip': 0, 'tools': {}, 'since': now()})
            o['calls'] += 1
            o[cls] = o.get(cls, 0) + 1
            o['tools'][tool] = o['tools'].get(tool, 0) + 1
            if tool == 'result' and doc and decided and cls != 'skip':
                done = set(r['doc'] for r in d['rounds'] if r['pid'] == pid)
                if doc not in done and self.doc_time(pid, doc) >= st['t'] and o['ok'] + o['bad'] > 0:
                    n = len([r for r in d['rounds'] if r['pid'] == pid]) + 1
                    d['rounds'].append({'pid': pid, 'no': n, 'doc': doc, 'at': now(), 't': time.time(), 'calls': o['calls'], 'ok': o['ok'], 'bad': o['bad'], 'skip': o['skip'],
                                        'score': round(100.0 * o['ok'] / (o['ok'] + o['bad']), 1), 'ver': VERSION, 'tools': o['tools']})
                    d['open'][pid] = {'calls': 0, 'ok': 0, 'bad': 0, 'skip': 0, 'tools': {}, 'since': now()}
            self.trial_save(d)

    def flip(self, pid):
        ""
        with self.lock:
            d = self.trial()
            o = d['open'].get(pid)
            if o and o.get('ok', 0) > 0:
                o['ok'] -= 1
                o['bad'] = o.get('bad', 0) + 1
            else:
                mine = [r for r in d['rounds'] if r['pid'] == pid]
                if not mine or mine[-1]['ok'] <= 0:
                    return
                r = mine[-1]
                r['ok'] -= 1
                r['bad'] += 1
                r['score'] = round(100.0 * r['ok'] / (r['ok'] + r['bad']), 1)
            self.trial_save(d)

    def derive(self, d=None):
        ""
        d = d or self.trial()
        home, bed = self.home_pid(), self.testbed_pid()
        stage, s1, pend2, pend3, batches, marks, rows = 1, [], [], [], [], {}, []
        resets = sorted(float(x.get('t') or 0) for x in d['resets'])
        ri = 0

        def batch(pend, st, at):
            sc = sum(x['score'] for x in pend) / len(pend)
            batches.append({'stage': st, 'n': len(pend), 'score': round(sc, 1), 'pass': sc >= MCP_PASS, 'at': at,
                            'projects': sorted(set(self.pname(x['pid']) for x in pend))})
            return sc >= MCP_PASS
        for r in sorted(d['rounds'], key=lambda x: x.get('t', 0)):
            while ri < len(resets) and resets[ri] <= r.get('t', 0):
                stage = min(stage, 2)
                pend2, pend3 = [], []
                ri += 1
            rows.append(dict(r, stage=stage))
            if stage == 1:
                if r['pid'] == bed:
                    s1.append(r)
                    last = s1[-MCP_STAGE1_N:]
                    if len(last) >= MCP_STAGE1_N and all(x['score'] >= 100 for x in last):
                        stage, marks['1'] = 2, r['at']
            elif stage == 2:
                if r['pid'] == bed:
                    pend2.append(r)
                    if len(pend2) >= MCP_BATCH:
                        passed = batch(pend2, 2, r['at'])
                        pend2 = []
                        if passed:
                            stage, marks['2'] = 3, r['at']
            else:
                pend3.append(r)
                if len(pend3) >= MCP_BATCH:
                    passed = batch(pend3, 3, r['at'])
                    pend3 = []
                    if passed and stage < 4:
                        stage, marks['3'] = 4, r['at']
        if ri < len(resets):
            stage = min(stage, 2) if stage > 1 else stage
            pend2, pend3 = [], []
        return {'stage': stage, 'marks': marks, 'stage1': s1[-MCP_STAGE1_N:], 'stage1_n': len(s1), 'pend2': len(pend2), 'pend3': len(pend3),
                'batches': batches, 'rounds': rows}

    def check_window(self):
        ""
        with self.lock:
            d = self.trial()
            w = d['window']
            if not w.get('start') or time.time() < float(w.get('end') or 0):
                return None
            dv = self.derive(d)
            inwin = [r for r in dv['rounds'] if float(w['start']) <= r.get('t', 0) <= float(w['end'])]
            per = {}
            for r in inwin:
                per.setdefault(r['pid'], []).append(r['score'])
            avg = sum(r['score'] for r in inwin) / len(inwin) if inwin else 0.0
            each = {self.pname(k): round(sum(v) / len(v), 1) for k, v in per.items()}
            ok_ = dv['stage'] >= 4 and avg > MCP_PASS and all(v >= MCP_PASS for v in each.values())
            res = dict(w, verdict='pass' if ok_ else 'fail', avg=round(avg, 1), each=each, n=len(inwin), judged_at=now())
            d['past'].append(res)
            d['window'] = {}
            if ok_:
                d['passed'] = res
                d['events'].append({'at': now(), 'what': '14일 시험 통과 — 평균 %.1f%% · %d회. MCP 는 통합관제 산하 프로그램으로, 배포판 · 정식 등록을 준비합니다.' % (avg, len(inwin))})
                self.trial_save(d)
                return res
            d['resets'].append({'t': time.time(), 'at': now()})
            d['events'].append({'at': now(), 'what': '14일 시험 미달 — 평균 %.1f%% · %d회. 임시 열쇠를 모두 거둠 (단계 2부터 다시).' % (avg, len(inwin))})
            self.trial_save(d)
            b = self.book()
            gone = []
            for pid, rec in list(b['projects'].items()):
                if isinstance(rec, dict) and rec.get('temp'):
                    try:
                        self._write_key_file(self.hub.project(pid), '', closed=True, why='14일 시험이 기준(정확도 95%%)에 못 미쳐 임시 열쇠를 거뒀습니다 (작가 결정 2026-10-16 · 평균 %.1f%%).' % avg)
                    except (OSError, HubError):
                        pass
                    b['projects'].pop(pid, None)
                    b.setdefault('closed', {})[pid] = now()
                    gone.append(pid)
            self.book_save(b)
        try:
            self.hub.ledger.add([{'ev': 'mcp_revoke', 'pid': x} for x in gone])
        except (OSError, ValueError, TypeError):
            pass
        return res

    def trial_summary(self):
        d = self.trial()
        dv = self.derive(d)
        b = self.book()['projects']
        home, bed = self.home_pid(), self.testbed_pid()
        st = dv['stage']
        texts = {1: '단계 1 — %s(실험대)에서 %d회 · 100%% (지금 %d회 중 %d회)%s' % (MCP_TESTBED, MCP_STAGE1_N, MCP_STAGE1_N, min(MCP_STAGE1_N, len(dv['stage1'])),
                                                                         '' if bed else ' · 실험대가 아직 등록되지 않았습니다'),
                 2: '단계 2 — %s(실험대)에서 %d회 평균 %d%% 이상 (지금 묶음 %d / %d회)' % (MCP_TESTBED, MCP_BATCH, MCP_PASS, dv['pend2'], MCP_BATCH),
                 3: '단계 3 — 다른 프로젝트 전부 합쳐 %d회 평균 %d%% 이상 (지금 묶음 %d / %d회)' % (MCP_BATCH, MCP_PASS, dv['pend3'], MCP_BATCH),
                 4: '기준 통과 — 14일이 끝날 때까지 시험을 이어 갑니다 (지금 묶음 %d / %d회)' % (dv['pend3'], MCP_BATCH)}
        if d.get('passed'):
            texts[4] = '14일 시험 통과 — 배포판 · 정식 등록을 준비합니다'
        w = d['window']
        win = None
        if w.get('start'):
            left = max(0.0, float(w['end']) - time.time())
            win = {'start_at': w.get('start_at', ''), 'end_at': w.get('end_at', ''), 'days_left': round(left / 86400, 1)}
        rows = []
        pids = [x['id'] for x in self.hub.reg.projects]
        for pid in pids:
            mine = [r for r in dv['rounds'] if r['pid'] == pid]
            o = d['open'].get(pid) or {}
            rec = b.get(pid)
            if not mine and not rec and pid not in d['started']:
                continue
            rows.append({'pid': pid, 'name': self.pname(pid), 'key': ('임시' if rec.get('temp') else '정식') if isinstance(rec, dict) else '닫힘',
                         'home': pid == home, 'testbed': pid == bed, 'rounds': len(mine),
                         'avg': round(sum(r['score'] for r in mine) / len(mine), 1) if mine else None,
                         'bad': sum(r['bad'] for r in mine) + o.get('bad', 0), 'skip': sum(r['skip'] for r in mine) + o.get('skip', 0),
                         'open_calls': o.get('calls', 0), 'last': [r['score'] for r in mine[-5:]]})
        return {'stage': st, 'stage_text': texts[st], 'stage1': [r['score'] for r in dv['stage1']], 'stage1_need': MCP_STAGE1_N, 'batch': MCP_BATCH, 'pass': MCP_PASS,
                'pend2': dv['pend2'], 'pend3': dv['pend3'], 'batches': dv['batches'][-8:], 'marks': dv['marks'], 'window': win,
                'past': d['past'][-3:], 'passed': d.get('passed'), 'events': d['events'][-8:], 'testbed': MCP_TESTBED, 'testbed_registered': bool(bed),
                'rounds_total': len(dv['rounds']), 'projects': rows}


class Consist:
    def __init__(self, hub):
        self.hub = hub
        self.lock = threading.RLock()
        self.dir = os.path.dirname(os.path.abspath(hub.reg.path))
        self.path = os.path.join(self.dir, CONSIST_FILE)
        self.md_path = os.path.join(self.dir, CONSIST_MD)
        self.cache = {}

    @staticmethod
    def label(r, latest):
        ""
        if not isinstance(r, dict) or r.get('demo') or r.get('sample') or r.get('trial') or r.get('status') != 'done':
            return None, ''
        if r.get('key') and latest.get(r['key']) not in (None, r.get('uid')):
            return None, 'old'
        fb = r.get('feedback') if isinstance(r.get('feedback'), dict) else {}
        ok = lambda d: d in ('approve', 'reject')
        if r.get('decidedBy') == 'author':
            if fb.get('verdict') == 'bad':
                return None, 'author_bad'
            return (r['decision'], 'author_decision') if ok(r.get('decision')) else (None, '')
        if fb.get('verdict') == 'bad' and ok(fb.get('correct')):
            return fb['correct'], 'author_correction'
        if fb.get('verdict') == 'bad' and r.get('decision') == 'approve':
            return 'reject', 'author_correction'
        if fb.get('verdict') == 'good' and ok(r.get('decision')):
            return r['decision'], 'author_like'
        return None, ''

    @staticmethod
    def compute(rec, names=None):
        ""
        rec = rec if isinstance(rec, dict) else {}
        names = names or {}
        log = [r for r in rec.get('log') or [] if isinstance(r, dict)]
        latest = {}
        for c in rec.get('ceo') or []:
            rr = c.get('row') if isinstance(c, dict) else None
            if isinstance(rr, dict) and rr.get('key'):
                latest[rr['key']] = rr.get('uid')
        for r in log:
            if r.get('key') and not r.get('demo') and r['key'] not in latest:
                latest[r['key']] = r.get('uid')
        rows, skipped = [], 0
        for r in log:
            lab, why = Consist.label(r, latest)
            if lab:
                rows.append((r, lab))
            elif why == 'author_bad':
                skipped += 1
        rows.sort(key=lambda x: str(x[0].get('doneAt') or x[0].get('time') or ''))
        branches, of_key, texts, vers = [], {}, {}, {}
        for r, lab in rows:
            bg = _bigrams(cons_text(r.get('title'), r.get('question')))
            vs = cons_vers(r.get('title'))
            dept = str(r.get('deptId') or '')
            m = {'uid': str(r.get('uid') or ''), 'key': str(r.get('key') or ''), 'title': str(r.get('title') or '')[:120], 'decision': lab, 'file': str(r.get('file') or ''),
                 'time': str(r.get('doneAt') or r.get('time') or '')[:19], 'dept_text': str(r.get('deptText') or ''),
                 'closed': bool(r.get('closed')) and lab == 'reject' and r.get('decidedBy') == 'author'}
            hit, rv = None, str(r.get('revises') or '')
            if rv and rv in of_key:
                hit = of_key[rv]
                for x in hit['m']:
                    if x['key'] == rv:
                        x['re'] = True
            else:
                best = 0.0
                for b in branches:
                    if b['dept'] != dept or any(x['file'] == m['file'] for x in b['m']):
                        continue
                    sc = max([(len(bg & y) / len(bg | y) if (bg or y) else 0.0) for y, v in zip(texts[b['id']], vers[b['id']]) if not (vs and v and vs.isdisjoint(v))] or [0.0])
                    if sc >= CONSIST_SIM and sc > best:
                        hit, best = b, sc
            if hit is None:
                hit = {'id': 'b' + (m['uid'] or str(len(branches))), 'dept': dept, 'm': []}
                branches.append(hit)
                texts[hit['id']], vers[hit['id']] = [], []
            hit['m'].append(m)
            texts[hit['id']].append(bg)
            vers[hit['id']].append(vs)
            if m['key']:
                of_key[m['key']] = hit
        out, single, revised, resolved = [], 0, 0, 0
        for b in branches:
            for i, x in enumerate(b['m']):
                if x['decision'] == 'reject' and not x.get('re') and any(y['decision'] == 'approve' for y in b['m'][i + 1:]):
                    x['re'] = x['resolved'] = True
                    resolved += 1
            cnt = [x for x in b['m'] if not x.get('re')]
            revised += len(b['m']) - len(cnt)
            n = len(cnt)
            if n < 2:
                single += 1
            a = len([x for x in cnt if x['decision'] == 'approve'])
            coef = (max(a, n - a) / float(n)) if n else 1.0
            la = cnt[-1] if cnt else b['m'][-1]
            pv = cnt[-2] if n >= 2 else None
            split = n >= 2 and coef < CONSIST_LOW
            changed = bool(pv) and pv['decision'] != la['decision']
            closed = bool(la.get('closed'))
            dname = names.get(b['dept']) or next((x['dept_text'] for x in reversed(b['m']) if x['dept_text']), '') or b['dept']
            out.append({'id': b['id'], 'dept': b['dept'], 'dept_name': dname, 'n': n, 'approve': a, 'reject': n - a, 'coef': round(coef, 3),
                        'split': split, 'changed': changed, 'flag': split or changed, 'closed': closed, 'title': la['title'],
                        'latest': {k: la[k] for k in ('uid', 'key', 'title', 'decision', 'time', 'file')},
                        'prev': {k: pv[k] for k in ('uid', 'key', 'title', 'decision', 'time', 'file')} if pv else None,
                        'members': [x['uid'] for x in b['m']], 'revised': len(b['m']) - n})
        by_uid = {u: b['id'] for b in out if b['n'] >= 2 or b['closed'] for u in b['members']}
        return {'branches': out, 'by_uid': by_uid, 'counted': len(rows), 'single': single, 'revised': revised, 'resolved': resolved, 'skipped': skipped,
                'sim': CONSIST_SIM, 'low': CONSIST_LOW}, (texts, vers)

    @staticmethod
    def dept_names(pr):
        flow = load_json(os.path.join(pr.data_dir(), '질문흐름.json'), None)
        chars = flow.get('characters') if isinstance(flow, dict) else None
        return {k: str(v.get('dept') or v.get('name') or '') for k, v in chars.items() if isinstance(v, dict)} if isinstance(chars, dict) else {}

    def of(self, pr, record=True):
        ""
        p = os.path.join(pr.data_dir(), '결정기록.json')
        try:
            st = os.stat(p)
            mark = (st.st_mtime_ns, st.st_size)
        except OSError:
            mark = None
        pid = pr.rec['id']
        with self.lock:
            hit = self.cache.get(pid)
            if hit and hit[0] == mark:
                out = hit[1]
            else:
                out, texts = self.compute(load_json(p, {}) if mark else {}, self.dept_names(pr))
                self.cache[pid] = (mark, out, texts)
            if record:
                try:
                    self.record(pr, out)
                except (OSError, ValueError) as e:
                    out = dict(out, error=scrub('일관성 기록을 쓰지 못했습니다: %s' % e))
        return out

    def match(self, pr, it, closed=False):
        ""
        hit = self.cache.get(pr.rec['id'])
        if not hit:
            return None
        out, (texts, vers) = hit[1], hit[2]
        bg = _bigrams(cons_text(it.get('title'), it.get('question')))
        vs = cons_vers(it.get('title'))
        dept = _fold(it.get('dept') or '')
        if dept:
            dj = load_json(os.path.join(pr.data_dir(), DEPTS_FILE), None)
            names = set(_fold(x.get('name') or '') for x in (dj.get('depts') if isinstance(dj, dict) and isinstance(dj.get('depts'), list) else []) if isinstance(x, dict))
            names.update(_fold(n) for n in self.dept_names(pr).values())
            names.discard('')
            if names and dept not in names and dept not in set(_fold(b.get('dept_name') or '') for b in out['branches']):
                dept = ''
        best, sc_best = None, 0.0
        for b in out['branches']:
            if not (b.get('closed') if closed else b['flag']) or (dept and _fold(b['dept_name']) != dept):
                continue
            sc = max([(len(bg & y) / len(bg | y) if (bg or y) else 0.0) for y, v in zip(texts.get(b['id']) or [], vers.get(b['id']) or []) if not (vs and v and vs.isdisjoint(v))] or [0.0])
            if sc >= CONSIST_SIM and sc > sc_best:
                best, sc_best = b, sc
        return best

    @staticmethod
    def cited(b, evs):
        ""
        blob = _fold(' '.join(str(e.get('source') or '') + ' ' + str(e.get('text') or '') for e in evs if isinstance(e, dict)))
        def has(x):
            return bool(x) and any(t and _fold(t)[:30] in blob for t in (x['title'], x['file'][:-5] if x['file'].lower().endswith('.json') else x['file']))
        return has(b['latest']) and has(b['prev'])

    def load(self):
        d = load_json(self.path, {})
        d = d if isinstance(d, dict) else {}
        for k, v in (('projects', {}), ('state', {}), ('log', []), ('logged', {})):
            if not isinstance(d.get(k), type(v)):
                d[k] = v
        return d

    def save(self, d):
        d.update({'format': 'gongbang-consistency', 'version': 1, 'updated': now()})
        d['log'] = d['log'][-400:]
        d['logged'] = dict(sorted(d['logged'].items(), key=lambda kv: kv[1])[-400:])
        write_atomic(self.path, json.dumps(d, ensure_ascii=False, indent=1) + '\n')
        write_atomic(self.md_path, self.render(d))

    def record(self, pr, out):
        pid, name = pr.rec['id'], pr.rec.get('label') or pr.rec.get('name') or ''
        multi = [b for b in out['branches'] if b['n'] >= 2 or b.get('closed')]
        with self.lock:
            d = self.load()
            was = d['state'].get(pid) if isinstance(d['state'].get(pid), dict) else {}
            new, logs = {}, []
            for b in multi:
                st = 'closed' if b.get('closed') else 'split' if b['split'] else ('changed' if b['changed'] else 'ok')
                new[b['id']] = st
                if st != 'ok' and was.get(b['id']) != st:
                    logs.append({'at': now(), 'pid': pid, 'project': name, 'bid': b['id'], 'dept': b['dept_name'], 'title': b['title'][:80], 'what': st,
                                 'coef': b['coef'], 'n': b['n'], 'approve': b['approve'], 'reject': b['reject']})
                elif st == 'ok' and was.get(b['id']) in ('split', 'changed', 'closed'):
                    logs.append({'at': now(), 'pid': pid, 'project': name, 'bid': b['id'], 'dept': b['dept_name'], 'title': b['title'][:80], 'what': 'settled',
                                 'coef': b['coef'], 'n': b['n'], 'approve': b['approve'], 'reject': b['reject']})
            summ = {'name': name, 'branches': [{k: b.get(k) for k in ('id', 'dept_name', 'n', 'approve', 'reject', 'coef', 'split', 'changed', 'closed', 'title')} for b in multi],
                    'single': out['single'], 'revised': out['revised'], 'resolved': out.get('resolved', 0), 'skipped': out['skipped'], 'counted': out['counted']}
            if not multi and not logs and pid not in d['projects'] and not os.path.isfile(self.path):
                return
            if d['projects'].get(pid) == summ and d['state'].get(pid) == new and not logs:
                return
            d['projects'][pid], d['state'][pid] = summ, new
            d['log'] += logs
            self.save(d)

    def note_check(self, pr, b, title):
        ""
        key = '%s|%s|%s|%s' % (pr.rec['id'], b['id'], _fold(title)[:40], time.strftime('%Y-%m-%d'))
        with self.lock:
            d = self.load()
            if key in d['logged']:
                return
            d['logged'][key] = now()
            d['log'].append({'at': now(), 'pid': pr.rec['id'], 'project': pr.rec.get('label') or pr.rec.get('name') or '', 'bid': b['id'], 'dept': b['dept_name'],
                             'title': b['title'][:80], 'what': 'mcp', 'doc': title[:80], 'coef': b['coef'], 'n': b['n'], 'approve': b['approve'], 'reject': b['reject'], 'changed': b['changed']})
            self.save(d)

    @staticmethod
    def render(d):
        st_kr = {'split': '갈림', 'changed': '바뀜', 'ok': '같음', 'closed': '종결'}
        md = ['# 작가님 답의 일관성 — 갈래별 계수', '',
              '작가공방이 적는 기록입니다 (고치지 않습니다 · 이 PC 의 통합관제에만 있고 밖으로 보내지 않습니다).',
              '작가 결정 2026-10-16 — 통합관제 시험 4단계 1차 5쪽 작가의 말 · 2차 2쪽 A(①②③④).', '',
              '- 갈래 = 한 프로젝트 · 같은 부서에서 제목 + 질문이 비슷한 서류들 (비슷함 %.2f 이상 · 머리의 [묶음 이름] · 쪽 번호 · 판 번호는 떼고 견줌 · 판 번호나 「N단계」가 서로 다르면 다른 갈래). 다시 올린 서류는 앞 서류의 갈래로 가고, 고쳐 물은 앞 답은 세지 않습니다. 같은 요청 파일 안의 쪽끼리는 견주지 않습니다.' % CONSIST_SIM,
              '- 작가 결정 2026-10-19 (5단계 6쪽): 미승인이 고쳐 가며 끝내 승인되면 그 갈래는 승인 — 앞의 미승인은 횟수와 무관하게 세지 않습니다. 끝까지 미승인 · 「다시 언급하지 말 것」(결재판의 「종결」)은 미승인으로 닫히고, 서류 검사가 그 갈래의 서류를 막습니다.',
              '- 계수 = 그 갈래에서 같은 쪽으로 답하신 몫. 작가님이 직접 정하신 답과 좋아요 · 싫어요만 셉니다 (모델 판정은 세지 않음). 작가님 답에 싫어요가 붙은 것은 원칙 3번으로 미승인이지만 뜻이 갈려 세지 않습니다.',
              '- %d%% 아래면 「갈림」, 마지막 두 답이 다르면 「바뀜」 — 그 갈래의 선례는 모델에 「작가님 답이 갈림」으로 가고(최근 답이 먼저), MCP 서류 검사가 앞 답 둘을 근거로 붙여 여쭈라고 알립니다. 「바뀜」이면 「바뀐 것입니까?」를 한 번 여쭙니다.' % round(CONSIST_LOW * 100),
              '- 작가님의 답은 바꾸지 않습니다 — 세고 표시만 합니다.', '', '## 지금의 계수 (답이 둘 이상인 갈래)', '',
              '| 프로젝트 | 부서 | 갈래 (최근 서류) | 답 | 승인 · 미승인 | 계수 | 상태 |', '|---|---|---|---|---|---|---|']
        rows, foot = [], []
        for pid, p in sorted(d['projects'].items(), key=lambda kv: str(kv[1].get('name') or '')):
            for b in sorted(p.get('branches') or [], key=lambda b: (b['coef'], b['dept_name'])):
                rows.append('| %s | %s | %s | %d | %d · %d | %d%% | %s |' % (p.get('name') or pid, b['dept_name'] or '-', str(b['title']).replace('|', '/')[:60], b['n'], b['approve'], b['reject'],
                                                                            round(b['coef'] * 100), st_kr['closed' if b.get('closed') else 'split' if b['split'] else 'changed' if b['changed'] else 'ok']))
            foot.append('- %s: 셈에 든 답 %d · 답이 하나뿐인 갈래 %d · 고쳐 물은 앞 답 %d (그 가운데 뒤에 승인으로 끝난 미승인 %d) · 싫어요가 붙은 작가님 답 %d (세지 않음)' % (
                p.get('name') or pid, p.get('counted', 0), p.get('single', 0), p.get('revised', 0), p.get('resolved', 0), p.get('skipped', 0)))
        md += rows or ['| (아직 답이 둘 이상인 갈래가 없습니다) | | | | | | |']
        md += [''] + foot + ['', '## 계수가 바꾼 것', '']
        what = {'split': '「갈림」이 됨 → 선례에 「작가님 답이 갈림」', 'changed': '「바뀜」 — 최근 답이 앞 답과 다름 → 최근 답을 따르고, 다음 서류에서 「바뀐 것입니까?」를 한 번 여쭘',
                'settled': '다시 같음 → 선례 표시를 뗌', 'closed': '「종결」 — 작가님이 닫으심 · 다시 언급하지 않음 → 서류 검사가 이 갈래를 막음'}
        lines = []
        for x in reversed(d['log'][-200:]):
            if x.get('what') == 'mcp':
                lines.append('- %s · %s · %s · 『%s』 — MCP 서류 검사가 『%s』에 「앞의 답 둘이 다릅니다 — 둘을 근거로」를 알림%s (계수 %d%%)' % (
                    str(x.get('at'))[:16], x.get('project'), x.get('dept') or '-', x.get('title'), x.get('doc'), ' · 「바뀐 것입니까?」' if x.get('changed') else '', round(float(x.get('coef') or 0) * 100)))
            else:
                lines.append('- %s · %s · %s · 『%s』 — %s (계수 %d%% · 승인 %s · 미승인 %s)' % (
                    str(x.get('at'))[:16], x.get('project'), x.get('dept') or '-', x.get('title'), what.get(x.get('what'), x.get('what')), round(float(x.get('coef') or 0) * 100), x.get('approve'), x.get('reject')))
        md += lines or ['- (아직 없습니다)']
        return '\n'.join(md) + '\n'

    def table(self):
        ""
        rows, log = [], []
        for rec in list(self.hub.reg.projects):
            try:
                pr = Project(rec, self.hub.mailbox)
                if not pr.exists():
                    continue
                out = self.of(pr, record=True)
            except (OSError, ValueError, HubError):
                continue
            for b in out['branches']:
                if b['n'] >= 2 or b.get('closed'):
                    rows.append(dict({k: b.get(k) for k in ('id', 'dept_name', 'n', 'approve', 'reject', 'coef', 'split', 'changed', 'flag', 'closed', 'title')}, pid=rec['id'], project=rec.get('label') or rec.get('name') or ''))
        with self.lock:
            if os.path.isfile(self.path):
                log = self.load()['log'][-12:]
        rows.sort(key=lambda r: (not (r['flag'] or r.get('closed')), r['coef'], r['project'], r['dept_name']))
        return {'rows': rows, 'log': list(reversed(log)), 'file': os.path.basename(self.dir) + '\\' + CONSIST_MD, 'low': CONSIST_LOW, 'sim': CONSIST_SIM}


class Follow:
    def __init__(self, hub):
        self.hub = hub
        self.lock = threading.RLock()
        self.path = os.path.join(os.path.dirname(os.path.abspath(hub.reg.path)), FOLLOW_FILE)
        self.seen = {}

    def load(self):
        d = load_json(self.path, {})
        d = d if isinstance(d, dict) else {}
        if not isinstance(d.get('follows'), list):
            d['follows'] = []
        if not isinstance(d.get('sent'), dict):
            d['sent'] = {}
        d['follows'] = [f for f in d['follows'] if isinstance(f, dict) and f.get('id')]
        return d

    def save(self, d):
        d.update({'format': 'gongbang-follow', 'version': 1, 'updated': now()})
        write_atomic(self.path, json.dumps(d, ensure_ascii=False, indent=1) + '\n')

    def groups(self, tp):
        ""
        rec = load_json(os.path.join(tp.data_dir(), '결정기록.json'), {})
        d = os.path.join(tp.data_dir(), REQUEST_DIR)
        try:
            names = sorted(e.name for e in os.scandir(d) if e.is_file() and e.name.lower().endswith('.json') and not skip_name(e.name) and e.stat().st_size <= MAX_FILE)
        except OSError:
            names = []
        groups = {}
        for n in names:
            data = load_json(os.path.join(d, n), None)
            if not good_items(data):
                continue
            meta = data if isinstance(data, dict) else {}
            batch = re.sub(r'\s+', ' ', str(meta.get('batch') or '')).strip()[:60]
            title = str(meta.get('title') or n[:-5])[:120]
            gk = ('b:' + _fold(batch)) if batch else ('f:' + n)
            g = groups.setdefault(gk, {'key': gk, 'label': batch or title, 'batch': batch, 'files': [], 'titles': [], 'finals': []})
            dec, has = self.hub.mcp.decisions(tp, n, rec)
            g['files'].append({'file': n, 'result': has, 'n': len(dec)})
            g['titles'].append(title)
            g['finals'] += [(n, x['n'], x['final']) for x in dec]
        out = []
        for g in groups.values():
            g['done'] = bool(g['finals']) and all(f[2] not in ('기다림', '검증 전') for f in g['finals'])
            g['sig'] = hashlib.sha1(json.dumps(sorted(g['finals']), ensure_ascii=False).encode('utf-8')).hexdigest()[:16]
            out.append(g)
        return out

    @staticmethod
    def hits(g, word):
        w = _fold(word)
        return bool(w) and (w in _fold(g['batch']) or any(w in _fold(t) for t in g['titles']))

    def target_sig(self, tp):
        d = tp.data_dir()
        sig = []
        for p in (os.path.join(d, '결정기록.json'),):
            try:
                st = os.stat(p)
                sig.append((st.st_mtime_ns, st.st_size))
            except OSError:
                sig.append(None)
        for sub in (REQUEST_DIR, SAVE_DIRS['result']):
            try:
                sig.append(sorted((e.name, e.stat().st_mtime_ns) for e in os.scandir(os.path.join(d, sub)) if e.is_file()))
            except OSError:
                sig.append(None)
        return hashlib.sha1(json.dumps(sig, ensure_ascii=False).encode('utf-8')).hexdigest()

    def order(self, pr, order):
        ""
        res = {}
        adds, dels = order.get('follow'), order.get('unfollow')
        if adds is None and dels is None:
            return res
        if not isinstance(adds or [], list) or not isinstance(dels or [], list):
            raise HubError(400, 'follow · unfollow 는 목록으로 적습니다: [{"project": "…", "batch": "…", "tab": "…"}]')
        seats = pr.seats_read()['seats']
        live = [s for s in seats if not s.get('off')]

        def parse(x, need_tab=True):
            if not isinstance(x, dict):
                raise HubError(400, '따라 보기는 {"project": "…", "batch": "…", "tab": "…"} 꼴로 적습니다')
            tgt = self.hub.control.find_project(x.get('project'))
            if not tgt:
                raise HubError(400, '따라 볼 프로젝트를 찾지 못했습니다: ' + str(x.get('project') or '(비었음)')[:60])
            if tgt['id'] == pr.rec['id']:
                raise HubError(400, '제 프로젝트의 묶음은 따라 보지 않습니다 — 다른 프로젝트를 적습니다')
            word = re.sub(r'\s+', ' ', str(x.get('batch') or '')).strip()[:60]
            if len(word) < 2:
                raise HubError(400, '따라 볼 묶음의 낱말(batch)을 두 글자 이상 적습니다 (예: 「기기 확인」)')
            t = re.sub(r'\s+', ' ', str(x.get('tab') or '')).strip()
            if not t or seat_norm(t).lower() in MAIN_WORDS:
                hit = next((s for s in live if s.get('main')), None) or (live[0] if live else None)
            else:
                hit = seat_find(seats, t)
            if not hit and need_tab:
                raise HubError(400, '알림을 받을 탭이 이 프로젝트에 없습니다: ' + (t or '메인'))
            tab = hit['name'] if hit else t
            fid = 'f' + hashlib.sha1(('%s|%s|%s|%s' % (pr.rec['id'], seat_norm(tab), tgt['id'], _fold(word))).encode('utf-8')).hexdigest()[:10]
            return fid, tgt, word, tab
        with self.lock:
            d = self.load()
            added, removed = [], []
            for x in dels or []:
                fid, tgt, word, tab = parse(x, need_tab=False)
                before = len(d['follows'])
                d['follows'] = [f for f in d['follows'] if f['id'] != fid]
                if len(d['follows']) < before:
                    d['sent'].pop(fid, None)
                    removed.append('%s · 「%s」 → %s' % (tgt.get('label') or tgt['name'], word, tab))
            for x in adds or []:
                fid, tgt, word, tab = parse(x)
                if any(f['id'] == fid for f in d['follows']):
                    continue
                f = {'id': fid, 'pid': pr.rec['id'], 'project': pr.rec.get('label') or pr.rec['name'], 'tab': tab, 'target_pid': tgt['id'], 'target': tgt.get('label') or tgt['name'],
                     'word': word, 'since': now(), 'last': ''}
                base = {}
                tp = Project(tgt, self.hub.mailbox)
                if tp.exists():
                    for g in self.groups(tp):
                        if g['done'] and self.hits(g, word):
                            base[g['key']] = g['sig']
                d['follows'].append(f)
                d['sent'][fid] = base
                added.append('%s · 「%s」 → %s' % (f['target'], word, tab))
            self.save(d)
            self.seen.clear()
        if added:
            res['follow_added'] = added
        if removed:
            res['follow_removed'] = removed
        return res

    def where(self, tp, file):
        base = file[:-5] if file.lower().endswith('.json') else file
        p = os.path.join(tp.data_dir(), SAVE_DIRS['result'], base + '_결과.md')
        segs = rel_under(p, BASE)
        return ('바탕화면\\' + '\\'.join(segs)) if segs else (tp.data_name() + '\\' + SAVE_DIRS['result'] + '\\' + base + '_결과.md')

    def run(self):
        ""
        with self.lock:
            if not os.path.isfile(self.path):
                return 0
            d = self.load()
            if not d['follows']:
                return 0
            n, by_t = 0, {}
            for f in d['follows']:
                by_t.setdefault(f['target_pid'], []).append(f)
            for tpid, fl in by_t.items():
                trec = next((r for r in self.hub.reg.projects if r.get('id') == tpid), None)
                if not trec:
                    continue
                tp = Project(trec, self.hub.mailbox)
                if not tp.exists():
                    continue
                sig = self.target_sig(tp)
                if self.seen.get(tpid) == sig:
                    continue
                groups = self.groups(tp)
                for f in fl:
                    frec = next((r for r in self.hub.reg.projects if r.get('id') == f['pid']), None)
                    if not frec:
                        f['error'] = '따라 보는 쪽 프로젝트가 목록에 없습니다'
                        continue
                    fp = Project(frec, self.hub.mailbox)
                    sent = d['sent'].setdefault(f['id'], {})
                    for g in groups:
                        if not g['done'] or not self.hits(g, f['word']) or sent.get(g['key']) == g['sig']:
                            continue
                        again = g['key'] in sent
                        cnt = {}
                        for x in g['finals']:
                            cnt[x[2]] = cnt.get(x[2], 0) + 1
                        res = ' · '.join('%s %d' % (k, cnt[k]) for k in ('승인', '미승인', '보류') if cnt.get(k)) + ''.join(' · %s %d' % (k, v) for k, v in cnt.items() if k not in ('승인', '미승인', '보류'))
                        body = '\n'.join([
                            '따라 보기 알림 — 작가공방이 저절로 놓은 것입니다 (작가 결정 2026-10-16 · 통합관제 시험 4단계 1차 6쪽).', '',
                            '- 따라 보는 것: %s · 「%s」 (신청 %s)' % (f['target'], f['word'], str(f.get('since') or '')[:10]),
                            '- 정해진 묶음: %s (요청 파일 %d편 · 서류 %d쪽)' % (g['label'], len(g['files']), len(g['finals'])),
                            '- 결과: %s (마지막 결정 — 싫어요는 미승인)' % res,
                            '- 결과 파일:'] + ['  - `%s`' % self.where(tp, x['file']) for x in g['files']] + [
                            '- 정해진 것을 본 때: %s' % now()[:16]] + (['- 앞서 알린 뒤 결과가 바뀌었습니다.'] if again else []) + [
                            '', '내용은 옮기지 않았습니다. 결과는 그 파일에서 읽습니다. 그 프로젝트의 일은 그 프로젝트가 정합니다 (절대 우선 원칙 2번).',
                            '그만 따라 보려면 부서와 탭 요청서로 「따라 보기 해지」를 통합관제에 보냅니다.'])
                        title = '따라 보기 — %s · %s %s' % (f['target'], g['label'], '다시 정해짐 (결과 바뀜)' if again else '정해짐')
                        try:
                            m = self.hub.control.memo_make(fp, {'from': '따라 보기', 'to': f['tab'], 'kind': '알림', 'title': title[:80], 'body': body}, '작가공방 (따라 보기)')
                        except (OSError, HubError, ValueError) as e:
                            f['error'] = scrub('알림을 놓지 못했습니다: %s' % e)[:200]
                            continue
                        sent[g['key']] = g['sig']
                        f['last'], f['last_memo'], f['error'] = now(), m.get('id') or '', ''
                        f['count'] = int(f.get('count') or 0) + 1
                        n += 1
                self.seen[tpid] = sig
            if n or any(f.get('error') for f in d['follows']):
                self.save(d)
            return n

    def listing(self):
        if not os.path.isfile(self.path):
            return []
        d = self.load()
        return [{k: f.get(k) for k in ('id', 'project', 'tab', 'target', 'word', 'since', 'last', 'count', 'error')} for f in d['follows']]


INSTR_FILE = '지침 관리.json'
INSTR_COPIED = '_지침 붙인 기록.json'
INSTR_MD = '_지침.md'
INSTR_TITLE = {1: '목록 위 단락', 2: '묶음 (버전 구분법)', 3: '목록 아래 단락', 4: '검증 요청을 쓰는 때', 5: '사실의 기준'}
INSTR_HEAD = {2: '    묶음: ', 4: '검증 요청을 쓰는 때: ', 5: '이 프로젝트에서 사실의 기준: '}
INSTR_AIHEAD = {2: '묶음: ', 4: '검증 요청을 쓰는 때: ', 5: '사실의 기준: '}
INSTR_DEFAULT = {
    2: '판 이름을 정해 둔 프로젝트면 그 판(예: v1.3.0). 같은 판 안에서 고치는 것은 같은 묶음. 정해 둔 판이 없으면 작가에게 「이번 것을 한 묶음으로 할까요? 이름은 ○○」 하고 한 번 묻는다.',
    4: '되돌리기 어려운 일을 하기 전 — 원고를 넘기기 전 · 코드를 합치기 전 · 기준 문서를 고치기 전 · 파일을 지우거나 옮기기 전 · 이름이나 구조를 바꾸기 전',
    5: '이 프로젝트 폴더 안의 실제 파일 — 근거는 그 파일에서 그대로 따온다 (정해 둔 기준 문서가 있으면 그 문서가 먼저)'}
INSTR_COMMON = (1, 3)
INSTR_ONE = (2, 4, 5)
INSTR_ADD_MAX = 20
INSTR_KEYS = ((4, ('검증요청을쓰는때', '검증요청쓰는때', '검증요청을쓸때', '검증요청쓸때', '검증요청을쓰는시점', '검증요청시점', '검증요청을올리는때')),
              (5, ('이프로젝트에서사실의기준', '이프로젝트의사실의기준', '이프로젝트사실의기준', '사실의기준', '사실기준')),
              (2, ('묶음이름붙이는법', '묶음이름', '묶음', '목록버전구분법', '버전구분법', '목록')))
_IFOLD = re.compile(r'[\s\-_–—·"\'“”‘’「」『』\[\]()<>《》*#`~.,|/\\]+')
_ILEAD = re.compile(r'^(?:[-*•·>#\s]+|\d+\s*[.)]\s*|[①②③④⑤]\s*)+')


def _instr_key(head):
    f = _IFOLD.sub('', head)
    for n, keys in INSTR_KEYS:
        if f in keys:
            return n
    return 0


def instr_head(line):
    ""
    s = _ILEAD.sub('', line.strip())
    if not s:
        return 0, ''
    n = _instr_key(s.rstrip(':：=-–— '))
    if n:
        return n, ''
    for m in re.finditer(r'[:：=]|\s[-–—]+\s|[-–—]+\s', s):
        if m.start() > 48:
            break
        n = _instr_key(s[:m.start()])
        if n:
            return n, s[m.end():].strip()
    m = re.match(r'^([「『"\'“‘\[(<*_]+)(.{2,28}?)([」』"\'”’\])>*_]+)\s*(\S.*)$', s)
    if m and _instr_key(m.group(2)):
        return _instr_key(m.group(2)), m.group(4).strip()
    return 0, ''


_IWRAP = (('《', '》'), ('「', '」'), ('『', '』'), ('〈', '〉'), ('<', '>'), ('"', '"'), ('“', '”'), ("'", "'"), ('‘', '’'), ('`', '`'), ('**', '**'), ('*', '*'), ('__', '__'), ('_', '_'))


def instr_numbered(text):
    ""
    body = str(text or '').rstrip('\n')
    num = hashlib.sha1(body.encode('utf-8')).hexdigest()[:8]
    return (body + '\n지침 번호: %s — 작가가 「작가공방 연결 확인해」라고 하면 이 번호와 이 방의 탭 이름을 이 프로젝트 작가공방 폴더의 「%s」 폴더에 남긴다 (쓰는 법: 통합관제 안내\\_먼저 읽기.md 의 「연결 확인」)' % (num, HELLO_DIR)), num


def _instr_trim(v):
    ""
    v = re.sub(r'\s+', ' ', str(v or '')).strip().rstrip('.。').strip() if re.search(r'[《「『〈<"“\'‘`*_]', str(v or '')[:2]) else re.sub(r'\s+', ' ', str(v or '')).strip()
    for _ in range(3):
        hit = False
        for a, b in _IWRAP:
            if len(v) > len(a) + len(b) and v.startswith(a) and v.endswith(b):
                inner = v[len(a):-len(b)]
                if (a == b and a not in inner) or (a != b and a not in inner and b not in inner):
                    v, hit = inner.strip(), True
                    break
        if not hit:
            break
    return v


def instr_parse(text):
    ""
    found, cur = {}, 0
    for line in str(text or '').replace('\r', '').split('\n'):
        n, rest = instr_head(line)
        if n:
            cur = n
            found[n] = rest
        elif cur and line.strip():
            if re.match(r'^\s*(```|---+\s*$)', line):
                cur = 0
                continue
            found[cur] = (found[cur] + ' ' + line.strip()).strip()
        elif not line.strip():
            cur = 0 if (cur and found.get(cur)) else cur
    return {n: _instr_trim(v)[:600] for n, v in found.items() if _instr_trim(v)}


class Instr:
    def __init__(self, hub):
        self.hub = hub
        self.lock = threading.RLock()
        self._badge = {}

    def _base(self):
        ctl = self.hub.control
        name = next((n for n in sorted(ctl.doc_files(DOCS_DIR)) if n.startswith('04') and n.lower().endswith('.md')), None)
        if not name:
            raise HubError(404, '08_인수인계문서에 04번 문서(프로젝트 지침)가 없습니다')
        m = re.search(r'```[^\n]*\n(.*?)\n```', read_text(os.path.join(DOCS_DIR, name)), re.S)
        if not m:
            raise HubError(500, '04번 문서에서 붙일 글(``` 로 싼 곳)을 찾지 못했습니다')
        lines = m.group(1).split('\n')
        at = lambda pred: next((i for i, l in enumerate(lines) if pred(l)), -1)
        i2, i4, i5 = at(lambda l: l.strip().startswith('묶음:')), at(lambda l: l.startswith('검증 요청을 쓰는 때:')), at(lambda l: l.startswith('이 프로젝트에서 사실의 기준:'))
        if not 0 < i2 < i4 < i5:
            raise HubError(500, '04번 문서의 붙일 글에서 「묶음」 · 「검증 요청을 쓰는 때」 · 「사실의 기준」 줄을 찾지 못했습니다')
        base = {1: '\n'.join(lines[:i2]), 2: INSTR_DEFAULT[2], 3: '\n'.join(lines[i2 + 1:i4]), 4: INSTR_DEFAULT[4], 5: INSTR_DEFAULT[5]}
        return name, base, '\n'.join(lines[i5 + 1:])

    def _file(self, pr, n):
        return os.path.join(os.path.dirname(self.hub.reg.path), INSTR_FILE) if n in INSTR_COMMON else os.path.join(pr.data_dir(), INSTR_FILE)

    def _load(self, pr):
        st = {}
        for n in (1, 2, 3, 4, 5):
            d = load_json(self._file(pr, n), {})
            x = (d.get('sections') or {}).get(str(n)) if isinstance(d, dict) and isinstance(d.get('sections'), dict) else None
            x = x if isinstance(x, dict) else {}
            adds = [{'id': str(a.get('id'))[:20], 'text': str(a.get('text') or '').strip()[:2000]} for a in (x.get('adds') if isinstance(x.get('adds'), list) else [])
                    if isinstance(a, dict) and a.get('id') and str(a.get('text') or '').strip()]
            st[n] = {'text': str(x['text']) if isinstance(x.get('text'), str) and x['text'].strip() else None, 'adds': adds[:INSTR_ADD_MAX]}
        return st

    def _save(self, pr, st, ns):
        for common in (True, False):
            mine = [n for n in (1, 2, 3, 4, 5) if (n in INSTR_COMMON) == common]
            if not any(n in ns for n in mine):
                continue
            secs = {str(n): {k: v for k, v in (('text', st[n]['text']), ('adds', st[n]['adds'])) if v} for n in mine}
            old = self.old2() if common else None
            if old:
                secs['2'] = {k: v for k, v in (('text', old['text']), ('adds', old['adds'])) if v}
            write_atomic(self._file(pr, mine[0]), json.dumps({
                'format': 'gongbang-instr', 'version': 1, 'updated': now(),
                'how': ('모든 프로젝트가 함께 쓰는 지침 마디(1 목록 위 단락 · 3 목록 아래 단락)입니다. 2 가 있으면 v2.7.7.08 전의 공통 묶음 글 — 그 글의 프로젝트에서 「이 프로젝트로 옮기기」를 누르면 옮겨 갑니다.' if common else '이 프로젝트의 지침 마디(2 묶음 · 4 검증 요청을 쓰는 때 · 5 사실의 기준)입니다.')
                       + ' 작가가 작가공방 화면의 「프로젝트 관리 → 지침」에서 고칩니다. text 가 없는 마디는 기본 문구를 씁니다. adds 는 더한 절입니다.',
                'sections': secs}, ensure_ascii=False, indent=2) + '\n')

    def old2(self):
        ""
        d = load_json(os.path.join(os.path.dirname(self.hub.reg.path), INSTR_FILE), {})
        x = (d.get('sections') or {}).get('2') if isinstance(d, dict) and isinstance(d.get('sections'), dict) else None
        if not isinstance(x, dict):
            return None
        t = str(x.get('text') or '').strip()
        adds = [{'id': str(a.get('id'))[:20], 'text': str(a.get('text') or '').strip()[:2000]} for a in (x.get('adds') if isinstance(x.get('adds'), list) else [])
                if isinstance(a, dict) and a.get('id') and str(a.get('text') or '').strip()]
        return {'text': t, 'adds': adds[:INSTR_ADD_MAX], 'at': str(d.get('updated') or '')} if (t or adds) else None

    def old2_clear(self):
        p = os.path.join(os.path.dirname(self.hub.reg.path), INSTR_FILE)
        d = load_json(p, {})
        if isinstance(d, dict) and isinstance(d.get('sections'), dict) and '2' in d['sections']:
            del d['sections']['2']
            d['updated'] = now()
            d['how'] = '모든 프로젝트가 함께 쓰는 지침 마디(1 목록 위 단락 · 3 목록 아래 단락)입니다. 작가가 작가공방 화면의 「프로젝트 관리 → 지침」에서 고칩니다. text 가 없는 마디는 기본 문구를 씁니다. adds 는 더한 절입니다.'
            write_atomic(p, json.dumps(d, ensure_ascii=False, indent=2) + '\n')

    def _full(self, pr, base, tail, st, group=''):
        def sec(n):
            body = st[n]['text'] if st[n]['text'] is not None else base[n]
            out = (INSTR_HEAD[n] + ' '.join(body.split())) if n in INSTR_ONE else body
            for a in st[n]['adds']:
                out += '\n' + ('    · ' if n == 2 else '  · ') + ' / '.join(x.strip() for x in a['text'].splitlines() if x.strip())
            return out
        block = '\n'.join(sec(n) for n in (1, 2, 3, 4, 5)) + (('\n' + tail) if tail.strip() else '')
        sr = pr.seats_read()
        seats = [x['name'] + (' (메인)' if x.get('main') else '') + ((' (' + seat_ai(x) + ')') if (x.get('ai') or 'claude') != 'claude' or seat_run(x) == 'web' else '') for x in sr['seats'] if not x.get('off')]
        tabs = ' / '.join(seats) if seats else '아직 정하지 않음 — 작가가 화면의 「탭 관리」에서 정하거나, 메인 아키텍처 탭이 부서와 탭 요청서로 통합관제에 요청한다'
        gs = list(sr.get('groups') or [])
        if gs:
            extra = ['  · 본부 — 일의 갈래다. 이 작가공방 폴더를 본부들이 함께 쓰고, 본부마다 Claude 프로젝트가 따로일 수도 같을 수도 있다. 자기 본부는 이 대화방의 탭이 든 본부다(아래 줄) — 탭이 아직 어느 본부에도 없으면 첫 말에서 작가에게 어느 본부인지 묻는다. 자기 본부가 맡은 일과 보는 폴더 안에서 일하고, 다른 본부의 일은 전달함으로 넘긴다.']
            for g in gs:
                extra.append('    · 본부 「%s」 = Claude 프로젝트 「%s」 — 맡은 일: %s · 보는 폴더: %s · 탭: %s' % (
                    g['name'], g['claude'] or g['name'], g['role'] or '적어 두지 않음', g['folders'].replace('\n', ' / ') or '적어 두지 않음',
                    ' / '.join(x['name'] for x in sr['seats'] if x.get('group') == g['name'] and not x.get('off')) or '없음'))
            mine = None
            if mine:
                extra.append('  · 이 Claude 프로젝트는 본부 「%s」다 — 맡은 일과 보는 폴더는 위 줄대로. 다른 본부의 일은 하지 않고 전달함으로 넘긴다. 이 본부의 탭이 아직 없으면 메인 탭 대신 이 본부의 첫 탭으로 부서와 탭 요청서를 쓴다.' % mine['name'])
            out, done = [], False
            for l in block.split('\n'):
                out.append(l)
                if not done and '《탭 목록》' in l:
                    out.extend(extra)
                    done = True
            block = '\n'.join(out if done else out + extra)
        block = (block.replace('《프로젝트 이름》', pr.rec['name']).replace('《프로젝트 폴더》', pr.shown_root()).replace('《자료 폴더》', pr.data_name())
                 .replace('《탭 목록》', tabs).replace('《자리 목록》', tabs))
        return block, seats

    def view(self, pr, st=None, group=''):
        with self.lock:
            name, base, tail = self._base()
            st = st or self._load(pr)
            group = ''
            full, seats = self._full(pr, base, tail, st, group)
            cur = lambda n: st[n]['text'] if st[n]['text'] is not None else base[n]
            tabs = ' / '.join(seats) if seats else '아직 정하지 않음'
            ow = self.hub.owner.of(pr)
            fill = lambda t: owner_text(t.replace('《프로젝트 이름》', pr.rec['name']).replace('《프로젝트 폴더》', pr.shown_root()).replace('《자료 폴더》', pr.data_name())
                              .replace('《탭 목록》', tabs).replace('《자리 목록》', tabs), ow)
            ai = ('아래 세 줄은 이 프로젝트(%s)의 Claude 프로젝트 지침에 들어갈 문구입니다. 이 프로젝트에 맞는지 보고, 고칠 줄만 고쳐서 같은 머리말 그대로 세 줄로 답해 주세요. '
                  '고칠 것이 없으면 그대로 돌려주세요. 설명은 붙이지 않아도 됩니다.\n\n' % pr.rec['name']) + '\n'.join(INSTR_AIHEAD[n] + ' '.join(cur(n).split()) for n in INSTR_ONE)
            full, ai = owner_text(full, ow), owner_text(ai, ow)
            full, num = instr_numbered(full)
            sig = hashlib.sha1(full.encode('utf-8')).hexdigest()[:12]
            rec = self.copied_load(pr).get('') or {}
            return {'file': name, 'full': full, 'ai': ai, 'seats': seats, 'sig': sig, 'copied': {'at': rec.get('at') or '', 'same': rec.get('sig') == sig} if rec else None, 'owner': {'call': ow['call'], 'title': ow['title']}, 'group': '', 'old2': self.old2(), 'num': num,
                    'groups': [g['name'] for g in pr.seats_read()['groups']], 'left': sorted(set(re.findall(r'《[^》\n]{1,60}》', full))),
                    'sections': [{'n': n, 'title': INSTR_TITLE[n], 'scope': 'common' if n in INSTR_COMMON else 'project', 'head': INSTR_AIHEAD.get(n, ''),
                                  'base': base[n], 'text': cur(n), 'shown': fill(cur(n)), 'changed': st[n]['text'] is not None, 'adds': st[n]['adds']} for n in (1, 2, 3, 4, 5)]}

    def copied_load(self, pr):
        d = load_json(os.path.join(pr.data_dir(), INSTR_COPIED), {})
        c = d.get('copied') if isinstance(d, dict) else None
        return c if isinstance(c, dict) else {}

    def mark_copied(self, pr, group, sig):
        if not re.match(r'^[0-9a-f]{12}$', str(sig or '')):
            raise HubError(400, '지침의 지문이 없습니다')
        c = {'': {'sig': sig, 'at': now()}}
        write_atomic(os.path.join(pr.data_dir(), INSTR_COPIED), json.dumps({
            'format': 'gongbang-instr-copied', 'version': 2, 'updated': now(),
            'how': '작가가 「프로젝트 관리 → 3 지침」에서 「전체 지침 복사하기」를 누른 때와 그 글의 지문입니다. 지침은 프로젝트에 하나 — 이 글을 이 프로젝트의 Claude 프로젝트(본부가 여럿이면 그 모두)의 지침 칸에 붙입니다. 지금의 지침과 지문이 다르면 「지침이 바뀜 — 다시 붙이기」가 보입니다. 작가공방이 씁니다.',
            'copied': c}, ensure_ascii=False, indent=2) + '\n')
        self._badge.pop(pr.rec['id'], None)
        return self.status(pr)

    def status(self, pr):
        ""
        with self.lock:
            name, base, tail = self._base()
            st = self._load(pr)
            sr = pr.seats_read()
            rec, ow = self.copied_load(pr), self.hub.owner.of(pr)
            claudes = []
            for g in sr['groups']:
                c = (g.get('claude') or g['name']).strip()
                if c and c not in claudes:
                    claudes.append(c)
            full, _ = self._full(pr, base, tail, st, '')
            full, num = instr_numbered(owner_text(full, ow))
            sig = hashlib.sha1(full.encode('utf-8')).hexdigest()[:12]
            r = rec.get('') or {}
            rows = [{'group': '', 'claude': ' · '.join(claudes), 'claudes': claudes, 'sig': sig, 'at': r.get('at') or '', 'state': 'never' if not r else ('same' if r.get('sig') == sig else 'changed')}]
            return {'rows': rows, 'changed': sum(1 for r in rows if r['state'] == 'changed'), 'never': sum(1 for r in rows if r['state'] == 'never'), 'num': num}

    def badge(self, pr):
        ""
        def mt(p):
            try:
                return os.path.getmtime(p)
            except OSError:
                return 0
        try:
            key = (pr.seats_read()['sig'], mt(os.path.join(pr.data_dir(), INSTR_COPIED)), mt(self._file(pr, 1)), mt(self._file(pr, 4)), mt(DOCS_DIR),
                   json.dumps(self.hub.owner.of(pr), ensure_ascii=False, sort_keys=True, default=str))
        except (OSError, ValueError):
            key = None
        hit = self._badge.get(pr.rec['id'])
        if hit and key is not None and hit[0] == key:
            return hit[1]
        try:
            n = self.status(pr)['changed']
        except (HubError, OSError, ValueError):
            n = 0
        self._badge[pr.rec['id']] = (key, n)
        return n

    def change(self, pr, body):
        try:
            n = int(body.get('n'))
        except (TypeError, ValueError):
            n = 0
        act, text = str(body.get('action') or ''), str(body.get('text') or '').replace('\r', '').strip()
        if n not in (1, 2, 3, 4, 5) or act not in ('save', 'add', 'remove', 'reset', 'take_old', 'drop_old'):
            raise HubError(400, '지침 마디나 할 일을 알 수 없습니다')
        if act in ('take_old', 'drop_old'):
            with self.lock:
                o = self.old2()
                if n != 2 or not o:
                    raise HubError(404, '옛 공통 묶음 글이 없습니다')
                if act == 'take_old':
                    st = self._load(pr)
                    if o['text']:
                        st[2]['text'] = _instr_trim(o['text'])[:600]
                    st[2]['adds'] = (st[2]['adds'] + o['adds'])[:INSTR_ADD_MAX]
                    self._save(pr, st, [2])
                self.old2_clear()
                return dict(self.view(pr), filled=[2] if act == 'take_old' else [])
        with self.lock:
            st, filled = self._load(pr), [n]
            if act == 'save':
                if not text:
                    raise HubError(400, '저장할 글을 칸에 적어 주세요')
                found = instr_parse(text) if n in INSTR_ONE else {}
                if found:
                    for k, v in found.items():
                        st[k]['text'] = v
                    filled = sorted(found)
                else:
                    st[n]['text'] = _instr_trim(text)[:600] if n in INSTR_ONE else text[:20000]
            elif act == 'add':
                if not text:
                    raise HubError(400, '더할 글을 칸에 적어 주세요')
                if len(st[n]['adds']) >= INSTR_ADD_MAX:
                    raise HubError(400, '한 마디에 더할 수 있는 절은 %d개까지입니다' % INSTR_ADD_MAX)
                st[n]['adds'].append({'id': 'a' + secrets.token_hex(4), 'text': text[:2000]})
            elif act == 'remove':
                before = len(st[n]['adds'])
                st[n]['adds'] = [a for a in st[n]['adds'] if a['id'] != str(body.get('id') or '')]
                if len(st[n]['adds']) == before:
                    raise HubError(404, '그 절을 찾지 못했습니다')
            else:
                st[n]['text'] = None
            self._save(pr, st, filled)
            return dict(self.view(pr, st, group=body.get('group') or ''), filled=filled)


PROG_ROOT = os.path.dirname(HERE) if re.match(r'^v\d+(\.\d+)+(\.fix\d*)?$', os.path.basename(HERE)) else HERE
UPD_DIR = os.path.join(PROG_ROOT, '_받을 판')
UPD_NOW = os.path.join(PROG_ROOT, '_now.txt')
UPD_PIN = os.path.join(PROG_ROOT, '_pin.txt')
UPD_MANIFEST = '꾸러미.json'
UPD_TOPS = ('01_소스', '02_시험도구', '03_문서', '08_인수인계문서', '10_MCP', '11_캐릭터 프리셋')
UPD_ROOT_FILES = ('작가공방_시작.bat', '_읽어주세요.txt', '작가공방.exe', '작가공방 사용 방법.html')
_VER_RE = re.compile(r'^v(\d+(?:\.\d+)+)(\.fix\d*)?$')


def _ver_key(v):
    m = re.match(r'^v?(\d+(?:\.\d+)*)(?:\.fix(\d*))?$', str(v))
    return (tuple(int(x) for x in m.group(1).split('.')), int(m.group(2) or 0) if '.fix' in str(v) else -1) if m else ((0,), -1)


class Update:
    def __init__(self, hub):
        self.hub = hub
        self.lock = threading.RLock()

    def versions(self):
        out = []
        try:
            for n in os.listdir(PROG_ROOT):
                if _VER_RE.match(n) and os.path.isfile(os.path.join(PROG_ROOT, n, 'gongbang_server.py')) and os.path.isfile(os.path.join(PROG_ROOT, n, '작가공방.html')):
                    out.append(n[1:])
        except OSError:
            pass
        return sorted(out, key=_ver_key)

    def previous(self):
        older = [v for v in self.versions() if _ver_key(v) < _ver_key(VERSION)]
        return older[-1] if older else ''

    def _pack(self, name):
        import zipfile
        name = os.path.basename(str(name or ''))
        p = os.path.join(UPD_DIR, name)
        if not name.lower().endswith('.zip') or not os.path.isfile(p):
            raise HubError(404, '받을 판 폴더에 그 꾸러미가 없습니다: ' + name)
        try:
            z = zipfile.ZipFile(p)
            man = json.loads(z.read(UPD_MANIFEST).decode('utf-8-sig'))
        except (OSError, KeyError, ValueError, zipfile.BadZipFile):
            raise HubError(400, '꾸러미를 읽지 못했습니다 (꾸러미.json 이 없거나 깨짐): ' + name)
        ver = str(man.get('version') or '')
        files = man.get('files') if isinstance(man.get('files'), list) else []
        if man.get('format') != 'gongbang-package' or not _VER_RE.match('v' + ver) or not files:
            raise HubError(400, '꾸러미의 꼴이 다릅니다: ' + name)
        prog = '00_프로그램/v' + ver + '/'
        seen = set()
        for f in files:
            rel, sha = str((f or {}).get('path') or '').replace('\\', '/'), str((f or {}).get('sha1') or '')
            parts = rel.split('/')
            if not rel or rel in seen or rel.startswith('/') or any(x in ('', '.', '..') for x in parts) or ':' in rel or not re.match(r'^[0-9a-f]{40}$', sha):
                raise HubError(400, '꾸러미에 받을 수 없는 길이 있습니다: ' + rel[:80])
            if not (rel.startswith(prog) or parts[0] in UPD_TOPS or (len(parts) == 1 and rel in UPD_ROOT_FILES)):
                raise HubError(400, '꾸러미가 놓을 수 없는 곳입니다 (프로그램 · 소스 · 시험도구 · 문서 · MCP 만): ' + rel[:80])
            seen.add(rel)
        if prog + 'gongbang_server.py' not in seen or prog + '작가공방.html' not in seen:
            raise HubError(400, '꾸러미에 새 판의 프로그램(관리 프로그램 · 화면)이 없습니다')
        if _real(os.path.join(HOME, *prog.rstrip('/').split('/'))) == _real(HERE):
            raise HubError(400, '켜져 있는 판(v%s)과 같은 판의 꾸러미입니다 — 켜져 있는 판의 폴더는 바꾸지 않습니다' % VERSION)
        if _ver_key(ver) <= _ver_key(VERSION):
            raise HubError(400, '지금 판(v%s)보다 새 판이 아닙니다 — 지난 꾸러미입니다 (「옛 판 정리」가 _Old\\받은 꾸러미 로 옮깁니다)' % VERSION)
        return z, man, ver, files, p

    def _old_packs(self):
        ""
        import zipfile
        out = []
        try:
            names = sorted(n for n in os.listdir(UPD_DIR) if n.lower().endswith('.zip'))
        except OSError:
            return out
        for n in names:
            try:
                with zipfile.ZipFile(os.path.join(UPD_DIR, n)) as z:
                    ver = str(json.loads(z.read(UPD_MANIFEST).decode('utf-8-sig')).get('version') or '')
            except (OSError, KeyError, ValueError, zipfile.BadZipFile):
                continue
            if _VER_RE.match('v' + ver) and _ver_key(ver) <= _ver_key(VERSION):
                out.append(n)
        return out

    def info(self):
        packs = []
        try:
            names = sorted(n for n in os.listdir(UPD_DIR) if n.lower().endswith('.zip'))
        except OSError:
            names = []
        for n in names:
            try:
                z, man, ver, files, _ = self._pack(n)
                z.close()
                packs.append({'name': n, 'version': ver, 'files': len(files), 'note': str(man.get('note') or '')[:300], 'ok': True, 'newer': _ver_key(ver) > _ver_key(VERSION)})
            except HubError as e:
                packs.append({'name': n, 'version': '', 'files': 0, 'note': '', 'ok': False, 'why': e.msg})
        vs = self.versions()
        try:
            pointer = read_text(UPD_NOW).strip()
        except OSError:
            pointer = ''
        keep = {VERSION, self.previous()}
        old_dirs = [v for v in vs if v not in keep and _ver_key(v) < _ver_key(VERSION)]
        old_bats = self._old_bats(keep)
        try:
            pin = read_text(UPD_PIN).strip()
        except OSError:
            pin = ''
        return {'current': VERSION, 'versions': vs, 'previous': self.previous(), 'newer': [v for v in vs if _ver_key(v) > _ver_key(VERSION)], 'pointer': pointer, 'pin': pin if pin in vs else '',
                'packages': packs, 'folder': os.path.basename(HOME) + '\\' + os.path.basename(PROG_ROOT) + '\\' + os.path.basename(UPD_DIR),
                'old': {'dirs': old_dirs, 'bats': old_bats, 'packs': self._old_packs()}, 'one_bat': os.path.isfile(os.path.join(HOME, '작가공방_시작.bat')), 'launcher': os.path.isfile(os.path.join(HOME, LAUNCH_NAME))}

    def _old_bats(self, keep):
        out = []
        try:
            for n in sorted(os.listdir(HOME)):
                m = re.match(r'^작가공방_시작_v(.+)\.bat$', n)
                if m and m.group(1) not in keep and _ver_key(m.group(1)) < _ver_key(VERSION):
                    out.append(n)
        except OSError:
            pass
        return out

    @staticmethod
    def _sha(p):
        h = hashlib.sha1()
        with open(p, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
        return h.hexdigest()

    def apply(self, name):
        ""
        with self.lock:
            z, man, ver, files, zpath = self._pack(name)
            placed, same, backed, bad = [], [], [], []
            try:
                for f in files:
                    rel, sha = str(f['path']).replace('\\', '/'), str(f['sha1'])
                    data = z.read(rel)
                    if hashlib.sha1(data).hexdigest() != sha:
                        raise HubError(400, '꾸러미 안의 파일이 꾸러미.json 의 지문과 다릅니다: ' + rel)
                    dst = os.path.join(HOME, *rel.split('/'))
                    if os.path.isfile(dst):
                        if self._sha(dst) == sha:
                            same.append(rel)
                            continue
                        parts = rel.split('/')
                        top = parts[0] if len(parts) > 1 else '시작 파일'
                        old = os.path.join(HOME, '_Old', ('문서' if top == '03_문서' else top) + '_v' + VERSION, *(parts[1:] if len(parts) > 1 else parts))
                        if not os.path.exists(old):
                            g_makedirs(os.path.dirname(old), exist_ok=True)
                            shutil.move(dst, old)
                            backed.append(rel)
                    g_makedirs(os.path.dirname(dst), exist_ok=True)
                    tmp = dst + '.tmp'
                    with open(tmp, 'wb') as out:
                        out.write(data)
                    replace_retry(tmp, dst)
                    placed.append(rel)
                for f in files:
                    rel = str(f['path']).replace('\\', '/')
                    dst = os.path.join(HOME, *rel.split('/'))
                    if not os.path.isfile(dst) or self._sha(dst) != str(f['sha1']):
                        bad.append(rel)
            finally:
                z.close()
            moved = ''
            if not bad:
                keepdir = os.path.join(HOME, '_Old', '받은 꾸러미')
                g_makedirs(keepdir, exist_ok=True)
                to = os.path.join(keepdir, os.path.basename(zpath))
                if not os.path.exists(to):
                    shutil.move(zpath, to)
                    moved = '_Old\\받은 꾸러미\\' + os.path.basename(zpath)
            return {'version': ver, 'files': len(files), 'placed': len(placed), 'same': len(same), 'backed': len(backed), 'bad': bad, 'ok': not bad,
                    'kept': moved, 'backup': '_Old\\…_v' + VERSION, 'info': self.info()}

    def switch(self, ver):
        ""
        ver = str(ver or '')
        if ver == VERSION or ver not in self.versions():
            raise HubError(400, '다시 켤 판이 없습니다: ' + (ver or '(빈 값)'))
        write_atomic(UPD_NOW, ver)
        vs = self.versions()
        write_atomic(UPD_PIN, '' if vs and ver == vs[-1] else ver)
        script = os.path.join(PROG_ROOT, 'v' + ver, 'gongbang_server.py')
        cmd = [sys.executable, script, '--port', str(self.hub.port), '--wait', '25']
        hook = os.environ.get('GONGBANG_TEST_HOOK')
        if hook:
            with open(hook, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'kind': 'switch', 'version': ver, 'cmd': cmd[1:]}, ensure_ascii=False) + '\n')
            return {'switching': ver, 'test': True}
        kw = {'cwd': HOME, 'close_fds': True}
        if IS_WIN:
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 7
            kw.update(creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=si)
        else:
            kw.update(start_new_session=True)
        try:
            subprocess.Popen(cmd, **kw)
        except OSError as e:
            raise HubError(500, '새 판을 켜지 못했습니다 — 이 창을 끄고 %s 를 눌러 주세요 (%s)' % (LAUNCH_NAME, e))

        def bye():
            time.sleep(0.6)
            self.hub.control.stop.set()
            self.hub.mailbox.stop_all()
            self.hub.local.stop()
            self.hub.remote.stop()
            self.hub.httpd.shutdown()
        threading.Thread(target=bye, daemon=True).start()
        return {'switching': ver}

    def tidy(self):
        ""
        with self.lock:
            keep = {VERSION, self.previous()}
            moved_d, moved_b, skipped = [], [], []
            for v in self.versions():
                if v in keep or _ver_key(v) >= _ver_key(VERSION):
                    continue
                src, dst = os.path.join(PROG_ROOT, 'v' + v), os.path.join(HOME, '_Old', os.path.basename(PROG_ROOT), 'v' + v)
                if os.path.exists(dst):
                    skipped.append('v' + v)
                    continue
                g_makedirs(os.path.dirname(dst), exist_ok=True)
                try:
                    shutil.move(src, dst)
                    moved_d.append('v' + v)
                except OSError:
                    skipped.append('v' + v)
            for n in self._old_bats(keep):
                dst = os.path.join(HOME, '_Old', '시작 파일', n)
                if os.path.exists(dst):
                    skipped.append(n)
                    continue
                g_makedirs(os.path.dirname(dst), exist_ok=True)
                try:
                    shutil.move(os.path.join(HOME, n), dst)
                    moved_b.append(n)
                except OSError:
                    skipped.append(n)
            moved_p = []
            for n in self._old_packs():
                dst = os.path.join(HOME, '_Old', '받은 꾸러미', n)
                if os.path.exists(dst):
                    skipped.append(n)
                    continue
                g_makedirs(os.path.dirname(dst), exist_ok=True)
                try:
                    shutil.move(os.path.join(UPD_DIR, n), dst)
                    moved_p.append(n)
                except OSError:
                    skipped.append(n)
            return {'dirs': moved_d, 'bats': moved_b, 'packs': moved_p, 'skipped': skipped, 'info': self.info()}


class Hub:
    def __init__(self, port, app_path, registry_path):
        self.port = port
        self.app_path = app_path
        self.token = os.environ.get('GONGBANG_TEST_TOKEN') or secrets.token_urlsafe(24)
        self.reg = Registry(registry_path)
        self.jev = Jev()
        self.local = Local()
        self.mailbox = Mailbox()
        self.ledger = Ledger(os.path.join(os.path.dirname(os.path.abspath(registry_path)), '사용 장부.jsonl'))
        self.control = Control(self)
        self.remote = Remote(self, os.path.dirname(os.path.abspath(registry_path)))
        self.key_sweep = None
        self.mcp = McpDesk(self)
        self.consist = Consist(self)
        self.follow = Follow(self)
        self.instr = Instr(self); self.update = Update(self)
        global AI_LIST_PATH
        AI_LIST_PATH = os.path.join(os.path.dirname(self.reg.path), 'AI 목록.json')
        _AI_CACHE['items'] = None
        self.links = Links(self)
        self.quick = Quick(self)
        self.merged = Merged(self); ALLOW.merged_of = self.merged.of
        self.owner = Owner(self)
        self.work = Work()
        Project.HUB = self
        self.hosts = {'127.0.0.1:%d' % port, 'localhost:%d' % port}
        self.origins = {'http://' + h for h in self.hosts}
        self.httpd = None

    def lic_info(self, pr):
        info = pr.license_info()
        try:
            cur = {x['n']: x['text'] for x in self.instr.view(pr)['sections']}
        except HubError:
            cur = {}
        info['new_instr'] = [{'n': int(n), 'title': INSTR_TITLE[int(n)], 'text': t} for n, t in sorted((info.get('instr') or {}).items()) if cur and t != cur.get(int(n))]
        return info

    def lic_act(self, pr, body):
        body = body if isinstance(body, dict) else {}
        act = str(body.get('act') or '')
        if act == 'apply':
            info = self.lic_info(pr)
            st = self.instr._load(pr)
            out = pr.license_act(dict(body, instr_before={str(x['n']): st[x['n']]['text'] for x in info['new_instr']}))
            done = []
            for x in info['new_instr']:
                self.instr.change(pr, {'n': x['n'], 'action': 'save', 'text': x['text']})
                done.append(x['n'])
            out['done']['instr'] = done
            out['license'] = self.lic_info(pr)
            return out
        out = pr.license_act(body)
        if act == 'undo':
            for n, t in ((out.get('undone') or {}).get('instr') or {}).items():
                self.instr.change(pr, {'n': int(n), 'action': 'reset'} if t is None else {'n': int(n), 'action': 'save', 'text': t})
        if isinstance(out.get('license'), dict):
            out['license'] = self.lic_info(pr)
        return out

    def lic_form(self, pr):
        ""
        cell = lambda t: re.sub(r'\s+', ' ', str(t or '')).replace('|', '/').strip()
        sr = pr.seats_read()
        live = [x for x in sr['seats'] if not x.get('off')]
        aiw = lambda x: re.sub(r'\s*·\s*(대화창|PC.*)$', '', seat_ai(x)) or 'Claude'
        runw = lambda x: '대화창' if seat_run(x) == 'web' else 'PC'
        top = max([int(seat_no(x['name'])) for x in sr['seats'] if seat_no(x['name'])] or [0])
        L = [LICENSE_MARK, '# 작가공방 이용허가서 — ' + (pr.rec.get('label') or pr.rec['name']), '',
             '- 프로젝트: ' + (pr.rec.get('label') or pr.rec['name']) + (' (' + pr.rec['name'] + ')' if pr.rec.get('label') else ''),
             '- 작가공방 폴더: ' + pr.shown_root() + '\\' + pr.data_name(),
             '- 쓴 방: ( )', '- 날짜: ( )', '',
             '이 양식은 작가공방이 만들었습니다. 맨 위의 표시 줄과 표의 머리 줄은 그대로 두고, 괄호 ( ) 칸만 채웁니다. 표의 줄은 더하거나 빼도 됩니다. '
             '다 채우면 이 프로젝트의 작가공방 폴더 바로 안에 「작가공방 이용허가서.md」로 넣습니다. 쓰는 법: 통합관제 안내\\인수인계문서\\08 이용허가서 쓰는 법.md', '',
             '## 1. 프로젝트 소개', '', '( 두세 줄 )', '',
             '## 2. 팀원 표', '', 'AI = Claude · 그록 · 제미나이 · 기타 / 도는 곳 = PC(이 PC 에서 폴더를 읽음) · 대화창(웹 · 앱). 메인 팀원 하나에 (메인).', '',
             '| 팀원 | 맡은 일 | 본부 | AI | 도는 곳 |', '|---|---|---|---|---|']
        for x in live:
            L.append('| %s%s | %s | %s | %s | %s |' % (cell(x['name']), ' (메인)' if x.get('main') else '', cell(x.get('role')) or '( )', cell(x.get('group')) or '-', aiw(x), runw(x)))
        if not live:
            L.append('| [#01] (이름) : (맡은 일) (메인) | ( ) | ( ) | Claude | PC |')
            top = 1
        for i in range(2):
            L.append('| [#%02d] (이름) : (맡은 일) | ( ) | ( ) | ( ) | ( ) |' % (top + 1 + i))
        L += ['', '## 3. 본부 표', '', '본부 하나 = Claude 프로젝트 하나. Claude 프로젝트 하나로 쓰면 빈 줄을 지웁니다. 보는 폴더가 여럿이면 <br> 로 나눕니다.', '',
              '| 본부 | Claude 프로젝트 | 맡은 일 | 보는 폴더 |', '|---|---|---|---|']
        for g in sr['groups']:
            L.append('| %s | %s | %s | %s |' % (cell(g['name']), cell(g['claude']) or '( )', cell(g['role']) or '( )', '<br>'.join(cell(f) for f in g['folders'].split('\n') if f.strip()) or '( )'))
        L.append('| ( ) | ( ) | ( ) | ( ) |')
        dd = load_json(os.path.join(pr.data_dir(), DEPTS_FILE), {})
        depts = [x for x in (dd.get('depts') if isinstance(dd, dict) and isinstance(dd.get('depts'), list) else []) if isinstance(x, dict) and str(x.get('name') or '').strip()]
        L += ['', '## 4. 부서 표', '', '지금 들어 있는 부서입니다. 고칠 칸만 고치고, 더할 부서는 줄을 더합니다. 줄을 지워도 부서는 없어지지 않습니다(없애는 것은 작가가 화면에서). 붙는 곳 = 공통 · 본부 이름 · 팀원 이름.', '',
              '| 부서 | 붙는 곳 | 보는 것 | 기준 | 항상 작가에게 |', '|---|---|---|---|---|']
        for x in depts:
            at = cell(x.get('tab')) or cell(x.get('group')) or '공통'
            L.append('| %s | %s | %s | %s | %s |' % (cell(x['name']), at, cell(x.get('scope_kr')) or '( )', cell(x.get('rule_kr')) or '( )', '예' if x.get('always_ask_author') else ''))
        L.append('| ( ) | ( ) | ( ) | ( ) | |')
        try:
            cur = {x['n']: x['text'] for x in self.instr.view(pr)['sections']}
        except HubError:
            cur = {}
        L += ['', '## 5. 판정 방식', '', '처음에는 「Jev만」 — 바꾸는 것은 작가가 화면에서. 다르게 하자면 까닭과 함께: ( )', '',
              '## 6. 이 프로젝트가 지킬 것', '', '지침의 세 줄입니다 (지금 들어 있는 글). 이 프로젝트에 맞게 고칩니다 — 허가하면 이 프로젝트의 지침에 그대로 들어갑니다.', '',
              '- 묶음: ' + (cell(cur.get(2)) or '( )'), '- 검증 요청을 쓰는 때: ' + (cell(cur.get(4)) or '( )'), '- 사실의 기준: ' + (cell(cur.get(5)) or '( )'), '',
              '## 7. 하지 않는 것', '', '- ( )', '',
              '## 8. 작가가 정할 것 (답이 없으면 기본으로)', '', '| # | 정할 것 | 기본 |', '|---|---|---|', '| 1 | ( ) | ( ) |', '']
        return owner_text('\n'.join(L), self.owner.of(pr))

    def req_paste(self, pr, body):
        ""
        body = body if isinstance(body, dict) else {}
        text = str(body.get('text') or '').replace('\r', '')
        m = re.search(r'```[a-zA-Z]*\s*\n(.*?)\n\s*```', text, re.S)
        blob = m.group(1) if m else text
        a, b = blob.find('{'), blob.rfind('}')
        if a < 0 or b <= a:
            raise HubError(400, '붙여 넣은 글에서 서류(JSON 의 { … })를 찾지 못했습니다 — 그 AI 의 답 가운데 서류 덩어리를 통째로 붙여 넣어 주세요')
        try:
            data = json.loads(blob[a:b + 1])
        except ValueError as e:
            raise HubError(400, '서류(JSON)로 읽히지 않습니다: %s — 그 AI 에게 「JSON 이 깨졌다, 덩어리 하나로 다시」라고 해 주세요' % str(e)[:120])
        if not isinstance(data, dict):
            raise HubError(400, '서류의 꼴이 다릅니다 — { 로 시작하는 덩어리 하나여야 합니다')
        seat = re.sub(r'\s+', ' ', str(body.get('seat') or '')).strip()
        if seat:
            hit = pr.talk_seat(seat)
            if not hit or hit.get('off'):
                raise HubError(404, '그 팀원이 이 프로젝트에 없습니다: ' + seat)
            data['seat'] = hit['name']
            data.setdefault('by', seat_ai(hit) + ' (작가가 붙여 넣음)')
        data.setdefault('format', 'gongbang-review-request')
        data.setdefault('version', 2)
        title = re.sub(r'\s+', ' ', str(data.get('title') or '')).strip()
        name = time.strftime('%Y%m%d_%H%M') + '_' + (title or '붙여 넣은 서류')
        r = self.mcp.t_submit(pr, {'text': json.dumps(data, ensure_ascii=False, indent=2), 'name': name})
        lines = []
        for part in r.get('parts') or []:
            if isinstance(part, dict) and part.get('text'):
                lines.append(str(part['text']))
        if r.get('ok') is False:
            raise HubError(400, str(r.get('error') or '넣지 못했습니다'))
        return {'submitted': bool(r.get('submitted')), 'file': r.get('file') or '', 'text': '\n\n'.join(lines), 'blocked': r.get('blocked') or 0, 'seat': data.get('seat') or ''}

    def project(self, pid):
        return Project(self.reg.get(pid), self.mailbox)

    def sweep_keys(self):
        ""
        out = {'at': now(), 'files': [], 'cloud': 0, 'checked': 0}
        roots = [os.path.dirname(os.path.abspath(self.reg.path))]
        for p in self.reg.projects:
            try:
                d = Project(p, self.mailbox).data_dir()
            except Exception:
                continue
            if os.path.isdir(d):
                roots.append(d)
        top_files = ('결정기록.json', '질문흐름.json', '사용 장부.jsonl', 'projects.json', '관제 설정.json', '바깥 답.json')
        subs = ('판정 결과', '판정 근거', '기록 일지', '기록 내보내기', '학습자료', '방식 견주기', '질문흐름 내보내기')
        seen = set()
        for r in roots:
            cands = [os.path.join(r, n) for n in top_files]
            for sub in subs:
                sd = os.path.join(r, sub)
                if os.path.isdir(sd):
                    for dp, dns, fns in os.walk(sd):
                        dns[:] = [x for x in dns if not x.startswith('.')]
                        cands += [os.path.join(dp, n) for n in fns if n.lower().endswith(('.json', '.jsonl', '.md', '.txt'))]
            for fp in cands:
                rp = _real(fp)
                if rp in seen or not os.path.isfile(fp):
                    continue
                seen.add(rp)
                try:
                    st = os.stat(fp)
                    if getattr(st, 'st_file_attributes', 0) & (0x400000 | 0x40000 | 0x1000):
                        out['cloud'] += 1
                        continue
                    if st.st_size > 30 * 1024 * 1024:
                        continue
                    out['checked'] += 1
                    t = read_text(fp)
                    if redact(t) != t:
                        write_atomic(fp, t)
                        out['files'].append(os.path.relpath(fp, BASE) if rel_under(fp, BASE) is not None else fp)
                except Exception:
                    continue
        if out['files']:
            try:
                lf = os.path.join(roots[0], '키 가림 기록.txt')
                with open(lf, 'a', encoding='utf-8', newline='\r\n') as f:
                    f.write('%s — 키가 적혀 있던 파일 %d곳에서 키를 가림 (키 값은 적지 않음)\n%s\n\n' % (out['at'], len(out['files']), '\n'.join('  ' + x for x in out['files'])))
            except OSError:
                pass
        self.key_sweep = out
        return out

    def page(self):
        html = read_text(self.app_path)
        inject = '<script>window.__HUB = ' + json.dumps({'token': self.token, 'version': VERSION}) + ';</script>\n'
        return html.replace('</head>', inject + '</head>', 1)

    def hub_info(self):
        return {'version': VERSION, 'home': HOME, 'last': self.reg.last, 'is_windows': IS_WIN, 'jev': self.jev.info(), 'local': self.local.status(),
                'projects': [Project(p, self.mailbox).summary() for p in self.reg.projects], 'weigh': self.control.settings()['weigh'],
                'allow': ALLOW.info(self.reg), 'key_sweep': self.key_sweep, 'onedrive': any(_fold(x).replace(' ', '').startswith('onedrive') for x in _segs(BASE)),
                'base': BASE, 'moved': [m for m in self.reg.moved if any(_real(p['path']) == _real(m['to']) for p in self.reg.projects)],
                'team_return': os.environ.get('GONGBANG_TEAM_RETURN') != '0',
                'owner': self.owner.base(),
                'mcp': self.mcp.summary()}

    def start_mailboxes(self):
        for p in list(self.reg.projects):
            try:
                pr = Project(p, self.mailbox)
                if pr.exists():
                    p['mailbox_auto'] = True
                    pr.mailbox_auto_start()
            except (OSError, HubError):
                pass

    def pending_all(self):
        out = {}
        for p in list(self.reg.projects):
            try:
                if os.path.isdir(p['path']):
                    out[p['id']] = Project(p, self.mailbox).pending()
            except (OSError, ValueError):
                pass
        return out

    @staticmethod
    def presets():
        out = []
        try:
            names = sorted(n for n in os.listdir(PRESET_DIR) if n.lower().endswith('.json') and not skip_name(n))
        except OSError:
            names = []
        for n in names:
            p = os.path.join(PRESET_DIR, n)
            d = load_json(p, None) if os.path.getsize(p) <= MAX_FILE else None
            if isinstance(d, dict) and isinstance(d.get('depts'), list):
                out.append({'file': n, 'name': str(d.get('name') or n[:-5]), 'data': d})
        return {'dir': os.path.basename(PRESET_DIR), 'presets': out}

    def preset_save(self, name, data):
        name = re.sub(r'[\\/:*?"<>|\x00-\x1f]', ' ', str(name or '')).strip(' ._')[:40].strip()
        if not name:
            raise HubError(400, '묶음 이름을 적어 주세요')
        if not isinstance(data, dict) or not isinstance(data.get('depts'), list) or not data['depts']:
            raise HubError(400, '묶을 부서가 없습니다')
        p = os.path.join(PRESET_DIR, name + '.json')
        if os.path.exists(p):
            raise HubError(409, '같은 이름의 부서 묶음이 이미 있습니다. 다른 이름을 적어 주세요.')
        data = dict(data, name=name)
        write_atomic(p, json.dumps(data, ensure_ascii=False, indent=2) + '\n')
        return self.presets()

    @staticmethod
    def char_name(v, what='캐릭터'):
        name = re.sub(r'[^0-9A-Za-z가-힣 _\-]', ' ', str(v or ''))
        name = re.sub(r'\s+', ' ', name).strip(' ._')[:30].strip()
        if not name or name.startswith('_'):
            raise HubError(400, what + ' 이름을 적어 주세요 (한글 · 영문 · 숫자 · 빈칸 · - _ 서른 자까지)')
        return name

    @staticmethod
    def _png_uri(p, limit):
        try:
            if os.path.getsize(p) > limit:
                return None
            with open(p, 'rb') as f:
                data = f.read(limit + 1)
        except OSError:
            return None
        return 'data:image/png;base64,' + base64.b64encode(data).decode('ascii') if shot_ext(data) == '.png' else None

    def chars(self):
        out, icons = [], []
        try:
            names = sorted(n for n in os.listdir(CHAR_DIR) if os.path.isdir(os.path.join(CHAR_DIR, n)) and not skip_name(n))
        except OSError:
            names = []
        for n in names[:CHAR_MAX]:
            sheets, big, d = {}, [], os.path.join(CHAR_DIR, n)
            for m in CHAR_MOTIONS:
                p = os.path.join(d, m + '.png')
                if not os.path.isfile(p):
                    continue
                uri = self._png_uri(p, CHAR_INLINE_MAX)
                if uri:
                    sheets[m] = uri
                else:
                    big.append(m)
            out.append({'name': n, 'sheets': sheets, 'big': big, 'missing': [m for m in CHAR_MOTIONS if m not in sheets and m not in big]})
        try:
            inames = sorted(n for n in os.listdir(os.path.join(CHAR_DIR, CHAR_ICON_DIR)) if n.lower().endswith('.png'))
        except OSError:
            inames = []
        for n in inames[:CHAR_MAX]:
            uri = self._png_uri(os.path.join(CHAR_DIR, CHAR_ICON_DIR, n), 200 * 1024)
            if uri:
                icons.append({'name': n[:-4], 'data': uri})
        return {'dir': os.path.basename(CHAR_DIR), 'motions': list(CHAR_MOTIONS), 'chars': out, 'icons': icons}

    @staticmethod
    def _png_bytes(raw, limit, what):
        if not isinstance(raw, str) or not raw.strip():
            raise HubError(400, what + ' 그림이 없습니다')
        if raw.startswith('data:'):
            raw = raw.split(',', 1)[-1]
        try:
            data = base64.b64decode(raw, validate=False)
        except (binascii.Error, ValueError):
            raise HubError(400, what + ' 그림을 읽지 못했습니다')
        if shot_ext(data) != '.png':
            raise HubError(400, what + ' 그림은 PNG 여야 합니다')
        if len(data) > limit:
            raise HubError(413, what + ' 그림이 너무 큽니다')
        return data

    @staticmethod
    def _write_png(p, data):
        g_makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(data)
        g_replace(tmp, p)

    def char_save(self, body):
        name = self.char_name(body.get('name'))
        sheets = body.get('sheets') if isinstance(body.get('sheets'), dict) else {}
        todo = [(m, self._png_bytes(sheets[m], CHAR_INLINE_MAX, '「' + m + '」 시트')) for m in CHAR_MOTIONS if sheets.get(m)]
        if not todo:
            raise HubError(400, '넣을 시트가 없습니다 (walk · desk · tableF · tableB · sit · report 가운데 하나 이상)')
        d = os.path.join(CHAR_DIR, name)
        if not inside(CHAR_DIR, d):
            raise HubError(403, '캐릭터 프리셋 폴더 밖에는 쓰지 않습니다')
        if not os.path.isdir(d) and len([n for n in (os.listdir(CHAR_DIR) if os.path.isdir(CHAR_DIR) else []) if not skip_name(n)]) >= CHAR_MAX:
            raise HubError(400, '캐릭터 프리셋은 %d개까지입니다' % CHAR_MAX)
        with SHOT_LOCK:
            for m, data in todo:
                self._write_png(os.path.join(d, m + '.png'), data)
        return self.chars()

    def char_raw(self, name, motion):
        name = self.char_name(name)
        if motion not in CHAR_MOTIONS:
            raise HubError(400, '모르는 모션입니다')
        p = os.path.join(CHAR_DIR, name, motion + '.png')
        if not inside(CHAR_DIR, p) or not os.path.isfile(p):
            raise HubError(404, '그런 시트가 없습니다')
        uri = self._png_uri(p, SHOT_MAX_BYTES)
        if not uri:
            raise HubError(400, 'PNG 가 아니거나 너무 큽니다 (12MB까지)')
        return {'name': name, 'motion': motion, 'data': uri}

    def icon_save(self, body):
        name = self.char_name(body.get('name'), '아이콘')
        data = self._png_bytes(body.get('data'), 200 * 1024, '아이콘')
        d = os.path.join(CHAR_DIR, CHAR_ICON_DIR)
        p = os.path.join(d, name + '.png')
        if not inside(CHAR_DIR, p):
            raise HubError(403, '캐릭터 프리셋 폴더 밖에는 쓰지 않습니다')
        if not os.path.exists(p) and len([n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.lower().endswith('.png')]) >= CHAR_MAX:
            raise HubError(400, '아이콘은 %d개까지입니다' % CHAR_MAX)
        with SHOT_LOCK:
            self._write_png(p, data)
        return self.chars()

    def chars_reveal(self):
        g_makedirs(CHAR_DIR, exist_ok=True)
        open_folder(CHAR_DIR)
        return {'opened': CHAR_DIR}

    def open_project(self, pid):
        pr = self.project(pid)
        if not pr.exists():
            raise HubError(404, '프로젝트 폴더를 찾지 못했습니다: ' + pr.root)
        pr.ensure_data()
        pr.mailbox_auto_start()
        self.reg.last = pid
        self.reg.save()
        return {'project': pr.summary(), 'scan': pr.scan(), 'state': pr.state(), 'jev': pr.jev(), 'exports': pr.exports(), 'requests': pr.requests(),
                'context': pr.context(), 'depts': pr.depts_read(), 'depts_trusted': self.control.trusted_sig(pr), 'seats': pr.seats_read(), 'memos': self.control.memos(pr), 'talk': pr.talk_list(), 'owner': self.owner.of(pr), 'work': self.work.of(pid)}

    def peek_project(self, pid):
        ""
        pr = self.project(pid)
        if not pr.exists():
            raise HubError(404, '프로젝트 폴더를 찾지 못했습니다: ' + pr.root)
        return {'project': pr.summary(), 'scan': pr.scan(), 'state': pr.state(), 'jev': pr.jev(), 'exports': pr.exports(), 'requests': pr.requests(),
                'context': pr.context(), 'depts': pr.depts_read(), 'depts_trusted': self.control.trusted_sig(pr), 'seats': pr.seats_read(), 'memos': self.control.memos(pr), 'talk': pr.talk_list(), 'owner': self.owner.of(pr), 'work': self.work.of(pid),
                'state_sig': pr.state_sig(), 'peek': True}

    def guide_check(self):
        ""
        L = self.local
        ver = L.up()
        try:
            vt = tuple(int(x) for x in re.findall(r'\d+', ver)[:2]) if ver else ()
        except ValueError:
            vt = ()
        nimble = (L.resolve('nimble', True) or '') if ver else ''
        return {'ollama': {'installed': bool(L._cmd()) or bool(ver), 'up': bool(ver), 'version': ver, 'version_ok': bool(vt) and vt >= OLLAMA_MIN,
                           'min': '%d.%d' % OLLAMA_MIN, 'nimble': nimble, 'size': NIMBLE_SIZE, 'starting': L.starting, 'can_start': bool(L._cmd())},
                'jev': {'key': bool(api_key()), 'untidy': api_key_untidy(), 'env': KEY_ENV}, 'guide': self.owner.base()['guide']}

    def feedback(self, body):
        ""
        import io
        import zipfile
        body = body if isinstance(body, dict) else {}
        text = str(body.get('text') or '').replace('\r\n', '\n').strip()
        shots = body.get('shots') or []
        if not isinstance(shots, list):
            raise HubError(400, '그림을 읽지 못했습니다')
        if not text and not shots:
            raise HubError(400, '적은 글이나 붙인 그림이 없습니다')
        if len(text) > FEEDBACK_MAX_TEXT:
            raise HubError(413, '글이 너무 깁니다 (2만 자까지)')
        if len(shots) > FEEDBACK_MAX_SHOTS:
            raise HubError(413, '그림은 %d장까지 붙일 수 있습니다' % FEEDBACK_MAX_SHOTS)
        imgs = []
        for i, s in enumerate(shots, 1):
            data, ext = Project._talk_image_bytes(s if isinstance(s, dict) else {'data': s})
            imgs.append(('그림 %d%s' % (i, ext), data))
        when = time.strftime('%Y-%m-%d %H:%M')
        lines = ['# 작가공방 의견', '', '- 만든 때: ' + when, '- 작가공방: v' + VERSION]
        if body.get('env'):
            lines += self.feedback_env(body)
        lines += ['', '## 적은 글', '', text or '(글 없음 — 그림만 붙였습니다)']
        if imgs:
            lines += ['', '## 붙인 그림', ''] + ['- ' + n for n, _ in imgs]
        md = redact('\n'.join(lines) + '\n')
        d = os.path.join(FEED_DIR, FEEDBACK_SUB)
        g_makedirs(d, exist_ok=True)
        stamp = time.strftime('%Y%m%d_%H%M%S')
        name = '의견_%s.zip' % stamp
        n = 2
        while os.path.exists(os.path.join(d, name)):
            name = '의견_%s_%d.zip' % (stamp, n)
            n += 1
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('의견.md', md.encode('utf-8'))
            for nm, data in imgs:
                z.writestr(nm, data)
        path = os.path.join(d, name)
        tmp = path + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(buf.getvalue())
        replace_retry(tmp, path)
        return {'file': os.path.basename(FEED_DIR) + '\\' + FEEDBACK_SUB + '\\' + name, 'name': name, 'bytes': len(buf.getvalue()), 'shots': len(imgs), 'env': bool(body.get('env')), 'md': md}

    def feedback_env(self, body):
        ""
        import platform
        g = self.owner.base().get('guide') or {}
        own = os.path.normcase(os.path.join(PROG_ROOT, 'python')) + os.sep
        bundled = os.path.normcase(os.path.abspath(sys.executable or '')).startswith(own)
        try:
            osname = '%s %s (%s)' % (platform.system(), platform.release(), platform.version())
        except Exception:
            osname = sys.platform
        out = ['- 컴퓨터: ' + osname, '- 파이썬: %s%s' % (platform.python_version(), ' · 배포판이 함께 가져온 것' if bundled else ' · 이 PC 에 깔린 것'),
               '- 처음 켜기 안내: %s · 고른 판정 모델: %s' % ('끝냄' if g.get('done') else '%s / 3 에서 멈춤' % (g.get('step') or 1), FEEDBACK_JUDGE.get(g.get('judge') or '', '고르지 않음')),
               '- 등록한 프로젝트: %d개' % len(self.reg.projects)]
        mode = re.sub(r'[^0-9A-Za-z가-힣 ·:()/+.-]', '', (str(body.get('judge_now') or '').splitlines() or [''])[0])[:40]
        if mode:
            out.append('- 지금 판정: ' + mode)
        scr = re.sub(r'[^0-9x×]', '', str(body.get('screen') or ''))[:20]
        if scr:
            out.append('- 화면: ' + scr)
        return out

    def feedback_reveal(self, body):
        ""
        name = os.path.basename(str((body or {}).get('name') or ''))
        d = os.path.join(FEED_DIR, FEEDBACK_SUB)
        p = os.path.join(d, name)
        if not name or not re.match(r'^의견_[0-9_]+\.zip$', name) or not os.path.isfile(p):
            raise HubError(404, '의견 파일을 찾지 못했습니다')
        reveal_path(p, True)
        return {'ok': True}

    def note_call(self, eng, meta, r):
        meta = meta if isinstance(meta, dict) else {}
        try:
            self.ledger.add([{'ev': 'call', 'eng': eng, 'pid': str(meta.get('pid') or ''), 'seat': str(meta.get('seat') or ''), 'kind': str(meta.get('kind') or 'judge'),
                              'tok': int((r.get('usage') or {}).get('input_tokens') or 0), 'ms': int(r.get('ms') or 0)}])
        except (OSError, ValueError, TypeError):
            pass

    def route(self, method, parts, body, query, remote=False):
        ""
        if parts == ['hub'] and method == 'GET':
            return self.hub_info()
        if parts == ['browse'] and method == 'POST':
            return {'path': browse_folder()}
        if parts == ['feedback'] and method == 'POST' and not remote:
            return self.feedback(body)
        if parts == ['feedback', 'reveal'] and method == 'POST' and not remote:
            return self.feedback_reveal(body)
        if parts == ['quit'] and method == 'POST':
            def bye():
                time.sleep(0.3)
                self.control.stop.set()
                self.mailbox.stop_all()
                self.local.stop()
                self.remote.stop()
                self.httpd.shutdown()
            threading.Thread(target=bye, daemon=True).start()
            return {'bye': True}
        if parts == ['jev'] and method == 'GET':
            return self.jev.info()
        if parts == ['jev', 'check'] and method == 'POST':
            r = self.jev.check()
            self.note_call('jev', {'kind': 'check'}, r)
            return r
        if parts == ['jev', 'ask'] and method == 'POST':
            r = self.jev.ask(body.get('state'), body.get('questions'))
            self.note_call('jev', body.get('meta'), r)
            return r
        if parts == ['local'] and method == 'GET':
            return self.local.status()
        if parts == ['local', 'start'] and method == 'POST':
            self.local.start()
            return self.local.status()
        if parts == ['local', 'stop'] and method == 'POST':
            if not self.local.stop():
                raise HubError(400, '작가공방이 켠 Ollama 가 아니라서 끄지 않았습니다. 작업표시줄의 Ollama 에서 끌 수 있습니다.')
            return self.local.status()
        if parts == ['local', 'warm'] and method == 'POST':
            self.local.warm_async(body.get('model'))
            return self.local.status()
        if parts == ['local', 'unload'] and method == 'POST':
            self.local.unload(body.get('model'))
            return self.local.status()
        if parts == ['local', 'ask'] and method == 'POST':
            r = self.local.ask(body.get('model'), body.get('state'), body.get('questions'))
            self.note_call('local', body.get('meta'), r)
            return r
        if parts == ['ledger'] and method == 'POST':
            return {'added': self.ledger.add(body.get('events'))}
        if parts == ['control'] and method == 'GET':
            return self.control.snapshot()
        if parts == ['control', 'sync'] and method == 'POST':
            self.control.sync_all()
            return self.control.snapshot()
        if parts == ['control', 'reveal'] and method == 'POST':
            return self.control.reveal(body.get('which'), body.get('name'), body.get('pid'))
        if parts == ['control', 'settings'] and method == 'PUT':
            return self.control.settings_save(body)
        if parts == ['ai-list'] and method == 'GET':
            return {'items': ai_list()}
        if parts == ['ai-list'] and method == 'PUT':
            return ai_list_save(body.get('items'))
        if parts == ['owner'] and method == 'GET':
            return self.owner.base()
        if parts == ['owner'] and method == 'PUT':
            return self.owner.base_save(body)
        if parts == ['owner', 'guide'] and method == 'PUT':
            return self.owner.guide_save(body)
        if parts == ['guide', 'check'] and method == 'GET':
            return self.guide_check()
        if parts == ['links'] and method == 'GET':
            return self.links.view()
        if parts == ['links'] and method == 'POST':
            return self.links.save(body)
        if len(parts) == 2 and parts[0] == 'links' and method == 'DELETE':
            return self.links.remove(parts[1])
        if parts == ['merged'] and method == 'PUT':
            return self.merged.save(body)
        if parts == ['control', 'instr'] and method == 'GET':
            return self.instr.view(self.project((query.get('pid') or [''])[0]), group=(query.get('group') or [''])[0])
        if parts == ['control', 'instr'] and method == 'PUT':
            return self.instr.change(self.project(str(body.get('pid') or '')), body)
        if parts == ['control', 'instr', 'status'] and method == 'GET':
            return self.instr.status(self.project((query.get('pid') or [''])[0]))
        if parts == ['control', 'instr', 'copied'] and method == 'POST':
            return self.instr.mark_copied(self.project(str(body.get('pid') or '')), body.get('group'), body.get('sig'))
        if parts == ['allow', 'check'] and method == 'GET':
            return ALLOW.check((query.get('path') or [''])[0], self.reg)
        if parts == ['allow', 'open'] and method == 'POST':
            open_folder(ALLOW.path)
            return {'opened': os.path.basename(ALLOW.path)}
        if parts == ['update'] and method == 'GET':
            return self.update.info()
        if parts == ['update', 'apply'] and method == 'POST':
            return self.update.apply(body.get('name'))
        if parts == ['update', 'switch'] and method == 'POST':
            return self.update.switch(body.get('version'))
        if parts == ['update', 'tidy'] and method == 'POST':
            return self.update.tidy()
        if parts == ['control', 'instructions'] and method == 'GET':
            return self.control.instructions((query.get('pid') or [''])[0])
        if parts == ['remote'] and method == 'GET':
            return self.remote.settings()
        if parts == ['remote'] and method == 'PUT':
            return self.remote.save(body)
        if parts == ['remote', 'tailscale'] and method == 'GET':
            return self.remote.tailscale()
        if parts == ['remote', 'tailscale'] and method == 'POST':
            return self.remote.tailscale_serve()
        if parts == ['remote', 'pending'] and method == 'GET':
            self.remote.seen((query.get('pid') or [''])[0])
            return {'answers': self.remote.pending()}
        if parts == ['remote', 'done'] and method == 'POST':
            return self.remote.done(str(body.get('id') or ''), bool(body.get('ok')), body.get('msg'))
        if parts == ['remote', 'live'] and method == 'PUT':
            return self.remote.live_put(body)
        if parts == ['remote', 'live'] and method == 'GET':
            return self.remote.live_get()
        if parts == ['remote', 'order'] and method == 'POST':
            return self.remote.answer(body)
        if parts == ['tick'] and method == 'GET':
            if not remote:
                self.remote.seen((query.get('pid') or [''])[0])
            out = {'pending': self.pending_all(), 'control_sig': self.control.sig, 'control_error': self.control.error,
                   'allow_sig': ALLOW.info(self.reg)['sig'],
                   'work_sig': self.work.sig()}
            pid = (query.get('pid') or [''])[0]
            if pid:
                try:
                    pr = self.project(pid)
                    out['requests_sig'] = pr.requests_sig()
                    out['depts_sig'] = pr.depts_sig()
                    out['depts_trusted'] = self.control.trusted_sig(pr)
                    out['seats_sig'] = pr.seats_read()['sig']
                    out['memos_sig'] = pr.memo_sig()
                    out['talk_sig'] = pr.talk_sig()
                    out['quick_sig'] = self.quick.sig(pr)
                    out['state_sig'] = pr.state_sig()
                    out['owner_sig'] = self.owner.sig(pr)
                    out['work'] = self.work.of(pid)
                except HubError:
                    pass
            if remote:
                out['pc'] = self.remote.pc_info()
                out['waiting'] = len(self.remote.pending())
            return out
        if parts == ['presets'] and method == 'GET':
            return self.presets()
        if parts == ['presets'] and method == 'POST':
            return self.preset_save(body.get('name'), body.get('data'))
        if parts == ['chars'] and method == 'GET':
            return self.chars()
        if parts == ['chars'] and method == 'POST':
            return self.char_save(body)
        if parts == ['chars', 'raw'] and method == 'GET':
            return self.char_raw((query.get('name') or [''])[0], (query.get('motion') or [''])[0])
        if parts == ['chars', 'icon'] and method == 'POST':
            return self.icon_save(body)
        if parts == ['chars', 'reveal'] and method == 'POST':
            return self.chars_reveal()
        if parts == ['projects'] and method == 'POST':
            rec = self.reg.add(body.get('path'), body.get('win'))
            label_error = ''
            if str(body.get('label') or '').strip():
                try:
                    self.reg.set_label(rec['id'], body.get('label'))
                except HubError as e:
                    label_error = e.msg
            out = self.open_project(rec['id'])
            if label_error:
                out['label_error'] = label_error
            return out
        if parts == ['projects', 'order'] and method == 'PUT':
            self.reg.arrange(body.get('items'))
            return self.hub_info()
        if len(parts) >= 2 and parts[0] == 'projects':
            pid, rest = parts[1], parts[2:]
            if not rest and method == 'DELETE':
                key = self.project(pid).mb_key()
                if not any(p['id'] != pid and Project(p, self.mailbox).mb_key() == key for p in self.reg.projects):
                    self.mailbox.stop(key)
                self.reg.remove(pid)
                return self.hub_info()
            if rest == ['label'] and method == 'PUT':
                self.reg.set_label(pid, body.get('label'))
                return self.hub_info()
            pr = self.project(pid)
            if rest == ['open'] and method == 'POST':
                return self.open_project(pid)
            if rest == ['peek'] and method == 'GET':
                return self.peek_project(pid)
            if rest == ['scan'] and method == 'GET':
                return pr.scan()
            if rest == ['roles'] and method == 'PUT':
                pr.set_roles(body.get('roles'))
                return pr.scan()
            if rest == ['requests'] and method == 'GET':
                return pr.requests()
            if rest == ['read'] and method == 'GET':
                return pr.read_file((query.get('path') or [''])[0])
            if rest == ['state'] and method == 'PUT':
                n, merged = pr.save_state(body)
                out = {'saved_at': now(), 'consist': self.consist.of(pr)}
                if n:
                    out['restored'] = n
                    out['log'] = merged
                return out
            if rest == ['consist'] and method == 'GET':
                return self.consist.of(pr)
            if rest == ['image'] and method == 'GET':
                return pr.image_read((query.get('path') or [''])[0])
            if rest == ['reveal-source'] and method == 'POST':
                return pr.reveal_source(body.get('source'))
            if rest == ['save'] and method == 'POST':
                return {'saved': pr.save_file(body.get('kind'), body.get('name'), body.get('text'))}
            if rest == ['exports'] and method == 'GET':
                return pr.exports()
            if rest == ['shots'] and method == 'POST':
                return pr.shot_save(body)
            if rest == ['shots'] and method == 'GET':
                return pr.shot_read((query.get('path') or [''])[0])
            if rest == ['depts'] and method == 'GET':
                return dict(pr.depts_read(), trusted=self.control.trusted_sig(pr))
            if rest == ['owner'] and method == 'GET':
                return self.owner.of(pr)
            if rest == ['owner'] and method == 'PUT':
                return self.owner.own_save(pr, body)
            if rest == ['seats'] and method == 'GET':
                return pr.seats_read()
            if rest == ['groups'] and method == 'PUT':
                return pr.groups_put(body)
            if rest == ['quick'] and method == 'GET':
                return self.quick.view_list(pr)
            if len(rest) == 2 and rest[0] == 'quick' and method == 'GET':
                d = self.quick.detail(pr, rest[1])
                if not d:
                    raise HubError(404, '그 번호의 간이 검사지를 찾지 못했습니다: ' + rest[1][:40])
                return d
            if rest == ['license'] and method == 'GET':
                return self.lic_info(pr)
            if rest == ['license'] and method == 'POST':
                return self.lic_act(pr, body)
            if rest == ['todo'] and method in ('GET', 'PUT'):
                out = pr.todo_read() if method == 'GET' else pr.todo_set(body)
                try:
                    num = self.instr.status(pr).get('num') or ''
                except HubError:
                    num = ''
                return dict(out, hello=pr.hello_read(), num=num)
            if rest == ['license', 'form'] and method == 'GET':
                return {'text': self.lic_form(pr), 'file': pr.data_name() + '\\' + NEWS_DIR + '\\' + LICENSE_FORM_MD}
            if rest == ['requests', 'paste'] and method == 'POST':
                return self.req_paste(pr, body)
            if rest == ['seats'] and method == 'PUT':
                return pr.seats_put(body)
            if rest == ['memos'] and method == 'GET':
                return self.control.memos(pr)
            if rest == ['memos'] and method == 'POST':
                return self.control.memo_new(pr, body)
            if len(rest) == 2 and rest[0] == 'memos' and method == 'GET':
                return self.control.memo_read(pr, rest[1])
            if len(rest) == 2 and rest[0] == 'memos' and method == 'PUT':
                self.control.memo_file(pr, rest[1])
                self.control.memo_status(rest[1], str(body.get('status') or ''), by='작가 (화면)')
                return self.control.memos(pr)
            if len(rest) == 3 and rest[0] == 'memos' and rest[2] == 'reveal' and method == 'POST':
                open_folder(self.control.memo_file(pr, rest[1])[1])
                return {'opened': True}
            if rest == ['talk'] and method == 'GET':
                return pr.talk_list()
            if len(rest) >= 2 and rest[0] == 'talk':
                sid, tail = rest[1], rest[2:]
                if not tail and method == 'GET':
                    return pr.talk_thread(sid, whole=(query.get('all') or [''])[0] == '1')
                if tail == ['draft'] and method == 'PUT':
                    return pr.talk_draft(sid, body)
                if tail == ['next'] and method == 'POST':
                    return pr.talk_next(sid)
                if tail == ['image'] and method == 'POST':
                    return pr.talk_image_add(sid, body)
                if tail == ['image'] and method == 'GET':
                    return pr.talk_image_read(sid, (query.get('name') or [''])[0])
                if tail == ['image'] and method == 'DELETE':
                    return pr.talk_image_remove(sid, (query.get('name') or [''])[0])
                if tail == ['seen'] and method == 'POST':
                    return pr.talk_seen(sid)
                if tail == ['reveal'] and method == 'POST':
                    return pr.talk_reveal(sid)
            if rest == ['depts'] and method == 'PUT':
                return pr.depts_write(body.get('text'))
            if rest == ['jev'] and method == 'GET':
                return pr.jev()
            if rest in (['jev', 'on'], ['jev', 'off']) and method == 'POST':
                r = pr.mailbox_set(rest[1] == 'on')
                self.reg.save()
                return r
            if rest == ['jev', 'scaffold'] and method == 'POST':
                return pr.jev_scaffold()
            if rest == ['reveal'] and method == 'POST':
                return pr.reveal(body.get('which'))
            if rest == ['mcp'] and method == 'GET':
                return self.mcp.info(pid)
            if len(rest) == 2 and rest[0] == 'mcp' and rest[1] in ('open', 'rotate', 'close') and method == 'POST':
                return self.mcp._set(pid, rest[1])
        raise HubError(404, '없는 주소입니다')


def make_handler(hub):
    class H(BaseHTTPRequestHandler):
        server_version = 'Gongbang/' + VERSION
        protocol_version = 'HTTP/1.1'

        def log_message(self, fmt, *args):
            pass

        def _send(self, code, payload, ctype='application/json; charset=utf-8'):
            data = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(data)

        def _handle(self, method):
            try:
                if self.headers.get('Host', '') not in hub.hosts:
                    raise HubError(403, '이 주소로는 받지 않습니다')
                u = urllib.parse.urlsplit(self.path)
                path = urllib.parse.unquote(u.path)
                if method == 'GET' and path in ('/', '/index.html', '/작가공방.html'):
                    return self._send(200, hub.page().encode('utf-8'), 'text/html; charset=utf-8')
                if method == 'GET' and path == '/favicon.ico':
                    return self._send(204, b'', 'image/x-icon')
                if method == 'GET' and path == '/ping':
                    return self._send(200, ('gongbang ' + VERSION).encode('ascii'), 'text/plain; charset=utf-8')
                if path.startswith('/mcp/'):
                    if method != 'POST':
                        raise HubError(405, 'MCP 창구는 POST 로만 받습니다')
                    if self.headers.get('Origin') is not None:
                        raise HubError(403, '다른 곳에서 온 요청은 받지 않습니다')
                    if not secrets.compare_digest(self.headers.get('X-Gongbang-Door', ''), hub.mcp.door):
                        raise HubError(403, 'MCP 문 열쇠가 맞지 않습니다 — 작가공방을 다시 켰다면 MCP 는 다음 부름에서 새 문을 읽습니다.')
                    n = int(self.headers.get('Content-Length') or 0)
                    if n > 8 * 1024 * 1024:
                        raise HubError(413, '너무 큰 요청입니다')
                    try:
                        body = json.loads(self.rfile.read(n).decode('utf-8')) if n else {}
                    except ValueError:
                        raise HubError(400, '읽을 수 없는 요청입니다')
                    if not isinstance(body, dict):
                        raise HubError(400, '읽을 수 없는 요청입니다')
                    return self._send(200, hub.mcp.call(path[len('/mcp/'):].strip('/'), body))
                if not path.startswith('/api/'):
                    raise HubError(404, '없는 주소입니다')
                origin = self.headers.get('Origin')
                if origin is not None and origin not in hub.origins:
                    raise HubError(403, '다른 곳에서 온 요청은 받지 않습니다')
                if not secrets.compare_digest(self.headers.get('X-Gongbang-Token', ''), hub.token):
                    raise HubError(403, '표가 맞지 않습니다. ' + LAUNCH_NAME + ' 로 다시 열어 주세요.')
                body = {}
                n = int(self.headers.get('Content-Length') or 0)
                if n > 64 * 1024 * 1024:
                    raise HubError(413, '너무 큰 요청입니다')
                if n:
                    try:
                        body = json.loads(self.rfile.read(n).decode('utf-8'))
                    except ValueError:
                        raise HubError(400, '읽을 수 없는 요청입니다')
                    if not isinstance(body, dict):
                        raise HubError(400, '읽을 수 없는 요청입니다')
                parts = [p for p in path[len('/api/'):].split('/') if p]
                out = hub.route(method, parts, body, urllib.parse.parse_qs(u.query))
                if isinstance(out, RawOut):
                    return self._send(200, out.data, out.ctype)
                return self._send(200, out)
            except HubError as e:
                return self._send(e.code, {'error': e.msg, 'kind': e.kind})
            except Exception as e:
                return self._send(500, {'error': scrub('관리 프로그램 안에서 문제가 생겼습니다: %s' % e)})

        def do_GET(self):
            self._handle('GET')

        def do_POST(self):
            self._handle('POST')

        def do_PUT(self):
            self._handle('PUT')

        def do_DELETE(self):
            self._handle('DELETE')
    return H


def remote_api_ok(method, parts):
    ""
    if not parts:
        return False
    if method == 'GET':
        if parts == ['remote', 'live']:
            return True
        if parts[0] == 'remote' or parts[0] == 'browse':
            return False
        if parts[0] in REMOTE_GET_OK:
            return len(parts) == 1 or (parts[0] == 'control' and parts[1:] == ['instructions'])
        if parts[0] == 'projects' and len(parts) >= 3:
            return parts[2] in REMOTE_GET_PROJ and (len(parts) == 3 or (parts[2] in ('memos', 'quick') and len(parts) == 4)
                                                    or (parts[2] == 'talk' and (len(parts) == 4 or (len(parts) == 5 and parts[4] == 'image'))))
        return False
    talk = parts[0] == 'projects' and len(parts) == 5 and parts[2] == 'talk'
    if method == 'PUT':
        return talk and parts[4] == 'draft'
    if method == 'DELETE':
        return talk and parts[4] == 'image'
    if method == 'POST':
        return (parts == ['remote', 'order'] or (parts[0] == 'projects' and len(parts) == 3 and parts[2] == 'shots')
                or (talk and parts[4] in ('next', 'image', 'seen'))
                or (parts[0] == 'projects' and len(parts) == 4 and parts[2:] == ['requests', 'paste']))
    return False


def make_remote_handler(hub):
    ""
    R = hub.remote
    csp = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self'; font-src 'self' data:; "
           "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")

    class RH(BaseHTTPRequestHandler):
        server_version = 'Gongbang-outside'
        protocol_version = 'HTTP/1.1'

        def log_message(self, fmt, *args):
            pass

        def _send(self, code, payload, ctype='application/json; charset=utf-8', cookie=None):
            data = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Content-Security-Policy', csp)
            if cookie:
                self.send_header('Set-Cookie', cookie)
            if code >= 400:
                self.send_header('Connection', 'close')
                self.close_connection = True
            self.end_headers()
            self.wfile.write(data)

        def _token(self):
            for part in (self.headers.get('Cookie') or '').split(';'):
                k, _, v = part.strip().partition('=')
                if k == REMOTE_COOKIE:
                    return v.strip()
            return ''

        def _cookie(self, tok, age):
            secure = '; Secure' if (self.headers.get('X-Forwarded-Proto') or '').lower() == 'https' else ''
            return '%s=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Strict%s' % (REMOTE_COOKIE, tok, age, secure)

        def _handle(self, method):
            try:
                if not R.on():
                    raise HubError(403, '바깥에서 답하기가 꺼져 있습니다. PC의 작가공방 「설정」에서 켭니다.', 'off')
                u = urllib.parse.urlsplit(self.path)
                path = urllib.parse.unquote(u.path)
                if method == 'GET' and path in ('/', '/index.html'):
                    return self._send(200, R.page(), 'text/html; charset=utf-8')
                if method == 'GET' and path in ('/app', '/app/', '/작가공방.html'):
                    return self._send(200, R.page_full(), 'text/html; charset=utf-8')
                if method == 'GET' and path == '/favicon.ico':
                    return self._send(204, b'', 'image/x-icon')
                if not path.startswith('/r/') and not path.startswith('/api/'):
                    raise HubError(404, '없는 주소입니다')
                if method != 'GET':
                    if self.headers.get('X-Gongbang-R') != '1':
                        raise HubError(403, '이 화면에서 온 요청만 받습니다')
                    origin = self.headers.get('Origin')
                    if origin and urllib.parse.urlsplit(origin).netloc != self.headers.get('Host', ''):
                        raise HubError(403, '다른 곳에서 온 요청은 받지 않습니다')
                body = {}
                n = int(self.headers.get('Content-Length') or 0)
                if n > 20 * 1024 * 1024:
                    raise HubError(413, '너무 큰 요청입니다')
                if n:
                    try:
                        body = json.loads(self.rfile.read(n).decode('utf-8'))
                    except ValueError:
                        raise HubError(400, '읽을 수 없는 요청입니다')
                    if not isinstance(body, dict):
                        raise HubError(400, '읽을 수 없는 요청입니다')
                if path == '/r/login' and method == 'POST':
                    tok = R.login(body.get('pin'))
                    return self._send(200, {'ok': True}, cookie=self._cookie(tok, REMOTE_DAYS * 86400))
                tok = self._token()
                if not R.check(tok):
                    raise HubError(401, '비밀번호를 넣어 들어와 주세요', 'login')
                query = urllib.parse.parse_qs(u.query)
                if path.startswith('/api/'):
                    parts = [p for p in path[len('/api/'):].split('/') if p]
                    if not remote_api_ok(method, parts):
                        raise HubError(403, 'PC 화면에서만 할 수 있습니다', 'pconly')
                    out = hub.route(method, parts, body, query, remote=True)
                    if isinstance(out, RawOut):
                        return self._send(200, out.data, out.ctype)
                    return self._send(200, out)
                if path == '/r/logout' and method == 'POST':
                    R.logout(tok)
                    return self._send(200, {'ok': True}, cookie=self._cookie('', 0))
                if path == '/r/items' and method == 'GET':
                    return self._send(200, R.items())
                if path == '/r/status' and method == 'GET':
                    return self._send(200, R.status())
                if path == '/r/answer' and method == 'POST':
                    return self._send(200, R.answer(body))
                if path == '/r/shot' and method == 'POST':
                    return self._send(200, R.shot(body))
                if path == '/r/shot' and method == 'GET':
                    out = R.shot_get(query)
                    return self._send(200, out.data, out.ctype)
                raise HubError(404, '없는 주소입니다')
            except HubError as e:
                return self._send(e.code, {'error': e.msg, 'kind': e.kind})
            except Exception as e:
                return self._send(500, {'error': scrub('관리 프로그램 안에서 문제가 생겼습니다: %s' % e)})

        def do_GET(self):
            self._handle('GET')

        def do_POST(self):
            self._handle('POST')

        def do_PUT(self):
            self._handle('PUT')

        def do_DELETE(self):
            self._handle('DELETE')
    return RH


class Server(ThreadingHTTPServer):
    allow_reuse_address = not IS_WIN
    daemon_threads = True


def hold():
    ""
    try:
        if sys.stdin and sys.stdin.isatty():
            input('Enter 를 누르면 닫힙니다. ')
    except (EOFError, OSError):
        pass


def main():
    ap = argparse.ArgumentParser(description='작가공방 관리 프로그램')
    ap.add_argument('--port', type=int, default=DEFAULT_PORT)
    ap.add_argument('--app', default=os.path.join(HERE, '작가공방.html'), help='내줄 화면 파일')
    ap.add_argument('--registry', default=os.path.join(HOME, '05_프로젝트 목록', 'projects.json'), help='프로젝트 목록 파일')
    ap.add_argument('--wait', type=int, default=0, help='포트가 빌 때까지 기다릴 초 (다시 켜기 — v2.7.7.01)')
    a = ap.parse_args()
    if not os.path.isfile(a.app):
        print('화면 파일이 없습니다:', a.app)
        hold()
        return 1
    hub = Hub(a.port, a.app, a.registry)
    httpd, t_end = None, time.time() + max(0, a.wait)
    while httpd is None:
        try:
            httpd = Server(('127.0.0.1', a.port), make_handler(hub))
        except OSError as e:
            if time.time() < t_end:
                time.sleep(0.5)
                continue
            break
    if httpd is None:
        e = '쓰는 중'
        print('포트 %d 를 열지 못했습니다 (이미 켜져 있을 수 있습니다): %s' % (a.port, e))
        hold()
        return 1
    hub.httpd = httpd
    if PROG_ROOT != HERE and not os.environ.get('GONGBANG_TEST_TOKEN'):
        try:
            write_atomic(UPD_NOW, VERSION)
            vs = hub.update.versions() if getattr(hub, 'update', None) else []
            if vs and vs[-1] == VERSION and os.path.isfile(UPD_PIN) and read_text(UPD_PIN).strip():
                write_atomic(UPD_PIN, '')
        except OSError:
            pass
    started = now()
    hub.run_mark = lambda on=True: mark_running(hub.reg.path, a.port, started, on)
    hub.run_mark(True)
    hub.mcp.door_write(a.port, started, True)
    if IS_WIN:
        try:
            import ctypes
            routine = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_uint)

            def on_close(_event):
                hub.mailbox.stop_all()
                hub.local.stop()
                hub.run_mark(False)
                hub.mcp.door_write(a.port, started, False)
                return False
            hub._close_handler = routine(on_close)
            ctypes.windll.kernel32.SetConsoleCtrlHandler(hub._close_handler, True)
        except Exception:
            pass
    print('작가공방 관리 프로그램 v%s — http://127.0.0.1:%d  (이 창을 닫으면 꺼집니다)' % (VERSION, a.port))
    hub.remote.apply()
    if hub.remote.httpd is not None:
        print('바깥에서 답하기: 켜짐 — 바깥 문 http://127.0.0.1:%d (Tailscale 사설망으로만 이어짐)' % REMOTE_PORT)
    elif hub.remote.error:
        print(hub.remote.error)
    sys.stdout.flush()
    try:
        ks = hub.sweep_keys()
        if ks['files']:
            print('기록 파일 %d곳에서 Jev 키를 가렸습니다 — 05_프로젝트 목록\\키 가림 기록.txt' % len(ks['files']))
    except Exception:
        pass
    threading.Thread(target=hub.local.autostart, daemon=True).start()
    threading.Thread(target=hub.start_mailboxes, daemon=True).start()
    threading.Thread(target=hub.control.loop, daemon=True).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    hub.mailbox.stop_all()
    hub.local.stop()
    hub.remote.stop()
    hub.run_mark(False)
    hub.mcp.door_write(a.port, started, False)
    httpd.server_close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
