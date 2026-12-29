# 기술 선택 기록 (ADR)

중요한 기술 선택의 배경과 이유를 남긴다. 결정이 바뀌면 기존 문서를 지우지 않고 상태를 `대체됨`으로 바꾼 뒤 새 문서를 쓴다.

| 번호 | 결정 | 상태 |
|---|---|---|
| [0001](0001-pregenerate-questions.md) | 문제를 미리 생성하고 검수한다 | 승인 |
| [0002](0002-self-hosted-postgresql.md) | Supabase 대신 리눅스에서 PostgreSQL을 직접 운영한다 | 승인 |
| [0003](0003-server-sessions.md) | JWT 대신 서버 세션으로 로그인한다 | 승인 |
| [0004](0004-questions-as-json.md) | 문제은행을 DB가 아닌 JSON 파일로 관리한다 | 승인 |
| [0005](0005-react-spa.md) | 화면을 React와 TypeScript로 만들고 FastAPI에서 제공한다 | 승인 |

상태: `제안` → `승인` → `대체됨`

## 형식

배경, 결정, 검토한 대안, 결과(장점과 감수할 점), 다시 검토할 조건
