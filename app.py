# =============================================================
#  [메인 페이지]  담당: 팀장
#  실행 방법:  streamlit run app.py
#
#  팀장은 아래 "✏️ 여기만 바꾸세요" 부분의 글자만 바꾸면 됩니다.
#  팀원 페이지를 합칠 때는 4) 페이지 목록에 한 줄씩 추가하세요.
#  코드는 고치지 않아도 됩니다.
# =============================================================
from pathlib import Path

import streamlit as st

# ✏️ 여기만 바꾸세요 ------------------------------------------

# 1) 앱 이름과 한 줄 소개
PROJECT_TITLE = "PNU NOW"
ONE_LINE = "PNU NOW는 캠퍼스 내 주요 시설(도서관, 순환버스 정류장, 학생식당)의 이용 및 대기 현황 데이터를 시각화하여, 학생들이 혼잡한 시간과 장소를 피해 효율적으로 캠퍼스 생활을 할 수 있도록 돕는 앱 입니다."

# 2) 목표 한 문장 (누가 / 무엇을 하려고 / 이 앱을 쓰나요?)
GOAL = "부산대 학생이 / 주요 시설 이용을 원활하게 할 수 있게 도와주려 / 이 앱을 씁니다."

# 3) 팀원 소개: (역할, 이름, 학과, 담당 페이지)
TEAM = [
    ("팀장", "박지완", "체육교육과", "메인 페이지"),
    ("팀원", "박동우", "일어일문학과", "📚 도서관 좌석 현황"),
    ("팀원", "이중수", "언어정보학과", "🚌 순환버스 대기 현황"),
    ("팀원", "조한영", "지리교육과", "🍱 학생식당 이용 학생 수"),
]

# 4) 페이지 목록: (파일 경로, 아이콘, 메뉴에 보일 이름, 이 페이지에서 할 수 있는 것)
#    팀원 페이지를 pages 폴더에 넣고 여기에 한 줄씩 추가하세요.
#    여기 적은 순서대로 왼쪽 메뉴에 나옵니다.
PAGES = [
    ("pages/1_pnu_seat.py", "📚", "도서관 좌석 현황", "도서관 및 열람실별 좌석 이용 현황 조회 기능 및 막대그래프 구현 합니다."),
    ("pages/2_pnu_bus.py", "🚌", "순환버스 대기 현황", "요일·승차 정류장별 시간대별 순환버스 대기 인원 막대그래프 구현 합니다."),
    ("pages/3_pnu_geumjeong.py", "🍱", "학생식당 이용 학생 수", "요일·식사 종류별 금정회관 학생 식당 이용 학생 수 막대그래프 구현 합니다."),
]

# 5) 데이터 출처 (데이터 이름과 어디서 받았는지)
DATA_SOURCES = [
    "도서관 좌석 현황 · 부산대학교 웹사이트 (2026년 11월 내려받음)",
    "순환버스 대기 현황 · 직접 관찰 & 조사 데이터",
    "학생식당 이용 현황 · 직접 관찰 & 조사 데이터",
]

# ------------------------------------------------------------


def show_header():
    st.title(PROJECT_TITLE)
    st.write(ONE_LINE)
    st.info(f"🎯 **목표**  \n{GOAL}")


def show_team():
    st.subheader("👥 팀원 소개")
    rows = [
        {"역할": role, "이름": name, "학과": major, "담당": page}
        for role, name, major, page in TEAM
    ]
    st.dataframe(rows, hide_index=True)


def show_pages():
    st.subheader("🗂️ 페이지 안내")
    st.caption("왼쪽 메뉴에서 페이지를 고르세요.")
    for _, icon, name, desc in PAGES:
        st.markdown(f"- {icon} **{name}**: {desc}")


def show_sources():
    st.subheader("📚 데이터 출처")
    for src in DATA_SOURCES:
        st.markdown(f"- {src}")


def home():
    show_header()
    show_team()
    show_pages()
    show_sources()


# ---------------- 여기부터는 바꾸지 마세요 ----------------
# 왼쪽 메뉴를 만들고, 고른 페이지를 보여 줍니다.
def main():
    st.set_page_config(page_title=PROJECT_TITLE, page_icon="🏠", layout="wide")
    here = Path(__file__).resolve().parent
    menu = [st.Page(home, title="메인", icon="🏠", default=True)]
    for path, icon, name, _ in PAGES:
        if (here / path).exists():
            menu.append(st.Page(path, title=name, icon=icon))
        else:
            st.sidebar.warning(f"파일이 없어요: {path}")
    st.navigation(menu).run()


main()
