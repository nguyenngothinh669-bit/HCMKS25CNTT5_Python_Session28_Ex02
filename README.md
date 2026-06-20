# Phân Tích Edge Cases (Bẫy Dữ Liệu Nâng Cao)
## Hệ Thống Quản Lý Nội Dung E-Learning Rikkei Education

Tài liệu này phân tích chi tiết 4 nhóm bẫy dữ liệu được yêu cầu trong đề bài, bao gồm: nguyên nhân phát sinh lỗi, vị trí cần đặt cơ chế kiểm tra, cách xử lý bằng Python, và lý do thiết kế.

---

## Bẫy 1 — Khởi tạo lớp trừu tượng trực tiếp

### Mô tả lỗi
Nếu lập trình viên (vô tình hoặc cố ý) viết:
```python
lesson = BaseLesson()
```
thì một đối tượng "bài học" không xác định loại (không phải Video, không phải Coding, không phải Hybrid) sẽ được tạo ra. Đối tượng này không có cách tính điểm (`calculate_completion_score`) cụ thể, phá vỡ toàn bộ logic nghiệp vụ của hệ thống.

### Nguyên nhân kỹ thuật
`BaseLesson` chỉ đóng vai trò là **bộ khung chuẩn (contract)** định nghĩa các hành vi mà mọi bài học *phải có*, nhưng không tự mình biết cách thực hiện hành vi đó (vì mỗi loại bài học tính điểm khác nhau). Đây là bản chất của **Abstract Base Class (ABC)**.

### Cách xử lý
- Cho `BaseLesson` kế thừa từ `abc.ABC`.
- Đánh dấu `calculate_completion_score()` và `update_content()` bằng decorator `@abstractmethod`.
- Khi đó, Python tự động chặn việc khởi tạo (instantiate) trực tiếp lớp này:

```python
from abc import ABC, abstractmethod

class BaseLesson(ABC):
    @abstractmethod
    def calculate_completion_score(self):
        pass

    @abstractmethod
    def update_content(self, new_data):
        pass
```

Khi gọi `BaseLesson()`, Python sẽ tự ném ra:
```
TypeError: Can't instantiate abstract class BaseLesson with abstract methods calculate_completion_score, update_content
```

→ **Không cần` try-except` thủ công** vì cơ chế ABC của Python đã tự xử lý ở mức ngôn ngữ. Lập trình viên chỉ cần bắt lỗi này tại tầng Menu (CLI) nếu muốn hiển thị thông báo thân thiện hơn cho người dùng cuối:

```python
try:
    lesson = BaseLesson()
except TypeError as e:
    print(f"Lỗi: Không thể khởi tạo lớp trừu tượng. ({e})")
```

### Tại sao cần thiết
Bảo vệ tính **đóng gói thiết kế (encapsulation of design)** — đảm bảo mọi bài học thực tế trong hệ thống luôn thuộc một loại cụ thể (Video, Coding, Hybrid), tránh tình trạng tồn tại các đối tượng "bài học rỗng" không có hành vi xác định, gây lỗi không kiểm soát khi tính điểm hoặc đồng bộ dữ liệu.

---

## Bẫy 2 — Nhập sai số liệu thời lượng hoặc thông số kỹ thuật

### Mô tả lỗi
Khi cấu hình bài học, người dùng có thể nhập:
- `duration_minutes <= 0` (thời lượng bằng 0 hoặc âm)
- `number_of_testcases <= 0` (số testcase bằng 0 hoặc âm)

Nếu không kiểm tra, các giá trị vô lý này sẽ làm sai lệch hoàn toàn công thức tính điểm (`calculate_completion_score`), ví dụ điểm thưởng có thể ra số âm hoặc bằng 0 một cách vô lý.

### Vị trí cần đặt kiểm tra
Đặt validation tại:
1. **Setter cập nhật thời lượng** (hàm nội bộ được gọi từ `update_content()` của `VideoLesson` và `CodingChallenge`).
2. **Hàm nhập số lượng testcase** trong `CodingChallenge.update_content()`.
3. Tại tầng Menu (CLI), trước khi truyền dữ liệu xuống đối tượng, để tránh vòng lặp lỗi vô hạn.

### Cách xử lý
```python
def _set_duration(self, minutes):
    if minutes <= 0:
        raise ValueError(
            "Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0"
        )
    self.__duration_minutes = minutes
```

Tại Menu, bao bằng `try...except ValueError`:
```python
try:
    new_duration = int(input("Nhập thời lượng mới (phút): "))
    lesson._set_duration(new_duration)
except ValueError as e:
    print(f"Lỗi: {e}")
```

### Tại sao cần thiết
- Đảm bảo **tính nhất quán dữ liệu (data integrity)**: thời lượng và số testcase là các đại lượng vật lý/nghiệp vụ luôn phải dương.
- Ngăn chặn lỗi dây chuyền (cascading error): nếu giá trị sai lọt qua được, công thức tính điểm `base_completion_points + (duration_minutes * 0.5)` hoặc `base_completion_points * number_of_testcases * difficulty_multiplier` sẽ trả về kết quả vô nghĩa (điểm âm, điểm 0), ảnh hưởng trực tiếp đến trải nghiệm và uy tín hệ thống tính XP cho học viên.

---

## Bẫy 3 — Lỗi kiểu dữ liệu khi Operator Overloading (`__add__`, `__lt__`)

### Mô tả lỗi
Khi học viên hoặc hệ thống thực hiện:
```python
total = lesson_a + 5          # cộng với số nguyên
total = lesson_a + "abc"      # cộng với chuỗi
result = lesson_a < "video"   # so sánh với chuỗi
```
Nếu không kiểm tra kiểu dữ liệu, Python sẽ cố gắng truy cập `other.duration_minutes` trên một `int` hoặc `str` không có thuộc tính này → ném `AttributeError` không kiểm soát, làm crash chương trình.

### Nguyên nhân kỹ thuật
`__add__` và `__lt__` được thiết kế để chỉ hoạt động giữa hai đối tượng **cùng kế thừa từ `BaseLesson`**. Khi đối số bên phải (`other`) không thuộc kiểu này, phương thức không có khả năng xử lý logic — đây chính là trường hợp chuẩn để trả về `NotImplemented` (không phải raise exception trực tiếp).

### Cách xử lý
```python
def __add__(self, other):
    if not isinstance(other, BaseLesson):
        return NotImplemented
    return self.duration_minutes + other.duration_minutes

def __lt__(self, other):
    if not isinstance(other, BaseLesson):
        return NotImplemented
    return self.duration_minutes < other.duration_minutes
```

### Tại sao trả về `NotImplemented` mà không phải raise lỗi trực tiếp
- `NotImplemented` là **quy ước chuẩn của Python** cho các toán tử nạp chồng (dunder methods). Khi trả về giá trị này, Python sẽ tự động:
  1. Thử gọi phương thức đối ứng phía bên kia (ví dụ `other.__radd__(self)`).
  2. Nếu vẫn không xử lý được, Python mới tự ném ra `TypeError: unsupported operand type(s)` với thông báo rõ ràng, dễ debug hơn so với một `AttributeError` mơ hồ.
- Nếu raise `TypeError` thủ công ngay trong `__add__`, ta sẽ chặn đứng khả năng Python thử các cơ chế dự phòng khác — vi phạm best practice của ngôn ngữ.

### Tại sao cần thiết
Đảm bảo **tính an toàn kiểu (type safety)** cho các phép toán tổng hợp dữ liệu (tính tổng thời lượng khóa học, sắp xếp bài học theo độ dài), tránh crash hệ thống khi có dữ liệu đầu vào không đồng nhất từ các module khác.

---

## Bẫy 4 — Sai lệch phương thức trong Duck Typing (đồng bộ Cloud)

### Mô tả lỗi
Hàm toàn cục `sync_to_cloud(cloud_service, lesson)` giả định rằng `cloud_service` luôn có phương thức `upload_lesson(lesson)`. Nếu truyền vào một đối tượng không tuân thủ "giao diện ngầm định" này (ví dụ một class không có hàm `upload_lesson`, hoặc truyền nhầm một con số/chuỗi), hệ thống sẽ ném `AttributeError` ngay tại thời điểm gọi hàm, làm gián đoạn luồng đồng bộ.

### Nguyên nhân kỹ thuật
Duck Typing trong Python **không kiểm tra kiểu (type-checking) tại thời điểm khai báo**, mà chỉ kiểm tra hành vi (phương thức) tại **thời điểm gọi (runtime)** — "If it walks like a duck and quacks like a duck, it's a duck". Điều này mang lại sự linh hoạt nhưng đồng nghĩa với việc lỗi chỉ phát hiện được khi chương trình đang chạy, không phải lúc biên dịch.

### Cách xử lý
```python
def sync_to_cloud(cloud_service, lesson):
    try:
        cloud_service.upload_lesson(lesson)
    except AttributeError:
        print(
            "Dịch vụ lưu trữ đám mây không hợp lệ hoặc chưa ký kết chứng chỉ API liên thông"
        )
```

### Tại sao cần thiết
- Cho phép hệ thống Core LMS **không cần biết trước** cloud_service thuộc class cụ thể nào (`AWSS3StorageService`, `GoogleCloudStorageService`, hay tương lai là `AzureBlobStorageService`...), chỉ cần đối tượng đó "biết" hàm `upload_lesson`.
- Việc bọc `try...except AttributeError` là **lớp bảo vệ cuối cùng (fail-safe)**, đảm bảo nếu trong tương lai có module mới được tích hợp sai hoặc thiếu phương thức, hệ thống chỉ báo lỗi nghiệp vụ rõ ràng cho người vận hành thay vì crash toàn bộ chương trình.

---

## Tổng Kết Bảng Ánh Xạ Bẫy Dữ Liệu

| Bẫy | Loại lỗi Python | Vị trí xử lý | Cơ chế OOP liên quan |
|---|---|---|---|
| 1. Khởi tạo lớp trừu tượng | `TypeError` (tự động từ `abc`) | Constructor `BaseLesson` | Abstract Base Class |
| 2. Số liệu âm/bằng 0 | `ValueError` (raise thủ công) | Setter / `update_content()` | Encapsulation, Property |
| 3. Sai kiểu dữ liệu khi Overloading | `NotImplemented` → Python tự raise `TypeError` | `__add__`, `__lt__` | Operator Overloading |
| 4. Thiếu phương thức Duck Typing | `AttributeError` (bắt bằng try-except) | `sync_to_cloud()` | Duck Typing |

**Nguyên tắc chung:** Mỗi bẫy dữ liệu tương ứng với một cơ chế OOP cụ thể trong yêu cầu đề bài — việc xử lý đúng từng bẫy không chỉ giúp chương trình không bị crash, mà còn thể hiện rõ học viên đã hiểu **bản chất vận hành** của ABC, Encapsulation, Operator Overloading và Duck Typing, không chỉ áp dụng máy móc cú pháp.