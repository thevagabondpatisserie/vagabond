# B2b.4: cửa đọc nhân sự

Bảng đã áp dụng chỉ tác động các ô có trong ảnh chụp và `O_THU_DUOC`. Chưa áp dụng hoặc ô ngoài ảnh chụp giữ kết quả, câu lỗi, loại lỗi và truy vấn nghiệp vụ cũ; dấu được đọc một lần mỗi yêu cầu. Màn mới: không. Tệp dùng chung: `quyen_vao_thuan.py`, `bo_phan_chung.py` và bản ghép `public/js/app_bep.js`. Các mô-đun máy chủ trong bảng nằm dưới `vagabond/`, phần `bep/` nằm dưới `vagabond/public/js/`.

| Ô | Tệp sản phẩm | Cửa và ranh giới |
|---|---|---|
| TD | `tuyen_dung.py`, `bep/60-tuyen-dung.js`, `bep/82-onboard.js` | `tuyen_dung.tong_quan` chọn từng trường của hồ sơ có vị trí thuộc bộ phận cùng công ty, giữ điều kiện thời gian và trạng thái cũ. CV, ảnh, đánh giá AI luôn đòi vai cũ. Onboard dùng `bo_phan_onboard`, không phụ thuộc ô tuyển dụng. |
| KPI | `kpi.py`, `bep/44-kpi.js` | Danh sách và chi tiết chỉ đọc phiếu của người có đúng một công ty nhân sự phù hợp. Không trả điểm tiền, hoa hồng, lời nhận xét. Bộ chọn dựng phiếu và cấu hình phục vụ lập phiếu vẫn kiểm vai cũ. |
| KPICD | `kpi.py`, `bep/44-kpi.js` | Cửa cấu hình riêng, dùng chung lõi với KPI. Người thêm ô chỉ thấy số bộ và số bậc, không có giá trị hoặc nút sửa. |
| KPITOI | `kpi.py`, `bep/44-kpi.js` | Chỉ phiếu của người đăng nhập, giữ quyền cũ. Thu ô chặn màn, không gác đường tự khai hay xử lý phiếu của mình. |
| NSNV | `thu_viec.py`, `ho_so_nhan_su.py`, `onboard.py`, `quyen_bo_phan.py`; các phần `bep/82`, `83`, `84`, `85`, `94` | Danh sách chỉ có tên, bộ phận, chức danh, ngày, trạng thái cùng công ty. Các màn con hồ sơ, thử việc, nhận việc và bảng quyền có cửa NSNV cố định, luôn giữ kiểm vai cũ đối với dữ liệu riêng. Xuất dùng cửa riêng, vẫn đòi vai xuất. |
| NSMOI | `moi_nhan_vien.py`, `bep/98-moi-nhan-vien.js` | Chỉ những hồ sơ thuộc danh sách lời mời cũ và cùng công ty. Không trả email, số điện thoại, đường mời hoặc giấy tờ. Thêm ô không cấp quyền gửi mời. |
| NSCD | `bao_cao_ns.py`, `onboard.py`, `quyen_bo_phan.py`, `quyen_hieu_luc.py`, `bep/94-nhan-su-them.js` | Người thêm ô chỉ thấy tên bộ phận cùng công ty. Bảng đề xuất, xem trước và trạng thái áp dụng giữ kiểm vai cũ, quyền Giám đốc và chống tự nâng quyền. |
| HSNS | `ho_so_nhan_su.py`, `bep/02-trang-chu.js`, `bep/83-ho-so-nhan-su.js` | `cua_toi_hsns` gác màn Hồ sơ của tôi. Các cửa nộp hồ sơ, onboarding, ảnh đại diện và việc bắt buộc giữ nguyên, không gác HSNS. |
| NSDY | `yeu_cau_ns.py`, `cham_cong.py`, `bep/88-duyet-ns.js` | Danh sách duyệt và ảnh chứng cứ gác ô, vẫn giữ phạm vi quản lý cũ. Thêm ô không tạo phạm vi duyệt. Cửa ảnh chấm công dùng chung không thay đổi. |
| NSXL | `cham_cong.py`, `lich_tu_chay.py`, `bep/89-xep-lich.js` | Đọc lịch và danh sách chuẩn bị gửi giữ phạm vi xếp lịch cũ. Nhận lịch, đăng ký, gửi lịch, mẫu lịch và tiến trình nền giữ đường cũ. |
| NSCV | `cong_viec.py`, `bep/94-nhan-su-them.js` | Danh sách, chi tiết, tệp và điểm hoàn thành giữ phạm vi nhóm hoặc việc giao mình. Lõi chi tiết dùng lại sau ghi không gác ô; việc bắt buộc và luồng ra ca không thay đổi. |
| NSBC | `cham_cong.py`, `luong_ky.py`, `trang_doi_tac_ns.py`, `bep/90-bang-cong.js` | Bảng công, chi tiết ca, xuất, trạng thái lương và quản lý trang đối tác giữ vai và phạm vi cũ. Thêm ô không mở lương, xuất tệp hay phạm vi quản lý. Các hàm ghi dùng lõi không whitelist khi trả kết quả. |
| NSCDC | `cham_cong.py`, `bo_phan_ns.py`, `quyen_bo_phan.py`, `bep/91-cai-dat-cham-cong.js`, `bep/94-nhan-su-them.js` | Người thêm ô chỉ thấy tên bộ phận cùng công ty. Bộ chọn người, bộ phận và bảng quyền nhúng có cửa riêng, luôn kiểm vai cài đặt cũ. |
| NSQ | `cham_cong.py`, `bep/93-quyen-ns.js` | Cửa cấu hình và bộ chọn người cố định NSQ, dùng lõi chung với cài đặt chấm công. Người thêm ô không đọc tài khoản hay soạn quyền. |
| NSBAO | `bao_cao_ns.py`, `bep/94-nhan-su-them.js` | Lọc hồ sơ, nhân viên, lịch và yêu cầu theo công ty trước khi tổng hợp. DTO chỉ trả tên bộ phận, ngày và số lượng. Cửa xuất báo cáo riêng luôn đòi vai xuất cũ. |
| NSBD | `bien_dong_ns.py`, `bep/94-nhan-su-them.js` | Chỉ phiếu liên kết đúng hồ sơ, nhân viên và công ty. Không trả lý do nghỉ, lương hoặc nhận xét. Hai cửa chuẩn bị đề xuất vẫn đòi vai cũ; bộ chọn nhân viên dùng ở màn khác giữ nguyên. |

## Giới hạn

- Công bố đủ 16 ô bằng mã sản phẩm. Quyền ô không cấp quyền lập, sửa, duyệt, gửi, xuất hoặc ghi sổ. Nhánh chỉ đọc suy từ vai và phạm vi cũ.
- Người chỉ được thêm ô không nhận lương, phụ cấp, thưởng, hoa hồng, tiền KPI, căn cước, ngày sinh, địa chỉ, tài khoản, liên hệ, CV, ảnh giấy tờ, nhận xét hay lý do nghỉ của người khác. DTO chọn từng trường ở máy chủ; màn hiện một thông báo Đang ẩn.
- NSDY, NSXL, NSBC, NSCV, HSNS và KPITOI không có nhánh mở rộng phạm vi cũ. Không có vai hoặc phạm vi phù hợp thì vẫn nhận lời từ chối cũ dù được thêm ô.
- Hồ sơ thiếu căn cứ công ty không được mở thêm. Quyền File và cửa mở tệp dùng chung giữ nguyên; người thêm ô không có đường tải CV hoặc giấy tờ mới.
- Vai đọc cũ giữ dữ liệu và phạm vi cũ. Các màn chỉ đọc mới là nhánh của màn đang có, không thêm ô hoặc màn độc lập.

## Kiểm

- [Ca khung](../../vagabond/khung/kiem_thu/thu_quyen_b2b4_1.py): dữ liệu nền, thu/thêm ô, DTO riêng tư, công ty, vai thao tác, lõi dùng chung và dấu một lần.
- [Kiểm kê](../../vagabond/khung/kiem_thu/cua_doc_b2b4.json): màn thật, API trực tiếp, cửa dùng chung và lời gọi động; đồng bộ kiểm kê B2b.1.
- [Ca hành vi](../../vagabond/khung/kiem_thu/hanh_vi/quyen_b2b4.cjs): dùng app ghép thật, thu trước API, danh sách và chi tiết chỉ đọc, thông báo che và không có nút thao tác.
- [Ca bench](../../vagabond/khung/kiem_that/thu_quyen_b2b4.py): dữ liệu giả, kiểm đọc, từ chối thao tác, không commit, số bản ghi và GL không đổi. Cần chạy trên ERPNext khi rà; lượt triển khai này không gọi site.
- [Đột biến](../../cong_cu/dot_bien_b2b4.py): bỏ cổng, đổi công ty, lộ trường riêng, mở lại cổng trong lõi dùng chung và thay đổi kết quả nền. Lệnh: `python3 -B -m cong_cu.dot_bien_b2b1 --b2b4`.
