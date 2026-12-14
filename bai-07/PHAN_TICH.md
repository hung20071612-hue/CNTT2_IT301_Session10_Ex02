# Phân tích và thiết kế: cáp treo Vinpearl

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Chọn `1` (`str`) | In các mã vé cách nhau bởi `, ` (ví dụ `CT0001, ..., CT0008`) và dòng `Đang chờ <k>/<sức chứa> khách` (thêm ` (đầy)` nếu đủ sức chứa) | Hàng chờ rỗng -> in `Hàng chờ đang trống.` và `Đang chờ 0/<sức chứa> khách`; hàng đủ sức chứa -> `Đang chờ 12/12 khách (đầy)` |
| 2. Khách xếp hàng | Chọn `2` (`str`), số khách `n` (`str` chuyển sang `int` từ `1` đến `10`) | Cấp vé `CTxxxx` tăng dần cho cả nhóm, thêm vào cuối hàng và in `Đã cấp vé <đầu> đến <cuối>.` (hoặc `Đã cấp vé <mã>.` nếu 1 khách) | `n` ngoài `1`–`10`, chữ hoặc rỗng -> `Lỗi: Số khách phải từ 1 đến 10`; không đủ chỗ cho cả nhóm (ví dụ còn 4 chỗ mà nhập 5) -> `Lỗi: Hàng chờ chỉ còn 4 chỗ` và không thêm ai |
| 3. Cabin rời ga | Chọn `3` (`str`) | Lấy tối đa `CABIN = 6` khách đầu hàng và in `Cabin chở: <danh sách vé>` (nếu còn ít hơn 6 khách thì chở hết số khách đang chờ) | Hàng chờ đang trống -> `Lỗi: Không có khách đang chờ` |
| 4. Chọn giải pháp hàng chờ | Chọn `4` (`str`), chọn giải pháp ở menu phụ (`str`: `"1"` hoặc `"2"`) | Chuyển sang `QueueV1` hoặc `QueueV2` cùng sức chứa, giữ nguyên khách và thứ tự, in `Đang dùng giải pháp <1\|2>, giữ <k> khách.` | Nhập menu phụ khác `"1"`, `"2"` -> `Lựa chọn không hợp lệ.` (giữ nguyên giải pháp hiện tại) |
| 5. Đo so sánh hai giải pháp | Chọn `5` (`str`) | In bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho `n = 20000, 40000, 80000` | Dữ liệu lớn `n = 100.000` chạy xong hai vòng thêm đầy lấy hết dưới 1 giây |
| 6. Thoát | Chọn `6` (`str`) | `Cáp treo dừng hoạt động. Tạm biệt!` | Nhập menu chính ngoài `1`–`6` -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

Khởi tạo `station = make_station()` (mặc định dùng `QueueV1(12)`, đã có 8 khách từ `CT0001` đến `CT0008`), sau đó lặp vô hạn để in menu 6 chức năng và đọc lựa chọn:
- Chọn `1`: lấy danh sách vé qua `station.queue.items()`, in các vé hiện có (hoặc `Hàng chờ đang trống.`) và dòng `Đang chờ <size>/<capacity> khách` kèm ` (đầy)` nếu `is_full()`.
- Chọn `2`: đọc số khách `so_khach`, gọi `join(station, so_khach)` để kiểm tra hợp lệ và đủ chỗ cho cả nhóm trước khi cấp vé; hợp lệ thì in vé đã cấp, sai thì bắt `ValueError` và in `Lỗi: <thông báo>`.
- Chọn `3`: gọi `board(station)` để lấy tối đa 6 khách đầu hàng và in `Cabin chở: <các vé>`; nếu hàng rỗng thì bắt `ValueError` và in `Lỗi: Không có khách đang chờ`.
- Chọn `4`: in menu phụ `1. Giải pháp 1 2. Giải pháp 2`; nhập `1` hoặc `2` thì gọi `switch(station, QueueV1/QueueV2)` và in `Đang dùng giải pháp <1|2>, giữ <size> khách.`; nhập sai thì in `Lựa chọn không hợp lệ.`.
- Chọn `5`: gọi `benchmark(SIZES)` đo thời gian chạy `workload` của cả hai giải pháp và in bảng kết quả.
- Chọn `6`: in `Cáp treo dừng hoạt động. Tạm biệt!` và thoát vòng lặp; nhập ngoài `1`–`6` thì báo `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. Hai giải pháp

### Giải pháp 1

Ý tưởng: Dùng một `list` Python động (`self._data = []`) để lưu các khách từ đầu hàng (`index 0`) tới cuối hàng (`index -1`). Khi thêm khách (`enqueue`) thì gọi `append` vào cuối danh sách; khi lấy khách (`dequeue`) thì gọi `pop(0)` ở đầu danh sách.

Sơ đồ vùng lưu trữ sau từng thao tác của Bẫy 1 (`capacity = 3`):
- Khởi tạo: `_data = []`
- Thêm `a`: `_data = ['a']`
- Thêm `b`: `_data = ['a', 'b']`
- Thêm `c`: `_data = ['a', 'b', 'c']` (đầy `3/3`)
- Lấy `a` (`pop(0)`): trả về `'a'`, dời `'b'` và `'c'` sang trái 1 ô -> `_data = ['b', 'c']`
- Thêm `d` (`append('d')`): `_data = ['b', 'c', 'd']`

Mã giả:

    lớp QueueV1(capacity):
        khởi_tạo(capacity):
            self.capacity = capacity
            self._data = []
        enqueue(value):
            nếu len(self._data) == self.capacity: báo ValueError("Hàng chờ đã đầy")
            self._data.append(value)
        dequeue():
            nếu len(self._data) == 0: báo IndexError("hàng đợi rỗng")
            trả về self._data.pop(0)
        peek():
            nếu len(self._data) == 0: báo IndexError("hàng đợi rỗng")
            trả về self._data[0]
        size(): trả về len(self._data)
        is_full(): trả về len(self._data) == self.capacity
        items(): trả về bản sao list của self._data

Số phần tử bị dời mỗi lần lấy: Khi hàng chờ đang có $k$ khách, thao tác `pop(0)` phải dời toàn bộ **$k - 1$** phần tử phía sau sang trái 1 ô (tối đa $n - 1$ phần tử khi khu chờ đầy $n$ chỗ), nên mất $O(n)$.

### Giải pháp 2

Ý tưởng: Cài đặt mảng vòng (circular buffer) bằng một `list` có kích thước cố định tạo duy nhất một lần (`self._data = [None] * capacity`), kết hợp chỉ số đầu hàng `self._head = 0` và số khách hiện tại `self._count = 0`. Vị trí cuối để thêm khách mới được tính bằng `(self._head + self._count) % self.capacity`, còn khi lấy khách chỉ cần đọc tại `self._head`, gán lại `None` và tăng `self._head = (self._head + 1) % self.capacity` mà không dời bất kỳ phần tử nào.

Sơ đồ vùng lưu trữ sau từng thao tác của Bẫy 1 (`capacity = 3`):
- Khởi tạo: `_data = [None, None, None]`, `_head = 0`, `_count = 0`
- Thêm `a` (vị trí `(0 + 0) % 3 = 0`): `_data = ['a', None, None]`, `_head = 0`, `_count = 1`
- Thêm `b` (vị trí `(0 + 1) % 3 = 1`): `_data = ['a', 'b', None]`, `_head = 0`, `_count = 2`
- Thêm `c` (vị trí `(0 + 2) % 3 = 2`): `_data = ['a', 'b', 'c']`, `_head = 0`, `_count = 3` (đầy)
- Lấy `a` (tại `_head = 0`): trả về `'a'`, xóa ô 0 -> `_data = [None, 'b', 'c']`, `_head = 1`, `_count = 2`
- Thêm `d` (vị trí `(1 + 2) % 3 = 0`): `_data = ['d', 'b', 'c']`, `_head = 1`, `_count = 3` (duyệt từ `_head = 1` qua 3 ô ra `['b', 'c', 'd']`)

Mã giả:

    lớp QueueV2(capacity):
        khởi_tạo(capacity):
            self.capacity = capacity
            self._data = [None] * capacity
            self._head = 0
            self._count = 0
        enqueue(value):
            nếu self._count == self.capacity: báo ValueError("Hàng chờ đã đầy")
            vi_tri = (self._head + self._count) % self.capacity
            self._data[vi_tri] = value
            self._count = self._count + 1
        dequeue():
            nếu self._count == 0: báo IndexError("hàng đợi rỗng")
            gia_tri = self._data[self._head]
            self._data[self._head] = None
            self._head = (self._head + 1) % self.capacity
            self._count = self._count - 1
            trả về gia_tri
        peek():
            nếu self._count == 0: báo IndexError("hàng đợi rỗng")
            trả về self._data[self._head]
        size(): trả về self._count
        is_full(): trả về self._count == self.capacity
        items(): trả về [self._data[(self._head + i) % self.capacity] với i từ 0 đến self._count - 1]

Số phần tử bị dời mỗi lần lấy: **0 phần tử** (chỉ cập nhật chỉ số `_head` và `_count` trong thời gian $O(1)$).

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `dequeue`: $O(n)$, hai vòng đầy–rỗng tốn $O(n^2)$ (1316,2 ms với $n = 80.000$) | Mọi thao tác trừ `items()` đều $O(1)$, hai vòng đầy–rỗng tốn $O(n)$ (185,8 ms với $n = 80.000$) |
| Bộ nhớ | $O(k)$ theo số khách thực tế đang đứng chờ (tối đa $O(n)$ khi đầy) | $O(n)$ cố định ngay từ lúc khởi tạo (`[None] * capacity`, ~640 KB cho 80.000 chỗ) |
| Độ dễ đọc | Rất dễ đọc, dùng thẳng `append` và `pop(0)` | Khá dễ đọc nếu nắm phép chia lấy dư `% capacity` để quay vòng chỉ số |
| Dễ bảo trì | Đơn giản, ít biến trạng thái | Cần đồng bộ chính xác `_head`, `_count` và phép chia lấy dư khi sửa đổi |
| Phù hợp ngày lễ | Kém phù hợp — chậm tăng theo bậc hai khi khu chờ trực tuyến lên tới hàng chục nghìn chỗ | Rất phù hợp — ổn định ở $O(1)$ cho mọi lượt thêm/lấy kể cả 100.000 chỗ |

Phiên bản Python, máy đo: Python 3.10.16

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 20.000 | 98.3 | 43.3 |
| 40.000 | 329.7 | 88.9 |
| 80.000 | 1316.2 | 185.8 |

Lựa chọn và lý do: Chọn Giải pháp 2 (`QueueV2`) vì khu chờ cáp treo Vinpearl đã biết trước sức chứa tối đa `capacity`, mảng vòng cố định giúp mọi thao tác xếp hàng và lên cabin đều đạt $O(1)$ thực sự (nhanh hơn Giải pháp 1 hơn 7 lần ở mốc 80.000 chỗ và xử lý 100.000 chỗ trong chưa tới 0,25 giây) mà không tốn chi phí cấp phát lại hay dời phần tử trong ngày lễ cao điểm.