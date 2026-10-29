# CS420 – Seminar S10: Fuzzy Logic & Mamdani Inference
**Ghi chú đọc hiểu: yêu cầu seminar + Mamdani & Assilian (1975) + Zadeh (1965)**

> Quy ước: **[Z65]** = Zadeh (1965), **[MA75]** = Mamdani & Assilian (1975), **[Yêu cầu]** = file seminar S10.
> Phần "ví dụ minh hoạ" ở mục 6 là do mình tự dựng để hiểu công thức, **không phải** kết quả trong paper. Khi viết báo cáo phải tách rõ "paper báo cáo" và "nhóm tự làm".

---

## 1. Yêu cầu seminar – những điểm cốt lõi

**Câu hỏi dẫn dắt:** "temperature is high" quyết định tốc độ quạt như thế nào?

**Bài toán nhóm phải làm (Task 2–6):**

| # | Việc phải làm | Ràng buộc quan trọng |
|---|---|---|
| 1 | Giải thích crisp set, fuzzy set, membership grade, linguistic variable; phân biệt membership với probability; minh hoạ hàm tam giác/hình thang | |
| 2 | Bộ khuyến nghị tốc độ quạt: nhiệt độ **T ∈ [0, 40] °C**, độ ẩm **H ∈ [0, 100] %**, lệnh **u ∈ [0, 100] %** | **3 tập mờ cho mỗi biến**, phủ kín toàn miền |
| 3 | Bảng luật **3 × 3 = 9 luật** | AND = **min**, cắt hệ quả (clipping) = **min**, gộp (aggregation) = **max**, giải mờ = **centroid**; giải thích vì sao chọn luật đó |
| 4 | Tính tay **một** cặp (T, H) kích hoạt **nhiều luật** | Ghi đủ: membership → firing strength → consequent bị cắt → output gộp → centroid (lưới rời rạc đều được phép) |
| 5 | So với baseline **ngưỡng cứng (crisp threshold)** trên **5 cặp đầu vào** (có ca biên) | Tính tay hoặc bằng code; thử **một** thay đổi ở luật hoặc biên membership |
| 6 | Thảo luận: độ phủ luật, xung đột luật, độ nhạy; giải thích vì sao ánh xạ tĩnh này **không thể** chứng minh tiết kiệm năng lượng hay ổn định vòng kín | Phần cứng/lập trình là tuỳ chọn |

**Hai phương trình phải giải thích (định nghĩa mọi ký hiệu + đơn vị):**

$$\mu_{out}(u)=\max_r\Big\{\min\big(\mu_{A_r}(T),\ \mu_{B_r}(H),\ \mu_{C_r}(u)\big)\Big\}$$

$$u^*\approx\frac{\sum_{j=1}^{M}u_j\,\mu_{out}(u_j)}{\sum_{j=1}^{M}\mu_{out}(u_j)}$$

Lưu ý đề: với centroid rời rạc phải **nêu rõ lưới u đều** và **đảm bảo tổng membership > 0**.

**Sản phẩm tối thiểu:** đồ thị membership; bảng 9 luật; 1 phép suy diễn đầy đủ (aggregated output + centroid); so sánh baseline 5 ca; phân tích 1 thay đổi luật/biên.

**Định dạng:** báo cáo 6–10 trang A4 tiếng Anh (Abstract, Introduction, Background/Paper Review, Method/Worked Example, Results and Discussion, Conclusion, References); 8–12 slide, 15 phút nói + ~5 phút Q&A; **mọi thành viên phải thuyết trình và trả lời ≥ 1 câu hỏi**; trích dẫn mọi hình/bảng/công thức/công cụ AI; tự kiểm chứng mọi thứ AI gợi ý.

**Trọng số rubric (100 điểm) – nên dồn sức vào đâu:**
Q&A 20 · Đọc & tổng hợp paper 15 · Giải thích thuật toán/công thức 15 · Thuyết trình 15 · Bằng chứng/baseline 10 · Phân tích phê phán & giới hạn 10 · Slide & trích dẫn 10 · Đặt vấn đề 5.
→ Q&A + đọc paper + giải thích công thức = 50 điểm; phải hiểu sâu chứ không chỉ làm được ví dụ.

**Hướng đọc đề bài cho trước:** Mamdani: "tập trung vào việc dịch luật ngôn ngữ thành quyết định điều khiển số; không cần tái tạo plant vật lý". Zadeh: "đọc membership, intersection, union và cách hiểu min/max; chứng minh nâng cao là tuỳ chọn".

---

## 2. Bản đồ khái niệm (chuỗi suy diễn từ đầu đến cuối)

```
Đầu vào crisp (T=26°C, H=60%)
   │  (1) FUZZIFICATION: tra hàm membership μ(·) của từng tập mờ
   ▼
Membership grades: μ_Cao(T), μ_Vừa(T), μ_Ẩm(H), ...      ← số trong [0,1]
   │  (2) AND trong tiền đề = MIN   → firing strength w_r
   ▼
Mức kích hoạt (firing strength) của từng luật r
   │  (3) IMPLICATION/CLIPPING: min(w_r, μ_Cr(u))   → cắt tập hệ quả
   ▼
Các tập hệ quả bị cắt (clipped consequents)
   │  (4) AGGREGATION: ELSE / OR giữa các luật = MAX
   ▼
Tập mờ đầu ra μ_out(u)       ← đây chính là phương trình (1) của đề
   │  (5) DEFUZZIFICATION: centroid
   ▼
Lệnh crisp u*  (phương trình (2) của đề)
```

**Phương trình (1) của đề chính là bước (2)+(3)+(4) gộp lại:**

| Thành phần trong phương trình | Ý nghĩa | Bước |
|---|---|---|
| $\mu_{A_r}(T)$, $\mu_{B_r}(H)$ | độ thuộc của nhiệt độ/độ ẩm đo được vào tập mờ tiền đề của luật r | (1) |
| $\min(\mu_{A_r}(T),\mu_{B_r}(H))$ | **firing strength** $w_r$ (AND = min) | (2) |
| $\min(w_r,\ \mu_{C_r}(u))$ | cắt tập hệ quả $C_r$ ở độ cao $w_r$ | (3) |
| $\max_r\{\cdots\}$ | gộp 9 luật (ELSE = max) | (4) |

Tức: $\mu_{out}(u)=\max_r\{\min(w_r,\mu_{C_r}(u))\}$ với $w_r=\min(\mu_{A_r}(T),\mu_{B_r}(H))$.

**Phương trình (2) là bước (5):** lấy trọng tâm của $\mu_{out}$ trên lưới $u_1,\dots,u_M$. Mỗi $u_j$ được "bỏ phiếu" với trọng số $\mu_{out}(u_j)$. Mẫu số > 0 nghĩa là ít nhất một luật có firing strength > 0 → liên quan trực tiếp tới **độ phủ luật/miền** (nếu các tập mờ không phủ kín miền, có thể gặp mẫu số = 0).

---

## 3. Zadeh (1965) – "Fuzzy Sets": khái niệm phải nhớ

### 3.1 Động cơ
- Nhiều "lớp" ngoài đời không có tiêu chí thành viên sắc nét (ví dụ "số thực lớn hơn nhiều so với 1", "người cao"). Tập hợp cổ điển không mô tả được, nhưng chúng quan trọng trong nhận dạng mẫu, truyền đạt thông tin, trừu tượng hoá.
- Zadeh nhấn mạnh: nguồn gốc của sự không chính xác là **không có tiêu chí thành viên rõ ràng**, **chứ không phải do biến ngẫu nhiên**.

### 3.2 Định nghĩa nền tảng
- **Fuzzy set A** trên không gian X được đặc trưng bởi **hàm membership** $f_A(x)\in[0,1]$ = "grade of membership" của x trong A. Càng gần 1 càng thuộc về A nhiều.
- Tập cổ điển là trường hợp riêng: $f_A\in\{0,1\}$ (hàm đặc trưng).
- Ví dụ của Zadeh (số "much greater than 1"): $f_A(1)=0,\ f_A(5)=0.01,\ f_A(10)=0.2,\ f_A(100)=0.95,\ f_A(500)=1$ — chủ quan nhưng chính xác về mặt toán học.
- **Rỗng**: $f_A\equiv0$. **Bằng nhau**: $f_A=f_B$ với mọi x.

### 3.3 Toán tử (đây là nền của min/max trong đề)

| Phép | Công thức | Số hiệu [Z65] | Liên hệ logic |
|---|---|---|---|
| Phần bù | $f_{A'}=1-f_A$ | (1) | NOT |
| Chứa | $A\subset B\iff f_A\le f_B$ | (2) | |
| Hợp | $f_C(x)=\max[f_A(x),f_B(x)]$ | (3) | OR |
| Giao | $f_C(x)=\min[f_A(x),f_B(x)]$ | (5) | AND |

- Hợp = tập mờ **nhỏ nhất** chứa cả A và B; giao = tập mờ **lớn nhất** chứa trong cả A và B. Đây là lý do toán học "tự nhiên" để dùng **min cho AND** và **max cho OR/aggregation**.
- Giữ được De Morgan $(A\cup B)'=A'\cap B'$ và luật phân phối (7)–(10): tập mờ tạo thành **dàn phân phối (distributive lattice)**.
- Các phép khác (không dùng trong đề nhưng nên biết để so sánh): tích đại số $f_{AB}=f_Af_B$ (14) — thay thế khả dĩ cho min; tổng đại số (16); hiệu tuyệt đối; tổ hợp lồi.

### 3.4 Quan hệ mờ và hợp thành (rất quan trọng cho Mamdani)
- **Quan hệ mờ** trên $X\times X$ là một tập mờ trong không gian tích (ví dụ "$x\gg y$").
- **Hợp thành (composition) max-min:**
$$f_{B\circ A}(x,y)=\sup_v\ \min[f_A(x,v),\ f_B(v,y)]$$
→ đây chính là cơ chế mà Mamdani–Assilian dùng để suy ra đầu ra từ đầu vào (xem 4.4).
- (23): khi ánh xạ nhiều–một, lấy **max** các grade → nền tảng của aggregation bằng max.

### 3.5 Membership ≠ probability (câu hỏi Q&A gần như chắc chắn gặp)
- Zadeh: hàm membership *trông giống* hàm xác suất/mật độ, nhưng khái niệm tập mờ là **hoàn toàn phi thống kê (nonstatistical)**.
- Hệ quả để nói được khi trả lời: tổng membership của các tập **không** cần bằng 1; $\mu=0.7$ không có nghĩa "70% khả năng xảy ra" mà là "mức độ thuộc về"; phép AND/OR dùng min/max chứ không phải nhân/cộng xác suất; không cần giả định có phân phối ngẫu nhiên.

### 3.6 Phần có thể lướt (tuỳ chọn theo đề)
Convexity, bounded set, shadow, định lý tách (separation theorem: độ tách tối đa $D=1-M$). Chỉ cần biết tồn tại và liên quan đến phân loại mẫu/tối ưu hoá; **không cần** chứng minh.

---

## 4. Mamdani & Assilian (1975): khái niệm phải nhớ

### 4.1 Bối cảnh & đóng góp
- Thí nghiệm **"linguistic synthesis"**: dùng logic mờ chuyển các **luật kinh nghiệm bằng ngôn ngữ của người vận hành** thành chiến lược điều khiển tự động, áp dụng cho mô hình **động cơ hơi nước + nồi hơi** (nhận 1973, đăng 1975).
- Ban đầu nhằm nghiên cứu tương tác người–bộ điều khiển có học, nhưng chiến lược điều khiển ngôn ngữ **tự nó đã tốt hơn mong đợi**, nên paper báo cáo thí nghiệm này với bộ điều khiển **không học (non-learning)**.
- Động cơ: các phương pháp kinh điển cần mô hình toán học định lượng của plant; con người lại điều khiển thủ công bằng chỉ dẫn ngôn ngữ lỏng. Cần một "giải tích bán định lượng" → dùng phép tính mờ của Zadeh.

### 4.2 Plant và biến
- Plant: 2 đầu vào (nhiệt cấp cho nồi hơi, độ mở van tiết lưu), 2 đầu ra (áp suất hơi, tốc độ động cơ); **phi tuyến mạnh**, nên bộ điều khiển số cố định (DDC) phải chỉnh lại bằng thử–sai mỗi khi đổi điểm làm việc.
- **4 biến vào, 2 biến ra:**

| Ký hiệu | Ý nghĩa | Loại |
|---|---|---|
| PE | Pressure Error = giá trị hiện tại − set point | vào |
| SE | Speed Error | vào |
| CPE | Change in PE (PE hiện tại − PE lần lấy mẫu trước) | vào |
| CSE | Change in SE | vào |
| HC | Heat Change | ra (hành động) |
| TC | Throttle Change | ra (hành động) |

- **Tập mờ cơ bản (7):** PB, PM, PS, NO, NS, NM, NB (Positive Big/Medium/Small, Nil, Negative Small/Medium/Big). Riêng PE, SE tách "zero" thành NO (ngay dưới set point) và PO (ngay trên set point). Thêm giá trị **ANY** (membership = 1 tại mọi phần tử, nghĩa là "không quan tâm").
- Miền giá trị **lượng tử hoá** thành các điểm rời rạc: PE, SE: 13 điểm (−6…+6); CPE, CSE: 13 điểm; HC: 15 điểm (−7…+7); TC: 5 điểm (−2…+2). Giá trị membership cho trong bảng phụ lục (ví dụ PB của PE: 0.1, 0.4, 0.8, 1.0 ở +3…+6). Đây là tiền lệ cho **lưới rời rạc** trong phương trình centroid của đề.
- Không dùng hedge ("rất", "hơi") để tránh phức tạp.

### 4.3 Luật và cách mã hoá
- Luật là **câu điều kiện mờ**: "If PE is NB then HC is PB".
- Luật nhiều điều kiện: "If A then (If B then C)" ⇒ quan hệ 3 ngôi $A\times B\times C$ (tích Descartes mờ).
- **Tích Descartes mờ:**
$$A\times B=\sum_{i,j}\min\{\mu_A(u_i),\mu_B(v_j)\}$$
(ở đây ký hiệu $\Sigma$ của paper nghĩa là **hợp (union)**, KHÔNG phải tổng số học! Đừng nhầm với $\Sigma$ trong công thức centroid của đề.)
- **ELSE** nối các luật = phép **max**.
- Toán tử: hợp $A+B=\max$ (OR), giao $A\cdot B=\min$ (AND), bù $1-\mu$ (NOT) – đúng định nghĩa của [Z65].

### 4.4 Suy diễn (inference)
- Cho giá trị biến thứ nhất $x$, suy ra biến thứ hai: $y=x\circ R$ với $R=A\times B$ và hợp thành là **max–min**:
$$B'=\sum_j\max_i\min\,u_i'\,\min u_iv_j$$
- Trong ứng dụng, đầu vào $A', B'$ là **vector không mờ (singleton)**: chỉ một phần tử bằng 1, còn lại 0. Khi đó công thức rút gọn:
$$C'=\sum_k \min\,u_a v_b w_k$$
với $a,b$ là vị trí có giá trị 1. Tức: **tra membership tại điểm đo được** ($u_a,v_b$) rồi **cắt** $w_k$ bằng min.
- Nhiều luật nối bằng ELSE:
$$C=\max\{C_1',C_2',\dots\}=\sum_k\max\{\min u_{a1}v_{b1}z_k,\ \min u_{a2}v_{b2}z_k,\dots\}$$
- ➜ **Đây chính xác là phương trình (1) của đề**, với $\mu_{A_r}(T)=u_{a}$, $\mu_{B_r}(H)=v_{b}$, $\mu_{C_r}(u_k)=w_k$ và max trên các luật.
- Nhiều luật có thể cùng đóng góp vào một hành động điều khiển (vì bản chất mờ).

### 4.5 Chọn hành động (defuzzification trong paper) – KHÁC với đề
- Đầu ra của mỗi thuật toán là một tập mờ trên các giá trị của biến điều khiển. Để ra hành động xác định, paper **chọn giá trị có membership lớn nhất**; nếu có nhiều đỉnh (Fig. 1a) hoặc đỉnh phẳng (Fig. 1b) thì lấy **điểm giữa hai đỉnh / giữa cao nguyên**.
- ⚠ Đề yêu cầu **centroid**, còn paper dùng **max-membership (lấy điểm giữa khi có nhiều đỉnh)**. Nhớ nói rõ khác biệt này trong báo cáo: đó là lựa chọn thiết kế của nhóm, không phải của paper.
- Đọc Fig. 1: hai đỉnh tách rời (a) = **dấu hiệu có ≥ 2 luật mâu thuẫn**, cần tìm và sửa; đỉnh phẳng (b) = thiếu bộ luật mạnh/tốt, ít nghiêm trọng hơn. → liên hệ trực tiếp Task 6 (xung đột luật, độ phủ).

### 4.6 Bộ luật và thuật toán
- Hai thuật toán: **Heater (HC)** dùng PE, CPE (và SE, CSE = ANY); **Throttle (TC)** dùng SE, CSE (PE, CPE = ANY). Tổng **24 luật** (15 + 9). Nguyên lý **không tương tác (non-interactive)**: vòng áp suất–nhiệt và tốc độ–van tách rời.
- Luật được viết theo ngôn ngữ người vận hành, ví dụ: PE lớn âm và CPE không âm lớn/vừa thì tăng nhiệt rất lớn (HC = PB).
- Bộ luật được **tinh chỉnh bằng data-logging** ghi lại luật nào đóng góp cho mỗi hành động; ghi nhận rằng **sửa luật**, chứ không phải sửa định nghĩa chủ quan của 7 tập cơ bản, mới là việc cần làm: bộ luật **tương đối không nhạy** với định nghĩa từng tập mờ. (Nên đối chiếu nhận định này với thí nghiệm "thay biên membership" của nhóm: nếu nhóm thấy khác, đó là phát hiện thú vị, nhưng đừng phủ nhận paper một cách vội vàng.)

### 4.7 Kết quả và kết luận của paper
- Cài trên PDP-8, so sánh với bộ điều khiển số cố định (DDC): bộ cố định phải chỉnh nhiều lần bằng thử–sai; **chất lượng điều khiển mờ tốt hơn mức tốt nhất của bộ cố định ở mọi lần thử** với nhiều set point (Fig. 2: đáp ứng áp suất).
- Paper tự nhận giới hạn: **chỉ là một case study**; khó khái quát; điểm mạnh là chuyển được **tập heuristic phi cấu trúc** nói bằng ngôn ngữ thành thuật toán. Nhắc tới Gaines (priming), gợi ý nghiên cứu nhận dạng mờ và hệ phức tạp hơn (nhiều biến → khó viết luật hơn).
- Cách nói an toàn: paper **không** chứng minh logic mờ vượt trội tổng quát; nó chỉ cho thấy một thí nghiệm cụ thể trên plant cụ thể với baseline cụ thể.

---

## 5. Bảng ánh xạ: khái niệm ↔ paper ↔ phương trình của đề

| Khái niệm | Zadeh 1965 | Mamdani–Assilian 1975 | Trong đề / phương trình |
|---|---|---|---|
| Fuzzy set, membership | $f_A(x)\in[0,1]$ | $\mu:U\to[0,1]$, 7 tập cơ bản | $\mu_{A_r}(T),\mu_{B_r}(H),\mu_{C_r}(u)$ |
| Linguistic variable/giá trị | ví dụ "much greater than 1" | PE, HC… nhận giá trị PB…NB | T ∈ {Thấp, Vừa, Cao}, H, u |
| AND | giao = min (5) | giao $A\cdot B$ = min | $\min(\mu_{A_r},\mu_{B_r})$ → firing strength |
| OR / ELSE | hợp = max (3) | hợp = max; ELSE = max | $\max_r$ (aggregation) |
| NOT | bù $1-f_A$ (1) | $\neg A$ | (không dùng trong 9 luật cơ bản) |
| Luật If–then | quan hệ mờ trong $X\times Y$ | $A\times B=\sum\min u_iv_j$ | bảng 9 luật |
| Clipping | | $\min u_av_bw_k$ | $\min(w_r,\mu_{C_r}(u))$ |
| Suy diễn | hợp thành sup–min | $y=x\circ R$ (max–min), singleton | toàn bộ phương trình (1) |
| Aggregation | max trên các preimage (23) | $C=\max\{C_1',C_2',\dots\}$ | $\max_r$ |
| Giải mờ | – | **max-membership/điểm giữa** (Fig. 1) | **centroid**, phương trình (2) |
| Lưới rời rạc | – | miền lượng tử hoá 13/15/5 điểm | lưới đều $u_1..u_M$ trong centroid |
| Mâu thuẫn luật | – | hai đỉnh tách rời (Fig. 1a) | Task 6: xung đột/độ phủ |
| Baseline | – | DDC cố định, chỉnh thử–sai | baseline ngưỡng cứng (Task 5) |

---

## 6. Ví dụ minh hoạ (tự dựng, để hiểu công thức; số liệu phải kiểm lại khi viết báo cáo)

**Định nghĩa tập mờ (tam giác/hình thang, phủ kín miền):**
- T (°C): Thấp = 1 khi T ≤ 10, giảm tuyến tính về 0 tại 20; Vừa = tam giác (10, 20, 30); Cao = 0 khi T ≤ 20, tăng lên 1 tại 30, giữ 1 đến 40.
- H (%): Khô = 1 khi H ≤ 30, về 0 tại 50; Vừa = tam giác (30, 50, 70); Ẩm = 0 khi H ≤ 50, lên 1 tại 70.
- u (%): Chậm = $\max(0,(50-u)/50)$; Trung bình = $\max(0,1-|u-50|/50)$; Nhanh = $\max(0,(u-50)/50)$.

**Bảng luật 3×3 (một lựa chọn hợp lý: nóng hoặc ẩm thì quạt nhanh hơn):**

| T \ H | Khô | Vừa | Ẩm |
|---|---|---|---|
| Thấp | Chậm | Chậm | Trung bình |
| Vừa | Chậm | Trung bình | Nhanh |
| Cao | Trung bình | Nhanh | Nhanh |

**Đầu vào: T = 26 °C, H = 60 %**
- Fuzzify T: Thấp = 0; Vừa = 1 − |26−20|/10 = **0.4**; Cao = (26−20)/10 = **0.6**.
- Fuzzify H: Khô = 0; Vừa = 1 − |60−50|/20 = **0.5**; Ẩm = (60−50)/20 = **0.5**.
- Firing strength (min):
  - (Vừa, Vừa) → min(0.4, 0.5) = **0.4** → Trung bình
  - (Vừa, Ẩm) → min(0.4, 0.5) = **0.4** → Nhanh
  - (Cao, Vừa) → min(0.6, 0.5) = **0.5** → Nhanh
  - (Cao, Ẩm) → min(0.6, 0.5) = **0.5** → Nhanh
  - Các luật còn lại = 0.
- Aggregation (max): Trung bình bị cắt ở **0.4**; Nhanh bị cắt ở max(0.4, 0.5, 0.5) = **0.5**.
  $\mu_{out}(u)=\max\{\min(0.4,\mu_{TB}(u)),\ \min(0.5,\mu_{Nhanh}(u))\}$.
- Lưới u = 0, 10, …, 100 (M = 11):

| u | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| $\mu_{out}$ | 0 | 0.2 | 0.4 | 0.4 | 0.4 | 0.4 | 0.4 | 0.4 | 0.5 | 0.5 | 0.5 |

- Tử số $\sum u_j\mu_{out}(u_j)=245$; mẫu số $\sum\mu_{out}(u_j)=4.1>0$ ✔
- $u^*\approx245/4.1\approx\mathbf{59.8\ \%}$.

**Nhận xét để dùng trong thảo luận:** ba luật cùng kết luận "Nhanh" nhưng chỉ đóng góp qua max (không cộng dồn) nên "Nhanh" chỉ bị cắt ở 0.5 chứ không phải 1.4; đây là một đặc điểm của bộ min–max. Kết quả ~60 % nằm giữa "Trung bình" và "Nhanh", điều mà ngưỡng cứng không thể tạo ra một cách mượt mà.

---

## 7. Điểm cần cẩn thận / bẫy khi viết báo cáo & Q&A

1. **Ký hiệu Σ**: trong [MA75] là *union* (max); trong centroid của đề là *tổng số học*. Hai thứ khác nhau.
2. **Giải mờ**: paper dùng max-membership/điểm giữa; đề yêu cầu centroid. Không được nói "paper dùng centroid".
3. **Reproduce plant không bắt buộc**; nhưng phải phân biệt rõ: *paper báo cáo* (24 luật, steam engine, hơn DDC trong các thử nghiệm) vs *nhóm làm* (quạt, 9 luật, ví dụ tự dựng).
4. **Đừng overclaim**: ví dụ của nhóm là ánh xạ tĩnh T,H → u. Nó không cho thấy tiết kiệm năng lượng, ổn định vòng kín, hay vượt trội tổng quát (đề yêu cầu nêu rõ điều này, và rubric trừ điểm nếu khái quát hoá từ demo nhỏ).
5. **Độ phủ**: nếu các tập mờ không phủ kín miền (T 0–40, H 0–100), có thể có đầu vào mà mọi luật = 0 → $\sum\mu_{out}=0$ → centroid không xác định. Hãy kiểm tra (ví dụ tổng membership tại mọi điểm > 0).
6. **Ca biên baseline**: chọn đầu vào ngay sát ngưỡng (ví dụ T = 19.9 và 20.1) để chỉ ra baseline nhảy bậc còn mờ thì mượt.
7. **Min vs tích đại số**: [Z65] có tích đại số (14); [MA75] dùng min. Có thể nêu như hướng thay thế/phân tích độ nhạy.
8. **Câu hỏi Q&A dự đoán**: vì sao min cho AND? (hợp/giao là cận nhỏ nhất/lớn nhất, [Z65]); membership khác xác suất thế nào?; vì sao max cho aggregation?; luật mâu thuẫn trông như thế nào (Fig. 1a)?; sửa luật hay sửa membership?; centroid khác max-membership ra sao; điều gì xảy ra khi thêm luật/đổi biên; vì sao không chứng minh được ổn định?
9. **AI tools**: ghi nguồn đã dùng và tự kiểm chứng số liệu (đặc biệt các phép tính tay ở mục 6).

---

## 8. Tài liệu tham khảo (theo đề)

- Mamdani, E. H., & Assilian, S. (1975). An experiment in linguistic synthesis with a fuzzy logic controller. *International Journal of Man-Machine Studies*, 7(1), 1–13. https://doi.org/10.1016/S0020-7373(75)80002-2
- Zadeh, L. A. (1965). Fuzzy sets. *Information and Control*, 8(3), 338–353. https://doi.org/10.1016/S0019-9958(65)90241-X