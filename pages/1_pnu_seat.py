"""부산대학교 도서관 좌석현황 — 저장된 CSV 기반 (실시간 API 요청 없음)."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

HOME_URL = "https://lib.pusan.ac.kr/"
CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "seats.csv"
LIBRARIES = ["새벽벌도서관", "중앙도서관", "미리내열람실", "의생명과학도서관", "나노생명과학도서관"]

class SeatDataError(RuntimeError):
    pass

@dataclass(frozen=True)
class SeatRoom:
    room_id: int
    name: str
    floor: str
    total: int
    occupied: int
    available: int
    unavailable: int
    chargeable: bool
    message: str

    @property
    def label(self) -> str:
        return f"{self.floor}층 · {self.name}" if self.floor else self.name

@dataclass(frozen=True)
class SeatSnapshot:
    library: str
    rooms: tuple[SeatRoom, ...]
    fetched_at: datetime


def load_snapshot(library: str) -> SeatSnapshot:
    """열람실 행만 읽습니다. 도서관 합계/전체 합계 행은 중복 집계하지 않습니다."""
    try:
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
            rows = [row for row in csv.DictReader(file)
                    if row["구분"] == "열람실" and row["도서관"] == library]
        if not rows:
            raise SeatDataError("선택한 도서관의 열람실 데이터가 없습니다.")
        rooms = []
        for idx, row in enumerate(rows, 1):
            counts = [int(row[key]) for key in ("전체 좌석", "사용 중", "잔여 좌석", "사용 불가")]
            if min(counts) < 0 or counts[0] != counts[1] + counts[2]:
                raise SeatDataError(f"{row['열람실']}: 좌석 수가 일치하지 않습니다.")
            rooms.append(SeatRoom(idx, row["열람실"], row["층"], *counts,
                                  row["배정 상태"] == "배정 가능", row["안내"]))
        fetched_at = max(datetime.fromisoformat(row["조회 시각(KST)"]) for row in rows)
        return SeatSnapshot(library, tuple(rooms), fetched_at)
    except (OSError, UnicodeError, csv.Error, KeyError, ValueError, TypeError) as exc:
        raise SeatDataError(f"app.py와 같은 폴더의 seats.csv를 확인하세요. ({exc})") from exc


# 기존 Streamlit 화면 (단독 실행 및 팀 프로젝트 페이지 공용)
import streamlit as st
import altair as alt
import pandas as pd


st.set_page_config(page_title="PNU 좌석현황 | CSV 기준", page_icon="📚", layout="wide")
st.markdown("""
<style>
.block-container {max-width:1180px; padding-top:2.4rem; padding-bottom:3rem;}
h1 {letter-spacing:-0.045em;}
div[data-testid="stMetric"] {background:white; border:1px solid #dce5f1;
    border-radius:14px; padding:18px 20px;}
div[data-testid="stMetricValue"] {color:#1167b1;}
</style>
""", unsafe_allow_html=True)

st.caption("2026.12.08 수집본 · 부산대학교 공식 도서관 데이터 (CSV)")
st.title("부산대 도서관 좌석현황")
st.write("도서관과 열람실을 선택하고, 수집 시점의 잔여 좌석을 확인하세요.")

with st.sidebar:
    st.header("조회 설정")
    library = st.selectbox("도서관 선택", list(LIBRARIES), key="library")
    st.link_button("부산대 도서관 홈페이지", HOME_URL, width="stretch")
    st.caption("저장된 CSV 기준이며 실시간 조회가 아닙니다. 좌석 배정은 공식 홈페이지 또는 PNUL 앱에서 진행하세요.")


def dashboard():
    st.subheader(library)
    try:
        snapshot = load_snapshot(library)
    except SeatDataError as error:
        st.error(f"CSV 좌석 데이터 읽기 실패 · {error}")
        return

    st.caption(f"수집 시각 {snapshot.fetched_at:%Y.%m.%d %H:%M:%S} (한국시간) · 부산대학교 공식 공개 데이터 저장본")
    if not snapshot.rooms:
        st.info("선택한 도서관에서 공개한 열람실 좌석 정보가 없습니다.")
        return

    labels = {room.room_id: room.label for room in snapshot.rooms}
    options = [0, *labels]
    widget_key = f"room_{library}"
    # 갱신 중 열람실이 삭제되어도 오래된 선택값이 남지 않게 합니다.
    if widget_key in st.session_state and st.session_state[widget_key] not in options:
        st.session_state[widget_key] = 0
    selected_room = st.selectbox(
        "열람실 선택", options,
        format_func=lambda value: "전체 열람실" if value == 0 else labels[value],
        key=widget_key,
    )
    rooms = [room for room in snapshot.rooms if selected_room == 0 or room.room_id == selected_room]
    total = sum(room.total for room in rooms)
    occupied = sum(room.occupied for room in rooms)
    available = sum(room.available for room in rooms)
    unavailable = sum(room.unavailable for room in rooms)
    ratio = occupied / total * 100 if total else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("전체 좌석", f"{total:,}석")
    c2.metric("사용 중", f"{occupied:,}석")
    c3.metric("잔여 좌석", f"{available:,}석")
    c4.metric("이용률", f"{ratio:.1f}%" if total else "—")

    closed = [room for room in rooms if not room.chargeable]
    if closed:
        st.warning("배정 제한 열람실이 포함되어 있습니다. 수집 당시 잔여 좌석이 있어도 배정되지 않았을 수 있습니다.")
        for room in closed:
            st.caption(f"{room.label}: {room.message or '수집 당시 배정 불가로 표시되었습니다.'}")
    st.caption(f"사용 불가 좌석 {unavailable:,}석은 별도 항목입니다. 전체·사용 중·잔여 좌석은 저장된 공식 데이터 값을 그대로 사용합니다.")

    # 차트 1개: 열람실별 사용 중/잔여 좌석을 누적 가로 막대로 비교합니다.
    st.subheader("열람실별 좌석 비교")
    chart_rows = []
    for room in rooms:
        for state, count, order in [("사용 중", room.occupied, 0), ("잔여 좌석", room.available, 1)]:
            chart_rows.append({
                "열람실": room.label, "좌석 상태": state, "좌석 수": count,
                "순서": order, "전체 좌석": room.total,
                "배정 상태": "배정 가능" if room.chargeable else "배정 제한",
            })
    chart = (
        alt.Chart(pd.DataFrame(chart_rows)).mark_bar(size=23, cornerRadiusEnd=3)
        .encode(
            x=alt.X("좌석 수:Q", stack="zero", title="좌석 수 (석)", axis=alt.Axis(tickMinStep=1)),
            y=alt.Y("열람실:N", title=None, sort=[room.label for room in rooms],
                    axis=alt.Axis(labelLimit=240)),
            color=alt.Color("좌석 상태:N", title=None,
                            scale=alt.Scale(domain=["사용 중", "잔여 좌석"], range=["#2364AD", "#38BFA3"]),
                            legend=alt.Legend(orient="top")),
            order=alt.Order("순서:Q", sort="ascending"),
            tooltip=["열람실:N", "좌석 상태:N", alt.Tooltip("좌석 수:Q", format=",d"),
                     alt.Tooltip("전체 좌석:Q", format=",d"), "배정 상태:N"],
        )
        .properties(height=max(150, 36 * len(rooms)))
        .configure_view(strokeWidth=0)
        .configure_axis(labelFont="sans-serif", titleFont="sans-serif", labelFontSize=12)
    )
    st.altair_chart(chart, width="stretch")

    with st.expander("정확한 좌석 수 보기"):
        table = pd.DataFrame([{
            "열람실": room.label, "전체 좌석": room.total, "사용 중": room.occupied,
            "잔여 좌석": room.available, "사용 불가": room.unavailable,
            "배정 상태": "배정 가능" if room.chargeable else "배정 제한",
        } for room in rooms])
        st.dataframe(table, hide_index=True, width="stretch")

    st.caption("2026년 12월 8일에 수집한 고정 데이터입니다. 현재 실제 좌석 현황과 다를 수 있습니다.")
    st.markdown(f"[공식 홈페이지]({HOME_URL})")


dashboard()
