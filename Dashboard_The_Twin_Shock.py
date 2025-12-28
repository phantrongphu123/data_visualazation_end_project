import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# -----------------------------------------------------------------------------
# 1. CẤU HÌNH TRANG (PAGE CONFIG)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Dashboard: Cú Sốc Kép (The Twin Shock)",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Thêm CSS tùy chỉnh cho giao diện Dark Theme đẹp hơn
st.markdown("""
<style>
    /* Chỉnh màu nền cho các metric card */
    [data-testid="stMetricValue"] {
        font-size: 24px;
    }
    .css-1r6slb0 {
        background-color: #0e1117;
        border: 1px solid #30333F;
        padding: 20px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. XỬ LÝ DỮ LIỆU (DATA PREP)
# -----------------------------------------------------------------------------
@st.cache_data
def load_and_prep_data():
    # --- A. Load Files ---
    try:
        # Lưu ý: Hãy đổi tên file WB dưới đây nếu tên file thực tế của bạn khác
        wb_file = '97423cf5-a6f7-4692-bf44-0e4d0b4d0882_Data.csv'
        covid_file = 'owid-covid-data.csv'
        policy_file = 'OxCGRT_simplified_v1.csv'
        
        df_wb_raw = pd.read_csv(wb_file)
        df_covid = pd.read_csv(covid_file)
        df_policy = pd.read_csv(policy_file, low_memory=False)
    except FileNotFoundError as e:
        st.error(f"Lỗi: Không tìm thấy file dữ liệu. Chi tiết: {e}")
        return None, None, None

    # --- B. Process World Bank Data ---
    # 1. Melt từ Wide sang Long
    id_vars = ['Country Name', 'Country Code', 'Series Name', 'Series Code']
    # Lấy các cột năm (thường có dạng '2018 [YR2018]')
    value_vars = [c for c in df_wb_raw.columns if '[' in c]
    
    df_wb_melt = df_wb_raw.melt(id_vars=id_vars, value_vars=value_vars, var_name='Year_Raw', value_name='Value')
    
    # 2. Làm sạch cột Năm và Giá trị
    df_wb_melt['Year'] = df_wb_melt['Year_Raw'].apply(lambda x: int(x.split(' [')[0]))
    df_wb_melt['Value'] = pd.to_numeric(df_wb_melt['Value'], errors='coerce')
    
    # 3. Lọc chỉ số quan trọng
    # Mapping mã chỉ số sang tên dễ đọc
    indicators = {
        'NY.GDP.MKTP.KD.ZG': 'GDP Growth',
        'IS.AIR.PSGR': 'Air Passengers',
        'NE.CON.GOVT.ZS': 'Gov Expenditure',
        'SL.UEM.TOTL.NE.ZS': 'Unemployment', # Ưu tiên số liệu quốc gia
        'SL.UEM.TOTL.ZS': 'Unemployment',    # Fallback (ILO estimate)
        'FP.CPI.TOTL.ZG': 'Inflation'
    }
    
    df_wb_clean = df_wb_melt[df_wb_melt['Series Code'].isin(indicators.keys())].copy()
    df_wb_clean['Indicator'] = df_wb_clean['Series Code'].map(indicators)
    
    # 4. Pivot lại thành dạng Wide (Mỗi chỉ số là 1 cột) để dễ vẽ
    # Xử lý trùng lặp nếu có nhiều mã unemployment -> lấy mean
    df_wb_pivot = df_wb_clean.pivot_table(
        index=['Country Code', 'Country Name', 'Year'], 
        columns='Indicator', 
        values='Value',
        aggfunc='mean'
    ).reset_index()

    # --- C. Process COVID Data ---
    df_covid['date'] = pd.to_datetime(df_covid['date'])
    
    # --- D. Process Policy Data ---
    # OxCGRT Date format thường là YYYYMMDD
    df_policy['Date'] = pd.to_datetime(df_policy['Date'], format='%Y%m%d')

    return df_wb_pivot, df_covid, df_policy

# Gọi hàm load dữ liệu
df_wb, df_covid, df_policy = load_and_prep_data()

# -----------------------------------------------------------------------------
# 3. SIDEBAR & BỘ LỌC
# -----------------------------------------------------------------------------
if df_wb is not None:
    st.sidebar.title("Cấu Hình")
    st.sidebar.markdown("Chọn quốc gia để xem báo cáo chi tiết.")
    
    # Danh sách quốc gia có trong dữ liệu WB
    country_list = df_wb['Country Name'].unique()
    country_list.sort()
    
    # Mặc định chọn Vietnam hoặc US
    default_ix = list(country_list).index('Vietnam') if 'Vietnam' in country_list else 0
    selected_country = st.sidebar.selectbox("Quốc gia:", country_list, index=default_ix)
    
    # Lấy ISO Code tương ứng
    try:
        iso_code = df_wb[df_wb['Country Name'] == selected_country]['Country Code'].iloc[0]
    except:
        iso_code = 'VNM' # Fallback
        
    st.sidebar.markdown("---")
    st.sidebar.info(f"Đang hiển thị dữ liệu cho: **{selected_country} ({iso_code})**")

    # --- Lọc dữ liệu theo quốc gia ---
    wb_country = df_wb[df_wb['Country Code'] == iso_code].sort_values('Year')
    covid_country = df_covid[df_covid['iso_code'] == iso_code].sort_values('date')
    policy_country = df_policy[df_policy['CountryCode'] == iso_code].sort_values('Date')

    # -----------------------------------------------------------------------------
    # 4. GIAO DIỆN CHÍNH (LAYOUT)
    # -----------------------------------------------------------------------------
    st.title(f"PHÂN TÍCH CÚ SỐC KÉP: COVID-19 & KINH TẾ - XÃ HỘI CỦA TỪNG QUỐC GIA")
    st.subheader(f"Báo cáo phân tích giai đoạn 2020-2022: {selected_country}")
    st.markdown("---")

    # =============================================================================
    # TẦNG 1: HEADLINE KPIs
    # =============================================================================
    st.header("1️⃣ CÁC CON SỐ BIẾT NÓI (KEY METRICS)")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    # KPI 1: Đỉnh dịch
    peak_cases = covid_country[covid_country['date'].dt.year.between(2020, 2022)]['new_cases_smoothed'].max()
    kpi1.metric("Đỉnh Dịch (Ca/Ngày)", f"{peak_cases:,.0f}" if pd.notna(peak_cases) else "N/A")

    # KPI 2: Đỉnh Phong tỏa
    max_stringency = covid_country['stringency_index'].max()
    kpi2.metric("Đỉnh Phong Tỏa (0-100)", f"{max_stringency}/100" if pd.notna(max_stringency) else "N/A")

    # KPI 3: Đáy Tăng trưởng (2020 hoặc 2021)
    gdp_20_21 = wb_country[wb_country['Year'].isin([2020, 2021])]['GDP Growth']
    min_gdp = gdp_20_21.min() if not gdp_20_21.empty else None
    
    if min_gdp is not None:
        kpi3.metric("Đáy Tăng Trưởng (20-21)", f"{min_gdp:.2f}%", delta_color="inverse")
    else:
        kpi3.metric("Đáy Tăng Trưởng", "N/A")

    # KPI 4: Thiệt hại Hàng không (So sánh 2020 vs 2019)
    try:
        air_2019 = wb_country[wb_country['Year'] == 2019]['Air Passengers'].values[0]
        air_2020 = wb_country[wb_country['Year'] == 2020]['Air Passengers'].values[0]
        aviation_drop = ((air_2020 - air_2019) / air_2019) * 100
        kpi4.metric("Sụt Giảm Hàng Không", f"{aviation_drop:.1f}%", delta=f"{aviation_drop:.1f}%", delta_color="inverse")
    except:
        kpi4.metric("Sụt Giảm Hàng Không", "N/A")

    st.markdown("---")

    # =============================================================================
    # TẦNG 2: BỐI CẢNH THỜI GIAN (THE TIMELINE)
    # =============================================================================
    st.header("2️⃣ BỐI CẢNH THỜI GIAN: DỊCH BỆNH & LỆNH CẤM")
    
    # Chart 1: Diễn biến Kép (Dual-Axis)
    fig_dual = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Area chart cho số ca nhiễm
    fig_dual.add_trace(
        go.Scatter(x=covid_country['date'], y=covid_country['new_cases_smoothed'], 
                   name='Số ca nhiễm (Smoothed)', fill='tozeroy', 
                   line=dict(color='silver', width=1), opacity=0.6),
        secondary_y=False
    )
    # Line chart cho Stringency
    fig_dual.add_trace(
        go.Scatter(x=covid_country['date'], y=covid_country['stringency_index'], 
                   name='Độ khắt khe (Stringency)', 
                   line=dict(color='#ff4b4b', width=3)),
        secondary_y=True
    )
    
    fig_dual.update_layout(
        title="Mối tương quan: Bùng phát dịch vs Siết chặt phong tỏa",
        template="plotly_dark",
        height=450,
        hovermode="x unified",
        legend=dict(orientation="h", y=1.1)
    )
    fig_dual.update_yaxes(title_text="Số ca nhiễm mới", secondary_y=False)
    fig_dual.update_yaxes(title_text="Chỉ số khắt khe (0-100)", secondary_y=True)
    st.plotly_chart(fig_dual, use_container_width=True)
    st.caption("Biểu đồ thể hiện 'vũ điệu' giữa virus và chính sách: Khi dịch bùng lên, lệnh phong tỏa thường được siết chặt ngay sau đó.")

    # Chart 2: Policy Heatmap
    if not policy_country.empty:
        policy_cols = ['C1M_combined_numeric', 'C2M_combined_numeric', 'C3M_combined_numeric', 'C8EV_combined_numeric']
        policy_labels = ['Trường học', 'Công sở', 'Sự kiện', 'Di chuyển QT']
        
        # Kiểm tra cột tồn tại
        valid_cols = [c for c in policy_cols if c in policy_country.columns]
        if valid_cols:
            heatmap_data = policy_country.set_index('Date')[valid_cols].T
            
            fig_heat = px.imshow(
                heatmap_data, 
                y=policy_labels, 
                x=heatmap_data.columns,
                color_continuous_scale='Reds',
                title="Bản Đồ Nhiệt: Cường Độ Lệnh Cấm Theo Thời Gian"
            )
            fig_heat.update_layout(template="plotly_dark", height=300)
            st.plotly_chart(fig_heat, use_container_width=True)
            st.caption("Màu càng đậm thể hiện lệnh cấm càng nghiêm ngặt (Ví dụ: Đóng cửa hoàn toàn).")

    st.markdown("---")

    # =============================================================================
    # TẦNG 3 & 4: TÁC ĐỘNG KINH TẾ - XÃ HỘI (Chia 2 Cột Lớn)
    # =============================================================================
    col_left, col_right = st.columns(2)

    # -----------------------------------------------------------------------------
    # CỘT TRÁI: KINH TẾ (THE DAMAGE)
    # -----------------------------------------------------------------------------
    with col_left:
        st.header("3️⃣ TÁC ĐỘNG KINH TẾ")
        
        # Chart: GDP Growth
        wb_plot_data = wb_country[wb_country['Year'].between(2018, 2022)]
        avg_gdp_pre = wb_country[wb_country['Year'].between(2010, 2019)]['GDP Growth'].mean()
        
        fig_gdp = px.bar(wb_plot_data, x='Year', y='GDP Growth', 
                         color='GDP Growth', color_continuous_scale='RdYlGn',
                         text_auto='.2f',
                         title="Tăng Trưởng GDP (2018-2022)")
        
        if pd.notna(avg_gdp_pre):
            fig_gdp.add_hline(y=avg_gdp_pre, line_dash="dash", annotation_text=f"TB 2010-2019: {avg_gdp_pre:.1f}%")
            
        fig_gdp.update_layout(template="plotly_dark")
        st.plotly_chart(fig_gdp, use_container_width=True)
        st.caption("So sánh tăng trưởng thực tế với đường trung bình giai đoạn trước dịch (nét đứt).")

        # Chart: Aviation Collapse
        fig_air = px.area(wb_plot_data, x='Year', y='Air Passengers',
                          title="Sự Sụp Đổ Của Ngành Hàng Không",
                          color_discrete_sequence=['#636EFA'])
        fig_air.update_layout(template="plotly_dark")
        st.plotly_chart(fig_air, use_container_width=True)
        st.caption("Thể hiện cú rơi thẳng đứng của lượng hành khách vận chuyển trong năm 2020.")

        # Chart: Global Trade-off (Scatter)
        st.subheader("🌐 Góc Nhìn Toàn Cầu: Sự Đánh Đổi")
        
        # Chuẩn bị dữ liệu Global cho năm 2020
        @st.cache_data
        def get_global_tradeoff():
            # Gom nhóm COVID data 2020
            cov_20 = df_covid[df_covid['date'].dt.year == 2020].groupby('iso_code').agg({
                'stringency_index': 'mean',
                'total_cases_per_million': 'max',
                'continent': 'first'
            }).reset_index()
            
            # Lấy GDP 2020
            wb_20 = df_wb[df_wb['Year'] == 2020][['Country Code', 'GDP Growth']]
            
            # Merge
            merged = pd.merge(cov_20, wb_20, left_on='iso_code', right_on='Country Code')
            merged['total_cases_per_million'] = merged['total_cases_per_million'].fillna(0)
            return merged

        df_tradeoff = get_global_tradeoff()
        
        fig_scatter = px.scatter(
            df_tradeoff, 
            x='stringency_index', 
            y='GDP Growth',
            size='total_cases_per_million', 
            color='continent',
            hover_name='Country Code',
            title="Đánh Đổi: Chống Dịch vs Kinh Tế (2020)",
            labels={'stringency_index': 'Độ khắt khe TB (2020)', 'GDP Growth': 'Tăng trưởng GDP (%)'},
            size_max=40
        )
        fig_scatter.update_layout(template="plotly_dark")
        st.plotly_chart(fig_scatter, use_container_width=True)
        st.caption("Mỗi chấm là một quốc gia. Kích thước chấm thể hiện quy mô ca nhiễm. Có thể thấy xu hướng: Chống dịch càng gắt, GDP càng giảm sâu.")

    # -----------------------------------------------------------------------------
    # CỘT PHẢI: HỆ QUẢ & PHẢN ỨNG (RESPONSE)
    # -----------------------------------------------------------------------------
    with col_right:
        st.header("4️⃣ HỆ QUẢ & PHẢN ỨNG")
        
        # Chart: Unemployment & Inflation
        st.subheader("Sức Khỏe Nền Kinh Tế")
        
        ui_cols = ['Unemployment', 'Inflation']
        # Lọc các cột thực sự có trong dữ liệu
        avail_ui = [c for c in ui_cols if c in wb_country.columns]
        
        if avail_ui:
            df_ui = wb_country[wb_country['Year'].between(2018, 2022)].melt(
                id_vars='Year', value_vars=avail_ui, var_name='Chỉ số', value_name='Giá trị (%)'
            )
            
            # Xử lý nếu dữ liệu trống -> Fill bằng Global Average hoặc thông báo
            if df_ui['Giá trị (%)'].isna().all():
                st.warning("Dữ liệu Thất nghiệp/Lạm phát của quốc gia này bị thiếu.")
            else:
                fig_ui = px.bar(df_ui, x='Year', y='Giá trị (%)', color='Chỉ số', barmode='group',
                                title="Thất nghiệp & Lạm phát")
                fig_ui.update_layout(template="plotly_dark")
                st.plotly_chart(fig_ui, use_container_width=True)
        else:
            st.warning("Không có dữ liệu Thất nghiệp & Lạm phát.")

        # Chart: Fiscal Response (Bơm tiền)
        st.subheader("Phản Ứng Chính Phủ")
        if 'Gov Expenditure' in wb_country.columns:
            # Impute đơn giản nếu thiếu: Dùng ffill hoặc giữ nguyên (Plotly tự xử lý đứt đoạn)
            fig_fiscal = px.line(wb_country[wb_country['Year'].between(2018, 2022)], 
                                 x='Year', y='Gov Expenditure', markers=True,
                                 title="Chi Tiêu Chính Phủ (% GDP)")
            fig_fiscal.update_layout(template="plotly_dark")
            st.plotly_chart(fig_fiscal, use_container_width=True)
            st.caption("Xem liệu chính phủ có tăng chi tiêu đột biến để cứu trợ nền kinh tế?")
        
        # Chart: Support vs Outcome
        st.subheader("Hiệu Quả Gói Hỗ Trợ")
        # Tính chỉ số hỗ trợ trung bình năm
        if not policy_country.empty and 'Unemployment' in wb_country.columns:
            support_yr = policy_country.groupby(policy_country['Date'].dt.year)['EconomicSupportIndex'].mean().reset_index()
            support_yr.columns = ['Year', 'EconomicSupport']
            
            outcome_yr = wb_country[['Year', 'Unemployment']]
            
            # Merge
            combo = pd.merge(support_yr, outcome_yr, on='Year')
            
            if not combo.empty:
                fig_combo = make_subplots(specs=[[{"secondary_y": True}]])
                
                fig_combo.add_trace(
                    go.Bar(x=combo['Year'], y=combo['EconomicSupport'], 
                           name='Mức Hỗ Trợ Kinh Tế (Index)', marker_color='green', opacity=0.7),
                    secondary_y=False
                )
                
                fig_combo.add_trace(
                    go.Scatter(x=combo['Year'], y=combo['Unemployment'], 
                               name='Tỷ lệ thất nghiệp (%)', line=dict(color='orange', width=3)),
                    secondary_y=True
                )
                
                fig_combo.update_layout(
                    title="Tiền Hỗ Trợ vs Thất Nghiệp",
                    template="plotly_dark",
                    legend=dict(orientation="h", y=1.1)
                )
                fig_combo.update_yaxes(title_text="Economic Support Index", secondary_y=False)
                fig_combo.update_yaxes(title_text="Thất nghiệp (%)", secondary_y=True)
                
                st.plotly_chart(fig_combo, use_container_width=True)
                st.caption("So sánh nỗ lực hỗ trợ tài chính (Cột) với kết quả thất nghiệp (Đường).")
            else:
                st.info("Không đủ dữ liệu chung để so sánh.")
        else:
            st.info("Thiếu dữ liệu Policy hoặc Unemployment.")

else:
    st.error("Chưa load được dữ liệu. Vui lòng kiểm tra lại file CSV.")