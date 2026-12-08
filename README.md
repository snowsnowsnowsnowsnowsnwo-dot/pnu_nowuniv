# 팀프로젝트 멀티페이지 앱 템플릿

## 폴더 구조

```
team_project/
├── app.py                  ← 메인 페이지 + 왼쪽 메뉴 (팀장)
├── pages/
│   ├── 1_data_page.py      ← 팀원 템플릿 ① 데이터 분석 페이지
│   └── 2_quiz_page.py      ← 팀원 템플릿 ② 게임(퀴즈) + 기록 분석 페이지
├── data/
│   └── sample_practice.csv ← 연습용 예시 데이터 (실제 값이 아닙니다)
└── requirements.txt
```

## 실행 방법

1. PyCharm 터미널에서 `team_project` 폴더로 이동합니다.
2. `streamlit run app.py` 를 입력합니다.
3. 내 페이지만 확인할 때는 `streamlit run pages/1_data_page.py` 처럼 실행해도 됩니다.

> Streamlit 1.37 이상이 필요합니다. 버전이 낮으면 `pip install -U streamlit` 으로 올려 주세요.

## 팀원이 할 일

1. 두 템플릿 중 내 페이지에 맞는 것을 복사해서 이름을 바꿉니다. (영어와 숫자만, 예: `1_shelter.py`)
2. 내 데이터 파일을 `data` 폴더에 넣습니다.
3. 파일 안에서 ✏️ 표시가 있는 곳만 바꿉니다. 산지니에게 이 파일을 보여 주고 고쳐 달라고 해도 됩니다.
4. 완성한 `.py` 파일과 데이터 파일을 팀장에게 보냅니다.

## 팀장이 할 일

1. `app.py` 의 "✏️ 여기만 바꾸세요" 부분 글자를 우리 팀 내용으로 바꿉니다.
2. 팀원에게 받은 `.py` 파일은 `pages` 폴더에, 데이터 파일은 `data` 폴더에 넣습니다.
3. `app.py` 의 `PAGES` 목록에 팀원 페이지를 한 줄씩 추가합니다. 적은 순서대로 왼쪽 메뉴에 나옵니다.
4. 쓰지 않는 템플릿 파일과 `sample_practice.csv` 는 지웁니다.
5. `streamlit run app.py` 로 모든 페이지가 열리는지 확인합니다.

## 배포할 때 (선택)

- `requirements.txt`, `data` 폴더까지 모두 GitHub에 올려야 합니다.
- 퀴즈 기록(`quiz_log.csv`)은 배포된 앱이 다시 시작되면 지워질 수 있습니다. 발표 영상은 내 컴퓨터에서 실행한 화면으로 녹화하는 것이 안전합니다.
