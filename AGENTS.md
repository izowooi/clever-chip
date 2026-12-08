# AGENTS.md — clever-chip (Layer 2)

상위 지침은 `../AGENTS.md`(L1, `/Users/izowooi/git/AGENTS.md`)를 따른다. 하위 폴더에 `AGENTS.md`가 있으면 그 지침을 우선한다.

`clever-chip`은 Claude 커스텀 커맨드, 스킬 등 AI 도구를 만드는 **공개 모노레포**다(`https://github.com/izowooi/clever-chip.git`, `main`에서 작업). 공개 저장소이므로 개인 경로·계정·내부 주소·비밀값이 커밋에 들어가지 않게 한다.

## 구조

| 폴더 | 무엇 |
|---|---|
| `claude-commands/` | Claude 커스텀 커맨드 (`*.md`) |
| `claude-agents/` | Claude 서브에이전트 정의 (`agents-md-*`) |
| `claude-schedule/` | Claude 예약 작업 프롬프트 |
| `skills/` | Claude 스킬. 폴더는 원본, `*.skill`은 배포용 묶음 |
| `Agents/` | `AGENTS.md`·`REPOS.md` 계층 문서의 예시 |
| `coding-guide/` | 바이브 코딩 가이드 문서 |
| `devports/` | 로컬 개발 서버 포트 목록 CLI (Python, macOS) |
| `slack-commands/vote/` | Slack 투표 봇 (Firebase Functions). 지침은 그 폴더의 `CLAUDE.md` |

## 규칙

- 이 저장소의 커맨드·스킬·에이전트는 원본이고, 실제로 쓰이는 사본은 `~/.claude/` 아래에 따로 설치돼 있다. 한쪽만 고치면 서로 달라지므로 고칠 때 어느 쪽이 대상인지 확인한다.
- 스킬을 고치면 대응하는 `*.skill` 묶음도 다시 만든다.
- 폴더를 추가하면 위 표와 `~/git/PROJECTS.md`를 함께 고친다.
