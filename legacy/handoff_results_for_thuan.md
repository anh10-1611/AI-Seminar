# Kết Quả Tính Toán & Bàn Giao (Duy -> Thuận & Triết)

Chào Thuận và Triết, Duy đã hoàn thành toàn bộ phần tính toán mô hình mờ (Mamdani Inference), vẽ đồ thị Worked Example, so sánh Crisp Baseline và Sensitivity Test theo đúng các thông số mà Thuận đã chốt.

Dưới đây là bảng tổng hợp kết quả chi tiết để Thuận dùng viết tiếp mục **IV-C (Rule Coverage, Conflicts, and Sensitivity)** và Triết dùng viết **Abstract, Introduction & Conclusion**.

---

## 1. Bảng kết quả so sánh 5 trường hợp (Table III)

| Case | $T$ ($^\circ$C) | $H$ (%) | Crisp Baseline (%) | Fuzzy Gốc (%) | Fuzzy Biến đổi ($A_3^{\text{mod}}$) (%) | Độ lệch ($\Delta$) | Đặc điểm ca thử nghiệm |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | 10 | 20 | 15.00% | **17.78%** | 17.78% | 0.00% | Biên trái, chỉ 1 luật duy nhất kích hoạt ($R_1$). |
| **2** | 20 | 60 | 50.00% | **50.00%** | 50.00% | 0.00% | Vùng giao thoa 4 luật ($R_2, R_3, R_5, R_6$), Worked Example. |
| **3** | 25 | 50 | 50.00% | **50.00%** | **67.50%** | **+17.50%** | Đỉnh/lõi tập mờ. Nhạy cảm mạnh với thay đổi của $A_3$. |
| **4** | 32 | 85 | 85.00% | **81.21%** | **82.22%** | **+1.01%** | Vùng nhiệt/ẩm cao, bão hòa dần về phía Fast. |
| **5** | 40 | 100 | 85.00% | **82.22%** | 82.22% | 0.00% | Cực đại biên phải ($R_9$ kích hoạt tối đa $\alpha=1$). |

---

## 2. Chi tiết Worked Example: Case 2 $(T = 20^\circ\text{C}, H = 60\%)$

### Bước 1: Mờ hóa (Fuzzification)
- **Nhiệt độ $T = 20^\circ\text{C}$:**
  - $\mu_{A_1}(20) = \frac{25 - 20}{25 - 15} = 0.50$ (Cool)
  - $\mu_{A_2}(20) = \frac{20 - 15}{25 - 15} = 0.50$ (Warm)
  - $\mu_{A_3}(20) = 0.00$ (Hot)
- **Độ ẩm $H = 60\%$:**
  - $\mu_{B_1}(60) = 0.00$ (Dry)
  - $\mu_{B_2}(60) = \frac{70 - 60}{70 - 50} = 0.50$ (Normal)
  - $\mu_{B_3}(60) = \frac{60 - 50}{70 - 50} = 0.50$ (Wet)

### Bước 2: Kích hoạt luật (Rule Evaluation)
- Có đúng **4 luật kích hoạt** với cường độ $\alpha = 0.50$:
  - $R_2$: IF $T$ is $A_1$ AND $H$ is $B_2$ THEN $u$ is $C_1 \implies \alpha_2 = \min(0.5, 0.5) = 0.50$
  - $R_3$: IF $T$ is $A_1$ AND $H$ is $B_3$ THEN $u$ is $C_2 \implies \alpha_3 = \min(0.5, 0.5) = 0.50$
  - $R_5$: IF $T$ is $A_2$ AND $H$ is $B_2$ THEN $u$ is $C_2 \implies \alpha_5 = \min(0.5, 0.5) = 0.50$
  - $R_6$: IF $T$ is $A_2$ AND $H$ is $B_3$ THEN $u$ is $C_3 \implies \alpha_6 = \min(0.5, 0.5) = 0.50$
- Các luật còn lại ($R_1, R_4, R_7, R_8, R_9$) đều có $\alpha = 0$.

### Bước 3: Cắt xén và Hợp thành (Clipping & Aggregation)
- Cả 3 hệ quả đều bị cắt ở mức $0.50$:
  - $\mu'_{C_1}(u) = \min(0.50, \mu_{C_1}(u))$
  - $\mu'_{C_2}(u) = \min(0.50, \mu_{C_2}(u))$
  - $\mu'_{C_3}(u) = \min(0.50, \mu_{C_3}(u))$
- Vì $\{C_1, C_2, C_3\}$ phủ kín không gian $[0, 100]\%$, đường bao $\mu_{\text{out}}(u) = \max(\mu'_{C_1}, \mu'_{C_2}, \mu'_{C_3}) = 0.50$ trên toàn bộ 11 điểm lưới.

### Bước 4: Giải mờ trọng tâm (Centroid Defuzzification)
- Lưới $M=11$: $u \in \{0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100\}\%$
- Tử số: $\sum_{j=1}^{11} u_j \mu_{\text{out}}(u_j) = 0.50 \times 550 = 275.00$
- Mẫu số: $\sum_{j=1}^{11} \mu_{\text{out}}(u_j) = 11 \times 0.50 = 5.50 > 0$
- Giá trị ngõ ra:
  $$u^* = \frac{275.00}{5.50} = 50.00\%$$

Đồ thị minh họa đã được vẽ và lưu tại `src/fig2.png` và nhúng chuẩn vào LaTeX.

---

## 3. Phân tích độ nhạy (Sensitivity Analysis - Gửi Thuận cho mục IV-C)
- Khi đổi $A_3$ từ $[25, 35, 40, 40]$ sang $[20, 30, 40, 40]$:
  - **Case 3 ($25^\circ\text{C}, 50\%$):** Ban đầu $\mu_{A_3}(25) = 0 \implies R_8$ không kích hoạt. Khi đổi sang mốc mới, $\mu_{A_3}(25) = 0.50 \implies R_8$ kích hoạt với $\alpha_8 = \min(0.5, 1.0) = 0.50$ ($C_3$ Fast được kéo vào), làm ngõ ra tăng vọt từ **$50.00\%$ lên $67.50\%$ (+17.50%)**.
  - **Case 4 ($32^\circ\text{C}, 85\%$):** $\mu_{A_3}$ tăng từ $0.70$ lên $1.00$, ngõ ra tăng nhẹ từ **$81.21\%$ lên $82.22\%$ (+1.01%)**.
  - **Case 1, 2, 5:** Hoàn toàn không bị ảnh hưởng ($\Delta = 0.00\%$), chứng minh tính cục bộ (local effect) rất tốt của hàm thuộc tính mờ.
