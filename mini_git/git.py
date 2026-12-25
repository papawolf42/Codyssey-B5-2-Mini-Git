"""MiniGit 클래스 정의 모듈"""

from datetime import datetime


class MiniGit:
    def __init__(self):
        self.user = None
        self.email = None
        self.commits: dict[str, Commit] = {}
        self.branches = {}
        self.head = None
        self.branch = "main"# default is main
        self.count = 0
        self.ready = False

    def commit(self, message):
        if self.ready is False:
            raise ValueError("Repository not initialized. Run INIT <user_name> first.")

        if message.strip() == "":
            raise ValueError("Invalid args: commit message cannot be empty")

        parents = [self.head] if self.head is not None else []

        commit = Commit(message, parents, self.user, self.email, self.count)
        self.count += 1
        self.commits[commit.hash] = commit
        self.head = commit.hash
        self.branches[self.branch] = commit.hash

    def init(self, user_name):
        """사용자를 설정하고 준비 상태를 켠다."""
        if user_name.strip() == "":
            raise ValueError("Invalid args: user name cannot be empty")

        self.user = user_name
        self.ready = True

class Commit:
    def __init__(self, message, parents, author, email, count):
        self.message = message
        self.author = author
        self.email = email
        self.timestamp = datetime.now()
        self.parents: list[str] | None = parents
        self.hash: str = self._cat_file(count)

    def _cat_file(self, count):
        """커밋용 해시를 생성한다."""
        email = self.email if self.email is not None else ""
        return self._fnv1a_32("\n".join([
            str(count),
            self.message,
            *self.parents,
            f"{self.author} <{email}> {self.timestamp}"
        ]))

    @staticmethod
    def _fnv1a_32(key):
        """문자열 key를 UTF-8 바이트로 변환해 32비트 FNV-1a 해시 정수를 반환한다."""
        _FNV_OFFSET_BASIS = 2166136261
        _FNV_PRIME = 16777619
        _MASK_32 = 0xFFFFFFFF

        h = _FNV_OFFSET_BASIS
        for byte in key.encode("utf-8"):
            h ^= byte
            h = (h * _FNV_PRIME) & _MASK_32
        return f"{h:08x}"
