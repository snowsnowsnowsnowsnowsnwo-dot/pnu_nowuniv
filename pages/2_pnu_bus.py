from pathlib import Path
import pandas as pd
import streamlit as st
import altair as alt

st.title('🚌 부산대 순환버스 혼잡도 분석')
st.caption('담당: 이중수 | 정류장별·시간대별 대기 혼잡도')
levels = ['매우 낮음', '낮음', '보통', '약간 높음', '높음', '매우 높음']
colors = ['#6599C8','#49A39A','#82A85D','#D5AE36','#E67E22','#C0392B']
df = pd.read_csv(Path(__file__).resolve().parent.parent / 'data' / 'shuttle.csv', dtype={'시간':str})
st.info('평소 이용 경험을 참고한 정성적 혼잡도입니다. 실시간 정보나 정확한 대기 인원은 아닙니다.')
if df['자료구분'].ne('관찰').any():
    st.warning('현재 데이터는 가상 예시이며 실제 조사 결과가 아닙니다.')
df['등급'] = df['혼잡도'].map({v:i+1 for i,v in enumerate(levels)})
stops = df['정류장'].unique().tolist()
summary = []
for stop in stops:
    s = df[(df['정류장']==stop)&df['등급'].notna()].sort_values('시간')
    if s.empty:
        summary.append([stop,'미조사','미조사','미조사']); continue
    overall = levels[int(s['등급'].median()+0.5)-1]
    peak = s['등급'].max()
    summary.append([stop,overall,levels[int(peak)-1],', '.join(s.loc[s['등급']>=4,'시간']) if peak>=4 else '뚜렷한 혼잡 없음'])
st.subheader('전체 정류장 혼잡도 현황')
st.dataframe(pd.DataFrame(summary,columns=['정류장','종합 혼잡도','최고 혼잡도','주요 혼잡 시간대']),hide_index=True,use_container_width=True)
st.caption('종합 혼잡도는 시간대별 등급의 중앙값을 반올림한 값입니다. 혼잡도가 약간 높음 이상인 모든 시간만 주요 혼잡 시간대로 표시합니다.')
st.subheader('정류장별 상세 분석')
stop = st.selectbox('승차 정류장 선택',stops)
s = df[(df['정류장']==stop)&df['등급'].notna()].sort_values('시간')
if s.empty:
    st.info('조사 자료가 없습니다.')
else:
    row = next(r for r in summary if r[0]==stop)
    a,b=st.columns(2)
    a.metric('종합 혼잡도',row[1]); b.metric('최고 혼잡도',row[2])
    st.write('주요 혼잡 시간대: '+row[3])
    chart=alt.Chart(s).mark_bar(cornerRadiusTopLeft=4,cornerRadiusTopRight=4).encode(x=alt.X('시간:O',sort=s['시간'].tolist(),title='시간대'),y=alt.Y('등급:Q',title='혼잡도',scale=alt.Scale(domain=[0,6.5]),axis=alt.Axis(values=[1,2,3,4,5,6],labelExpr="['','매우 낮음','낮음','보통','약간 높음','높음','매우 높음'][datum.value]")),color=alt.Color('혼잡도:N',scale=alt.Scale(domain=levels,range=colors),legend=None),tooltip=['시간','혼잡도'])
    st.altair_chart(chart,use_container_width=True)
st.caption('혼잡도는 승차 대기 줄에 대한 정성적 등급이며 차량 내부 혼잡도나 하차 인원을 나타내지 않습니다. 미조사 시간은 예측하지 않습니다.')
