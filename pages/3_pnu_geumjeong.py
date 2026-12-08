import platform
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


# 1. 페이지 기본 설정
st.set_page_config(
    page_title="부산대 금정회관 학생식당 식단 분석 및 식수 조회",
    page_icon="🍱",
    layout="wide"
)


# 2. 운영체제별 한글 폰트 자동 설정
def set_korean_font():
    system_name = platform.system()
    if system_name == "Windows":
        plt.rcParams["font.family"] = "Malgun Gothic"
    elif system_name == "Darwin":  # macOS
        plt.rcParams["font.family"] = "AppleGothic"
    else:  # Linux / Streamlit Cloud
        plt.rcParams["font.family"] = "NanumGothic"
    plt.rcParams["axes.unicode_minus"] = False


set_korean_font()


# 3. 식단 텍스트 자동 분석 함수
def analyze_menu_category(menu_str):
    if not isinstance(menu_str, str):
        return "기타"

    noodle_asian_keywords = [
        "가츠동", "돈코츠", "라멘", "짜계치", "꿔바로우",
        "탄탄면", "우동", "스파게티", "파스타", "짜장", "짬뽕면"
    ]
    rice_bowl_keywords = [
        "덮밥", "볶음밥", "비빔밥", "국수", "주먹밥", "카레", "오므라이스"
    ]
    soup_stew_keywords = [
        "국밥", "미역국", "시락국", "짬뽕국", "만두국",
        "김치찌개", "닭개장", "순두부", "된장찌개", "육개장", "설렁탕", "갈비탕"
    ]

    if any(kw in menu_str for kw in noodle_asian_keywords):
        return "면/중식/일식"
    elif any(kw in menu_str for kw in rice_bowl_keywords):
        return "덮밥/볶음밥/비빔밥"
    elif any(kw in menu_str for kw in soup_stew_keywords):
        return "국/찌개/탕류"
    else:
        return "기타 특식"


# 4. CSV 파일 로드 함수 (UTF-8 / CP949 자동 인코딩 처리)
@st.cache_data
def load_csv_data(uploaded_file):
    try:
        df = pd.read_csv(uploaded_file, encoding="utf-8")
    except UnicodeDecodeError:
        uploaded_file.seek(0)
        df = pd.read_csv(uploaded_file, encoding="cp949")
    return df


# --- UI 레이아웃 ---
st.title("🍱 금정회관 학생식당 식단 자동 분석 & 식수 현황")
st.markdown("CSV 파일을 업로드하면 **메뉴 구성을 자동으로 분석**하여 요일 및 식단 유형별 이용 학생 수를 막대그래프로 시각화합니다.")

# 사이드바: 파일 업로드 및 필터 컨트롤
with st.sidebar:
    st.header("📂 데이터 업로드")
    uploaded_file = st.file_uploader(
        "금정회관 식단 CSV 파일을 선택하세요",
        type=["csv"],
        help="필수 컬럼: 날짜, 요일, 메뉴, 식수인원"
    )

if uploaded_file is None:
    st.info("👈 왼쪽 사이드바에서 **CSV 파일 업로드** 버튼을 눌러 식단 데이터 파일을 올려주세요.")
    st.stop()

# 데이터 로드 및 유효성 검사
try:
    df = load_csv_data(uploaded_file)
except Exception as e:
    st.error(f"CSV 파일을 읽는 중 오류가 발생했습니다: {e}")
    st.stop()

required_cols = {"날짜", "요일", "메뉴", "식수인원"}
if not required_cols.issubset(set(df.columns)):
    st.error(f"CSV 파일에 필수 컬럼({', '.join(required_cols)})이 모두 포함되어 있어야 합니다.")
    st.stop()

# 식단 자동 분석 컬럼 추가
df["식단유형"] = df["메뉴"].apply(analyze_menu_category)

# 사이드바 필터 UI
with st.sidebar:
    st.divider()
    st.header("🔍 조회 조건 필터")

    day_order = ["월", "화", "수", "목", "금", "토", "일"]
    available_days = [d for d in day_order if d in df["요일"].unique()]
    selected_day = st.selectbox("요일 선택", ["전체"] + available_days)

    available_categories = sorted(df["식단유형"].unique().tolist())
    selected_cat = st.selectbox("식단 분석 유형", ["전체"] + available_categories)

    view_mode = st.radio(
        "그래프 보기 기준",
        ["일자/메뉴별 상세", "식단 유형별 평균 비교"]
    )

# 데이터 필터링
filtered_df = df.copy()
if selected_day != "전체":
    filtered_df = filtered_df[filtered_df["요일"] == selected_day]
if selected_cat != "전체":
    filtered_df = filtered_df[filtered_df["식단유형"] == selected_cat]

if filtered_df.empty:
    st.warning("선택하신 조건에 해당하는 식단 데이터가 없습니다. 왼쪽 필터 조건을 변경해 보세요.")
    st.stop()

# 상단 핵심 지표(KPI) 카드
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("조회된 식단 수", f"{len(filtered_df)}건")
with col2:
    st.metric("총 이용 학생 수", f"{int(filtered_df['식수인원'].sum()):,}명")
with col3:
    st.metric("평균 식수 인원", f"{filtered_df['식수인원'].mean():.1f}명")
with col4:
    max_row = filtered_df.loc[filtered_df["식수인원"].idxmax()]
    st.metric("최다 이용 기록", f"{int(max_row['식수인원'])}명", f"{max_row['날짜']}({max_row['요일']}) {max_row['식단유형']}")

st.divider()

# 막대그래프 시각화
color_map = {
    "면/중식/일식": "#f97316",
    "덮밥/볶음밥/비빔밥": "#10b981",
    "국/찌개/탕류": "#3b82f6",
    "기타 특식": "#8b5cf6"
}

fig, ax = plt.subplots(figsize=(11, 4.8), dpi=120)

if view_mode == "식단 유형별 평균 비교":
    grouped = filtered_df.groupby("식단유형")["식수인원"].mean().sort_values(ascending=False)
    x_labels = grouped.index.tolist()
    counts = grouped.values.tolist()
    colors = [color_map.get(cat, "#64748b") for cat in x_labels]

    bars = ax.bar(x_labels, counts, color=colors, width=0.45, edgecolor="#333333", linewidth=0.7)
    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"평균 {height:.1f}명",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center", va="bottom", fontsize=10.5, fontweight="bold"
        )
    ax.set_ylabel("평균 이용 학생 수 (명)", fontsize=11, fontweight="bold")
    ax.set_title(f"식단 분석 유형별 평균 식수 인원 [요일: {selected_day}]", fontsize=14, fontweight="bold", pad=16)
    plt.setp(ax.get_xticklabels(), rotation=0, ha="center", fontsize=11)

else:
    x_labels = [
        f"{row['날짜']}({row['요일']})\n[{row['식단유형']}]"
        for _, row in filtered_df.iterrows()
    ]
    counts = filtered_df["식수인원"].tolist()
    colors = [color_map.get(cat, "#64748b") for cat in filtered_df["식단유형"]]

    bars = ax.bar(x_labels, counts, color=colors, width=0.55, edgecolor="#333333", linewidth=0.6)
    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{int(height)}명",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center", va="bottom", fontsize=9, fontweight="bold"
        )
    ax.set_ylabel("이용 학생 수 (명)", fontsize=11, fontweight="bold")
    ax.set_title(
        f"식단 분석 기반 식수 현황 [요일: {selected_day} | 식단유형: {selected_cat}]",
        fontsize=13.5, fontweight="bold", pad=16
    )
    if len(x_labels) > 7:
        plt.setp(ax.get_xticklabels(), rotation=35, ha="right", fontsize=9)
    else:
        plt.setp(ax.get_xticklabels(), rotation=0, ha="center", fontsize=10)

ax.set_ylim(0, max(counts) * 1.18)
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()

st.pyplot(fig)

# 하단 상세 데이터 표
st.subheader("📋 세부 식단 및 분석 결과 내역")
display_cols = [c for c in ["날짜", "요일", "구분", "식단유형", "식수인원", "메뉴", "가격"] if c in filtered_df.columns]
st.dataframe(
    filtered_df[display_cols],
    use_container_width=True,
    hide_index=True
)