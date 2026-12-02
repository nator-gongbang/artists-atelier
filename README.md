# 작가공방 (Artist's Atelier)

여러 AI를 한 사무실에 두고, 그들이 올린 서류를 사람이 결재하는 윈도우 프로그램입니다.

> **처음 공개하는 판입니다.** 만든 사람은 날마다 이렇게 쓰고 있지만, 처음 쓰시는 분께는 어디가 어려운지 아직 모릅니다.
> 써 보시고 막힌 곳 · 좋았던 곳을 알려 주시면 다음 판에 반영하겠습니다. → [의견 남기는 법](#의견-보내-주세요)

**[받기 — 최신 판](../../releases/latest)** · 윈도우 10 · 11 (64비트)용

---

## 무엇인가요

작은 회사의 사무실이라고 생각하시면 됩니다. 일은 AI 팀원들이 하고, 팀원들이 「이렇게 해도 될까요?」 하고 올린 서류는 판정 모델(심사관)이 먼저 가려 주고, 마지막 결정은 사람이 합니다.

| 사무실에 빗대면 | 작가공방에서는 |
|---|---|
| 팀원 한 명 | 대화방 하나. Claude · GPT · 제미나이 · 그록 … 어느 회사의 AI든 됩니다 |
| 서류함 · 결재 | 팀원이 올린 「검증 요청」. 판정 모델이 승인 · 미승인을 먼저 가리고, 자신 없는 것만 사람의 책상으로 옵니다 |
| 사내 메신저 | 「전달함」 — 팀원끼리 주고받는 쪽지. 작가공방 폴더 안의 파일입니다 |
| 회사 규정 | 「판단의 기준」 — 부서마다 무엇을 보고 승인하는지 |
| 서류 분류 딱지 | 「꼬리표」 — 서류마다 무엇에 대한 결정인지 달아 두면, 같은 것을 다룬 앞의 결정을 선례로 먼저 꺼내 줍니다 |
| 이웃 회사와 거래 | 「이웃 프로젝트」 — 다른 프로젝트와 단추 한 번으로 이어, 쪽지와 파일을 주고받습니다 |
| 채점표 | 「간이 검사지」 — 결정이 아닌 O · X 채점은 서류함을 거치지 않고 판정 모델이 규칙대로 점수를 매깁니다. 돌린 팀원의 의도와 평가가 함께 남습니다 |

모든 것은 내 PC의 폴더 안에 파일로 남습니다. 인터넷에 올리지 않습니다 (판정 모델을 Jev로 고르면 판정 물음만 Jev로 갑니다).

## 다른 점 셋

1. **여러 회사의 AI가 한 사무실에서** — AI끼리 잇는 프로그램을 짝마다 따로 깔지 않습니다. 모든 팀원이 같은 폴더의 파일을 읽고 씁니다.
2. **명령어가 아니라 채팅과 단추로** — 검은 창에 코드를 치지 않습니다. 대화방에 한국어로 말하고, 화면의 단추를 누릅니다.
3. **왜 그렇게 정했는지가 남는다** — 질문 · 판정 근거 · AI의 판단 · 사람의 말까지 기록으로 남아, 다음 판정의 선례가 됩니다.

## 처음 켜기

1. [Releases](../../releases/latest)에서 `ArtistsAtelier-v….zip`을 받아 **바탕화면**에 풉니다. `_작가공방` 폴더 하나가 생깁니다.
2. `_작가공방` 안의 **작가공방.exe**를 두 번 누릅니다. 몇 초 뒤 브라우저에 작가공방 화면이 열립니다. 파이썬은 함께 들어 있어 따로 깔지 않습니다.
3. 처음 한 번, 파란 창 「Windows의 PC 보호」가 뜨면 「추가 정보」 → 「실행」을 누릅니다. 서명(인증서)을 사지 않은 개인 프로그램이라 나오는 창입니다.
4. 화면의 **처음 켜기 안내** 세 단계(부르는 말 → 판정 모델 고르기 → 첫 프로젝트 연결)를 따라갑니다.
5. 작가공방에는 **팀원도 부서도 들어 있지 않습니다** — 일에 맞게 직접 짓습니다. 거들 안내 친구 한 명만 샘플로 넣어 두었습니다. **`_작가공방/01_처음 시작 (담당 AI에게 보낼 글)/`** 폴더에 안내 친구 치우를 만드는 글과, 메인 방 · 팀원 방에 보낼 첫 글(지침 · 이용허가서 부탁 · 첫 한 줄 · 연결 확인 · MCP · 날마다 하는 말)이 차례대로 있습니다 — `00_처음 차례 — 먼저 읽기.md` 부터.

자세한 것은 함께 든 **`작가공방 사용 방법.html`** 한 장에 있습니다.

## 필요한 것

| 무엇 | 설명 |
|---|---|
| 윈도우 10 · 11 (64비트) | 파이썬은 배포판에 들어 있습니다 |
| 판정 모델 하나 | **님블** — 내 PC에서 도는 무료 모델 (Ollama 위 · 약 9.5GB · 그래픽 메모리 10GB쯤이면 빠름) 또는 **Jev** — 인터넷 판정 모델 (열쇠가 필요 · 판정마다 요금) |
| AI 팀원 | Claude 앱 · Antigravity처럼 PC 폴더를 읽고 쓰는 AI면 폴더를 직접 씁니다. 브라우저 대화창의 AI는 그 답을 화면의 「서류 붙여 넣기」로 옮깁니다 |

## 열쇠와 내 자료

- **Jev 열쇠는 작가공방 파일 어디에도 적히지 않습니다.** 윈도우 환경 변수(`TYPESAFE_API_KEY`)에만 두고, 작가공방은 거기서 읽어 Jev 로만 보냅니다. 배포판에도 이 저장소에도 열쇠는 없습니다 — 비워 둘 칸 자체가 없습니다.
- MCP 열쇠 · 프로젝트 목록 · 서류 · 의견은 내 PC 의 `_작가공방` 안에만 생깁니다. 이 저장소의 [.gitignore](.gitignore)는 배포 묶음 말고는 아무것도 깃에 올라가지 않게 막습니다.

## 의견 보내 주세요

- 작가공방 화면 「설정 → 의견 남기기」에서 글과 화면 그림을 적고 「의견 파일 만들기」를 누르면 `_작가공방\09_피드백\보낼 의견\`에 zip 하나가 생깁니다.
- 그 zip을 이 저장소의 **[Issues](../../issues) → New issue**에 붙여 주세요 (또는 배포판을 받은 곳으로 보내 주세요).
- 「이 PC의 정보도 함께 적기」를 고르면 작가공방 판 · 윈도우 판 · 고른 판정 모델 · 프로젝트 수 · 화면 크기만 적힙니다. 프로젝트 이름 · 폴더 · 서류 · 열쇠는 들어가지 않습니다.

지금은 **의견(이슈)만 받고, 코드 기여(풀 리퀘스트)는 받지 않습니다.** 다음 판을 한 사람이 정리해 가기 위해서입니다. 고치고 싶은 곳이 있으면 이슈로 알려 주세요.

## 이 저장소에 든 것

| 자리 | 무엇 |
|---|---|
| `_작가공방/00_프로그램/v…/` | 관리 프로그램(`gongbang_server.py`)과 화면(`작가공방.html` — 한 파일로 묶은 것) |
| `_작가공방/10_MCP/` | AI 앱에 작가공방을 잇는 MCP 프로그램 |
| `_작가공방/08_인수인계문서/` | AI 팀원이 읽는 쓰는 법 (검증 요청 · 전달 · 부서) |
| `_작가공방/06_부서 묶음/` | 내가 남긴 부서 묶음이 쌓이는 곳 (처음에는 안내 한 장) |
| `_작가공방/01_처음 시작 (담당 AI에게 보낼 글)/` | 처음 차례 · 안내 친구 치우(들어 있는 팀원은 이 샘플 하나) · 메인 방 첫 연동 메시지 · 팀원 방 첫 한 줄 · MCP 잇기 · 날마다 하는 말 |
| `_작가공방/작가공방 사용 방법.html` | 사용 방법 안내 한 장 |

켜는 문 `작가공방.exe`와 함께 넣는 파이썬은 [Releases](../../releases/latest)의 zip에만 들어 있습니다.

## 사용 허가

- 작가공방의 프로그램과 문서는 **MIT 허가**입니다 — [LICENSE](LICENSE).
- 배포판 zip의 `00_프로그램/python`(함께 넣은 파이썬 3.12.16 · conda-forge)은 각자의 허가를 따릅니다. 허가 글이 그 폴더의 `LICENSE_PYTHON.txt` · `_라이선스/`에 있습니다.
- 「작가공방」 · 「Artist's Atelier」라는 이름과 아이콘은 MIT 허가에 들지 않습니다.

## 만든 곳

**네이터 공방** — 「네이터가 거들고, 작가가 짓습니다」

- 블로그: https://cowork-lab.blogspot.com
- 유튜브: https://www.youtube.com/@Nator-Gongbang

---

### English (short)

**Artist's Atelier** is a Windows app that puts several AI assistants (Claude, GPT, Gemini, Grok …) in one "office": they file review requests as files in a shared folder, a judge model (local *Nimble* via Ollama, or the *Jev* API) screens them by department rules, and the human makes the final call. Every question, judgment and decision is kept as a record that becomes precedent for the next one. Everything stays in local folders.

Download the zip from [Releases](../../releases/latest), unzip it to the Desktop, and run `작가공방.exe` (Python is bundled). No teammates or departments are bundled — you build your own; one sample guide assistant ("치우") explains the app and helps you set them up. The first messages to send to each AI room are in `_작가공방/01_처음 시작 (담당 AI에게 보낼 글)/`. The UI is in Korean. Feedback is welcome via [Issues](../../issues); code contributions are not accepted for now. MIT licensed — see [LICENSE](LICENSE).
