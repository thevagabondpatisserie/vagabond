# B2b.4: cửa đọc nhân sự và cài đặt

Bảng đã áp dụng chỉ tác động các ô có trong ảnh chụp và `O_THU_DUOC`. Chưa áp dụng hoặc ô ngoài ảnh chụp giữ kết quả, câu lỗi, loại lỗi và truy vấn nghiệp vụ cũ; dấu được đọc một lần mỗi yêu cầu. Màn mới: không. Tệp dùng chung: `quyen_vao.py`, `quyen_vao_thuan.py` và bản ghép `public/js/app_bep.js`. Các mô-đun máy chủ trong bảng nằm dưới `vagabond/`, phần `bep/` nằm dưới `vagabond/public/js/`.

| Ô | Tệp sản phẩm | Cửa và ranh giới |
|---|---|---|
| TD | `tuyen_dung.py`, `bep/60-tuyen-dung.js`, `bep/82-onboard.js` | `tuyen_dung.tong_quan` chọn từng trường của hồ sơ có vị trí thuộc bộ phận cùng công ty, giữ điều kiện thời gian và trạng thái cũ. CV, ảnh, đánh giá AI luôn đòi vai cũ. Onboard dùng `bo_phan_onboard`, không phụ thuộc ô tuyển dụng. |
| KPI | `kpi.py`, `bep/44-kpi.js` | Danh sách chỉ đọc phiếu của người có đúng một công ty nhân sự phù hợp. Không trả điểm tiền, hoa hồng, lời nhận xét. Phiếu của mình không gác KPI; chi tiết người khác gác KPI và luôn đòi vai cũ. Bộ chọn người dùng chung với bill giữ _kiem_quyen, không gác KPI. |
| KPICD | `kpi.py`, `bep/44-kpi.js` | Màn con đi qua KPICD, KPI hoặc NSCD bằng o_vao, dùng chung lõi với KPI. Người thêm ô chỉ thấy số bộ và số bậc, không có giá trị hoặc nút sửa. |
| NSNV | `thu_viec.py`, `ho_so_nhan_su.py`, `onboard.py`, `quyen_bo_phan.py`; các phần `bep/82`, `83`, `84`, `85`, `94` | Danh sách chỉ có tên, bộ phận, chức danh, ngày, trạng thái cùng công ty. Các màn con hồ sơ, thử việc, nhận việc và bảng quyền có cửa NSNV cố định, luôn giữ kiểm vai cũ đối với dữ liệu riêng. Xuất qua xuat_excel loại nhan_vien, vẫn đòi vai xuất. |
| NSMOI | `moi_nhan_vien.py`, `bep/98-moi-nhan-vien.js` | Chỉ những hồ sơ thuộc danh sách lời mời cũ và cùng công ty. Không trả email, số điện thoại, đường mời hoặc giấy tờ. Thêm ô không cấp quyền gửi mời. |
| NSCD | `bao_cao_ns.py`, `onboard.py`, `quyen_bo_phan.py`, `quyen_hieu_luc.py`, `bep/94-nhan-su-them.js` | Người thêm ô chỉ thấy tên bộ phận cùng công ty. Bảng đề xuất, xem trước và trạng thái áp dụng giữ kiểm vai cũ, quyền Giám đốc và chống tự nâng quyền. |
| NSDY | `yeu_cau_ns.py`, `cham_cong.py`, `bep/88-duyet-ns.js` | Danh sách duyệt và ảnh chứng cứ gác ô, vẫn giữ phạm vi quản lý cũ. Thêm ô không tạo phạm vi duyệt. Cửa ảnh chấm công dùng chung không thay đổi. |
| NSXL | `cham_cong.py`, `lich_tu_chay.py`, `bep/89-xep-lich.js` | Đọc lịch và danh sách chuẩn bị gửi giữ phạm vi xếp lịch cũ. Nhận lịch, đăng ký, gửi lịch, mẫu lịch và tiến trình nền giữ đường cũ. |
| NSCV | `cong_viec.py`, `bep/94-nhan-su-them.js` | Danh sách chỉ gác khi có phạm vi quản lý; chi tiết và tệp của chính mình không gác. Điểm hoàn thành và xuất vẫn gác NSCV. Lõi chi tiết sau ghi không gác ô; Chấm công và chuông vẫn mở việc của mình, kể cả quản lý bị thu ô. |
| NSBC | `cham_cong.py`, `luong_ky.py`, `trang_doi_tac_ns.py`, `bep/90-bang-cong.js` | Bảng công, chi tiết ca, xuất, trạng thái lương và quản lý trang đối tác giữ vai và phạm vi cũ. Thêm ô không mở lương, xuất tệp hay phạm vi quản lý. Các hàm ghi dùng lõi không whitelist khi trả kết quả. |
| NSCDC | `cham_cong.py`, `bo_phan_ns.py`, `quyen_bo_phan.py`, `bep/91-cai-dat-cham-cong.js`, `bep/94-nhan-su-them.js` | Người thêm ô chỉ thấy tên bộ phận cùng công ty. Bộ chọn người, bộ phận và bảng quyền nhúng đi qua NSCDC hoặc NSCD bằng o_vao, luôn kiểm vai cài đặt cũ. |
| NSQ | `cham_cong.py`, `bep/93-quyen-ns.js` | Cửa cấu hình và bộ chọn người đi qua NSQ hoặc NSCD bằng o_vao, dùng lõi chung với cài đặt chấm công. Người thêm ô không đọc tài khoản hay soạn quyền. |
| NSBAO | `bao_cao_ns.py`, `bep/94-nhan-su-them.js` | Lọc hồ sơ, nhân viên, lịch và yêu cầu theo công ty trước khi tổng hợp. DTO chỉ trả tên bộ phận, ngày và số lượng. Xuất qua xuat_excel loại bao_cao, luôn đòi vai xuất cũ; bỏ hai wrapper xuất không có màn gọi. |
| NSBD | `bien_dong_ns.py`, `bep/94-nhan-su-them.js` | Chỉ phiếu liên kết đúng hồ sơ, nhân viên và công ty. Không trả lý do nghỉ, lương hoặc nhận xét. Hai cửa chuẩn bị đề xuất vẫn đòi vai cũ; bộ chọn nhân viên dùng ở màn khác giữ nguyên. |

## Giới hạn

- Công bố 14 ô bằng mã sản phẩm. Quyền ô không cấp quyền lập, sửa, duyệt, gửi, xuất hoặc ghi sổ. Nhánh chỉ đọc suy từ vai và phạm vi cũ.
- Người chỉ được thêm ô không nhận lương, phụ cấp, thưởng, hoa hồng, tiền KPI, căn cước, ngày sinh, địa chỉ, tài khoản, liên hệ, CV, ảnh giấy tờ, nhận xét hay lý do nghỉ của người khác. DTO chọn từng trường ở máy chủ; màn hiện một thông báo Đang ẩn.
- NSDY, NSXL, NSBC và NSCV không có nhánh mở rộng phạm vi cũ. Không có vai hoặc phạm vi phù hợp thì vẫn nhận lời từ chối cũ dù được thêm ô.
- Hồ sơ thiếu căn cứ công ty không được mở thêm. Quyền File và cửa mở tệp dùng chung giữ nguyên; người thêm ô không có đường tải CV hoặc giấy tờ mới.
- Vai đọc cũ giữ dữ liệu và phạm vi cũ. Các màn chỉ đọc mới là nhánh của màn đang có, không thêm ô hoặc màn độc lập.

## Kiểm

- [Ca khung](../../vagabond/khung/kiem_thu/thu_quyen_b2b4_1.py): dữ liệu nền, thu/thêm ô, DTO riêng tư, công ty, vai thao tác, lõi dùng chung và dấu một lần.
- [Kiểm kê](../../vagabond/khung/kiem_thu/cua_doc_b2b4.json): màn thật, API trực tiếp, cửa dùng chung và lời gọi động; đồng bộ kiểm kê B2b.1.
- [Ca hành vi](../../vagabond/khung/kiem_thu/hanh_vi/quyen_b2b4.cjs): dùng app ghép thật, thu trước API, danh sách chỉ đọc, ba bộ lọc, tìm không mất tiêu điểm, thông báo che và không có nút thao tác.
- [Ca bench](../../vagabond/khung/kiem_that/thu_quyen_b2b4.py): dữ liệu giả, kiểm đọc, từ chối thao tác, không commit, số bản ghi và GL không đổi. Cần chạy trên ERPNext khi rà; lượt triển khai này không gọi site.
- [Đột biến](../../cong_cu/dot_bien_b2b4.py): bỏ cổng, đổi công ty, lộ trường riêng, mở lại cổng trong lõi dùng chung và thay đổi kết quả nền. Lệnh: `python3 -B -m cong_cu.dot_bien_b2b1 --b2b4`.

## Sửa theo rà soát ngày 29/12/2026

- HSNS để ngoài `O_THU_DUOC`: hồ sơ cá nhân là việc bắt buộc, nhân viên chưa xếp bộ phận vẫn phải nộp qua `/ho-so`. Bỏ wrapper `cua_toi_hsns`, tham số `tuHoSoToi` và mọi gác màn HSNS.
- KPITOI để ngoài `O_THU_DUOC`: ô chung `ai_cung_vao=True`, không ai bị thu. `cua_toi` và màn cá nhân giữ quyền cũ; không có DTO chi tiết mới cho phiếu người khác.
- KPICD, NSCDC, NSQ có điều kiện `['hoac']`, không tự xuất hiện trên trang chủ. Máy chủ chọn mã con hoặc cha đầu tiên chưa bị từ chối qua `o_vao`; máy khách dùng `qvChanMot` và `qvCo` nhận danh sách mã. Ngoài đợt luôn quay về vai cũ.
- `dang_ap` gom kiểm ảnh chụp, không tạo nguồn hiệu lực mới. Lõi sau ghi giữ nguyên, mã ô cố định trên máy chủ.
- `bo_phan_onboard` chỉ truy vấn Department từ `_bo_phan_tuyen_dung`, nguồn chung với tổng quan. `obBp` nhớ riêng trong phiên; không đọc ứng viên hoặc gán vào `tdKq`.
- TD, KPI, NSNV, NSMOI, NSBD dùng `nsDsChiDoc` trong phần 94: một câu Đang ẩn, tìm tên không dấu, hàng chip mở sheet cho trạng thái có đếm số, bộ phận và ngày. Gõ chỉ vẽ lại chip và dòng, giữ nguyên ô tìm. Trạng thái có màu và chữ; nút, chip cao tối thiểu 44, chữ từ 13. TD và KPI bỏ nút Xem và nhánh chi tiết chỉ đọc thừa. NSBAO và ba màn cấu hình chỉ xem giữ nguyên.

## Rà từng cửa và các nơi gọi

Đã grep trong `bep/`, `www/` và các mô đun Python, đối chiếu thêm import và lời gọi cùng mô đun. Không thấy `www/`, Desk hay lịch nền gọi các cửa đã gác dưới đây. Các caller Python trong bảng đều là xuất cùng màn; bộ chọn, đường ghi và việc cá nhân dùng lõi hoặc cửa cũ. API động `nsXuat` được đối chiếu theo loại, không suy từ tên hàm. Các đường cá nhân của NSCV còn được gọi gián tiếp từ `87-cham-cong.js:cvMoDaXong` và `59-chuong.js:cv_ct`.

| Ô | Cửa máy chủ | Nơi gọi đã rà | Kết luận |
|---|---|---|---|
| TD | `tuyen_dung.tong_quan` | `60-tuyen-dung.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| TD | `tuyen_dung.xem_cv` | `60-tuyen-dung.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| TD | `tuyen_dung.anh_ung_vien` | `60-tuyen-dung.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| TD | `tuyen_dung.ho_so_ai` | `60-tuyen-dung.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| KPI | `kpi.danh_sach` | `44-kpi.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| KPI | `kpi.chi_tiet` | `44-kpi.js` | Của mình không gác; phiếu khác kiểm KPI trước get_doc và đòi vai cũ. |
| KPI | `kpi.cai_dat_kpi` | `44-kpi.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| KPICD | `kpi.cai_dat` | `44-kpi.js` | Chấp nhận KPICD, KPI hoặc NSCD; thêm ô chỉ đọc số bộ và số bậc. |
| NSNV | `thu_viec.nhan_vien` | `85-nhan-vien.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSNV | `thu_viec.xem_nsnv` | `84-thu-viec.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSNV | `ho_so_nhan_su.xem_nsnv` | `83-ho-so-nhan-su.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSNV | `onboard.xem_nsnv` | `82-onboard.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSNV | `bao_cao_ns.xuat_excel` (nhan_vien) | `94-nhan-su-them.js:nsXuat`, `85-nhan-vien.js` | Gác theo loại nhan_vien cố định; vẫn đòi vai xuất cũ. |
| NSNV | `quyen_bo_phan.xem_nguoi_nsnv` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSNV | `quyen_bo_phan.xem_nsnv` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `onboard.cai_dat_xem` | `82-onboard.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `bao_cao_ns.cai_dat_tong_quan` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `quyen_bo_phan.xem` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `quyen_bo_phan.xem_truoc` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `quyen_bo_phan.xem_nguoi` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `quyen_hieu_luc.xem_truoc` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `quyen_hieu_luc.trang_thai` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCD | `quyen_hieu_luc.lich_su` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSMOI | `moi_nhan_vien.danh_sach` | `98-moi-nhan-vien.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBAO | `bao_cao_ns.bao_cao_tong_quan` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBAO | `bao_cao_ns.xuat_excel` (bao_cao) | `94-nhan-su-them.js:nsXuat`, `94-nhan-su-them.js:scrNsBaoCao` | Gác theo loại bao_cao cố định; vẫn đòi vai xuất cũ. |
| NSCDC | `quyen_bo_phan.xem_nscdc` | `94-nhan-su-them.js` | Chấp nhận NSCDC hoặc NSCD; bộ chọn vẫn cần vai cũ. |
| NSCDC | `cham_cong.cai_dat_xem` | `91-cai-dat-cham-cong.js` | Chấp nhận NSCDC hoặc NSCD; màn Quyền nhân sự gọi cửa riêng `cai_dat_xem_nsq`. |
| NSCDC | `cham_cong.ds_nguoi_nscdc` | `91-cai-dat-cham-cong.js` | Chấp nhận NSCDC hoặc NSCD; bộ chọn vẫn cần vai cũ. |
| NSCDC | `bo_phan_ns.ds_nscdc` | `91-cai-dat-cham-cong.js` | Chấp nhận NSCDC hoặc NSCD; bộ chọn vẫn cần vai cũ. |
| NSXL | `cham_cong.xep_lich_xem` | `89-xep-lich.js`, `bao_cao_ns.py` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSXL | `lich_tu_chay.nguoi_cho` | `89-xep-lich.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBC | `cham_cong.bang_cong` | `90-bang-cong.js`, `bao_cao_ns.py` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBC | `cham_cong.chi_tiet_ca` | `90-bang-cong.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBC | `cham_cong.xuat` | `90-bang-cong.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBC | `luong_ky.tinh_trang` | `90-bang-cong.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBC | `luong_ky.tai_tep` | `90-bang-cong.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBC | `trang_doi_tac_ns.quan_ly` | `90-bang-cong.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSQ | `cham_cong.cai_dat_xem_nsq` | `93-quyen-ns.js` | Chấp nhận NSQ hoặc NSCD; bộ chọn vẫn cần vai cũ. |
| NSQ | `cham_cong.ds_nguoi_nsq` | `93-quyen-ns.js` | Chấp nhận NSQ hoặc NSCD; bộ chọn vẫn cần vai cũ. |
| NSDY | `cham_cong.xem_anh_nsdy` | `88-duyet-ns.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSDY | `yeu_cau_ns.ds_duyet` | `88-duyet-ns.js`, `bao_cao_ns.py` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSCV | `cong_viec.danh_sach` | `94-nhan-su-them.js` | Chỉ gác phạm vi quản lý; nhân viên giữ việc ca của mình. |
| NSCV | `cong_viec.chi_tiet` | `94-nhan-su-them.js` | Việc của mình không gác; lõi sau ghi không gác. |
| NSCV | `cong_viec.xem_tep` | `94-nhan-su-them.js` | Việc của mình không gác; việc khác kiểm NSCV trước đọc File. |
| NSCV | `cong_viec.diem_hoan_thanh` | `94-nhan-su-them.js` | Màn điểm quản lý vẫn gác NSCV và giữ phạm vi cũ. |
| NSCV | `cong_viec.xuat_diem` | `94-nhan-su-them.js` | Xuất điểm từ màn NSCV, vẫn gác và giữ phạm vi cũ. |
| NSBD | `bien_dong_ns.ds` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBD | `bien_dong_ns.nguoi_chon_nsbd` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |
| NSBD | `bien_dong_ns.cu_cua_nsbd` | `94-nhan-su-them.js` | Chỉ màn của ô; giữ vai và phạm vi thao tác cũ. |

Các cửa dùng chung không gác: `kpi.nguoi_dung` (gán người bán trong `10-bill-quay.js:hdGanBind` và dựng phiếu KPI), `tuyen_dung.bo_phan_onboard` (nhận việc), `ho_so_nhan_su.cua_toi`, `kpi.cua_toi`; bộ chọn biến động `nguoi_chon`, `cu_cua`; bộ chọn `cham_cong.ds_nguoi`, `bo_phan_ns.ds`. Không thêm quyền ghi hoặc mở dữ liệu riêng từ quyền ô. Đã bỏ `bao_cao_ns.xuat_nhan_vien` và `xuat_bao_cao` khỏi mã, whitelist và hai kiểm kê.

## Bằng chứng kiểm và giới hạn bàn giao

- Năm ca `ra_1_nguoi_ban` tới `ra_5_kpi_toi` đã đỏ trên mã đầu phiên, sau sửa đều xanh. Có thêm ca so dữ liệu, loại lỗi, câu lỗi và truy vấn ngoài đợt của chi tiết NSCV.
- 159 ca nhóm quyền, cửa và kiểm kê đạt; 190 ca nhân sự đạt ở lượt đầu, một ca onboard lỗi dữ liệu giả đã sửa. Bộ onboard sau sửa đạt 21/21; ba ca mới cho hiệu lực chung, bộ chọn bộ phận và nền chi tiết NSCV đạt.
- 109/109 lệnh node trong `kiem_truoc_deploy.sh` đạt. Một ca nháp công nợ còn in lỗi thiếu hàm quyền dù trả mã 0: đã nạp phần quyền thật và chạy lại sạch. Không chạy `chay.py` đầy đủ.
- `kiem_diem_otp.py`: 2.299/2.299 đạt. Đột biến B2b.4 và chốt chặn: xem kết quả chốt cuối bên dưới.
- Pyflakes không có cảnh báo mới; còn hai cảnh báo cũ ở `kpi.py` (cfg) và `quyen_vao_thuan.py` (VAI_BAO_VE tái xuất).
- Bench đã đổi mặc định tài khoản giả sang khóa `company`, khai bảng con KPI và dùng `_tra_ve` để trả lại hộp response cũ. Bộ đọc fixture giao tập cả `in` và `not in`, không mở đọc ra ngoài dữ liệu giả. Ca đủ mọi ô hỗ trợ ở bench B2a cộng tập B2b.4; các ca mới kiểm đường cá nhân, cha-con, quyền thao tác, số chứng từ, GL và vai/profile. Chưa chạy ERPNext, chưa có bằng chứng DB thật của lượt này.
- Màn mới: không. Không commit, push, đổi nhánh, số phiên bản hoặc bản vá. Không gọi mạng, site hay GitHub. Claude rà và commit phần đang ở thư mục làm việc.

## Chốt lượt tiếp tục ngày 29/12/2026

Đã đối chiếu đủ chín điểm rà với diff đang dở, giữ DTO che dữ liệu. Công bố
14 ô: TD, KPI, KPICD, NSNV, NSMOI, NSCD, NSDY, NSXL, NSCV, NSBC, NSCDC,
NSQ, NSBAO, NSBD. HSNS và KPITOI để ngoài theo lý do ở trên, không còn ô
nào khác phải chờ tách cửa. Kiểm kê có 50 cửa theo ô (49 API khác nhau vì
`xuat_excel` dùng hai loại); các màn công bố đều `da_ra=true`. Bảng từng
cửa ở trên là kết quả rà cuối, gồm các lối dùng chung, cá nhân và màn cha.

Phần bổ sung khi tiếp tục: khai rõ bảng đánh giá thử việc, tài khoản, tuần
lịch, hồ sơ và chức danh còn thiếu trong fixture bench; kiểm không có nút
Xem ngay tại màn TD/KPI; bỏ dữ liệu giả chi tiết KPI chỉ đọc đã không còn
trong sản phẩm; dọn dòng trắng cuối tệp và ghép lại app. Bản bench B2b.3
đang có khớp bản sửa tham chiếu của Claude, gồm khai bảng con/Item và trả
lại hộp response qua `_tra_ve`. B2b.4 dùng cùng cách đó.

Kết quả cuối thay cho số kiểm của các lượt phía trên:

- 403/403 ca khung liên quan đạt, gồm quyền, kiểm kê, KPI và các luồng nhân
  sự. Không chạy `chay.py` đầy đủ. Log: `/private/tmp/b2b4-resume-khung.log`.
- Năm ca `ra_1_nguoi_ban` tới `ra_5_kpi_toi`: 5/5 đỏ khi nạp hàm hoặc hằng
  từ HEAD trước sửa vào bộ nhớ, 5/5 xanh với cây làm việc. Không đổi tệp
  sản phẩm để dựng lại lỗi. Script và log: `/private/tmp/b2b4-resume-red-green.py`,
  `/private/tmp/b2b4-resume-red-green.log`.
- Mọi dòng Node trong `kiem_truoc_deploy.sh` đạt: 108 lệnh trực tiếp và
  vòng `node --check` cho 14 tệp web khách. Log:
  `/private/tmp/b2b4-resume-nodes.log`; kết quả từng lệnh:
  `/private/tmp/b2b4-resume-nodes.json`.
- OTP 2.299/2.299 đạt; đột biến B2b.4 bắt 75/75, có các lỗi chặn nhầm
  bill, việc cá nhân, lối cha ở máy chủ và máy khách. Log:
  `/private/tmp/b2b4-resume-otp.log`, `/private/tmp/b2b4-resume-dot-final.log`.
- Cú pháp 21 tệp Python và `git diff --check` đạt. Pyflakes dùng bản có
  sẵn tại máy, còn hai cảnh báo cũ: import `cfg` ở `kpi.py` và import tái
  xuất `VAI_BAO_VE` ở `quyen_vao_thuan.py`. Không tải thêm qua mạng.
- Chốt chặn `--base HEAD --cay` còn C4 vì giữ APPVER 1170 đúng chỉ dẫn.
  C10 nhắc rà các dòng xoá trong hai kiểm kê: đã đối chiếu việc bỏ HSNS,
  KPITOI, hai cửa xuất thừa và các nhánh chi tiết chỉ đọc. Không mất ô
  khác; bộ kiểm kê đã xanh. Log: `/private/tmp/b2b4-resume-chot.log`.
- Bench đã viết, chưa chạy ERPNext; chưa kiểm giao diện trên trình duyệt
  thật. Không coi ca khung hoặc đột biến là bằng chứng bench đạt.

Tệp sản phẩm thay đổi so HEAD:

- Máy chủ: `quyen_vao.py`, `quyen_vao_thuan.py`, `kpi.py`, `cong_viec.py`,
  `cham_cong.py`, `bo_phan_ns.py`, `quyen_bo_phan.py`, `ho_so_nhan_su.py`,
  `bao_cao_ns.py`, `thu_viec.py`, `bien_dong_ns.py`, `moi_nhan_vien.py`,
  `tuyen_dung.py`.
- Máy khách: các phần `bep/02`, `44`, `60`, `82`, `83`, `85`, `91`, `93`,
  `94`, `98` và `app_bep.js` đã ghép. Ca khung, hành vi, bench, mẫu nền,
  hai kiểm kê, whitelist và đột biến thay đổi cùng phạm vi.

HEAD giữ nguyên `ed68e5578dbd3bd5de326cc4f88e71119ff95754`, nhánh
`codex/phan-quyen-b2b4`. Làm tiếp đúng working tree theo chỉ dẫn phiên,
không cập nhật nhánh theo `origin/main` cục bộ và không fetch. Không có
SHA mới; Claude rà và commit. Không merge, không deploy.

## Cài đặt B2b.4.2 ngày 29/12/2026

Công bố đủ 18 ô dưới đây trong mã sản phẩm và hai kiểm kê. Màn mới: không. Nhánh chỉ được thêm ô dùng lại `nsDsChiDoc`, chỉ tìm và lọc; không có thanh nút thao tác. Các cấu hình dùng chung giữ giá trị và lỗi cũ. Khi cấu hình JSON hỏng, nhánh chỉ đọc không ghi cả Error Log; các luồng cũ vẫn ghi lỗi như trước.

- CDTDH: Chỉ đọc cấu hình tên việc, bộ phận, giờ và bật tắt; không gọi _tinh_hinh, không mở lưu hoặc nhắc tin. cau_hinh và nhịp nền giữ nguyên.

- CDDB: Cửa riêng danh_sach_cddb; danh_sach, ds, Phiếu hoàn tiền và Desk giữ nguyên. Thêm ô chỉ thấy tên và trạng thái. Còn lối từ BGDB.

- BGDB: Thêm ô đọc giá còn hạn, tên món và điểm; không đọc số bán hay ảnh. Giá quầy và cấu hình bán hàng không gác. Còn lối từ CDDB.

- CDKS: Chỉ cấu hình ngày khoá; chứng từ mở khoá vẫn cần vai cũ. Lưu gọi lõi, không gác pham_vi_khoa hoặc khoa_cua_to.

- CDPT: Thêm ô đọc tên và trạng thái phương thức. luu trả lõi không gác ô; ds, bang_tham_chieu cho quầy và ghi sổ không đổi.

- CDTK: Cửa riêng; Desk và bộ chọn danh_sach giữ nguyên. Nhánh mới che số/chủ tài khoản. tk_cho, bang_theo_nguon và QR không đổi.

- CDSP: Thêm ô đọc nhóm sản phẩm, không dựng danh mục. Xem trước, tìm mã gần đây và tìm trùng vẫn đòi vai cũ; mo_ma và _tim_trung dùng chung không gác.

- CDMI: Chỉ tên, khổ giấy và trạng thái máy; không dò QZ. Hai cửa lưu trả lõi không gác ô; poll, ds và căn tem vận hành giữ nguyên.

- CDMU: Nhánh mới chỉ có thông số số/bật tắt của mẫu chung; không nội dung tự nhập hoặc nút in. theo_diem, luu và tra_mac_dinh giữ lõi cũ.

- CDQQ: Chỉ đọc tên mức và mức đang áp dụng; không cấp quyền thao tác quầy. muc và lõi phản hồi sau lưu giữ nguyên.

- CDHT: Cửa hạng riêng; ds_hang, cai_dat_hang và dữ liệu khách giữ vai cũ. Không ảnh, đếm khách, sửa điểm hoặc xét hạng. Cửa diem_han chỉ đọc hạn điểm. Xem thử xét hạng và đốt điểm gác CDHT rồi vẫn đòi vai cũ; lịch nền dùng lõi không whitelist.

- CDCN: Thêm ô chỉ giờ chạy và bật tắt; không nhật ký, không gọi m-invoice. Lưu/chạy tay trả lõi. Nhánh xem thử của `hddt_cho_xuat.xu_ly_ngay_cu` gác CDCN và vẫn đòi vai cũ; nhánh thực thi, ghi sổ và xuất hoá đơn nền không gác.

- CDKHO: Nhánh mới chỉ đọc ba ngưỡng. doc, hsd_toi_thieu_cua và lõi sau lưu giữ nguyên; không gác vận hành kho.

- CDTL: Chỉ bật tắt và hạn mức, không giải mã khoá, đọc Zalo hoặc gọi danh sách mô hình. hoi giữ nguyên; luu trả lõi cũ.

- CDSE: Thêm ô chỉ trạng thái bật tắt; soi_khoa không đọc khoá, kể cả đuôi. Không đọc giao dịch hoặc bản đồ tài khoản. Xem thử nạp bù gác CDSE và vẫn đòi vai cũ; thực thi nạp bù và webhook giữ nguyên.

- NHAPSK: Chỉ tài khoản công ty đang dùng, che toàn bộ số. Không xem trước hoặc tải tệp; nap dùng lõi đọc tệp giữ quyền nhập cũ.

- CDZRDS: Chỉ tên và trạng thái nhân sự cùng công ty, không user, số điện thoại, mã Zalo, lỗi hay link bot. Mảng chỉ tên, không người nhận. Nhắc tin và luu_mang dùng lõi cũ.

- CDWEB: Chỉ số sản phẩm mỗi nhóm đang lên web, không đọc khoá hoặc nhật ký; không gọi mạng/đồng bộ. Giữ vai cũ cho thao tác đồng bộ.

HNGD, CDLOI, PTDON, PTCH, QLND, QLQ để ngoài vì O_GIAM_DOC khoá riêng cho Giám đốc; VCL để ngoài vì là ô chung và danh sách cá nhân. Không sửa các ô này.

### Tệp sản phẩm của lượt cài đặt

- Máy chủ: `ban_hang.py`, `bao_bi.py`, `chung_tu.py`, `danh_muc.py`, `diem_ban.py`, `diem_han.py`, `hddt_cho_xuat.py`, `khach_hang.py`, `kho_cai_dat.py`, `mau_in_quay.py`, `may_in.py`, `nguoi_giu.py`, `nhap_sao_ke.py`, `pt_thanh_toan.py`, `quyen_quay.py`, `quyen_vao_thuan.py`, `sepay.py`, `tai_khoan.py`, `tro_ly.py`, `viec_tu_dong.py`, `web_dong_bo.py`, `zalo_rieng.py`. Đều nằm trong `vagabond/`; không đổi `quyen_vao.py` của lượt trước.
- Màn đang có: `bep/17-cai-dat.js`, `18-doi-chieu-may-in.js`, `35-tro-ly.js`, `36-mau-in.js`, `59-chuong.js`, `65-bang-gia-diem.js`, `69-tu-dong-hoa.js`; đã ghép `app_bep.js`.
- Kiểm: `thu_quyen_b2b4_2.py` đăng ký trong `chay.py`; mẫu nền `mau_b2b4_2.json`, ca hành vi `quyen_b2b4_2.cjs`, ca bench trong `thu_quyen_b2b4.py`, hai kiểm kê và `dot_bien_b2b4.py`. Ba whitelist mới đã vào `thu_cua_ngo.py`.

### Kết quả và phần chờ Claude rà

Nền lượt cài đặt: `e12e61f5aee14d2e2535d8926d7639434e3e208e`, nhánh `codex/phan-quyen-b2b4`.

- 34/34 ca khung, kiểm kê và whitelist đạt ở lượt cuối. Bao gồm 26 ca cài đặt mới, hai ca B2b.1, năm ca cửa ngõ và một ca B2a. Log: `/private/tmp/b2b4-cai-dat/khung-cuoi.log`.
- 42/42 đột biến cài đặt bị bắt: bỏ từng cửa trong 36 cửa đọc, lộ tài khoản hoặc bí mật, sai công ty, mất lối cha và ghi Error Log ở nhánh chỉ đọc. Đột biến chạy trong bộ nhớ, không đổi tệp sản phẩm.
- Các bộ hành vi liên quan đã đạt, gồm bốn bộ nạp từng phần đã chuyển sang nạp hàm quyền thật. App ghép kiểm 18 màn ở 0, 1, 60 dòng, thu/thêm ô và lối cha. Chưa có bằng chứng CSS hoặc ảnh 390px trên trình duyệt thật.
- Ca bench đã thêm cho 18 ô và mọi cửa bị thu: chỉ bản ghi giả, không commit, so số chứng từ, GL, kho, tài khoản và Error Log trước/sau. Chưa chạy ERPNext vì phiên này không gọi site.
- Pyflakes đã chạy bằng bản có sẵn trên máy với Python 3.12. Không có cảnh báo mới trong mã sản phẩm; import đăng ký ca trong `chay.py` bị báo unused như các ca có sẵn.
- Chốt chặn `--base HEAD --cay` chỉ còn C4: APPVER 1170 giữ nguyên theo yêu cầu phiên. Không sửa APPVER, `patches.txt` hoặc `_phien-ban.md`.
- Không commit, push, đổi nhánh, merge hay deploy. Claude rà và commit; kết quả tại đây chỉ là working tree, không phải bằng chứng đã triển khai.
