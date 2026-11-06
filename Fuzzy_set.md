# BÁO CÁO PHÂN TÍCH CHI TIẾT TÀI LIỆU

**Tên bài báo:** Fuzzy sets

**Tác giả:** L. A. Zadeh

**Năm xuất bản:** 1965

**Tạp chí:** Information and Control 8(3), 338–353.

## 1. Nền tảng Lý thuyết và Khái niệm "Tập Mờ"

Bài báo của L. A. Zadeh (1965) là công trình nền tảng khai sinh ra lý thuyết logic mờ (fuzzy logic). Tác giả giới thiệu khái niệm **"tập mờ" (fuzzy set)** để giải quyết vấn đề phân loại trong thế giới thực, nơi mà các ranh giới thường mơ hồ và không thể định nghĩa một cách chính xác tuyệt đối.

Khác với tập hợp thông thường (crisp sets) chỉ có hai trạng thái thuộc về hoặc không thuộc về (nhận giá trị 0 hoặc 1), một tập mờ được định nghĩa là một lớp các đối tượng có **mức độ thành viên (grades of membership)** trải dài liên tục trên một khoảng.

## 2. Hàm Thành viên (Membership Function)

Tập mờ $A$ trong một không gian các điểm $X$ được đặc trưng bởi hàm thành viên $f_A(x)$.

* Hàm này gán cho mỗi đối tượng $x$ một số thực nằm trong khoảng $[0, 1]$.

* Giá trị $f_A(x)$ càng gần 1, mức độ thuộc về tập $A$ của đối tượng $x$ càng cao.

* Zadeh đặc biệt nhấn mạnh rằng khái niệm tập mờ hoàn toàn phi thống kê (nonstatistical) và hàm thành viên không phải là hàm xác suất. Nó biểu thị "độ thuộc về" chứ không phải "khả năng xảy ra".

## 3. Các Phép toán Cơ bản trên Tập Mờ

Zadeh đã mở rộng các phép toán của lý thuyết tập hợp cổ điển sang tập mờ:

* **Phần bù (Complement):** Tập phần bù $A'$ có hàm thành viên được định nghĩa là:
  $f_{A'} = 1 - f_A$

* **Sự bao hàm (Containment):** Tập $A$ được coi là tập con của $B$ ($A \subset B$) khi và chỉ khi hàm thành viên của nó luôn nhỏ hơn hoặc bằng hàm thành viên của $B$:
  $f_A \le f_B$

* **Phép hợp (Union):** Tập hợp của $A$ và $B$ (ký hiệu $A \cup B$) sử dụng hàm $Max$ để lấy giá trị lớn nhất:
  $f_{A \cup B}(x) = Max[f_A(x), f_B(x)]$

* **Phép giao (Intersection):** Phần giao của $A$ và $B$ (ký hiệu $A \cap B$) sử dụng hàm $Min$ để lấy giá trị nhỏ nhất:
  $f_{A \cap B}(x) = Min[f_A(x), f_B(x)]$

## 4. Tính chất và Phép toán Đại số

Các tập mờ duy trì được cấu trúc đại số và tuân thủ các định luật cơ bản tương tự tập hợp thông thường như:

* Định luật De Morgan.

* Định luật phân phối (Distributive laws).

Bên cạnh đó, bài báo định nghĩa các phép toán mở rộng như:

* **Tích đại số (Algebraic product):** $f_{AB} = f_A f_B$

* **Tổng đại số (Algebraic sum):** $f_{A+B} = f_A + f_B$ (với điều kiện tổng $\le 1$)

* **Hiệu tuyệt đối (Absolute difference):** $f_{\vert{}A-B\vert{}} = \vert{}f_A - f_B\vert{}$

* **Quan hệ mờ (Fuzzy relation):** Được thiết lập như một tập mờ trong không gian đa chiều (product space).

## 5. Tính Lồi (Convexity) và Định lý Phân tách

Một trong những đóng góp quan trọng nhất của bài báo là việc định nghĩa và chứng minh tính chất lồi cho tập mờ.

* **Tính lồi:** Một tập mờ $A$ là tập lồi nếu thỏa mãn điều kiện:
  $f_A[\lambda x_1 + (1-\lambda)x_2] \ge Min[f_A(x_1), f_A(x_2)]$
  với mọi giá trị $\lambda \in [0, 1]$. Zadeh chứng minh rằng phần giao của hai tập mờ lồi cũng tạo ra một tập mờ lồi.

* **Định lý phân tách:** Trong tập hợp cổ điển, hai tập lồi chỉ có thể phân tách nếu chúng hoàn toàn rời rạc. Tuy nhiên, Zadeh đã mở rộng định lý này cho tập mờ lồi **mà không yêu cầu chúng phải rời rạc hoàn toàn**.

  * Mức độ phân tách cao nhất (degree of separation) bằng một siêu mặt phẳng (hyperplane) được tính bằng $1 - M$.

  * Trong đó $M = Sup_x Min[f_A(x), f_B(x)]$ (giá trị lớn nhất thuộc phần giao của hai tập $A$ và $B$).

## 6. Kết luận và Ý nghĩa

Khung lý thuyết do L. A. Zadeh xây dựng trong bài báo này đã cung cấp một công cụ toán học mạnh mẽ, đặt nền móng cho việc xử lý sự mơ hồ trong các hệ thống thông tin. Các định lý về phân tách và tính lồi đặc biệt có giá trị định hướng cho các bài toán nhận dạng mẫu (pattern recognition), phân loại (classification), điều khiển tự động và tối ưu hóa trong Trí tuệ nhân tạo sau này.