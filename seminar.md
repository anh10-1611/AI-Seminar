# PHÂN TÍCH TÀI LIỆU HƯỚNG DẪN ĐỒ ÁN (SEMINAR S10)
**Chủ đề:** Logic Mờ và Suy luận Mamdani - Ra quyết định với Quy tắc Ngôn ngữ (Môn CS420)

## 1. Tổng quan Yêu cầu Hệ thống
Tài liệu hướng dẫn yêu cầu sinh viên thiết kế một hệ thống suy luận mờ để tự động đề xuất tốc độ quạt. 
* **Đầu vào (Inputs):** Nhiệt độ $T$ ($0-40^\circ\text{C}$) và Độ ẩm tương đối $H$ ($0-100\%$).
* **Đầu ra (Output):** Lệnh điều khiển tốc độ quạt $u$ ($0-100\%$).
* **Quy tắc (Rules):** Xây dựng bảng quy tắc $3 \times 3$ (tổng cộng 9 quy tắc) dựa trên ngôn ngữ tự nhiên.

Hệ thống toán học cốt lõi của bài toán dựa trên hai phương trình chính: Phương trình Suy luận/Hợp nhất và Phương trình Giải mờ.

---

## 2. Phân tích Chi tiết Phương trình Toán học

### 2.1. Phương trình Suy luận và Hợp nhất (Mamdani Inference & Aggregation)

Phương trình này tính toán tập mờ đầu ra tổng quát cho toàn bộ hệ thống sau khi đánh giá tất cả các quy tắc $r$:

$$
\mu_{out}(u) = \max_{r} \{ \min( \mu_{A_{r}}(T), \mu_{B_{r}}(H), \mu_{C_{r}}(u) ) \}
$$

**Giải nghĩa các thành phần:**
* **$\mu_{A_r}(T)$ và $\mu_{B_r}(H)$:** Là mức độ thành viên (giá trị từ 0 đến 1) của Nhiệt độ $T$ và Độ ẩm $H$ thực tế khi ánh xạ vào tập mờ $A_r$ và $B_r$ của tiền đề quy tắc thứ $r$.
* **Toán tử $\min$ (Đóng 2 vai trò):**
  1. **Tính toán cường độ kích hoạt (Firing strength):** Đại diện cho toán tử logic `AND` ở vế tiền đề (IF). Nó tìm giá trị nhỏ nhất giữa $\mu_{A_r}(T)$ và $\mu_{B_r}(H)$ để quyết định xem quy tắc $r$ này được thỏa mãn ở mức độ nào.
  2. **Cắt ngọn (Consequent clipping):** Áp dụng cường độ kích hoạt vừa tìm được để "cắt bằng" phần chóp của tập mờ kết luận $\mu_{C_r}(u)$ (vế THEN). Giá trị của tập mờ đầu ra cho quy tắc $r$ sẽ không được vượt quá cường độ kích hoạt này.
* **Toán tử $\max_{r}$ (Gom/Hợp nhất):** Sau khi các tập mờ kết luận của tất cả các quy tắc đã bị cắt ngọn, toán tử $\max$ (tương đương phép toán `OR` cho tập mờ) sẽ chồng/gộp tất cả các hình dạng cắt ngọn này lại thành một đa giác hình học duy nhất. Đa giác này được mô tả bởi hàm $\mu_{out}(u)$.

### 2.2. Phương trình Giải mờ (Centroid Defuzzification Approximation)

Hàm $\mu_{out}(u)$ ở trên vẫn là một không gian mờ. Để quạt có thể chạy, hệ thống cần một con số vật lý rõ ràng (crisp value). Bài toán sử dụng công thức xấp xỉ trọng tâm (Centroid):

$$
u^* \approx \frac{\sum_{i=1}^M u_i \mu_{out}(u_i)}{\sum_{i=1}^M \mu_{out}(u_i)}
$$

**Giải nghĩa các thành phần:**
* **$u^*$:** Là giá trị điều khiển đầu ra cuối cùng (lệnh tốc độ quạt tính bằng %).
* **$M$ và $u_i$:** Thay vì tính tích phân liên tục phức tạp, phương trình dùng tổng rời rạc. Lưới không gian đầu ra (từ 0 đến 100%) được chia đều thành $M$ điểm lấy mẫu. $u_i$ là tọa độ của điểm lấy mẫu thứ $i$ trên trục hoành.
* **$\mu_{out}(u_i)$:** Tọa độ trục tung (chiều cao/mức độ thành viên) của tập mờ tổng hợp tại điểm $u_i$.
* **Bản chất công thức:** Đây là công thức tính trung bình có trọng số (weighted average). Mỗi điểm $u_i$ được nhân với "trọng số" là chiều cao của nó tại điểm đó.
* **Lưu ý quan trọng từ tài liệu:** Mẫu số $\sum_{i=1}^M \mu_{out}(u_i)$ (tổng diện tích/khối lượng của tập mờ) bắt buộc phải mang giá trị lớn hơn 0 để tránh lỗi toán học (chia cho 0). Điều này đòi hỏi hệ thống quy tắc phải bao phủ tốt không gian đầu vào để luôn có ít nhất một quy tắc được kích hoạt.

---
**Kết luận:** Thông qua hai phương trình này, sự mơ hồ trong tư duy ngôn ngữ của con người (ví dụ: "Nóng và Hơi Ẩm thì quạt Nhanh") được lượng hóa thành một chuỗi tính toán chính xác, kết xuất ra một mệnh lệnh số học cụ thể cho phần cứng (ví dụ: "Tốc độ quạt 78%").