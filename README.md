# 🚨 The Twin Shock: Health & Economy Dashboard (2020-2022)

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red)
![Plotly](https://img.shields.io/badge/Plotly-Express-green)

> **Đồ án môn học: Tương tác dữ liệu & Trực quan hóa** > **Chủ đề:** Phân tích sự đánh đổi giữa Y tế (Chống dịch) và Kinh tế (Tăng trưởng) trong giai đoạn đại dịch COVID-19.

## 📖 Giới thiệu
Dự án này xây dựng một **Interactive Dashboard** nhằm kể lại câu chuyện về "Cú sốc kép" mà các quốc gia phải gánh chịu. Dashboard cho phép người dùng chọn một quốc gia bất kỳ để phân tích mối tương quan giữa lệnh phong tỏa (Lockdown) và sự sụt giảm GDP, cũng như sự phục hồi thông qua các gói hỗ trợ của chính phủ.

## 🌟 Tính năng nổi bật
- **Data Storytelling tự động:** Tự động sinh ra đoạn văn nhận xét, tóm tắt tình hình kinh tế - y tế dựa trên dữ liệu thực tế của quốc gia được chọn.
- **Giao diện Dark Mode chuyên nghiệp:** Thiết kế tối ưu cho việc báo cáo và trình chiếu.
- **Phân tích đa chiều:**
  - **Timeline:** So sánh biểu đồ 2 trục (Dual-Axis) giữa số ca nhiễm và độ khắt khe của lệnh cấm.
  - **Heatmap:** Chi tiết cường độ đóng cửa trường học, công sở, biên giới.
  - **Trade-off Scatter Plot:** Biểu đồ phân tán toàn cầu thể hiện sự đánh đổi giữa Y tế và Kinh tế.
  - **Policy Response:** Đánh giá hiệu quả của các gói "bơm tiền" hỗ trợ thất nghiệp.

## 📂 Cấu trúc dự án
📦 data_visualazation_end_project 
┣ 📜 Dashboard_The_Twin_Shock.py # Source code chính của Dashboard 
┣ 📜 requirements.txt # Danh sách thư viện cần thiết 
┣ 📜 README.md # Tài liệu hướng dẫn 
┣ 💾 97423cf5..._Data.csv # Dữ liệu Kinh tế (World Bank) 
┣ 💾 owid-covid-data.csv # Dữ liệu Y tế (Our World in Data) 
┗ 💾 OxCGRT_simplified_v1.csv # Dữ liệu Chính sách (Oxford)

## 🚀 Hướng dẫn cài đặt & Chạy

### Bước 1: Clone dự án

git clone [https://github.com/phantrongphu123/data_visualazation_end_project.git](https://github.com/phantrongphu123/data_visualazation_end_project.git)

cd data_visualazation_end_project

# Bước 2: Cài đặt thư viện
pip install -r requirements.txt

# Bước 3: Chạy Dashboard
streamlit run app.py

Sau khi chạy, trình duyệt sẽ tự động mở tại địa chỉ http://localhost:8501.

📊 Nguồn dữ liệu
World Bank: GDP, Lạm phát, Thất nghiệp, Du lịch.

Our World in Data (OWID): Số ca nhiễm, tử vong.

Oxford COVID-19 Government Response Tracker (OxCGRT): Chỉ số Stringency, gói hỗ trợ kinh tế.

👤 Tác giả
Phan Trọng Phú

Email: [Email của bạn]

Github: @phantrongphu123