# ADM 2026 | Four progressive local Spark labs

4 bài thực hành để học viên cao học PTIT chạy offline (sau khi cài phần mềm).

## Môi trường chuẩn
- Windows 10/11 x64 (PowerShell) hoặc Ubuntu 22.04/24.04.
- Python 3.11 x64, OpenJDK/Temurin 17, RAM >= 8 GB (khuyến nghị 16 GB), trống >= 6 GB.
- PySpark 3.5.10, chế độ `local[2]`; không yêu cầu Docker, Kafka, Hadoop cluster, cloud, GPU.
- Lưu thư mục ở đường dẫn đơn giản, không dấu, ví dụ `C:\ADM_Labs`.

## Windows PowerShell (chạy tại thư mục có README)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
java -version
.\.venv\Scripts\python.exe scripts\lab1_smoke.py
.\.venv\Scripts\python.exe scripts\generate_data.py
.\.venv\Scripts\python.exe scripts\lab2_batch.py
.\.venv\Scripts\python.exe scripts\lab2_query.py
.\.venv\Scripts\python.exe scripts\lab2_stream.py
.\.venv\Scripts\python.exe scripts\lab3_clean.py
.\.venv\Scripts\python.exe scripts\lab3_validate.py
.\.venv\Scripts\python.exe scripts\lab4_models.py
.\.venv\Scripts\python.exe scripts\lab4_nn.py
.\.venv\Scripts\python.exe scripts\lab4_temporal.py
```

## Ubuntu
```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/lab1_smoke.py
.venv/bin/python scripts/generate_data.py
.venv/bin/python scripts/lab2_batch.py
.venv/bin/python scripts/lab2_query.py
.venv/bin/python scripts/lab2_stream.py
.venv/bin/python scripts/lab3_clean.py
.venv/bin/python scripts/lab3_validate.py
.venv/bin/python scripts/lab4_models.py
.venv/bin/python scripts/lab4_nn.py
.venv/bin/python scripts/lab4_temporal.py
```

Đối với Windows, cần cấu hình `JAVA_HOME` là thư mục JDK 17 (không phải `bin`). Khuyến nghị `java -version` và biến `JAVA_HOME` đều trỏ JDK 17; khởi động lại PowerShell sau khi thay đổi biến hệ thống. Nếu Windows phát sinh lỗi Hadoop native/winutils, thử chạy trong WSL2 Ubuntu, KHÔNG lấy winutils.exe từ nguồn không rõ xuất xứ.

## Dữ liệu và tính minh bạch
- `scripts/generate_data.py` tạo **dữ liệu nhân tạo** theo schema của UCI Bike Sharing với 17.544 quan sát, không truy cập mạng.
- Học viên có thể **thay** `data/raw/hour.csv` bằng dữ liệu thật `hour.csv` của UCI, URL: https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset (CC BY 4.0). Phải nêu dữ liệu thật / mô phỏng trong báo cáo, ghi nguồn.
- `lake/scale_demo` chỉ nhân bản dữ liệu 10 lần để thử nghiệm kỹ thuật; KHÔNG coi là 175 nghìn quan sát độc lập.
- `lab2_stream.py` dùng **file source**; đây là mô phỏng luồng phát sự kiện trên máy local, không phải Kafka production và không chứng minh độ trễ đầu-cuối production.
- **Cảnh báo:** `lab2_stream.py` xóa thư mục `stream/inbox`, `stream/checkpoint`, `lake/stream_bronze` khi chạy lại để có thí nghiệm tái lập. Sao lưu nếu cần.
- `lab3_clean.py` chủ động đưa lỗi vào dữ liệu ở bộ nhớ phục vụ bài tập; dữ liệu đầu vào Bronze không bị sửa.
- `lab4_nn.py` dùng MLP 2 tầng ẩn chạy CPU với scikit-learn, không phải huấn luyện deep learning phân tán.

## Kết quả kiểm tra cơ bản
- `reports/lab1_environment.json`: Spark local; 10.000 bản ghi; 5 nhóm × 2.000.
- `reports/lab2_batch.json`: Bronze bằng số bản ghi CSV; scale_demo = 10 × Bronze.
- `reports/lab2_stream.json`: 4 JSON files; 120 events được Spark tiếp nhận.
- `reports/lab3_quality.json`: thống kê lỗi và số bản ghi Silver.
- `reports/lab4_models.json`: mô hình LR, RF, baseline; RMSE/MAE/R²; tách train/test theo thời gian.
- `reports/lab4_nn.json`: kết quả MLP CPU.
- `reports/lab4_temporal.json`: thống kê dữ liệu động theo năm/tháng.

## Sử dụng trong chấm điểm
Mã nguồn là ví dụ tham chiếu có thể chạy, **không phải đáp án cho điểm tối đa**. Học viên cần giải thích, thực hiện tối thiểu 2 thay đổi được kiểm chứng, kiểm tra đầu ra, phân tích hạn chế và demo được trên máy mình. Xem 4 tài liệu Lab Guide và tài liệu Kế hoạch - Rubric.

## Tài liệu nguồn
1. Đề cương PTIT Advanced Data Mining 2026 (user-provided).
2. Apache Spark 3.5.10: https://spark.apache.org/docs/3.5.10/
3. Spark Structured Streaming: https://spark.apache.org/docs/3.5.10/structured-streaming-programming-guide.html
4. UCI Bike Sharing: https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset — Fanaee-T, H., 2013, DOI:10.24432/C5W894, CC BY 4.0.

## Deep Learning mở rộng tùy chọn — PyTorch CPU

Có thể cài riêng PyTorch CPU, không thay đổi requirements.txt bắt buộc:

```powershell
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe scripts\lab4_torch_optional.py
```

Mô hình minh họa gồm hai hidden layers (32,16), 100 epochs, chạy CPU; kết quả tại `reports/lab4_torch_optional.json`. **Không cần làm phần này để hoàn thành các yêu cầu cốt lõi.**

---

## Lab 01 — Trần Tiến Hải (B26CHHT033)

**Môi trường đã chạy:** Windows 11 Pro 64-bit (10.0.26300), Intel Core i5-13420H (8 nhân/12 luồng), RAM 15,7 GB · Python 3.11.9 · OpenJDK Temurin 17.0.21.1 · PySpark 3.5.10 · master `local[2]` · thư mục `D:\ADM_Labs`.

**Nguồn dữ liệu:** phương án A — `data/raw/hour.csv` synthetic (seed 2026, 17.544 dòng, 17 cột); xem `data/PROVENANCE.md`. Bộ UCI gốc: Fanaee-T (2013), DOI 10.24432/C5W894, CC BY 4.0.

**Cài đặt và chạy lại (Windows):**
- `1_CAI_DAT.bat` — tải/cài Python 3.11.9 (python.org), JDK Temurin 17 (adoptium.net, bật JAVA_HOME), giải nén Starter, tạo `.venv`, cài `requirements.txt`.
- `2_CHAY_LAB1.bat` — chạy lần lượt `steps/*.ps1`: kiểm tra phiên bản, `lab1_smoke.py`, `lab1_explore.py`, thay đổi 5→10 nhóm (tự khôi phục), E1, E2, thông tin máy. Log trong `logs/`.
- Hoặc chạy tay: `.\.venv\Scripts\python.exe scripts\lab1_smoke.py`, `scripts\lab1_explore.py`, `scripts\lab1_e1_parallel.py "local[1]"` / `"local[2]"`, `scripts\lab1_e2_query.py`.

**Kết quả chính (`reports/lab1/`):**
| Hạng mục | Kết quả |
|---|---|
| Smoke test | local[2], 10.000 dòng, 2 partition, 5 nhóm × 2.000 |
| Thay đổi cá nhân | 10 nhóm × 1.000, sau đó khôi phục 5 × 2.000 |
| Khảo sát | 17.544 dòng × 17 cột; cnt mean 143,09, min 1, max 388 |
| E1 (200 triệu dòng) | median local[1] 2,461 s; local[2] 1,798 s (≈1,37×) |
| E2 | avg cnt theo giờ ngày làm việc; đỉnh 7–8h và 17–18h; kiểm chứng pandas giờ 8, 17 |

**Tệp mới so với Starter:** `scripts/lab1_explore.py` (theo hướng dẫn), `scripts/lab1_e1_parallel.py`, `scripts/lab1_e2_query.py`, `*.bat`, `steps/*.ps1` (tự viết, có AI hỗ trợ). Báo cáo: `reports/lab1/ADM_B26CHHT033_Lab01.pdf`.

**Hạn chế:** dữ liệu synthetic, không suy rộng sang hành vi thật; thời gian E1 phụ thuộc máy. Cảnh báo winutils/NativeCodeLoader trên Windows không ảnh hưởng Lab 1.

---

## Lab 02 — Trần Tiến Hải (B26CHHT033)

**Môi trường:** như Lab 01 (Windows 11 Pro, Python 3.11.9, JDK Temurin 17.0.21.1, PySpark 3.5.10, `local[2]`, `D:\ADM_Labs`). **Dữ liệu:** synthetic `data/raw/hour.csv` (seed 2026) — không phải dữ liệu thật; bộ gốc UCI Bike Sharing, DOI 10.24432/C5W894, CC BY 4.0.

**Chạy (Windows):** `LAB2_CHAY.bat` gọi lần lượt `steps/l2*.ps1`, hoặc chạy tay:
```powershell
.\.venv\Scripts\python.exe scripts\generate_data.py
.\.venv\Scripts\python.exe scripts\lab2_batch.py
.\.venv\Scripts\python.exe scripts\lab2_query.py
.\.venv\Scripts\python.exe scripts\lab2_query_custom.py
.\.venv\Scripts\python.exe scripts\lab2_stream.py
.\.venv\Scripts\python.exe scripts\lab2_stream_mfpt2.py
.\.venv\Scripts\python.exe scripts\lab2_scale15.py
.\.venv\Scripts\python.exe scripts\lab2_e1_microbatch.py
.\.venv\Scripts\python.exe scripts\lab2_e2_scale.py
```

**Lỗi Windows và cách xử lý:** ghi Parquet báo `HADOOP_HOME and hadoop.home.dir are unset` (thiếu winutils.exe). Không tải winutils không rõ nguồn; dùng adapter tự viết `tools/winfs/*.java` (bỏ qua thao tác quyền file POSIX), biên dịch thành `tools/adm-winfs.jar`:
```powershell
javac --release 11 -cp ".venv\Lib\site-packages\pyspark\jars\*" -d tools\winfs\out tools\winfs\*.java
jar cf tools\adm-winfs.jar -C tools\winfs\out .
```
`scripts/common.py` chỉ bật adapter khi `os.name == 'nt'` và có file jar; trên Linux/WSL2 Spark chạy như mặc định.

**Kết quả chính (`reports/lab2/`):**
| Hạng mục | Kết quả |
|---|---|
| Batch | source_rows = bronze_rows = 17.544; scale_demo_rows = 175.440 (10×) |
| Bronze | 24 phân vùng yr/mnth, 48 file Parquet, 1,02 MB |
| Spark SQL | PartitionFilters (yr=0, mnth=1) xuất hiện trong physical plan |
| Truy vấn tự chỉnh | AVG(cnt) lớn nhất: hr=17 (250,81), weathersit=1 (152,37) |
| Streaming | 4 file × 30 sự kiện, received_events = 120, checkpoint commits 0–3 |
| maxFilesPerTrigger=2 | producer 2,5 s: 4 batch × 30; 4 file ghi sẵn: 2 batch × 60 |
| scale 15× | 263.160 dòng, 6,57 MB (10×: 175.440 dòng, 5,11 MB) |
| E1 | 4×30: 3,83 s; 6×20: 5,86 s; độ trễ mỗi file ≈ 0,84 s ở cả hai |
| E2 | 1×/5×/10×: 0,69/2,35/3,96 MB; truy vấn 0,334/0,272/0,236 s (chi phí cố định chi phối) |

**Hạn chế:** dữ liệu synthetic; bản nhân bản không phải mẫu độc lập; file source và máy local không đại diện Kafka/cluster production. Mã tự viết có AI hỗ trợ: `scripts/lab2_{schema,query_custom,stream_mfpt2,scale15,e1_microbatch,e2_scale}.py`, `tools/winfs`, sửa `scripts/common.py`, `LAB2_CHAY.bat`, `steps/l2*.ps1`.

---

## Lab 03 — Trần Tiến Hải (B26CHHT033)

**Môi trường và dữ liệu:** như Lab 02; đầu vào `lake/bronze/` (17.544 dòng, synthetic seed 2026). Lỗi được chèn **trong RAM** có kiểm soát; Bronze không bị sửa.

**Chạy (Windows):** `LAB3_CHAY.bat` gọi lần lượt `steps/l3*.ps1`, hoặc chạy tay:
```powershell
.\.venv\Scripts\python.exe scripts\lab3_audit.py       # audit trước làm sạch
.\.venv\Scripts\python.exe scripts\lab3_clean.py       # chèn lỗi + Silver (mã có sẵn)
.\.venv\Scripts\python.exe scripts\lab3_validate.py    # validation (đã mở rộng)
.\.venv\Scripts\python.exe scripts\lab3_features.py    # kiểm chứng is_weekend/is_peak/hr_sin/hr_cos
.\.venv\Scripts\python.exe scripts\lab3_e1_missing.py  # E1: hum→0,5 vs bỏ dòng vs median train
.\.venv\Scripts\python.exe scripts\lab3_e2_tests.py    # E2: 15 ca kiểm thử expected–actual
```

**Kết quả chính (`reports/lab3/`):**
| Hạng mục | Kết quả |
|---|---|
| Audit Bronze gốc | 0 lỗi ở cả 11 kiểm tra (kể cả cnt = casual + registered) |
| Bản lỗi trong RAM | 17.661 dòng: trùng 117, hum thiếu 181, temp ngoài [0,1] 116, cnt<0 83 (tổng 497, nhưng chỉ 494 instant vì giao nhau) |
| Silver | 17.345 dòng (mất 199 so với Bronze, 1,13%); phân vùng yr, 4 file, 0,69 MB |
| Validation | passed = true: 5 kiểm tra gốc + 6 quy tắc mở rộng + kiểm tra công thức đặc trưng |
| Đặc trưng | khoảng cách (sin,cos) 23h–0h = 0,261 = 0h–1h; AVG(cnt) is_peak 1/0: 235,53 / 124,56 |
| E1 | A (0,5) và C (median train 0,6008) giữ 17.345 dòng; B (bỏ dòng) giữ 17.166 (mất 2,16%); A tạo đỉnh giả ở hum 0,50–0,55 |
| E2 | 15/15 ca đúng, phát hiện 1 bản trùng, ca biên hợp lệ không bị loại → PASSED |

**Tệp tự viết (có AI hỗ trợ):** `scripts/lab3_rules.py`, `lab3_audit.py`, `lab3_features.py`, `lab3_e1_missing.py`, `lab3_e2_tests.py`; sửa `scripts/lab3_validate.py` (thêm quy tắc mở rộng); `LAB3_CHAY.bat`, `steps/l3*.ps1`. Mã có sẵn giữ nguyên: `scripts/lab3_clean.py`.

**Hạn chế:** lỗi là mô phỏng theo `instant % k` (gần như ngẫu nhiên, đều theo giờ), nên thiên lệch khi bỏ dòng nhỏ hơn thực tế; dữ liệu synthetic; quy tắc hum=0,5 chỉ minh họa.

---

## Lab 04 — Trần Tiến Hải (B26CHHT033)

**Môi trường và dữ liệu:** như Lab 02–03; đầu vào `lake/silver/` của Lab 03 (17.345 giờ, synthetic seed 2026, `lab3_validation.json` passed = true). Nhãn `cnt`; **không** dùng `casual`, `registered` (target leakage). Chia train/test theo `event_ts`: 80% thời gian đầu là train (13.868 giờ, đến 2012-08-07 09:00 UTC), 20% cuối là test (3.477 giờ).

**Chạy (Windows):** `LAB4_CHAY.bat` gọi lần lượt `steps/l4*.ps1`, hoặc chạy tay:
```powershell
.\.venv\Scripts\python.exe scripts\lab4_models.py       # LR, RF, baseline (mã có sẵn)
.\.venv\Scripts\python.exe scripts\lab4_nn.py           # MLP (24,12) CPU (mã có sẵn)
.\.venv\Scripts\python.exe scripts\lab4_temporal.py     # theo năm/tháng (mã có sẵn)
.\.venv\Scripts\python.exe scripts\lab4_personal.py     # numTrees 8/15/25 + bỏ feature
.\.venv\Scripts\python.exe scripts\lab4_e1_classify.py  # E1: phân loại cnt > P75 train
.\.venv\Scripts\python.exe scripts\lab4_e2_errors.py    # E2: sai số theo tháng/khung giờ
```

**Kết quả chính (`reports/lab4/`, test theo thời gian):**
| Mô hình | RMSE | MAE | R² |
|---|---|---|---|
| Baseline mean train | 75,60 | 63,32 | −0,056 (tính từ RMSE) |
| Linear Regression | 35,45 | 28,26 | 0,768 |
| Random Forest (15 cây, depth 6) | 25,46 | 20,30 | 0,880 |
| MLP (24,12) CPU | 24,53 | 19,52 | 0,889 |

- numTrees 8 / 15 / 25: RMSE 26,11 / 25,46 / 25,84; thời gian fit ≈ 0,7–0,8 s, không tăng theo số cây (dữ liệu nhỏ).
- Bỏ `atemp`: LR không đổi (35,44), RF 25,46 → 26,59. Bỏ `hr_sin, hr_cos`: LR 35,45 → 55,06, RF → 33,92.
- 2011 → 2012: cnt trung bình 120,64 → 165,37 (+37%); đỉnh tháng 6. Đây là biến động quan sát, chưa đủ để khẳng định concept drift.
- E1: ngưỡng P75 train = 198; F1 test: Logistic Regression 0,752, RF Classifier 0,842 (baseline luôn đoán 0: F1 = 0).
- E2: RMSE của RF ổn định 24–27 theo tháng và khung giờ; LR sai nhiều nhất ở 06–09h (43,97).

**Tệp tự viết (có AI hỗ trợ):** `scripts/lab4_common.py`, `lab4_personal.py`, `lab4_e1_classify.py`, `lab4_e2_errors.py`, `LAB4_CHAY.bat`, `steps/l4*.ps1`. Mã có sẵn giữ nguyên: `lab4_models.py`, `lab4_nn.py`, `lab4_temporal.py`. `models/` không commit (theo .gitignore).

**Hạn chế:** dữ liệu synthetic; Spark local[2] không phải cluster; MLP đưa dữ liệu về pandas (toPandas) nên không mở rộng cho hàng triệu dòng; mỗi cấu hình chỉ train một lần trên một split, chưa có cross-validation theo thời gian.
