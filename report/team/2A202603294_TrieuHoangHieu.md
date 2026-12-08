# Báo cáo cá nhân Day 22 OMS — Triệu Hoàng Hiếu

- MSSV: 2A202603294
- Nhóm: HIEUDUNG, nhóm 2, L2B, ca chiều (class-b)
- Trạng thái: bản nháp đã được đối chiếu với lượt của Dũng và chốt trong exports/after (xem mục Cập nhật sau review chéo).

## Phần việc phụ trách

- OMS lần đầu: d22_wb01.jpg–d22_wb10.jpg.
- Pose lần đầu: d22_wb01.jpg, d22_wb03.jpg, d22_wb04.jpg, d22_wb05.jpg.
- OMS độc lập lần hai: d22_wb11.jpg, d22_wb13.jpg, d22_wb15.jpg, d22_wb17.jpg.
- Pose độc lập lần hai: d22_wb08.jpg, d22_wb13.jpg, d22_wb20.jpg.
- Review chéo phần của Hà Huy Dũng; tổng hợp XML, kiểm tra và bàn giao repo.

## Đóng góp và kiểm chéo

Đã chuẩn bị môi trường .venv Python 3.12 và cài các dependency theo requirements.txt. Bộ kiểm thử của repo chạy thành công: 33 tests passed. Preflight không báo vấn đề cấu hình; kết quả này không chứng minh nhãn đã đầy đủ hoặc CVAT đã sẵn sàng.

Đã cài gói class-b-student bằng install-pack: kiểm SHA-256 của đủ 20 ảnh, tạo work/images.jsonl và qc/pack_manifest.jsonl. Đã cập nhật danh sách và phân công hai thành viên trong TEAM.md.

Đã dùng CVAT local 2.81.0 tại http://localhost:8080, tài khoản hieuwewe123. Tạo task OMS gồm 20 ảnh, segment size 5, overlap 0; task Pose gồm đúng 8 ảnh, segment size 4, overlap 0. Nhập prelabel vào phạm vi w11–w20 cho Dũng sửa. Các task độc lập bắt đầu từ ảnh, không dùng nhãn prelabel làm đáp án.

Đã tạo và nhập bản gán nháp cho phần được phân công:

| Phần | Ảnh | Nhãn | Checker cục bộ |
|---|---|---|---|
| OMS lần đầu | w01–w10 | 16 box | 0 ERROR, 3 REVIEW |
| Pose lần đầu | w01, w03, w04, w05 | 5 skeleton | 0 ERROR, 0 REVIEW |
| OMS độc lập | w11, w13, w15, w17 | 11 box | 0 ERROR, 3 REVIEW |
| Pose độc lập | w08, w13, w20 | 4 skeleton | 0 ERROR, 0 REVIEW |

Các kết quả trên chỉ xác nhận cấu trúc và quy tắc checker, không chứng minh tọa độ hay độ đầy đủ đã đạt chuẩn chấm. Nhãn được Codex đề xuất từ việc quan sát ảnh; cần Hiếu và Dũng kiểm lại trên ảnh gốc. Bản tăng sáng chỉ dùng để quan sát cục bộ, task giữ nguyên JPEG gốc.

Các ca cần chú ý khi review:

- w01: ảnh tối, cần kiểm sát box và các mốc pose, đặc biệt khuôn mặt và hông bị che.
- w03: tay người bên trái bị người bên phải che; kiểm cờ occluded và tọa độ các điểm khuất.
- w04, w05, w08: trẻ đã đặt age=child và can_review=true; checker báo R_PENDING đúng theo cờ này. Không tắt cờ chỉ để hết REVIEW.
- w05: trẻ sơ sinh bị tay cầm ghế che; cần kiểm lại phạm vi pose và mốc đầu.
- w13 (độc lập): trẻ nằm ngược trong ghế, mặt khó quan sát; mốc mũi hiện để occluded và phải được người review xác nhận scope/tọa độ trước khi chốt.
- w10: gán vật rời trên S3 là item; cần xác nhận ranh giới vật thể trên ảnh tối.

Tại mốc nháp ban đầu chưa đối chiếu với bản của Dũng. Kết quả tổng hợp và review về sau được ghi ở mục cập nhật bên dưới, không thay đổi bản ghi tiến độ ban đầu.

## Bằng chứng

- TEAM.md: danh sách và phạm vi phân công.
- qc/pack_manifest.jsonl: manifest nguyên gốc của 20 ảnh ca chiều.
- work/images.jsonl: manifest dùng cục bộ cho checker, không đưa lên Git.
- Lệnh đã chạy: `.venv\Scripts\python.exe -m pytest -q` và `.venv\Scripts\python.exe -m oms_lab preflight --config config/lab.yaml`.
- Lệnh cài gói: `.venv\Scripts\python.exe -m oms_lab install-pack --pack C:\Users\Acer\Downloads\class-b-student`.
- Task OMS chung: http://localhost:8080/tasks/58 (phần w11–w20 hiện vẫn là prelabel cần Dũng sửa).
- Task Pose chung: http://localhost:8080/tasks/59 (phần của Dũng chưa gán).
- Task OMS độc lập của Hiếu: http://localhost:8080/tasks/60.
- Task Pose độc lập của Hiếu: http://localhost:8080/tasks/61.
- Task OMS độc lập của Dũng: http://localhost:8080/tasks/62 (chưa gán).
- Bản nháp XML phần Hiếu: work/hieu/oms_first.xml, pose_first.xml, oms_independent.xml, pose_independent.xml. Đây là tệp cục bộ, không phải bốn XML nộp nhóm.
- Báo cáo checker cục bộ: reports/hieu/oms_first, pose_first, oms_independent, pose_independent.
- Đã đọc lại dữ liệu qua API CVAT: task 58 có 35 box (16 box phần Hiếu và 19 box prelabel); task 59 có 5 skeleton; task 60 có 11 box; task 61 có 4 skeleton; task 62 chưa có nhãn. Bằng chứng cục bộ: work/hieu/cvat_verification.json.

## Cập nhật sau review chéo (do Hà Huy Dũng ghi)

Theo khai báo quy trình của Dũng, lượt gán riêng đã hoàn thành trước khi mở XML của Hiếu. Checker không xác nhận được mốc này. Bản nháp trong ZIP gửi Dũng đã được đưa vào bài nộp như sau:

- `hieu_oms_first.xml` (w01–w10) và `hieu_pose_first.xml` (w01, w03, w04, w05) nằm trong `exports/before/`.
- Bản độc lập `hieu_oms_independent.xml` và `hieu_pose_independent.xml` được lưu trong `exports/independent/` để đối chiếu.

Kết quả đối chiếu:

- OMS độc lập w11/w13/w15/w17 so với lượt đầu của Dũng: 10/11 cặp đạt ngưỡng IoU, không lệch seat, age, belt hay `can_review`.
- Ca lệch duy nhất là box trẻ w13 (IoU 0,62); reviewer chốt theo ảnh.

Thay đổi trong `exports/after` với phần w01–w10:

- w08: thu box trẻ S3 để không lấn cánh ghế.
- w10: thêm item S5 bị sót.
- Ghế trẻ có người: đặt `occluded=1` theo quy ước chung của nhóm.

Pose w01, w03, w04, w05 giữ nguyên. Chi tiết trong `qc/review_log.csv` và `report/team/group_report.md`. Hiếu cần tự đọc lại và xác nhận các thay đổi này trước khi nộp LMS.

## Hoàn thiện hồ sơ và xuất CVAT

Codex hỗ trợ rà lại box trên 20 ảnh và các điểm pose trên 8 ảnh, sửa lỗi đếm skeleton và bỏ suy đoán tỷ lệ lỗi tối đa khi chưa có gold trong báo cáo nhóm. Các rủi ro w10/w13 vẫn được ghi rõ, không đổi thành kết luận chắc chắn bằng checker.

Đã nhập XML tổng hợp vào bốn task local riêng: before OMS 63, before Pose 64, after OMS 65, after Pose 66. Xuất CVAT for images 1.1 không kèm ảnh, bỏ metadata và đối chiếu bảo toàn nội dung nhãn trước/sau export. Mỗi bản OMS có 20 ảnh, pose có 8 ảnh. Trình tự này ghi nhận bước xuất cuối, không thay thế bằng chứng về lịch sử gán độc lập.

Có sử dụng Codex để hỗ trợ setup, đọc guideline, phân công, đề xuất nhãn từ ảnh, nhập bản nháp qua CVAT SDK và soạn hồ sơ. Hai thành viên chịu trách nhiệm kiểm lại nhãn trên ảnh và cập nhật báo cáo theo công việc thực tế.
