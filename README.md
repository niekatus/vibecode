# Phân tích dữ liệu League of Legends Esports 2026

Dự án cuối kỳ học phần **MTH10605**. Nhóm sử dụng dữ liệu thi đấu chuyên nghiệp League of Legends năm 2026 để phân tích cơ cấu lớp tướng được chọn/cấm, tỷ lệ thắng theo vị trí và mức độ khác biệt giữa các giải đấu.

## 1. Câu hỏi phân tích

> Trong dữ liệu thi đấu chuyên nghiệp 2026, mỗi lớp tướng chiếm bao nhiêu phần trăm số lượt chọn và số lượt cấm, tỷ lệ thắng của từng lớp ở mỗi vị trí cao hay thấp nhất là lớp nào, và giải đấu nào lệch xa nhất so với mức chung về cơ cấu lớp tướng được chọn?

Các nội dung phân tích:

1. Tỷ trọng lượt **Pick** theo lớp tướng.
2. Tỷ trọng lượt **Ban** theo lớp tướng.
3. Tỷ lệ thắng (**Win rate**) theo từng lớp tướng ở từng vị trí.
4. Lớp có Win rate cao nhất và thấp nhất tại mỗi vị trí.
5. Giải đấu có cơ cấu Pick lệch nhiều nhất so với cơ cấu chung, đo bằng **Total Variation Distance (TVD)**.

## 2. Nguồn dữ liệu

- **Oracle's Elixir:** dữ liệu trận đấu chuyên nghiệp, được lưu tại `data/raw/2026_LoL_esports_match_data_from_OraclesElixir.csv`.
- **Data Dragon:** dữ liệu danh mục tướng và nhãn lớp tướng theo phiên bản, được lưu tại `data/external/datadragon/`.

Hai nguồn được kết hợp theo tên tướng và phiên bản patch. Việc ghép bổ sung `tag_1`, `tag_2` từ Data Dragon giúp phân tích theo lớp tướng; đây là bước kết hợp dữ liệu có ý nghĩa đối với câu hỏi nghiên cứu, không chỉ nối hai bảng một cách hình thức.

> Lưu ý: Data Dragon có thể gán một tướng vào hai lớp. Trong phân tích này, tướng có hai nhãn được tính vào cả hai lớp tương ứng. Vì vậy tổng tỷ trọng qua các lớp có thể lớn hơn 100%; không diễn giải các tỷ trọng lớp như những phần loại trừ lẫn nhau.

## 3. Cấu trúc thư mục

```text
project/
├── README.md
├── PHAN_CONG.md
├── cau_hinh.yaml
├── chay.py
├── requirements.txt
├── get_patch_data.py
├── data/
│   ├── raw/                 # Dữ liệu trận đấu Oracle's Elixir
│   ├── external/            # Dữ liệu Data Dragon theo patch
│   ├── interim/             # Dữ liệu trung gian
│   └── processed/           # CSV sau nạp/gộp và làm sạch
├── src/ten_goi/             # Mã nguồn theo các module chức năng
├── tests/                   # Kiểm thử tự động và dữ liệu mẫu
├── notebooks/               # Khảo sát dữ liệu ban đầu
├── ket_qua/
│   ├── bang/                 # Bảng kết quả (nếu xuất riêng)
│   ├── hinh/                 # Biểu đồ PNG
│   ├── tom_tat.json          # Kết quả phân tích dạng máy đọc được
│   └── nhat_ky.log           # Nhật ký chạy chương trình
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md
```

## 4. Cài đặt môi trường

Yêu cầu Python tương thích với các phiên bản thư viện trong `requirements.txt` (khuyến nghị Python 3.11 trở lên).

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Cách chạy

Chạy toàn bộ quy trình từ thư mục gốc dự án:

```bash
python chay.py --giai-doan tat-ca
```

Có thể chạy riêng từng giai đoạn:

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Có thể chỉ định thư mục dự án khác, miễn trong đó có `cau_hinh.yaml` và các đường dẫn dữ liệu được khai báo:

```bash
python chay.py --thu-muc-du-an "duong/dan/toi/project" --giai-doan tat-ca
```

### Đầu ra chính

- `data/processed/du_lieu_da_ghep.csv`: dữ liệu trận đấu đã ghép với nhãn lớp tướng (khi chạy giai đoạn `nap`).
- `data/processed/du_lieu_da_lam_sach.csv`: dữ liệu sau làm sạch.
- `ket_qua/tom_tat.json`: các bảng tỷ trọng Pick/Ban, Win rate, kết quả cao/thấp theo vị trí và giải có TVD cao nhất.
- `ket_qua/hinh/h1_ty_trong_pick.png`: tỷ trọng Pick theo lớp.
- `ket_qua/hinh/h2_ty_trong_ban.png`: tỷ trọng Ban theo lớp.
- `ket_qua/hinh/h3_win_rate_vi_tri_lop.png`: Win rate theo vị trí và lớp.
- `ket_qua/hinh/h4_do_lech_giai_dau.png`: các giải có cơ cấu Pick lệch nhiều nhất.
- `ket_qua/nhat_ky.log`: nhật ký xử lý và lỗi (nếu có).

## 6. Chạy kiểm thử

Từ thư mục gốc dự án:

```bash
python -m pytest -q
```

Các kiểm thử bao phủ chức năng nạp/gộp dữ liệu, làm sạch, phân tích và tạo biểu đồ. Dữ liệu mẫu trong `tests/du_lieu_mau/` được dùng để kiểm thử độc lập với bộ dữ liệu đầy đủ.

## 7. Cấu hình

Các tham số chính được quản lý trong `cau_hinh.yaml`:

- `nam_phan_tich` / `lam_sach.nam`: năm dữ liệu cần phân tích.
- `lam_sach.chi_lay_complete`: chỉ giữ bản ghi có `datacompleteness = complete` khi bật.
- `nap.csv.thu_muc`: đường dẫn CSV Oracle's Elixir.
- `nap.json.thu_muc`: thư mục JSON Data Dragon.
- `nap.ghep`: tên cột patch và tên tướng dùng để ghép.
- `phan_tich`: tên các cột vị trí, giải đấu, kết quả và nhãn lớp.
- `bieu_do`: cấu hình định dạng biểu đồ.

Đường dẫn trong cấu hình được hiểu tương đối từ thư mục gốc dự án.

## 8. Phương pháp và quy ước

- Chỉ phân tích năm được chỉ định trong cấu hình; mặc định là 2026.
- Khi `chi_lay_complete: true`, chỉ giữ dữ liệu được đánh dấu hoàn chỉnh nếu cột `datacompleteness` tồn tại.
- Bản ghi trùng được loại bỏ sau bước lọc.
- Pick được xác định từ các dòng tuyển thủ có tướng; dòng `position = team` không được tính là lượt Pick.
- Ban được lấy từ các cột `ban1` đến `ban5` ở dòng đội và ghép nhãn lớp theo champion + patch.
- Win rate được tính trên các bản ghi có `result` bằng 0 hoặc 1.
- Tỷ trọng lớp được tính trên tổng số sự kiện đã bung nhãn lớp. Một tướng có hai nhãn được tính hai lần, mỗi lần thuộc một lớp.
- TVD giữa cơ cấu Pick của giải đấu và cơ cấu Pick toàn bộ được tính theo công thức:

\[
TVD(P,Q)=\frac{1}{2}\sum_c |P(c)-Q(c)|\times 100\%
\]

Trong đó `P` là phân phối tỷ trọng lớp Pick của một giải, `Q` là phân phối tỷ trọng lớp Pick chung và `c` là lớp tướng. TVD càng cao thì cơ cấu Pick của giải càng khác mức chung.

## 9. Xử lý sự cố thường gặp

- **Không tìm thấy CSV:** kiểm tra `nap.csv.thu_muc` trong `cau_hinh.yaml` và bảo đảm tệp dữ liệu có mặt trong `data/raw/`.
- **Không tìm thấy Data Dragon:** kiểm tra `nap.json.thu_muc` và bảo đảm thư mục chứa các tệp JSON patch.
- **Thiếu cột bắt buộc:** kiểm tra phiên bản/tên cột trong CSV và danh sách `cot_bat_buoc` trong cấu hình.
- **Không có dữ liệu sau làm sạch:** kiểm tra năm phân tích, giá trị `datacompleteness` và cấu hình `chi_lay_complete`.
- **Không tạo được biểu đồ:** kiểm tra dữ liệu sau làm sạch có đủ các cột và bản ghi hợp lệ cho phân tích.

## 10. Tài liệu tham khảo và ghi nhận nguồn

- Oracle's Elixir – nguồn dữ liệu thống kê thi đấu chuyên nghiệp League of Legends: <https://oracleselixir.com/tools/downloads>
- Riot Games Data Dragon – dữ liệu tĩnh về tướng, phiên bản và metadata: <https://developer.riotgames.com/docs/lol>

Dữ liệu và tài nguyên thuộc quyền của các chủ sở hữu tương ứng; người sử dụng cần tuân thủ điều khoản và chính sách của từng nguồn. Dự án này phục vụ mục đích học tập.
