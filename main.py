from abc import ABC, abstractmethod

class BaseLesson(ABC):
    """
    Abstract Base Class: Khuôn mẫu chuẩn cho mọi bài học.
    Kế thừa ABC (Abstract Base Classes) để chặn khởi tạo trực tiếp.
    """
    platform_name = "Rikkei Academy LMS"
    base_completion_points = 10

    def __init__(self, lesson_code, title, **kwargs):
        # Validate đầu vào
        if not self.validate_lesson_code(lesson_code):
            raise ValueError("Mã bài học không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng LMS.")
        
        self.lesson_code = lesson_code
        self.title = title.strip().upper()  # Chuẩn hóa tiêu đề
        self.__duration_minutes = 0         # Private Attribute: Đóng gói thời lượng
        super().__init__(**kwargs)          # Truyền kwargs theo chuỗi MRO

    @property
    def duration_minutes(self):
        """
        @property: Biến phương thức thành thuộc tính chỉ đọc (read-only).
        Bảo vệ self.__duration_minutes khỏi việc bị sửa đổi tự do bên ngoài.
        """
        return self.__duration_minutes

    def add_duration(self, minutes):
        """ Phương thức an toàn để cập nhật thời lượng. """
        if minutes <= 0:
            raise ValueError("Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0")
        self.__duration_minutes += minutes

    @abstractmethod
    def calculate_completion_score(self):
        """
        @abstractmethod: Bắt buộc mọi lớp con phải tự triển khai logic tính điểm.
        """
        pass

    @abstractmethod
    def update_content(self, new_data):
        pass

    def __add__(self, other):
        # Overloading (+): Cộng gộp thời lượng
        if not isinstance(other, BaseLesson):
            return NotImplemented
        return self.duration_minutes + other.duration_minutes

    def __lt__(self, other):
        # Overloading (<): So sánh thời lượng bài học
        if not isinstance(other, BaseLesson):
            return NotImplemented
        return self.duration_minutes < other.duration_minutes

    @staticmethod
    def validate_lesson_code(lesson_code):
        """
        @staticmethod: Hàm tĩnh không truy cập biến instance (self) hay class (cls).
        Dùng cho các logic tiện ích chung.
        """
        return len(lesson_code) == 10 and lesson_code.startswith("LMS")

    @classmethod
    def update_base_points(cls, new_points):
        """
        @classmethod: Tương tác với thuộc tính của toàn bộ Class (cls).
        """
        if new_points > 0:
            cls.base_completion_points = new_points


class VideoLesson(BaseLesson):
    def __init__(self, lesson_code, title, video_quality="1080p", **kwargs):
        super().__init__(lesson_code=lesson_code, title=title, **kwargs)
        self.video_quality = video_quality
        self.view_count = 0

    def calculate_completion_score(self):
        return self.base_completion_points + (self.duration_minutes * 0.5)

    def update_content(self, new_data):
        self.video_quality = str(new_data)

    def play_video(self):
        self.view_count += 1


class CodingChallenge(BaseLesson):
    def __init__(self, lesson_code, title, difficulty_multiplier=1.5, **kwargs):
        super().__init__(lesson_code=lesson_code, title=title, **kwargs)
        self.number_of_testcases = 0
        self.difficulty_multiplier = difficulty_multiplier

    def calculate_completion_score(self):
        return self.base_completion_points * self.number_of_testcases * self.difficulty_multiplier

    def update_content(self, new_data):
        if int(new_data) <= 0:
            raise ValueError("Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0")
        self.number_of_testcases = int(new_data)


class HybridAssessment(VideoLesson, CodingChallenge):
    """
    Multiple Inheritance: Đa kế thừa
    MRO: HybridAssessment -> VideoLesson -> CodingChallenge -> BaseLesson -> object
    """
    def __init__(self, lesson_code, title, video_quality="1080p", difficulty_multiplier=2.0, **kwargs):
        super().__init__(lesson_code=lesson_code, title=title, 
                         video_quality=video_quality, 
                         difficulty_multiplier=difficulty_multiplier, **kwargs)

    def calculate_completion_score(self):
        # Tích hợp cơ chế tính điểm của cả VideoLesson và CodingChallenge
        video_points = self.duration_minutes * 0.5
        coding_points = self.base_completion_points * self.number_of_testcases * self.difficulty_multiplier
        return self.base_completion_points + video_points + coding_points

    def update_content(self, new_data):
        # Tái sử dụng logic cập nhật testcase từ CodingChallenge
        CodingChallenge.update_content(self, new_data)


class AWSS3StorageService:
    def upload_lesson(self, lesson):
        print("\n[Hệ thống AWS S3]: Đang khởi tạo luồng băng thông kết nối tới LMS...")
        print("Xác thực dịch vụ bằng Duck Typing thành công!")
        print(f"Hệ thống lưu trữ đám mây đã upload toàn bộ tài nguyên của bài học {lesson.lesson_code} lên cụm máy chủ an toàn AWS.")

class GoogleCloudStorageService:
    def upload_lesson(self, lesson):
        print("\n[Hệ thống Google Cloud]: Đang khởi tạo luồng băng thông kết nối tới LMS...")
        print("Xác thực dịch vụ bằng Duck Typing thành công!")
        print(f"Hệ thống lưu trữ đám mây đã upload toàn bộ tài nguyên của bài học {lesson.lesson_code} lên Google Cloud Storage.")

class InvalidCloudService:
    # Lớp giả lập để test bẫy lỗi Duck Typing (Không có hàm upload_lesson)
    pass

def sync_to_cloud(cloud_service, lesson):
    """ Hàm minh họa Duck Typing: Không cần kiểm tra kiểu (type) của cloud_service """
    try:
        cloud_service.upload_lesson(lesson)
    except AttributeError:
        print("\nLỗi: Dịch vụ lưu trữ đám mây không hợp lệ hoặc chưa ký kết chứng chỉ API liên thông.")


def get_lesson_by_code(lessons, code):
    for l in lessons:
        if l.lesson_code == code:
            return l
    return None

def main():
    lessons = []
    current_lesson = None

    try:
        _ = BaseLesson("LMS0000000", "TEST")
    except TypeError:
        pass 

    while True:
        print("\n===== RIKKEI ACADEMY LMS SIMULATOR PRO =====")
        print("1. Khởi tạo bài học mới (Chọn loại bài học nội dung)")
        print("2. Xem thông tin bài học & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Cập nhật thời lượng & Nội dung bài học (Tính đa hình)")
        print("4. Xem chi tiết điểm thưởng hoàn thành bài học")
        print("5. Kiểm tra gộp thời lượng & So sánh độ dài bài học (Overloading)")
        print("6. Đồng bộ bài giảng lên Nền tảng Đám mây (Duck Typing)")
        print("7. Thoát chương trình")
        print("============================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == '1':
            print("\n--- CHỌN LOẠI BÀI HỌC KHỞI TẠO ---")
            print("1. Video Lesson (Bài học Video Lý Thuyết)")
            print("2. Coding Challenge (Bài tập Thực Hành Code)")
            print("3. Hybrid Assessment (Bài Kiểm Tra Tổng Hợp)")
            
            lesson_type = input("Chọn loại bài học (1-3): ").strip()
            code = input("Nhập mã bài học 10 ký tự: ").strip()
            title = input("Nhập tiêu đề bài học: ").strip()

            try:
                if lesson_type == '1':
                    new_lesson = VideoLesson(code, title)
                    lessons.append(new_lesson)
                    current_lesson = new_lesson
                    print(f"\nKhởi tạo bài học Video thành công!\nTiêu đề bài học: {new_lesson.title}")
                elif lesson_type == '2':
                    new_lesson = CodingChallenge(code, title)
                    lessons.append(new_lesson)
                    current_lesson = new_lesson
                    print(f"\nKhởi tạo Coding Challenge thành công!\nTiêu đề bài học: {new_lesson.title}")
                elif lesson_type == '3':
                    new_lesson = HybridAssessment(code, title)
                    lessons.append(new_lesson)
                    current_lesson = new_lesson
                    print(f"\nKhởi tạo Hybrid Assessment thành công!\nTiêu đề bài học: {new_lesson.title}")
                else:
                    print("Lựa chọn loại bài học không hợp lệ.")
            except ValueError as e:
                print(e) 

        elif choice == '2':
            if not current_lesson:
                print("Lỗi: Chưa có bài học nào được chọn hoặc khởi tạo.")
                continue
                
            print("\n--- THÔNG TIN BÀI HỌC HIỆN TẠI ---")
            print(f"Loại bài học: {current_lesson.__class__.__name__}")
            print(f"Nền tảng: {current_lesson.platform_name}")
            print(f"Mã bài học: {current_lesson.lesson_code}")
            print(f"Tiêu đề bài học: {current_lesson.title}")
            print(f"Thời lượng bài học: {current_lesson.duration_minutes} phút")
            
            if hasattr(current_lesson, 'video_quality'):
                print(f"Chất lượng video: {current_lesson.video_quality}")
            if hasattr(current_lesson, 'number_of_testcases'):
                print(f"Số lượng testcase lập trình: {current_lesson.number_of_testcases} bài")
                
            print(f"\n[Kiểm tra MRO (Thứ tự tìm kiếm phương thức)]:")
            for mro_cls in current_lesson.__class__.__mro__:
                print(" ->", mro_cls.__name__)

        elif choice == '3':
            if not current_lesson:
                print("Lỗi: Chưa có bài học nào được chọn hoặc khởi tạo.")
                continue

            print("\n--- CẬP NHẬT NỘI DUNG & THỜI LƯỢNG ---")
            print("1. Giả lập học viên tăng lượt xem video (Chỉ dành cho Video/Hybrid)")
            print("2. Cập nhật thông số bài học (Thời lượng, testcase...)")
            task = input("Chọn tác vụ (1-2): ").strip()

            if task == '1':
                if hasattr(current_lesson, 'play_video'):
                    current_lesson.play_video()
                    print("\nGhi nhận thành công! Học viên đã xem video bài học.")
                    print(f"Tổng số lượt xem hiện tại: {current_lesson.view_count} lượt.")
                else:
                    print("Lỗi: Bài học này không phải là bài học dạng Video.")
            elif task == '2':
                if isinstance(current_lesson, (CodingChallenge, HybridAssessment)):
                    val = input("Nhập số lượng testcase kiểm thử mới bổ sung: ")
                else:
                    val = input("Nhập chất lượng video mới (vd: 4K, 1080p): ")
                
                try:
                    current_lesson.update_content(val)
                    
                    if current_lesson.duration_minutes == 0:
                        current_lesson.add_duration(45)

                    print("\nCập nhật thông số thành công!")
                    if hasattr(current_lesson, 'number_of_testcases'):
                        print(f"Số lượng testcase hiện tại trên hệ thống: {current_lesson.number_of_testcases} testcases.")
                except ValueError as e:
                    print(f"Lỗi: {e}")

        elif choice == '4':
            if not current_lesson:
                print("Lỗi: Chưa có bài học nào.")
                continue
                
            score = current_lesson.calculate_completion_score()
            
            print("\n--- CHI TIẾT ĐIỂM THƯỞNG HOÀN THÀNH ---")
            print(f"Bài học: {current_lesson.title} (Loại: {current_lesson.__class__.__name__})")
            print(f"Điểm cơ sở hệ thống: {current_lesson.base_completion_points} XP")
            print(f"Thời lượng tích lũy: {current_lesson.duration_minutes} phút")
            if hasattr(current_lesson, 'number_of_testcases'):
                print(f"Số lượng testcase cấu hình: {current_lesson.number_of_testcases} bài")
            print(f"Tổng điểm kinh nghiệm (XP) nhận được khi hoàn thành: {score:,.0f} XP")

        elif choice == '5':
            if not current_lesson:
                print("Lỗi: Chưa có bài học nào.")
                continue
                
            print("\n--- ĐỒNG BỘ & SO SÁNH THỜI LƯỢNG (OPERATOR OVERLOADING) ---")
            print(f"Bài học hiện tại (A): {current_lesson.title} (Thời lượng: {current_lesson.duration_minutes} phút)")
            target_code = input("Nhập mã bài học đối ứng (B) muốn so sánh (vd: LMS0099999): ").strip()
            
            target_lesson = get_lesson_by_code(lessons, target_code)
            
            if not target_lesson:
                print("Không tìm thấy mã bài học này trong hệ thống!")
                continue

            print(f"Bài học đối ứng (B): {target_lesson.title} (Thời lượng: {target_lesson.duration_minutes} phút)")
            
            try:
                is_less = current_lesson < target_lesson
                total_duration = current_lesson + target_lesson
                
                compare_str = "NGẮN HƠN" if is_less else "DÀI HƠN HOẶC BẰNG"
                print(f"[Kết quả So sánh (__lt__)]: Thời lượng bài học A {compare_str} thời lượng bài học B.")
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời lượng học tập của cả 2 bài học là: {total_duration} phút.")
            except Exception as e:
                print("Lỗi Overloading:", e)

        elif choice == '6':
            if not current_lesson:
                print("Lỗi: Chưa có bài học nào.")
                continue
                
            print("\n--- ĐỒNG BỘ BÀI GIẢNG LÊN NỀN TẢNG ĐÁM MÂY ---")
            print("1. Đồng bộ lên máy chủ AWS S3 Storage")
            print("2. Đồng bộ lên máy chủ Google Cloud Storage")
            print("3. Cổng Server Test Lỗi (Invalid Gateway - Demo Bẫy Duck Typing)")
            cloud_choice = input("Chọn dịch vụ lưu trữ (1-3): ").strip()
            
            service = None
            if cloud_choice == '1':
                service = AWSS3StorageService()
            elif cloud_choice == '2':
                service = GoogleCloudStorageService()
            else:
                service = InvalidCloudService()

            sync_to_cloud(service, current_lesson)

        elif choice == '7':
            print("Cảm ơn bạn đã trải nghiệm hệ thống Quản lý Bài học Rikkei Academy LMS Pro!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1-7.")

if __name__ == "__main__":
    main() 
    
   