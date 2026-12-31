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

## 설계 결정

- **저장:** 커밋은 `{hash: Commit}`, 브랜치는 `{이름: 마지막 커밋 hash}`로 저장합니다.
- **HEAD:** 현재 커밋의 hash입니다. `INIT` 직후에는 커밋이 없어 비어 있고, 커밋하면 현재 브랜치와 함께 새 커밋으로 이동합니다.
- **hash:** 메시지, 부모, 작성자, 시각으로 만든 SHA-256입니다. 겹치면 다시 만듭니다. 시각 때문에 실행할 때마다 달라지므로, 테스트는 값 대신 형식을 확인합니다. 카운터를 쓰면 매번 같고, 난수는 시드를 고정해야 같아집니다.
- **DAG:** 이미 있는 커밋만 부모가 되므로 순환이 없습니다. 부모 hash로 자식 hash를 만들기 때문에, 과거 커밋을 바꾸면 그 뒤의 hash가 맞지 않게 됩니다. 순환이 있으면 부모를 먼저 출력할 순서를 정할 수 없습니다.
- **탐색 방향:** `LOG`는 자식, `ANCESTORS`는 부모, `PATH`는 양쪽입니다.
- **`PATH`:** 최단 경로가 여러 개면 hash 사전순으로 가장 작은 경로를 고릅니다.
- **`MERGE`:** 합칠 커밋이 있으면 항상 부모가 둘인 커밋을 만듭니다.
- **정렬:** 병합 정렬을 직접 구현했습니다. 값이 같으면 먼저 만든 커밋이 먼저 나옵니다.
- **역색인:** 커밋할 때 단어별, 작성자별 목록에 추가하고, 검색할 때 그 목록만 봅니다. 모든 커밋을 훑으면 커밋이 늘수록 느려지지만, 딕셔너리에서 목록을 찾는 시간은 평균 O(1)로 일정합니다.

## 시간복잡도

`V`는 커밋 수, `E`는 커밋과 부모의 연결 수입니다.

| 기능 | 방법 | 시간 |
|---|---|---|
| 전체 hash로 커밋 조회 | 딕셔너리 | 평균 O(1) |
| 입력한 hash로 커밋 찾기 | 글자별로 나눈 중첩 딕셔너리 | 입력한 글자 수에 비례 |
| `LOG` | 위상 정렬(Kahn) | O(V + E) |
| `LOG --sort-by` | 병합 정렬 | 평균·최악 O(V log V), 추가 공간 O(V) |
| `PATH` | 너비 우선 탐색(BFS) | O(V + E) |
| `ANCESTORS` | 너비 우선 탐색(BFS) | O(V + E) |
| `SEARCH` | 역색인 | 검색어마다 들어 있는 커밋 수의 합에 비례, 최악 O(검색어 수 × V) |

### 커밋이 많아지면

- `LOG`, `PATH`, `ANCESTORS`는 실행할 때마다 그래프를 새로 만듭니다. 커밋을 1천 개에서 1만 개로 늘려 재 보니 시간도 10배 넘게 걸렸습니다.
- 부모와 자식 목록을 커밋할 때 함께 저장해 두면 그래프를 다시 만들지 않아도 됩니다.
- `SEARCH`는 역색인 덕분에 찾은 커밋 수가 같으면 거의 그대로입니다.
