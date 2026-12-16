import pandas as pd
import streamlit as st

st.set_page_config(page_title="제조 품질 현황 대시보드", layout="wide")
COLUMNS = ["inspection_date", "product_id", "result", "defect_type", "confidence"]


def make_sample_data():
    """재현 가능한 60건의 교육용 검사 데이터 생성."""
    rows = []
    defects = ["Scratch", "Crack", "Dent"]
    for i in range(60):
        ng = i % 5 == 1 or i % 11 == 3
        rows.append([
            pd.Timestamp("2026-10-01") + pd.Timedelta(days=i // 6),
            f"P{i % 6 + 1:03d}", "NG" if ng else "OK",
            defects[i % 3] if ng else "None", round(0.85 + (i % 15) / 100, 2),
        ])
    return pd.DataFrame(rows, columns=COLUMNS)


def validate_data(df):
    """필수 컬럼 및 값 검사. 잘못된 데이터는 조용히 삭제하지 않는다."""
    df.columns = df.columns.str.strip()
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("필수 컬럼 누락: " + ", ".join(missing))
    if df.empty:
        raise ValueError("검사 데이터가 없습니다.")
    df = df[COLUMNS].copy()
    df["inspection_date"] = pd.to_datetime(df["inspection_date"], errors="coerce")
    df["product_id"] = df["product_id"].astype("string").str.strip()
    df["result"] = df["result"].astype("string").str.strip().str.upper()
    df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")
    if df["inspection_date"].isna().any():
        raise ValueError("inspection_date에 잘못된 날짜가 있습니다.")
    if df["product_id"].isna().any() or df["product_id"].eq("").any():
        raise ValueError("product_id가 비어 있습니다.")
    if not df["result"].isin(["OK", "NG"]).all():
        raise ValueError("result는 OK 또는 NG여야 합니다.")
    if not df["confidence"].between(0, 1).all():
        raise ValueError("confidence는 0~1 사이의 숫자여야 합니다.")
    df["defect_type"] = df["defect_type"].fillna("").astype(str).str.strip()
    df.loc[df["result"].eq("OK"), "defect_type"] = "None"
    unknown = df["defect_type"].str.lower().isin(["", "none", "nan"])
    df.loc[df["result"].eq("NG") & unknown, "defect_type"] = "Unknown"
    return df


def read_csv(uploaded):
    try:
        return pd.read_csv(uploaded, encoding="utf-8-sig", dtype={"product_id": str})
    except UnicodeDecodeError:
        uploaded.seek(0)
        return pd.read_csv(uploaded, encoding="cp949", dtype={"product_id": str})


def calculate_kpi(df):
    total = len(df)
    ok = int(df["result"].eq("OK").sum())
    ng = int(df["result"].eq("NG").sum())
    return total, ok, ng, ng / total * 100 if total else 0.0


st.title("제조 품질 현황 대시보드")
st.caption("AI 비전검사 PoC 준비를 위한 품질 데이터 모니터링")
st.sidebar.header("데이터 및 필터")
uploaded = st.sidebar.file_uploader("CSV 업로드", type=["csv"])
try:
    data = validate_data(read_csv(uploaded) if uploaded is not None else make_sample_data())
except (ValueError, UnicodeError, pd.errors.ParserError) as e:
    st.error(f"CSV를 확인해 주세요: {e}")
    st.stop()

st.sidebar.caption("업로드 데이터" if uploaded is not None else "교육용 샘플 데이터 (60건)")
if uploaded is None:
    st.sidebar.download_button("샘플 CSV 다운로드", data.to_csv(index=False).encode("utf-8-sig"), "sample_data.csv", "text/csv")

# 데이터가 바뀌면 필터 선택도 초기화한다.
source_key = str(pd.util.hash_pandas_object(data, index=True).sum())
first = data["inspection_date"].min().date()
last = data["inspection_date"].max().date()
dates = st.sidebar.date_input("날짜 필터", value=(first, last), min_value=first, max_value=last, key="date_" + source_key)
products = st.sidebar.multiselect("제품 필터", sorted(data["product_id"].unique()), key="product_" + source_key, help="선택하지 않으면 전체 제품")
result = st.sidebar.selectbox("검사 결과 필터", ["전체", "OK", "NG"])
filtered = data.copy()
if len(dates) == 2:
    filtered = filtered[filtered["inspection_date"].dt.date.between(dates[0], dates[1])]
else:
    st.sidebar.info("종료 날짜를 선택하세요. 선택 완료 전에는 전체 기간을 표시합니다.")
if products:
    filtered = filtered[filtered["product_id"].isin(products)]
if result != "전체":
    filtered = filtered[filtered["result"].eq(result)]

# 모든 KPI와 차트, 최근 검사 표는 동일한 필터 결과를 사용한다.
total, ok, ng, rate = calculate_kpi(filtered)
a, b, c, d = st.columns(4)
a.metric("전체 검사", f"{total:,}건")
b.metric("정상 (OK)", f"{ok:,}건")
c.metric("불량 (NG)", f"{ng:,}건")
d.metric("불량률", f"{rate:.2f}%" if total else "—")
st.caption("KPI는 현재 필터 기준입니다. 불량률 = NG 건수 / 전체 검사 건수 × 100")

if filtered.empty:
    st.warning("필터 조건에 해당하는 검사 데이터가 없습니다.")
else:
    left, right = st.columns(2)
    with left:
        st.subheader("날짜별 검사 현황")
        daily = filtered.assign(불량=filtered["result"].eq("NG").astype(int))
        daily = daily.groupby(daily["inspection_date"].dt.normalize()).agg(전체검사=("result", "size"), 불량=("불량", "sum"))
        st.line_chart(daily)
    with right:
        st.subheader("불량 유형별 건수")
        counts = filtered.loc[filtered["result"].eq("NG"), "defect_type"].value_counts()
        if counts.empty:
            st.info("불량 데이터가 없습니다.")
        else:
            st.bar_chart(counts.rename("건수"))

with st.expander("원본 데이터 미리보기"):
    st.dataframe(data.head(20), hide_index=True)

st.subheader("최근 검사 결과 10건")
recent = filtered.sort_values("inspection_date", ascending=False, kind="stable").head(10).copy()
recent["inspection_date"] = recent["inspection_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
# OK/NG 색상 구분은 pandas Styler로 표현한다.
def result_color(value):
    return "color: #15803d; font-weight: bold" if value == "OK" else "color: #dc2626; font-weight: bold"

st.dataframe(recent.style.map(result_color, subset=["result"]).format({"confidence": "{:.2f}"}), hide_index=True, width="stretch")
