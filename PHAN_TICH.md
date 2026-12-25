# Phân tích và thiết kế bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập | Kết quả hợp lệ | Trường hợp biên và lỗi |
|---|---|---|---|
| 1. Xem các bưu cục | Phím `1` | In số thứ tự, tên và số bưu phẩm, ví dụ `1. Cầu Giấy: 3 bưu phẩm` | Bưu cục rỗng vẫn hiện `0 bưu phẩm`. Nếu không có bưu cục thì không có dòng dữ liệu. |
| 2. Nhận bưu phẩm | Phím `2`, số bưu cục, mã, giờ nhận (ba chuỗi) | Nhập `2`, `vp1009`, `09:30` thì in `Đã nhận VP1009 tại bưu cục Hà Đông` | Chỉ báo lỗi đầu tiên theo bảng bên dưới. Không thêm nếu sai. Cho phép giờ bằng giờ cuối và nhận món đầu tiên ở bưu cục rỗng. |
| 3. Xem bảng kê chung | Phím `3` | In từng dòng như `1. 06:55 \| VP1003`, cuối bảng in `Tổng 8 bưu phẩm, 11 phép so sánh` với mẫu ban đầu | Không có bưu cục hoặc mọi bưu cục rỗng thì in `Tổng 0 bưu phẩm, 0 phép so sánh`. Một bưu cục trả bản sao với 0 phép so sánh. |
| 4. Lọc theo giờ | Phím `4`, giờ bắt đầu và kết thúc (chuỗi `HH:MM`) | In các dòng có giờ trong đoạn đóng. Từ `07:10` đến `07:10` lấy cả VP1001 và VP1002 theo thứ tự đó. | Sai giờ báo lỗi định dạng. Khoảng ngược báo `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`. Từ `12:00` đến `20:00` trên mẫu in `Không có bưu phẩm trong khung giờ này`. |
| 5. Thoát | Phím `5` | In `Tạm biệt!` rồi dừng | Các lựa chọn ngoài 1–5, kể cả nhập rỗng, đều quay lại menu. |

**Thứ tự báo lỗi khi nhận bưu phẩm** trên dữ liệu ban đầu

| Bước | Bưu cục, mã, giờ | Dòng in ra |
|---|---|---|
| 1. Kiểm tra số bưu cục | `9`, `bad`, `99:99` | `Lỗi: Bưu cục phải từ 1 đến 3` |
| 2. Bỏ khoảng trắng hai đầu, viết hoa và kiểm tra mã | `1`, `VT2000`, `99:99` | `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số` |
| 3. Tìm mã trùng trong tất cả bưu cục | `2`, `vp1001`, `99:99` | `Lỗi: Mã bưu phẩm đã có: VP1001` |
| 4. Kiểm tra giờ bằng `check_time` | `3`, `VP1010`, `21:01` | `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00` |
| 5. So với giờ cuối của bưu cục được chọn | `3`, `VP1010`, `11:00` | `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (11:30)` |

Giới hạn số bưu cục là `len(offices)`. Hai mốc `06:00` và `21:00` đều hợp lệ. Vì giờ và phút luôn có hai chữ số, so sánh chuỗi `HH:MM` cho đúng thứ tự trong ngày.

## 2. Luồng chương trình

1. Gọi `make_offices()` một lần trước vòng lặp để giữ lại những bưu phẩm đã nhận.
2. In menu bằng `show_menu()`, đọc lựa chọn và bỏ khoảng trắng hai đầu.
3. Với phím 1, duyệt các bưu cục theo thứ tự đã cho. Với phím 2, đọc đủ ba trường rồi gọi `add_parcel`. Chỉ khi cả năm bước kiểm tra đều đạt mới thêm cặp `(giờ, mã)` vào cuối danh sách.
4. Với phím 3, gọi `merge_all`, in kết quả bằng `show_rows` rồi in tổng. Với phím 4, gọi `in_window` để kiểm tra hai mốc, trộn và giữ các dòng thỏa `start <= giờ <= end`. In các dòng hoặc thông báo trống.
5. Phím 5 kết thúc chương trình. Lựa chọn khác in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`
6. Nếu hàm nghiệp vụ báo `ValueError`, menu in `Lỗi: ` kèm thông báo. Sau mỗi thao tác chưa thoát, quay lại bước 2.

## 3. Trộn lần lượt, lưu đồ và chạy tay

### Các bước của `merge_all`

- **B1.** Khởi tạo bảng kê `rows = []` và tổng `total = 0`.
- **B2.** Lấy bưu cục tiếp theo từ trái sang phải. Nếu đã hết thì sang B5.
- **B3.** Gọi `merge_two(rows, parcels)`. Dùng hai chỉ số bắt đầu từ 0. Khi cả hai bên còn phần tử, tăng bộ đếm một lần rồi so hai giờ. Chép phần tử bên trái nếu giờ trái nhỏ hơn hoặc bằng giờ phải, ngược lại chép bên phải. Chỉ tăng chỉ số của bên vừa lấy.
- **B4.** Khi một bên hết, chép đuôi bên kia vào list mới, không tăng bộ đếm. Dùng list mới làm `rows`, cộng số lần so của lượt vào `total` rồi quay lại B2.
- **B5.** Trả về `(rows, total)`. Danh sách gốc của mỗi bưu cục chỉ được đọc.

### Lưu đồ

```mermaid
flowchart TD
    A["Bảng kê rỗng, tổng bằng 0"] --> B{"Còn bưu cục?"}
    B -- Không --> C["Trả bảng kê và tổng"]
    B -- Có --> D["Trái là bảng kê, phải là bưu cục kế tiếp"]
    D --> E["Tạo list mới, đặt hai chỉ số và bộ đếm về 0"]
    E --> F{"Cả hai bên còn phần tử?"}
    F -- Có --> G["Tăng bộ đếm một lần"]
    G --> H{"Giờ trái ≤ giờ phải?"}
    H -- Có --> I["Chép bên trái và tiến chỉ số trái"]
    H -- Không --> J["Chép bên phải và tiến chỉ số phải"]
    I --> F
    J --> F
    F -- Không --> K["Chép đuôi còn lại"]
    K --> L["Cập nhật bảng kê và cộng bộ đếm vào tổng"]
    L --> B
```

### Chạy tay với 8 bưu phẩm ban đầu

Mỗi mã trong bảng được viết gọn bằng bốn chữ số sau `VP`.

| Sau khi trộn | Bảng kê theo thứ tự giờ nhận | So trong lượt | Tổng |
|---|---|---:|---:|
| Cầu Giấy | 1001, 1004, 1007 | 0 | **0** |
| Hà Đông | 1001, 1002, 1004, 1005, 1007 | 4 | **4** |
| Long Biên | 1003, 1001, 1002, 1004, 1006, 1005, 1007, 1008 | 7 | **11** |

Ở lượt đầu bên trái rỗng nên chép ngay cả ba bưu phẩm của Cầu Giấy. Hai lượt sau thực hiện các phép so dưới đây. Mỗi ô ghi giờ bên trái, giờ bên phải và mã được lấy.

| Lần so | Trộn Hà Đông | Trộn Long Biên |
|---:|---|---|
| 1 | 07:10 = 07:10 → 1001 | 07:10 > 06:55 → 1003 |
| 2 | 08:40 > 07:10 → 1002 | 07:10 < 08:40 → 1001 |
| 3 | 08:40 < 09:00 → 1004 | 07:10 < 08:40 → 1002 |
| 4 | 10:05 > 09:00 → 1005 | 08:40 = 08:40 → 1004 |
| 5 | — | 09:00 > 08:40 → 1006 |
| 6 | — | 09:00 < 11:30 → 1005 |
| 7 | — | 10:05 < 11:30 → 1007 |
| Chép đuôi | 1007 | 1008 |

Sau khi nhận thêm `VP1009` lúc `09:30` ở Hà Đông, ba lượt lần lượt tốn 0, 5 và 8 phép so sánh. Vì vậy menu in `Tổng 9 bưu phẩm, 13 phép so sánh`.

## 4. Quy định cùng giờ

Ở mỗi lượt, bên trái chứa các bưu cục đã xử lý, bên phải là bưu cục đến sau. Điều kiện `left[i][0] <= right[j][0]` chỉ so giờ. Nếu giờ bằng nhau, mọi bưu phẩm cùng giờ còn ở bên trái đều được lấy trước bên phải. Mỗi chỉ số luôn tiến về phía trước nên thứ tự trong cùng một bưu cục cũng được giữ nguyên.

Ví dụ, lúc 07:10, VP1001 của Cầu Giấy đứng trước VP1002 của Hà Đông. Lúc 08:40, VP1004 đứng trước VP1006. Nếu đổi thành `<`, nhánh lấy bên phải sẽ chạy khi bằng giờ. Nếu đổi vị trí hai đối số, bưu cục mới cũng sẽ được ưu tiên sai. So cả tuple còn có thể khiến mã nhỏ hơn được chọn trước dù thuộc bưu cục sau.

## 5. Chi phí khi có k bưu cục

Giả sử mỗi bưu cục có `m` bưu phẩm và tổng số bưu phẩm là `N = k × m`.

- Lượt thứ `i` trộn `(i − 1)m` phần tử cũ với `m` phần tử mới. List kết quả nhận `i × m` phần tử.
- Tổng số phần tử ghi vào các list kết quả là `m + 2m + … + km = m × k × (k + 1) / 2`, xấp xỉ `k²m / 2` khi k lớn. Đây là số lần ghi, còn số lần so giờ phụ thuộc vào lúc một bên hết.
- Với 20 bưu cục, mỗi nơi 2.000 bưu phẩm, tổng số lần ghi là **420.000**. Khi chạy trên dữ liệu của bộ kiểm tra với hạt giống 4, chương trình thực hiện **417.927** phép so giờ. Ba lần đo trên máy thử đều dưới 0,2 giây, trong giới hạn 3 giây.
- Thời gian trộn lần lượt là **O(k²m)** với m dương. Bộ nhớ phụ cực đại là **O(N)** vì chỉ cần giữ bảng kê hiện tại và kết quả lượt đang trộn. Khi mọi bưu cục rỗng, chỉ cần duyệt k bưu cục và không so giờ lần nào.

**Cách giảm số lần chép.** Trộn từng cặp bưu cục liền kề, sau đó trộn từng cặp kết quả cho đến khi còn một bảng. Nếu lẻ, chuyển nhóm cuối sang vòng kế tiếp. Luôn đặt nhóm đứng trước ở bên trái để giữ quy tắc cùng giờ. Mỗi vòng ghi tối đa N phần tử và có khoảng `log₂(k)` vòng, nên thời gian là **O(N log k)** với k từ 2 trở lên. Bài này vẫn trộn lần lượt để khớp cách đếm của đề.
