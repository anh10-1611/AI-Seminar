# BÁO CÁO KỸ THUẬT: BỘ ĐIỀU KHIỂN LOGIC MỜ
**Tổng hợp ngôn ngữ hệ thống và cơ chế suy luận Mamdani**

> **Tóm tắt** — Báo cáo này phân tích cơ sở lý thuyết và ứng dụng thực tiễn của Bộ điều khiển Logic Mờ (FLC), kế thừa từ khái niệm tập mờ của Zadeh (1965) đến kiến trúc điều khiển động cơ hơi nước của Mamdani & Assilian (1975). Trọng tâm được đặt vào việc chuyển đổi các quy tắc ngôn ngữ kinh nghiệm thành thuật toán tự động thông qua cơ chế suy luận và giải mờ.

---

## 1. Kiến trúc Hệ thống Suy luận Mờ

Khác biệt căn bản của FLC so với điều khiển truyền thống (như PID hay DDC) là việc bỏ qua mô hình toán học vi phân phức tạp để sử dụng các *biến ngôn ngữ*. Hệ thống vận hành tuần tự qua ba giai đoạn cốt lõi, mô phỏng trực tiếp cách ra quyết định của con người:

**[ 1. Mờ hóa (Fuzzification) ]** $\rightarrow$ **[ 2. Động cơ Suy luận (IF-THEN Rules) ]** $\rightarrow$ **[ 3. Giải mờ (Defuzzification) ]**

## 2. Mô hình Động cơ Hơi nước (Mamdani, 1975)

Trong thử nghiệm nền tảng, hệ thống động cơ hơi nước và lò hơi phi tuyến tính được mô hình hóa bằng 6 biến mờ. Các biến này được lượng tử hóa thành 7 tập định lượng ngôn ngữ, kéo dài từ NB (Âm Lớn) đến PB (Dương Lớn):

| Phân loại | Biến số (Ký hiệu) | Ý nghĩa thực tiễn |
| :--- | :--- | :--- |
| **Đầu vào (Trạng thái)** | **PE** (Pressure Error) | Sai số áp suất hiện tại so với giá trị đặt. |
| | **SE** (Speed Error) | Sai số tốc độ động cơ hiện thời. |
| **Đầu vào (Đạo hàm)** | **CPE & CSE** (Change in Error) | Vận tốc thay đổi (đạo hàm) của các sai số tương ứng. |
| **Đầu ra (Hành động)**| **HC** (Heat Change) | Mức điều chỉnh nhiệt lượng cấp cho lò. |
| | **TC** (Throttle Change) | Mức độ điều chỉnh đóng/mở bướm ga. |

## 3. Cơ chế Toán học của Suy luận Mamdani

Luật suy luận được biểu diễn dưới dạng biểu thức điều kiện IF-THEN. Khi một tập các giá trị thực tế đầu vào (ví dụ: $x_1, x_2$) được đưa vào, mức độ kích hoạt của mỗi luật $r$ được tính bằng phép giao (toán tử $\min$ theo [3]). Tập mờ đầu ra tổng hợp $\mu_{out}$ được hình thành qua phép hợp (toán tử $\max$) của tất cả các hệ quả bị kích hoạt:

$$ \mu_{out}(u) = \max_r \{ \min [ \mu_{A_r}(x_1), \mu_{B_r}(x_2), \mu_{C_r}(u) ] \} $$

Để đưa ra một quyết định điều khiển vật lý cuối cùng (crisp value), hệ thống thực hiện giải mờ bằng phương pháp trọng tâm (Centroid). Giá trị đầu ra $u^*$ trên một lưới phân tán đều được xấp xỉ bằng:

$$ u^* \approx \frac{\sum \mu_{out}(u) \cdot u}{\sum \mu_{out}(u)} $$

## 4. Ứng dụng: Thiết kế Bộ điều khiển Tốc độ Quạt

Dựa trên nguyên lý trên, một hệ thống ra quyết định dân dụng có thể được xây dựng để điều chỉnh tốc độ quạt tự động [2]. Giả sử ta có đầu vào là Nhiệt độ $T$ (0–40°C) và Độ ẩm $H$ (0–100%).

### Khởi tạo Cơ sở Luật (Rule Base) 3x3
*   **Luật 1:** IF $T$ là *Thấp* AND $H$ là *Thấp* THEN Tốc độ $u$ là *Tắt*.
*   **Luật 2:** IF $T$ là *Cao* AND $H$ là *Trung bình* THEN Tốc độ $u$ là *Nhanh*.
*   **Luật 3:** IF $T$ là *Cao* AND $H$ là *Cao* THEN Tốc độ $u$ là *Tối đa*.

> Với một cặp dữ liệu đầu vào cụ thể (ví dụ: $T = 28^\circ\text{C}, H = 75\%$), nhiều luật sẽ cùng được kích hoạt với các cường độ (firing strengths) khác nhau. Quá trình giải mờ trọng tâm sẽ hòa trộn các hệ quả cắt vát (clipped consequents) để sinh ra một giá trị phần trăm chính xác cho động cơ quạt.

---

**Kết luận:** Thực nghiệm của [1] khẳng định tính ưu việt của FLC so với điều khiển DDC truyền thống, đặc biệt trong các hệ thống phi tuyến tính thiếu mô hình toán học chính xác. Khả năng "lập trình bằng ngôn ngữ" giúp giảm tải độ phức tạp tính toán và sát với tư duy logic của con người.

### Tài liệu Tham khảo
1. Mamdani, E. H. & Assilian, S. (1975). An experiment in linguistic synthesis with a fuzzy logic controller. *Int. J. of Man-Machine Studies* 7(1), 1–13.
2. CS420 (n.d.). *Fuzzy Logic and Mamdani Inference: Making Decisions with Linguistic Rules* (Seminar S10).
3. Zadeh, L. A. (1965). Fuzzy sets. *Information and Control* 8(3), 338–353.