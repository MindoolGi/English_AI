# English AI

검수된 문제로 영어를 연습하는 웹앱입니다. 문제는 AI로 미리 만들고 사람이 검수하며, 서비스는 AI를 호출하지 않습니다.

> **개발 중입니다.** 지금은 서버와 화면의 기반만 있습니다. 진행 상황은 [작업 목록](specs/tasks.md)에서 볼 수 있습니다.

## 구성

```
브라우저 ──127.0.0.1:8000── app (FastAPI + React 빌드)
             edge 네트워크     │
                               │ backend 네트워크 (외부 연결 없음)
                               └── db (PostgreSQL 18)
```

- 앱은 테이블을 바꿀 수 없는 전용 DB 계정으로 접속합니다. 구조 변경은 `migrate` 컨테이너가 따로 실행합니다.
- DB는 포트를 열지 않고 인터넷으로 나갈 수도 없습니다. [점검 스크립트](deploy/check-network.sh)로 확인합니다.
- 기술을 선택한 이유는 [ADR](specs/adr/README.md)에 있습니다.

## 실행

Ubuntu에 [Docker Engine](https://docs.docker.com/engine/install/ubuntu/)이 필요합니다. 개발 환경은 VMware의 Ubuntu Server이며, 설정 기준은 [서버 운영 스펙](specs/08-infra.md#개발용-가상머신-설정)에 있습니다.

```bash
cp .env.example .env      # 비밀번호 3개를 채웁니다: openssl rand -hex 24
docker compose up -d --build
```

앱은 서버 안의 `127.0.0.1:8000`에만 열립니다. 다른 PC에서는 SSH 터널을 연 채로 `http://localhost:8000`에 접속합니다.

```bash
ssh -L 8000:127.0.0.1:8000 <이용자>@<서버 IP>
```

종료는 `docker compose down`입니다. `-v`를 붙이면 **DB 데이터까지 삭제**됩니다.

DB 비밀번호는 처음 실행할 때 DB에 저장됩니다. 나중에 `.env`만 바꾸면 접속할 수 없습니다.

## 개발

[uv](https://docs.astral.sh/uv/)와 Node.js 26이 필요합니다.

```bash
# 서버: 단위 테스트는 DB 없이 실행됩니다
uv sync
uv run ruff check . && uv run mypy
uv run pytest tests/unit

# 통합 테스트: 비어 있는 테스트용 DB가 필요합니다 (이름은 _test로 끝나야 하며, 내용은 지워집니다)
docker run --rm -d --name english-test-db -p 127.0.0.1:5433:5432 \
  -e POSTGRES_DB=english_test -e POSTGRES_PASSWORD=test postgres:18.7
DB_HOST=127.0.0.1 DB_PORT=5433 DB_NAME=english_test DB_USER=postgres DB_PASSWORD=test uv run pytest

# 화면
cd web && npm ci
npm run dev               # http://localhost:5173, API는 8000번으로 전달
npm run lint && npm test
npm run e2e               # 실행 중인 localhost:8000을 검사
```

## 문서

[스펙](specs/README.md)을 먼저 고치고 코드를 고칩니다. 요구사항 ID(예: `COM-05`)로 스펙, 작업, 테스트를 연결합니다.
