# 02. 쓰기

공통 규칙: [00-common.md](00-common.md)

## 목적

문장 배열과 빈칸 채우기로 문장 구조를 익히고, 직접 영작한 뒤 모범답안과 비교한다.

자유 작문을 AI가 채점하거나 첨삭하는 기능은 제공하지 않는다.

## 문제 유형

| 유형 | 방법 | 채점 |
|---|---|---|
| `arrange` | 한국어 뜻을 보고 단어를 순서대로 배열 | 자동 |
| `blank` | 한국어 뜻을 보고 빈칸에 단어 입력 | 자동 |
| `translation` | 한국어 문장을 영어로 직접 쓰기 | 모범답안과 비교해 스스로 평가 |

## 요구사항

- **WRIT-01** 유형을 고르면 한 번에 5문제를 낸다. [출제 순서](00-common.md#9-출제-순서)를 따른다.
- **WRIT-02** 배열 문제는 누르기만으로 단어를 넣고 뺄 수 있다.
- **WRIT-03** 배열과 빈칸 문제는 `accepted_answers`에 있는 답 중 하나와 같으면 정답이다.
- **WRIT-04** 채점할 때 대소문자, 앞뒤와 연속된 공백, 문장 끝의 `.`, `!`, `?` 차이는 무시한다. `’`와 `'`는 같게 본다. 철자는 정확해야 한다.
- **WRIT-05** 채점한 뒤 정답과 한국어 해설을 보여준다.
- **WRIT-06** 영작 문제는 1~300자를 입력해야 모범답안을 볼 수 있다.
- **WRIT-07** 영작 문제는 모범답안 2~3개와 확인할 점 2~3개를 보여준다. "모범답안과 달라도 맞을 수 있어요"라고 안내한다.
- **WRIT-08** 영작 결과는 이용자가 `잘 썼어요`, `조금 달라요`, `다시 볼래요` 중에서 고른다. 이 값은 `self_ratings`에 저장하며 정답률에는 넣지 않는다.
- **WRIT-09** 영작 문제에서는 마지막 평가가 `다시 볼래요`인 문제를 SEL-02의 "마지막에 틀린 문제"로 다룬다.

## 문제 형식 (`content`)

```json
{
  "kind": "arrange",
  "category": "tense",
  "prompt_ko": "나는 어제 친구를 만났다.",
  "tokens": ["I", "met", "my", "friend", "yesterday"],
  "accepted_answers": ["I met my friend yesterday.", "Yesterday I met my friend."],
  "explanation_ko": "yesterday는 문장 끝이나 앞에 올 수 있습니다."
}
```

```json
{
  "kind": "blank",
  "category": "preposition",
  "prompt_ko": "그녀는 월요일에 일한다.",
  "sentence_en": "She works ___ Monday.",
  "accepted_answers": ["on"],
  "explanation_ko": "요일 앞에는 on을 씁니다."
}
```

```json
{
  "kind": "translation",
  "category": "modal",
  "prompt_ko": "창문을 열어도 될까요?",
  "model_answers": ["Can I open the window?", "May I open the window?"],
  "checkpoints_ko": ["허락을 구하는 조동사를 썼나요?", "window 앞에 the를 붙였나요?"]
}
```

`category`는 [문법 분류](00-common.md#10-문법-분류)를 쓴다.

## 인수 테스트

| 조건 | 기대 결과 |
|---|---|
| 배열: `Yesterday I met my friend` | 정답 |
| 빈칸: ` On ` | 정답 |
| 빈칸: `in` | 오답, 해설 표시 |
| 영작을 비워 두고 답안 보기 | 볼 수 없음 |
| 영작 후 `다시 볼래요` 선택 | 정답률은 그대로이고, 복습 순위에 포함 |
