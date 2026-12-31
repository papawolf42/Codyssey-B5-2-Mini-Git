# Mini Git

Git의 핵심 구조인 커밋 그래프, 브랜치, 검색을 직접 구현한 CLI 프로그램입니다.
파일 내용은 추적하지 않고 커밋 정보만 다루며, 프로그램을 끄면 기록도 사라집니다.

## 실행

Python 3.10 이상이 필요하고, 따로 설치할 라이브러리는 없습니다. 프로젝트 폴더에서 실행합니다.

```bash
python main.py
```

Windows에서 `python`이 실행되지 않으면 이 문서의 명령에서 `python` 대신 `py`를 사용하세요.
`mini-git>` 프롬프트에 명령을 입력하고, `exit`나 `quit`로 끝냅니다.

## 명령어

| 명령 | 하는 일 |
|---|---|
| `INIT <user_name>` | `main` 브랜치와 현재 사용자 설정 |
| `COMMIT <message>` | 새 커밋 생성 |
| `BRANCH <branch_name>` | 새 브랜치 생성 (첫 커밋 이후) |
| `SWITCH <branch_name>` | 브랜치 전환 |
| `MERGE <branch_name>` | 현재 브랜치에 다른 브랜치 병합 |
| `LOG` | 부모가 먼저 나오게 모든 커밋 출력 |
| `LOG --sort-by=date\|author` | 날짜순 또는 작성자순 출력 |
| `PATH <commit1> <commit2>` | 최단 경로 출력, 없으면 `No path` |
| `ANCESTORS <commit_hash>` | 모든 조상 출력, 없으면 `No ancestors` |
| `SEARCH <keyword>` | 메시지의 단어로 검색 |
| `SEARCH --author=<name>` | 작성자로 검색 |

- 명령어는 대소문자를 구분하지 않습니다.
- 공백이 있는 값은 큰따옴표로 감쌉니다.
- hash는 앞부분만 입력해도 됩니다.
- `INIT`을 다시 실행하면 사용자만 바뀝니다.
- 검색은 공백으로 나눈 단어 전체가 같아야 찾습니다.

## 사용 예

두 브랜치에 커밋을 나눠 만듭니다.

```text
init "Bob"
commit "Initial"
branch feature
switch feature
commit "Login"
commit "Fix login"
switch main
init "Alice"
commit "Payment"
```

커밋은 이렇게 이어집니다. hash는 실행할 때마다 다릅니다.

```text
b40602 ─┬─ 424ed6 ── a8eefd   feature
        └─ bb4184             main
```

```text
mini-git> path a8eefd bb4184
Path: a8eefd -> 424ed6 -> b40602 -> bb4184

mini-git> ancestors a8eefd
- 424ed6: Login
- b40602: Initial

mini-git> search login
Found 2 commit(s):

- 424ed6: Login
- a8eefd: Fix login
```

로그는 정렬 기준에 따라 순서가 달라집니다.

| 명령 | 출력 순서 |
|---|---|
| `log` | Initial → Login → Payment → Fix login |
| `log --sort-by=date` | Initial → Login → Fix login → Payment |
| `log --sort-by=author` | Payment(Alice) → Initial(Bob) → Login(Bob) → Fix login(Bob) |

## 파일 구조

```text
B5-2/
├── main.py            # 실행 시작점
└── mini_git/
    ├── main.py        # 입력과 출력 반복
    ├── parser.py      # 입력을 단어로 나누기
    ├── commands.py    # 명령 연결과 인자 검사
    ├── git.py         # 커밋, 브랜치, 사용자 관리
    ├── graph.py       # 위상 정렬, 최단 경로, 조상 탐색
    ├── sort.py        # 병합 정렬
    ├── index.py       # 역색인 검색
    ├── hash.py        # 짧은 hash 표시와 찾기
    └── decorator.py   # 오류 메시지 출력
```
