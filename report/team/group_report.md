# Báo cáo nhóm Day 22 OMS

Nhóm HIEUDUNG (nhóm 2), L2B ca chiều, gói `class-b`. Thành viên và phân công: [TEAM.md](../../TEAM.md). Tổng hợp: Hà Huy Dũng.

## Seat map và bộ dữ liệu

- Ca chiều, gói `class-b-student`, 20 ảnh `d22_wb01.jpg`–`d22_wb20.jpg`, 960×640. `install-pack` đã kiểm SHA-256 đủ 20 ảnh; `qc/pack_manifest.jsonl` giữ nguyên bản do lệnh tạo.
- Seat map `zoe_rear_v1` (`config/seat_maps/zoe_rear.json`): camera nhìn băng sau Renault Zoe. S1/S2 `not_present`; S3 ghế trái ảnh, S4 giữa, S5 ghế phải ảnh. Seat xác định theo chỗ hông đặt lên ghế. Trong 20 ảnh không có ai ngồi giữa nên bản cuối chỉ dùng S3 và S5.
- Dữ liệu: SVIRO (DFKI), ảnh render tổng hợp, giấy phép CC BY-NC-SA 4.0 ([SVIRO.md](../../data/licenses/SVIRO.md)). Không đẩy JPEG của gói lớp, prelabel hay ZIP lên fork (`.gitignore` chặn `data/images/d22_w*.jpg`, `data/prelabels/`, `*.zip`).
- Phạm vi: OMS 20 ảnh; pose 8 ảnh `pose_required=true` (w01, w03, w04, w05, w08, w09, w13, w20); prelabel có lỗi ở w11–w20.

## Before/after và ca khó

### Số liệu

| Bản | Ảnh | Box | Skeleton | ERROR | REVIEW |
|---|---:|---:|---:|---:|---:|
| `work_noisy.xml` (prelabel) | 10 | 19 | 0 | 3 | 1 |
| `exports/before` | 20 | 40 | 10 | 0 | 9 |
| `exports/after` | 20 | 41 | 10 | 0 | 9 |

REVIEW ở bản after gồm 8 `R_PENDING` (8 trẻ bật `can_review`, giữ đúng theo guideline) và 1 `R_SCOPE` (w13). Không có `R_CHILD_REVIEW_FLAG`, `R_DUP_SEAT`, `E_SEAT_LAYOUT`.

### Sửa prelabel w11–w20

Checker chỉ bắt được 4 lỗi của prelabel (w11 S1, w12/w19 thiếu belt, w14 trùng ghế). Kiểm theo ảnh tìm thêm các lỗi checker không thấy:

- Sai lớp: w12 thùng carton gán person; w16 và w19 ba lô gán person adult fastened → item.
- Bỏ sót người: w11 người S5; trẻ ở w13, w17, w18, w20.
- Sai tuổi và box: w15 trẻ trong ghế trẻ gán adult, box rộng sang phải; thiếu child_seat S5.
- Box trùng: w14 hai box person S3 gần như trùng → giữ một.
- Belt: không người nào thấy dây chéo vai–hông. Các box prelabel `fastened` đều sai.

### Hai lượt gán độc lập

Phần Hiếu được đề xuất bằng Codex, nhập vào các task CVAT local riêng và export trước khi bàn giao. Theo báo cáo cá nhân của Dũng, phần Dũng được gán từ JPEG và dựng XML ngoài CVAT, trước khi mở XML của Hiếu. Dũng gán OMS w08 riêng; Hiếu gán OMS w11, w13, w15, w17 và pose w08, w13, w20 riêng. Mốc chưa xem bản kia là thông tin do thành viên khai trong báo cáo, không phải điều checker có thể xác nhận. Sau khi có các bản XML, Dũng đối chiếu bằng `src/agreement.py`. Bốn XML tổng hợp before/after sau đó được nhập và xuất lại qua bốn task CVAT local riêng; thao tác xuất lại này không thay thế hay chứng minh lượt gán độc lập ban đầu.

| Phần | Kết quả |
|---|---|
| OMS w08 (Hiếu lượt đầu ↔ Dũng độc lập) | 3/3 cặp ghép, 3/3 đạt ngưỡng IoU (0,89–0,99), 0 lệch seat/age/belt/can_review, 1 lệch occluded |
| OMS w11, w13, w15, w17 (Dũng lượt đầu ↔ Hiếu độc lập) | 11/11 cặp ghép, 10/11 đạt ngưỡng IoU, 0 box một phía, 0 lệch thuộc tính chấm, 4 lệch occluded |
| Pose w08, w13, w20 | Cùng số skeleton và seat. Lệch trung bình: w08 S3 15 px, w08 S5 23 px, w20 S5 12 px, w13 S3 38 px |

Cách reviewer xử lý (chi tiết trong [review_log.csv](../../qc/review_log.csv)):

- **w13, trẻ sơ sinh trong ghế quay ngược (IoU 0,62).** Ảnh rất tối. Box của Hiếu kéo xuống góc dưới trái, vùng mà ảnh tăng sáng cho thấy là vải hoa văn của vỏ ghế. Chốt box ôm phần thấy được (tất trắng, thân áo hồng). Pose: chỉ 2 điểm visible (hai cổ chân), mốc đầu occluded nên `UNCERTAIN_SCOPE`. Nhóm giữ skeleton và box OMS, ghi review để Coach chấm tay. DECISIONS.md cũng ghi gold có thể thiếu skeleton trẻ sơ sinh.
- **w08, trẻ S3.** Box lượt đầu lấn sang cánh ghế trẻ (xbr 348). Chốt box sát cánh tay (xbr 331).
- **Cờ occluded.** Hai lượt dùng quy ước khác nhau cho ghế trẻ có người ngồi. Nhóm thống nhất: ghế có người = `occluded=1`, ghế trống = 0; người bị cắt bởi khung ảnh không tính là bị che. w11 S5: mảng xám trên đùi là váy, không phải vật che → 0.
- **Pose w08 và w20.** Điểm cùng phía, lệch ≤ 60 px được lấy trung bình hai lượt sau khi mở ảnh kiểm. Hông người lớn w08 đặt ở mép cạp quần (lượt Hiếu sát hơn). Hông trẻ bị tay che → occluded.
- **Review chéo w01–w10 (phần Hiếu).** Bổ sung item S5 bị bỏ sót ở w10 (vật tròn có quai, ảnh tối, cần Coach xác nhận ranh giới). Vệt nắng ở w05/w10 không gán. Belt w01 giữ unknown vì ảnh quá tối. Người đội mũ, mặc quần yếm ở w03 (cùng nhân vật ở w19) giữ adult vì không ngồi ghế trẻ và không có căn cứ khác. Pose w01, w03, w04, w05 khớp ảnh, giữ nguyên.

### Pose chưa đủ scope

| Ảnh | Seat | Visible | Mốc đầu | Trạng thái | Bằng chứng |
|---|---|---:|---|---|---|
| d22_wb13.jpg | S3 | 2 (ID 16, 17) | ID 1 occluded | `UNCERTAIN_SCOPE`, giữ skeleton và box | `reports/after/issues.csv` dòng R_SCOPE; review_log w13 |

Chín skeleton còn lại trong 8 ảnh pose có ≥ 6 điểm visible và mốc đầu, đều có seat trùng box OMS. Tổng cộng có 10 skeleton, trong đó w13 S3 chưa đủ scope. `verify-submission` kiểm cả liên kết skeleton–box.

## QC và quyết định bàn giao

- Phiếu QC 4: [qc/qc_form.csv](../../qc/qc_form.csv). 8/8 mục `yes`, có bằng chứng và người kiểm.
- Review log: [qc/review_log.csv](../../qc/review_log.csv). 41 dòng: 25 fixed, 14 confirmed, 2 ignored, 0 open.

**Đề xuất: Release.** Căn cứ:

1. Bản after: 0 ERROR. Mọi REVIEW còn lại là cờ trẻ bật đúng quy định, hoặc ca scope đã ghi bằng chứng.
2. Trên 5 ảnh gán hai lần, 13/14 cặp box đạt ngưỡng IoU của grader. Không có box chỉ một bên thấy. Seat, age, belt, `can_review` khớp 100% giữa hai lượt. Ca dưới ngưỡng (w13) đã phân xử theo ảnh.
3. Theo kết quả quan sát và review của nhóm, các trẻ nhận diện được đã có box child. Checker không phát hiện được người bị bỏ sót; điều kiện Rework liên quan đến trẻ vẫn cần Coach đối chiếu gold.
4. Rủi ro đã biết: box và pose trẻ w13 trong ảnh tối; item S5 w10 mới thêm khi review. Đây không phải danh sách đầy đủ mọi lỗi có thể có. Chưa có gold nên không xác định được n_bad/n, không khẳng định tỷ lệ lỗi ≤ 5% hay accuracy thuộc tính ≥ 98%. Release chỉ là đề xuất theo bằng chứng nội bộ; quyết định chấm và yêu cầu Hold/Rework theo rubric thuộc Coach.

Belt chưa có gold nên không tính accuracy. Nhóm điền theo bằng chứng nhìn thấy và mong Coach duyệt tay.

## Phân công và lệnh chạy lại

Phân công: [TEAM.md](../../TEAM.md). Bản nháp và bản độc lập để đối chiếu nằm trong `exports/independent/`. Bốn XML nộp nằm trong `exports/before/` và `exports/after/`.

### Xuất lại và kiểm tra bản bàn giao

Đã nhập và xuất lại bốn bản qua CVAT local 2.81.0, định dạng CVAT for images 1.1, không kèm ảnh:

| Bản | Task local |
|---|---|
| Before OMS | http://localhost:8080/tasks/63 |
| Before Pose | http://localhost:8080/tasks/64 |
| After OMS | http://localhost:8080/tasks/65 |
| After Pose | http://localhost:8080/tasks/66 |

Sau export, bỏ toàn bộ meta và so sánh theo tên/kích thước ảnh, lớp, tọa độ box, thuộc tính, cờ occluded, ID/tọa độ/trạng thái điểm pose. Cả bốn bản bảo toàn nội dung nhãn so với XML tổng hợp ban đầu; ID nội bộ/thứ tự XML không dùng làm khóa so sánh, tọa độ outside không có ý nghĩa. ZIP CVAT và bản sao đối chiếu chỉ lưu cục bộ trong work/final_cvat_roundtrip, không đưa lên fork.

Codex đã hỗ trợ rà box trên cả 20 ảnh và các điểm pose trên 8 ảnh bằng bản hiển thị tăng sáng cục bộ. Đây là bước hỗ trợ kiểm tra ảnh, không phải xác nhận độc lập của thành viên hoặc đối chiếu gold. Hai rủi ro w10 và w13 được giữ nguyên ghi chú để Coach duyệt.

Chạy từ gốc fork, trong `.venv` (PowerShell có thể thay `python` bằng `.\.venv\Scripts\python.exe`):

```text
python -m pip install -r requirements.txt
python -m pytest -q
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab install-pack --pack "../class-b-student"

python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare

python src/agreement.py --a exports/independent/dung_oms_independent_w08.xml --b exports/before/oms.xml --images d22_wb08.jpg
python src/agreement.py --a exports/before/oms.xml --b exports/independent/hieu_oms_independent.xml --images d22_wb11.jpg d22_wb13.jpg d22_wb15.jpg d22_wb17.jpg
python src/agreement.py --pose --a exports/before/pose.xml --b exports/independent/hieu_pose_independent.xml

python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```

Kết quả cục bộ: pytest 40 passed (33 test gốc + 7 test cho `src/agreement.py`); check before/after 0 ERROR; `verify-submission` qua.

### Bonus: `src/agreement.py`

Công cụ đo đồng thuận giữa hai lượt gán độc lập. Box được ghép greedy theo IoU 0,5, giống grader. Công cụ báo cặp dưới ngưỡng IoU theo cạnh ngắn (0,70/0,85), box chỉ một bên có, lệch lớp hay thuộc tính, và lệch occluded. Skeleton được ghép theo seat; công cụ báo khoảng cách từng điểm (> 20 px là lệch) và điểm lệch trạng thái. Test: `tests/test_agreement.py`, gồm IoU, ngưỡng cạnh ngắn, lệch thuộc tính, cặp khác lớp, box thiếu, skeleton thiếu seat và điểm outside.

Reviewer dùng công cụ để biết mở ảnh nào trước: w13 IoU 0,62 và pose w13 lệch 38 px được ưu tiên phân xử. Giới hạn: công cụ chỉ đo hai người khớp nhau đến đâu, không đo đúng sai. Hai lượt có thể cùng sai; trên ảnh tối như w01, w10, w13, kết quả vẫn phải được kiểm bằng mắt.

---

Công cụ AI đã dùng: Claude (Anthropic) trong Claude Code hỗ trợ tăng sáng và phóng ảnh để xem, đề xuất tọa độ box và điểm pose, dựng XML CVAT 1.1, đối chiếu hai lượt, viết `src/agreement.py` và soạn hồ sơ. Codex hỗ trợ phần nháp của Triệu Hoàng Hiếu (ghi trong báo cáo cá nhân của Hiếu).
