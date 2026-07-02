import streamlit as st
import pandas as pd

# 設定網頁標題與佈局（手機優化設定）
st.set_page_config(
    page_title="勞退新舊制「提前結存移轉」決策模擬器",
    page_icon="📱",
    layout="centered"
)

# 自訂網頁內文字體加大
st.markdown("""
    <style>
    html, body, [data-testid="stWidgetLabel"] {
        font-size: 18px !important;
        font-weight: bold !important;
    }
    .stNumberInput input {
        font-size: 18px !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📱 勞退新舊制決策模擬器")
st.subheader("(手機/網頁優化版)")

# ================= 核心計算邏輯 =================
def calculate_old_system_units(years):
    if years <= 15:
        return years * 2
    else:
        units = 30 + (years - 15)
        return min(units, 45)

def check_old_retirement_eligibility(age, years):
    if years >= 25: return True
    if years >= 15 and age >= 55: return True
    if years >= 10 and age >= 60: return True
    return False

# ================= 介面輸入區 =================
st.header("1. 基本資訊與模擬參數")

# 手機並排顯示基本資訊
col_age, col_years = st.columns(2)
with col_age:
    age = st.number_input("目前年齡：", min_value=15, max_value=100, value=45, step=1)
with col_years:
    years = st.number_input("目前舊制年資 (年)：", min_value=0.0, max_value=50.0, value=30.0, step=0.5)

# 近六個月薪資輸入
with st.expander("💰 點擊輸入：近六個月薪資紀錄 (核薪基數/本薪)", expanded=True):
    salaries = []
    for i in range(1, 7, 2):
        c1, c2 = st.columns(2)
        with c1:
            s1 = st.number_input(f"第 {i} 個月薪資：", min_value=0, max_value=500000, value=60000, step=1000)
            salaries.append(s1)
        with c2:
            s2 = st.number_input(f"第 {i+1} 個月薪資：", min_value=0, max_value=500000, value=60000, step=1000)
            salaries.append(s2)

avg_salary = sum(salaries) / 6

# 進階參數
col_growth, col_return = st.columns(2)
with col_growth:
    growth_rate = st.number_input("預估未來薪資年增率 (%)：", min_value=0.0, max_value=20.0, value=2.0, step=0.1) / 100
with col_return:
    fund_return_rate = st.number_input("預估新制基金年收益率 (%)：", min_value=0.0, max_value=20.0, value=7.64, step=0.1) / 100

# ================= 計算數據 =================
current_units = calculate_old_system_units(years)
current_old_payout = avg_salary * current_units
is_eligible = check_old_retirement_eligibility(age, years)

st.divider() # 🎯 這裡已修正為正確的 Streamlit 分隔線語法
st.header("2. 當前結清現況摘要")

# 使用美觀的數據卡片
c_sal, c_uni, c_pay, c_eli = st.columns(4)
c_sal.metric("平均薪資", f"{avg_salary:,.0f} 元")
c_uni.metric("累積基數", f"{current_units:.1f} 個")
c_pay.metric("目前可領總額", f"{current_old_payout:,.0f} 元")
c_eli.metric("舊制退休資格", "符合" if is_eligible else "不符合")

# ================= 模擬未來 10 年 =================
st.header("3. 未來 10 年效益對比動態表")

best_year = -1
transfer_now_grown = current_old_payout
data_list = []

for y in range(1, 11):
    future_years = years + y
    future_units = calculate_old_system_units(future_years)
    future_salary = avg_salary * ((1 + growth_rate) ** y)
    future_old_payout = future_salary * future_units
    
    transfer_now_grown = transfer_now_grown * (1 + fund_return_rate)

    if transfer_now_grown > future_old_payout:
        status_text = "轉新制 📈"
        if best_year == -1:
            best_year = y
    else:
        status_text = "留舊制 💼"

    data_list.append({
        "年份": f"第 {y} 年",
        "預估年資": f"{future_years:.1f} 年",
        "舊制基數": f"{future_units:.1f} 個",
        "方案A：留在舊制總額": f"{future_old_payout:,.0f} 元",
        "方案B：立馬轉新制(複利)": f"{transfer_now_grown:,.0f} 元",
        "決策指標": status_text
    })

df = pd.DataFrame(data_list)

# 自訂表格顏色樣式
def style_decision_table(val):
    if val == "轉新制 📈":
        return 'background-color: #1b5e20; color: white; font-weight: bold; text-align: center;'
    elif val == "留舊制 💼":
        return 'background-color: #e65100; color: white; font-weight: bold; text-align: center;'
    return ''

# 渲染網頁表格
st.dataframe(
    df.style.map(style_decision_table, subset=['決策指標']),
    use_container_width=True,
    hide_index=True
)

# ================= 系統終極建議 (純黑底白字高對比) =================
st.header("4. 系統分析與終極建議")

advise_str = ""
if current_units >= 45:
    advise_str += "💡 【關鍵指標分析】：您的舊制基數已經達到「45個最終上限」！\n"
    advise_str += "留在舊制，您的退休總額未來只能仰賴公司每年微幅的調薪（通常約2%~3%）。\n"
    advise_str += f"如果此時與雇主協商結存轉入新制專戶，這筆大額資金將改以勞退基金約 {fund_return_rate*100:.2f}% 的高效率進行複利增值。\n\n"
    if age < 60:
        advise_str += f"👉 終極建議：【高度推薦轉換】。雖然法規限制資金會被鎖定到 60 歲（仍有 {60-age} 年），但長期來看複利增值效果遠超越死守舊制。請先向公司人資詢問辦理意願。"
    else:
        advise_str += "👉 終極建議：【立刻啟動轉換】。您已年滿 60 歲，完全沒有新制專戶資金鎖定的問題，結算轉新制專戶去滾利息絕對穩賺不賠！"
elif best_year == 1:
    advise_str += "👉 終極建議：【現在就是轉換黃金期】！\n根據模擬結果，新制基金的複利滾存速度從第一年開始，就已經完全超越了您待在舊制依靠年資和調薪所帶來的增長。若老闆同意，現在切換最具效益。"
elif best_year > 1:
    advise_str += f"👉 終極建議：【黃金轉換點預估在第 {best_year} 年】。\n"
    advise_str += f"在前 {best_year-1} 年內，因為您的舊制基數尚在快速成長期（每年增發1~2個基數），待在舊制的強迫增值效益較大。\n"
    advise_str += f"但在第 {best_year} 年之後，大數法則的複利威力將會翻盤。建議在此黃金交叉點前後再向雇主提出結清移轉申請。"
else:
    advise_str += "👉 終極建議：【目前建議維持舊制】。\n您的舊制基數目前仍處於高度成長階段（每年+2個基數，成長幅度極大），新制專戶的利息目前追不上舊制增值速度，建議繼續累積舊制年資。"

if age < 60 and current_units < 45:
    advise_str += f"\n\n⚠️ 財務流動性提醒：請注意，只要錢移入新制個人專戶，無論是否離職，依法一律卡死至 60 歲才能提領。這期間若有急用資金需求，請務必審慎考量。"

# 把換行替換好存成新變數
html_ready_advise = advise_str.replace('\n', '<br>')

# 渲染純黑底高對比建議區
st.markdown(f"""
    <div style="background-color: #000000; color: #ffffff; padding: 20px; border-radius: 8px; line-height: 1.6; font-size: 18px; font-weight: bold; border: 2px solid #444444;">
        {html_ready_advise}
    </div>
""", unsafe_allow_html=True)