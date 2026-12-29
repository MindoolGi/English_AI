# English AI 스펙

다섯 영역(회화, 쓰기, 단어, 문법, 독해)을 연습하는 영어 학습 웹앱이다. 문제는 개발자가 Gemini API로 미리 만들고 검수한다. **앱과 서버는 AI를 호출하지 않는다.** 서버는 리눅스에서 Docker로 직접 운영한다.

## 문서

| 문서 | 내용 | 상태 |
|---|---|---|
| [00-common.md](00-common.md) | 목표, 가정, 구조, 저장 방식, 공통 규칙 | 승인 |
| [01-conversation.md](01-conversation.md) | 회화: 상황에 알맞은 답 고르기 | 초안 |
| [02-writing.md](02-writing.md) | 쓰기: 문장 배열, 빈칸, 영작 | 초안 |
| [03-vocabulary.md](03-vocabulary.md) | 단어: 학습과 간격 반복 | 초안 |
| [04-grammar.md](04-grammar.md) | 문법: 설명과 약점 문제 | 초안 |
| [05-reading.md](05-reading.md) | 독해: 지문과 문제 | 초안 |
| [06-content-pipeline.md](06-content-pipeline.md) | 문제 생성, 검사, 검수, 빌드 | 초안 |
| [07-account.md](07-account.md) | 회원가입, 로그인, 내 정보 | 승인 |
| [08-infra.md](08-infra.md) | Docker, 리눅스 서버, 배포, 백업 | 승인 |
| [09-engineering.md](09-engineering.md) | 개발 절차, 테스트, CI/CD, 보안, 성능, 문서화 | 승인 |
| [adr/](adr/README.md) | 주요 기술 선택과 이유 | 승인 |
| [tasks.md](tasks.md) | 구현 순서와 진행 상황 | 초안 |

상태: `초안` → `승인` → `구현 완료`

## 개발 규칙

1. 스펙이 `승인` 상태가 된 기능만 구현한다.
2. 요구사항마다 ID가 있다(예: `CONV-03`). 테스트 이름이나 주석에 이 ID를 적는다.
3. 동작을 바꾸려면 스펙을 먼저 고치고 코드를 고친다.
4. 모든 요구사항을 테스트나 수동 확인으로 검증하고 [완료 조건](09-engineering.md#2-완료-조건)을 만족해야 `구현 완료`가 된다.
5. 스펙에 없는 기능은 만들지 않는다. 필요하면 스펙에 먼저 추가한다.
