# Việc chạy lại mỗi lần cập nhật site: rà số bị cộng đôi

Ngày 27/12/2026. Anh Việt giao: Codex sửa và rà hết lỗi cùng kiểu, Claude xem lại.

## Sự cố 26/12/2026
Một mã bánh đang có số ở ô Bếp làm được khai thành hộp (thêm ruột ở Định mức). Lượt cập nhật site kế tiếp chạy `mua_vu.chuyen_so_nha_in()`: chép `san_xuat` sang `nha_in_giao`, đặt `san_xuat = 0`, nhưng không đặt lại `sx_dau_mua`. Lúc lưu, `san_xuat` tính lại từ `sx_dau_mua` nên đầy trở lại. Nguồn cung bằng tổng hai ô, thành gấp đôi, và web nhận đặt quá số thật.

## Vì sao là một loại lỗi
Hàm chuyển dữ liệu viết để chạy một lần cho dữ liệu cũ, nhưng nằm trong `patches/dong_bo_cau_truc.py` nên chạy lại ở mọi lần phát hành, trên cả dữ liệu mới người dùng vừa nhập. Hai điều kiện sinh lỗi:
1. Hàm dựa vào "ô đích đang bằng 0" để biết đã chuyển hay chưa, trong khi 0 cũng là giá trị người dùng chọn.
2. Hàm sửa ô máy tự tính mà không sửa ô nguồn của nó.

## Việc cần làm
1. Sửa `chuyen_so_nha_in()`: nguồn cung trước và sau khi chuyển phải bằng nhau; chạy lại không đổi gì; số bếp nhập theo ngày không mất và không đếm hai lần.
2. Khai một mã đang có số Bếp làm thành hộp (`them_dinh_muc`) thì số còn bán không được đổi ngầm, kể cả sau lần cập nhật kế tiếp.
3. Rà mọi hàm `patches/dong_bo_cau_truc.py` gọi tới và mọi hàm nối vào `after_migrate`. Lập bảng dưới đây, sửa hàm nào sai.

| Hàm | Ghi vào đâu | Chạy lại có đổi dữ liệu người dùng không | Kết luận |
|---|---|---|---|
| `VagabondMuaVu.on_update` | Thẻ nội dung web qua mua_vu_web.tao_the_noi_dung | Chỉ gắn mã/nhóm theo dữ liệu mùa | Giữ: không đổi nguồn cung; bench không khai nhóm web |
| `VagabondMuaVu.validate` | Dòng mùa vụ khi save | Tính san_xuat = đầu mùa + sổ ngày, nhà in theo đợt; không phụ thuộc phân loại nguồn | Giữ: một nguồn tính; ca gọi validate thật cho API, Desk, nhập và xoá định mức |
| `anh_web.anh_cong_khai` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `anh_web.chon_anh` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `anh_web.la_anh_pancake_da_chep` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `anh_web.thu_nho_anh` | Bộ nhớ ảnh | Không ghi CSDL; Image.save vào BytesIO | Giữ: xử lý ảnh cho tác vụ bù, không thay số nghiệp vụ |
| `banh_si.dam_bao` | Price List, Customer Group | Giữ bản ghi có sẵn, cả enabled=0 | Giữ: cấu trúc danh mục cần có cho giá sỉ riêng |
| `banh_web._anh_ve_may` | File ảnh công khai | Tải ảnh nguồn và tạo File khi cần | Giữ: chỉ được gọi sau lọc món thiếu ảnh; không chạy mạng trong phiên này |
| `banh_web._bang_co` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web._byte_anh` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web._chu_bien_tap` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web._ma_ung_vien` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web._them_ma` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.bam_hinh` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.bam_url` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.bu_anh_mon` | Item.image và mốc bù ảnh | Trong nhánh migrate chỉ điền ảnh trống trước khi xong mốc | Giữ: việc bù ảnh v1092 có chủ ý; không đè ảnh đã có, nhận danh sách thẻ cho ca riêng |
| `banh_web.dang_dung` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.doc_anh` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.gan_anh_mon` | Item.image và mốc bù ảnh | Trong nhánh migrate chỉ điền ảnh trống trước khi xong mốc | Giữ: việc bù ảnh v1092 có chủ ý; không đè ảnh đã có, nhận danh sách thẻ cho ca riêng |
| `banh_web.gieo` | Hàng đợi sau commit | Chỉ xếp khi thiếu mốc, có job_id deduplicate | Giữ: kiểm tiếp tác vụ thật bên dưới, không coi enqueue là đã gieo |
| `banh_web.gieo_that` | Thẻ Bánh, mốc | Không lặp sau CO_GIEO; trước mốc có điền thẻ Chờ ảnh trống | Giữ: gieo một lần có chủ ý; lỗi không ghi mốc hoàn tất |
| `banh_web.giong` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.gop_trung` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.khoa_banh` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.ma_can_gan` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.nhom_gieo` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.tach_dong` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.tim_giong` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `banh_web.xep_bu_anh` | Hàng đợi sau commit | Chỉ xếp khi thiếu mốc, có job_id deduplicate | Giữ: kiểm tiếp tác vụ thật bên dưới, không coi enqueue là đã gieo |
| `bao_bi.chen_vao_mau_in` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `bao_bi.them_vao_mau_in` | Print Format.html | Chỉ chèn khi mẫu khớp neo và chưa có dấu | Giữ: bản in được nghiệp vụ yêu cầu; mẫu không khớp thì báo, không đoán |
| `bao_gia.bang_thue` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `bao_gia.phan_bo_chiet_khau` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `bao_gia.sua_kieu_thue_bi_dat_mac_dinh` | Báo giá, Comment | Có: tờ trước mốc bị đổi dù đã tự chọn lại thuế theo dòng | Ngừng gọi khi cập nhật; giữ hàm đối chiếu cũ, không chạy chữa lịch sử |
| `bao_gia.tach_thue` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `bep_phu_trach._them_vao` | Custom Field.options | Chèn lựa chọn thiếu, giữ lựa chọn khác | Giữ: tập trạng thái/bếp mà mã nghiệp vụ sử dụng |
| `bep_phu_trach.dung` | Custom Field.options | Chèn lựa chọn thiếu, giữ lựa chọn khác | Giữ: tập trạng thái/bếp mà mã nghiệp vụ sử dụng |
| `bep_phu_trach.them_lua_chon` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `bo_phan._cong_ty` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `bo_phan._goc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `bo_phan._tao_mot` | Cost Center | Chỉ tạo bộ phận thiếu | Giữ: cây danh mục do mã nguồn khai, không ghi sổ cái |
| `bo_phan.dung` | Cost Center | Chỉ tạo bộ phận thiếu | Giữ: cây danh mục do mã nguồn khai, không ghi sổ cái |
| `bo_phan.ten_that` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `buoc_hoa_don_mua.buoc_cua_to` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `buoc_hoa_don_mua.lech_tu_so` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `buoc_hoa_don_mua.nap_lai_hang_loat` | Purchase Invoice.custom bước hiển thị | Chỉ nháp còn thiếu bước máy tính | Giữ: không đụng chứng từ đã ghi sổ, không ghi số tiền |
| `cong_no._tien_vn` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `cong_thuc.dung_sidebar` | Workspace Sidebar.items | Có: mục đã xoá/đổi nhãn có thể được thêm lại | Cần anh Việt chốt sidebar do repo giữ hay cho tuỳ biến xoá; chưa sửa màn hình |
| `cong_thuc.muc_sidebar` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `cua_don._cai_dat` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `cua_don.bat` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `cua_don.co_don` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `cua_don.qua` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dac_biet_tuan._anh_hop_le` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dac_biet_tuan._so_toi_da` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dac_biet_tuan.chuan_dot` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dac_biet_tuan.chuan_luc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `de_nghi_chi.chuyen_phieu_mot_dong` | Bảng kê đề nghị chi, tổng tiền cha | Có: bảng kê trống bị chép lại từ ô cũ | Ngừng gọi khi cập nhật; không sửa phiếu hay chứng từ đã ghi sổ |
| `de_nghi_chi.dung_danh_muc_chung_tu` | Danh mục loại chứng từ | Không sửa/tự bật bản ghi có sẵn | Giữ: danh mục lõi cần có; tạo tên còn thiếu |
| `doi_soat_thu._frappe` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `doi_soat_thu._nang_mac_dinh` | Singles, bảng người gửi/lịch thư, mốc | Không lặp sau mốc từng bước | Giữ: có mốc độc lập, kể cả xoá bảng hay để trống sau gieo |
| `doi_soat_thu.bo_payoo_v678` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `doi_soat_thu.gieo_mac_dinh` | Singles, bảng người gửi/lịch thư, mốc | Không lặp sau mốc từng bước | Giữ: có mốc độc lập, kể cả xoá bảng hay để trống sau gieo |
| `doi_soat_thu.gieo_noi_bo` | Singles, bảng người gửi/lịch thư, mốc | Không lặp sau mốc từng bước | Giữ: có mốc độc lập, kể cả xoá bảng hay để trống sau gieo |
| `doi_soat_thu.nang_mac_dinh_v651` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `doi_soat_thu.tach_mien` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dong_bo_ten_bom._dong_cua` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dong_bo_ten_bom._ten_danh_muc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dong_bo_ten_bom.can_doi` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dong_bo_ten_bom.dong_bo` | BOM Item, BOM Explosion Item.item_name | Có: tên bị ghi lại theo Item cho danh sách cố định | Giữ: danh sách được chốt riêng 02/09, chỉ tên hiển thị; không mở rộng hoặc chạy trên site trong phiên |
| `dong_bo_ten_bom.dung` | BOM Item, BOM Explosion Item.item_name | Có: tên bị ghi lại theo Item cho danh sách cố định | Giữ: danh sách được chốt riêng 02/09, chỉ tên hiển thị; không mở rộng hoặc chạy trên site trong phiên |
| `duyet_chi._dung_san_ten` | Workflow State, Workflow Action Master | Chỉ tạo tên thiếu | Giữ theo bộ khuôn, không sửa phiếu |
| `duyet_chi.dung_workflow` | Workflow.states/transitions/is_active | Có: thay bước, đường đi và bật lại quy trình | Cần anh Việt chốt: luôn áp khuôn hay giữ lần sửa/tắt trên Desk; chưa sửa |
| `duyet_chi.khuon_workflow` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `duyet_ycmh._them_trang_thai_tu_choi` | Custom Field.options | Chèn lựa chọn thiếu, giữ lựa chọn khác | Giữ: tập trạng thái/bếp mà mã nghiệp vụ sử dụng |
| `dvt_mua.bo_dau` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dvt_mua.chuan` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `dvt_mua.cung_don_vi` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ghi_moc._quen` | Cache defaults | Xoá cache đúng nhóm | Giữ: không ghi dữ liệu nghiệp vụ |
| `ghi_moc.ghi` | DefaultValue và cache mốc | Giữ giá trị trùng, cùng giao dịch | Giữ: mốc của tác vụ bù ảnh; không sửa dữ liệu người dùng |
| `gia_si.dam_bao` | Vagabond Si Bang Gia, mốc gieo | Cũ gieo lại khi xoá hết | Sửa: mốc độc lập; tôn trọng site đã qua v890 cả khi chưa có mốc mới |
| `gia_von_tam.dung_sidebar` | Workspace Sidebar.items | Có: mục đã xoá/đổi nhãn có thể được thêm lại | Cần anh Việt chốt sidebar do repo giữ hay cho tuỳ biến xoá; chưa sửa màn hình |
| `gia_von_tam.muc_sidebar` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ghi_moc._quen` | Bộ nhớ đệm bảng mốc | Chỉ xoá khoá defaults của đúng parent | Giữ: không xoá bộ nhớ đệm toàn site |
| `ghi_moc.ghi` | DefaultValue và khoá đệm tương ứng | Ghi mốc đã thành công, không commit | Giữ: khóa dòng, ghi tại chỗ, quên đúng bảng mốc và đăng ký callback commit/rollback |
| `gieo_mot_lan.da_qua` | Không ghi; đọc mốc và toàn bộ Patch Log của app | Giữ dấu đã gieo; phân biệt lô cài mới từ v1104 với nâng cấp | Bỏ skipped, không phân trang; xét bản nhỏ nhất đủ ngưỡng và creation cách mốc đầu app hơn 1 giờ. Lô cài trước v1104 hoặc thiếu ngày: giữ dữ liệu cũ, không suy đoán gieo lại |
| `gieo_mot_lan.xong` | DefaultValue | Mốc máy sau khi gieo thành công | Mới: dùng ghi_moc.ghi, không xoá cả bộ đệm, không commit; lỗi gieo không được ghi mốc |
| `gioi_thieu.gieo_mac_dinh` | Singles hoa hồng | Cũ lỗi đọc bị coi như ô chưa có | Sửa: đọc trực tiếp sự tồn tại dòng; lỗi đọc không được bật lại |
| `goi_y_mua.dung` | Custom Field và nháp gợi ý | Theo các hàm con | Giữ dựng cấu trúc, sửa gieo_nhap |
| `goi_y_mua.gieo_nhap` | Nháp Món đi kèm, mốc gieo | Cũ bảng đã có dòng không ghi mốc, xoá hết thì mọc lại | Sửa: ghi mốc khi gặp bảng có dòng và chừa site đã qua v668 |
| `hang_can.dvt_mua_cho_mon` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `hang_can.gieo` | Item cờ hàng cân, purchase_uom; mốc | Không lặp sau CO_GIEO | Giữ: mốc độc lập; bỏ tích sau gieo không bị bật lại |
| `hang_can.la_dvt_can` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `hoan_tien._cong_ty` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `hoan_tien.dung_kho_huy` | Warehouse | Chỉ tạo kho thiếu, giữ kho disabled | Giữ: kho huỷ cần cho nghiệp vụ, không ghi Stock Ledger |
| `hop_thu._don_rac_cu` | Email Account, IMAP Folder | Có thể ghi lại ô trống, GMail, thêm INBOX | Đã ngừng gọi từ migrate; không tự sửa tài khoản thư đã có |
| `hop_thu._du_thu_muc_imap` | Email Account, IMAP Folder | Có thể ghi lại ô trống, GMail, thêm INBOX | Đã ngừng gọi từ migrate; không tự sửa tài khoản thư đã có |
| `hop_thu._khai` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `hop_thu._ten_mien` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `hop_thu._thong_so` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `hop_thu.dung` | Email Account mới | Cũ chữa cả cấu hình quản trị đã đổi | Sửa: hộp đã có thì trả ngay, không gọi dọn thông số tháng 8 |
| `huong_dan_che_bien.dung_mau_in` | Print Format | Chỉ tạo mẫu còn thiếu | Giữ: mẫu do repo quản lý, nội dung theo mau_in.dong_bo |
| `in_don_mua.sua_mau_in` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `in_don_mua.sua_mau_in_tren_site` | Print Format.html | Chỉ chèn khi mẫu khớp neo và chưa có dấu | Giữ: bản in được nghiệp vụ yêu cầu; mẫu không khớp thì báo, không đoán |
| `ke_hoach_sx.dung_mau_in` | Print Format | Chỉ tạo mẫu còn thiếu | Giữ: mẫu do repo quản lý, nội dung theo mau_in.dong_bo |
| `kenh_zalo.don_tin_da_bo` | Vagabond Kenh Zalo.tin_nhan | Chỉ gỡ mã không còn trong danh mục | Giữ: mã bị loại không còn hành vi; không bật lại tin đã tắt |
| `kenh_zalo.go_ma_da_bo` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `kiem_banh._bo_anh_mo_ta` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `kiem_banh._mang` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `kiem_banh._mo_ta_san_pham` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `kiem_banh._sach_html` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `kiem_banh._sp_pancake` | Cache ảnh/mô tả | Ghi cache có hạn, không ghi chứng từ | Giữ: đường đọc dữ liệu cho gieo thẻ, không chạy mạng trong phiên |
| `kiem_banh._tach_ten_size` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `lib.cache_get` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `lib.cache_set` | Cache ảnh/mô tả | Ghi cache có hạn, không ghi chứng từ | Giữ: đường đọc dữ liệu cho gieo thẻ, không chạy mạng trong phiên |
| `lib.cfg` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `lib.cfg_o` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `lib.key` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_chung_tu.dung` | Series | Chỉ tạo thiếu hoặc nâng đến đuôi đã cấp, không hạ | Giữ: số đếm phải tránh cấp trùng, không phải cài đặt đặt lại về 0 |
| `ma_chung_tu.khoa` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_chung_tu.tien_to_tu_chuoi` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx._cac_dong_dem_cung_ho` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx._cac_ten_cung_ho` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx._dat_mot` | Property Setter naming_series; Series qua hàm con | Áp lại chuỗi chuẩn | Giữ: quy cách mã được chốt, không đổi tên chứng từ cũ |
| `ma_phieu_sx._dong_dem_dang_co` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx.chuoi_cua` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx.chuoi_ma` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx.dat_moc_bo_dem` | Series | Chỉ tạo thiếu hoặc nâng đến đuôi đã cấp, không hạ | Giữ: số đếm phải tránh cấp trùng, không phải cài đặt đặt lại về 0 |
| `ma_phieu_sx.dung` | Property Setter naming_series; Series qua hàm con | Áp lại chuỗi chuẩn | Giữ: quy cách mã được chốt, không đổi tên chứng từ cũ |
| `ma_phieu_sx.duoi_so_cua` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx.gop_chuoi` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_phieu_sx.moc_bao_toan` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ma_trung.dung_chi_muc` | Index Item.modified | Chỉ thêm chỉ mục thiếu | Giữ: cấu trúc truy vấn |
| `mau_in.doc_mau` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mau_in.dong_bo` | Print Format HTML, lề | Có, chủ ý | Giữ: mẫu in và lề A4/A5 do repo giữ, chừa tem; chỉ ghi khi khác |
| `mau_in.le_in.duoc_ap_le_chung` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mau_in.le_in.kho_giay_trong_mau` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu._khong_dau` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.ap_doi_ruot` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.banh_le_trong_hop` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.chuyen_so_nha_in` | Dòng mùa vụ | Cũ cộng đôi và ghi đè 0; mới giữ nguồn | Sửa: ô nhà in phải là None, chỉ chuyển đầu mùa, đặt nguồn về 0, giữ sổ ngày, bỏ dòng có đợt; nhận danh sách mùa |
| `mua_vu.con_ban_duoc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.con_hop_thuc_te` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.ghep_duoc_tu_ruot` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.giu_du_ban` | Ô dự bán trong tài liệu đang lưu | Khôi phục theo dòng DB mới nhất | Giữ: bảo vệ số Sales đã nhập, không thay nguồn cung |
| `mua_vu.gom_doi_ruot` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.han_muc_tu_dot` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.ma_co_nguon_cung` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.ma_la_hop` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.mo_so_san_luong_ngay` | Dòng mùa vụ | Cũ coi 0 là chưa mở sổ | Sửa: chỉ nâng None, giữ 0; nhận danh sách mùa, không commit riêng |
| `mua_vu.nguon_cung` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.nhan_tu_ten` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.san_luong_theo_ma` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu.them_dinh_muc` | Định mức mùa vụ | Thay ruột, không chuyển nguồn cung | Giữ hành vi lưu; sửa đường migrate dùng chung, kiểm thêm/sửa/xoá qua API và lưu trực tiếp |
| `mua_vu.xoa_dinh_muc` | Định mức mùa vụ | Thay ruột, không chuyển nguồn cung | Giữ hành vi lưu; sửa đường migrate dùng chung, kiểm thêm/sửa/xoá qua API và lưu trực tiếp |
| `mua_vu_web.chuan_loai` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu_web.khoa_nhom` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu_web.loai_cua_mua` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu_web.loai_hieu_luc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu_web.tao_the_noi_dung` | Thẻ Bánh mùa vụ | Gắn mã, tạo nhóm chưa có, giữ nội dung Marketing đã điền | Giữ: hook sau lưu, không đổi nguồn cung; chỉ đọc thẻ theo nhóm/mã của mùa |
| `mua_vu_web.ten_the` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu_web.the_cua` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `mua_vu_web.tim_the` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ngan_hang.doc_danh_muc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ngan_hang.nap_danh_muc` | Bank | Không sửa bản ghi có sẵn; tạo lại tên bị xoá | Giữ: danh mục chuẩn phục vụ đối chiếu ngân hàng, nguồn trong repo |
| `nghiep_vu_tien.nap_lai_hang_loat` | Payment Entry nhãn nghiệp vụ | Điền nhãn máy tính còn thiếu, gồm phiếu đã ghi sổ | Giữ mã hiện tại, không gọi site; cần anh Việt chốt có tiếp tục điền nhãn lịch sử không |
| `nghiep_vu_tien.nghiep_vu_cua_phieu` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._ban_cong_khai` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._chuan_hoa_chinh_sach` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._chuan_hoa_nhan` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._chuan_hoa_thong_tin` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._doc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._gia_tkr` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._https` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._kiem_banner` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._kiem_truong_586` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web._so` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.anh_nhan_hop_le` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.bo_nhan_da_go` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.cho_dien` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.chu_so_dien_thoai` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.chuan_hoa` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.chuan_tkr` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.gieo_thiet_ke_rieng` | Nội dung web, lịch sử, mốc | Không lặp sau mốc | Giữ: khoá bản ghi, chỉ gieo tác phẩm khi chưa có khối, không phục hồi khối đã xoá sau gieo |
| `noi_dung_web.kiem_san_pham` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.so_dung_cu` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `noi_dung_web.them_tkr_mau` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `patches.dong_bo_cau_truc.execute` | Các nhánh bên dưới | Có trên mã cũ | Sửa: ngừng hai bước chữa lịch sử; gieo cài đặt bằng mốc riêng từng ô, sau khi dựng trường |
| `patches.dong_bo_cau_truc.gieo_cai_dat_con_thieu` | Buying, Stock, Accounts Settings và mốc riêng | Site mới thay mặc định ERPNext một lần; site đã qua mốc giữ cả 0, trống, Stop, tắt | Mốc từng ô v316, v318, v338; thiếu vai hoặc ghi lỗi chưa đánh dấu ô đó. Gọi trong execute và after_migrate sau truong_tu_them.dung |
| `phan_tich.dung_sidebar` | Workspace Sidebar.items | Có: mục đã xoá/đổi nhãn có thể được thêm lại | Cần anh Việt chốt sidebar do repo giữ hay cho tuỳ biến xoá; chưa sửa màn hình |
| `phan_tich.muc_sidebar` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `pt_thanh_toan._chuan` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `pt_thanh_toan._cty` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `pt_thanh_toan._ghi_vet` | Comment cấu hình | Thêm vết khi thật sự thêm | Giữ; không gọi ở lần bị mốc chặn |
| `pt_thanh_toan._mo_loi_next` | Mode of Payment | Chỉ tạo phương thức chưa có, không bật lại enabled=0 | Giữ: đường gieo đã có mốc; hàm còn phục vụ thao tác Lưu của người dùng |
| `pt_thanh_toan.bo_sung_mac_dinh` | Singles phương thức, Mode of Payment | Cũ phục hồi mục đã bỏ, chuẩn hoá mất ô và số 0 | Sửa: mốc riêng v678; giữ nguyên dict dòng cũ, không gieo vào ô đã lưu trống |
| `pt_thanh_toan.khai_tk_shinhan` | Mode of Payment Account | Cũ nối lại tài khoản đã gỡ | Sửa: mốc riêng v678; không đổi ánh xạ hiện có hay chứng từ |
| `quy_cach_ncc.dung` | Custom Field, cấu trúc cột | Áp lại khai báo trường | Giữ: cấu trúc do mã nguồn quản lý, không ghi số nghiệp vụ |
| `quyen_ap._doc_duoc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap._dong_quyen` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap._thieu` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap._xuat_duoc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap.can_cap` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap.can_cap_them` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap.can_khoi_phuc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap.cap_xuat_excel_v537` | Custom DocPerm.export | Có: bật lại export đã tắt trên vai có read | Cần anh Việt chốt chính sách thu hồi export; chưa sửa |
| `quyen_ap.co_quyen_hieu_luc` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `quyen_ap.dung` | Custom DocPerm | Có: cấp lại quyền đã tắt | Cần anh Việt chốt: quyền tối thiểu do repo giữ hay ưu tiên lần thu hồi tay; chưa sửa |
| `quyen_ap.ke_hoach_xuat_excel` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `so_don_erp_thuan.dang_bat` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `tai_khoan_btp.co_o_item_default` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `tai_khoan_btp.dung` | Custom Field, cấu trúc cột | Áp lại khai báo trường | Giữ: cấu trúc do mã nguồn quản lý, không ghi số nghiệp vụ |
| `tang_qua.nap_danh_muc` | Nhóm khách và mẫu thiệp CRM | Giữ ô sửa/tắt ở bản ghi tồn tại; tạo lại tên bị xoá | Cần anh Việt chốt xoá hẳn danh mục có được hiểu là ngừng gieo không; chưa sửa |
| `ten_hang_ncc.chen_vao_mau_in` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `ten_hang_ncc.them_vao_mau_in` | Print Format.html | Chỉ chèn khi mẫu khớp neo và chưa có dấu | Giữ: bản in được nghiệp vụ yêu cầu; mẫu không khớp thì báo, không đoán |
| `ten_nguoi.dung` | Property Setter | Áp lại thuộc tính màn/form | Giữ: quy tắc hiển thị và bắt buộc do mã nguồn giữ |
| `tham_chieu_tien.dung` | Property Setter | Áp lại thuộc tính màn/form | Giữ: quy tắc hiển thị và bắt buộc do mã nguồn giữ |
| `thanh_vien.dam_bao_ctkm_qua` | Vagabond CTKM | Giữ chương trình sửa/tắt; xoá hẳn thì tạo lại | Cần anh Việt chốt việc xoá hẳn Quà chào mừng; chưa sửa |
| `trang.doc_mot` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `trang.dong_bo` | Web Page | Có, chủ ý | Giữ: trang do repo giữ, không tạo mới, không hạ APPVER |
| `trang.duoc_day` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `trang.duong_tep` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `trang.loc_rac` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `trang.so_appver` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `trang_thai_thu._dung_o_ly_do` | Custom Field, cấu trúc cột | Áp lại khai báo trường | Giữ: cấu trúc do mã nguồn quản lý, không ghi số nghiệp vụ |
| `trang_thai_thu._them_lua_chon_dang_cho` | Custom Field.options | Chèn lựa chọn thiếu, giữ lựa chọn khác | Giữ: tập trạng thái/bếp mà mã nghiệp vụ sử dụng |
| `trang_thai_thu.dung` | Custom Field.options | Chèn lựa chọn thiếu, giữ lựa chọn khác | Giữ: tập trạng thái/bếp mà mã nghiệp vụ sử dụng |
| `tru_nvl_cong_thuc.an_kho_dich` | Property Setter | Áp lại thuộc tính màn/form | Giữ: quy tắc hiển thị và bắt buộc do mã nguồn giữ |
| `truong_tu_them._dung_nhom` | Custom Field, cấu trúc cột | Áp lại khai báo trường | Giữ: cấu trúc do mã nguồn quản lý, không ghi số nghiệp vụ |
| `truong_tu_them._khong_co_cot` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `truong_tu_them.dung` | Custom Field và các hàm con trong bảng | Có các nhánh gieo và quyền | Giữ bộ điều phối, sửa tại đúng hàm con |
| `tuyen_dung_form._chu_gon` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `tuyen_dung_form.chuan_form` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |
| `vai_cua_hang._dung_vai` | Role | Không sửa vai có sẵn | Giữ: khai vai mà mã app sử dụng |
| `vai_cua_hang._gan_vao_ho_so` | Role Profile, User.roles | Có: gắn lại vai đã gỡ khỏi hồ sơ | Cần anh Việt chốt ưu tiên hồ sơ do repo hay thu hồi tay; chưa sửa quyền |
| `vai_cua_hang._luu_lai_nguoi_dung` | Role Profile, User.roles | Có: gắn lại vai đã gỡ khỏi hồ sơ | Cần anh Việt chốt ưu tiên hồ sơ do repo hay thu hồi tay; chưa sửa quyền |
| `vai_cua_hang.dung` | Role Profile, User.roles | Có: gắn lại vai đã gỡ khỏi hồ sơ | Cần anh Việt chốt ưu tiên hồ sơ do repo hay thu hồi tay; chưa sửa quyền |
| `vai_cua_hang.vai_can_co` | Không ghi CSDL; trả giá trị hoặc đọc nguồn | Không tự thay dữ liệu người dùng | Giữ: phép thuần/đọc cho hàm cha, tác động ghi được ghi riêng ở hàm cha |

## Giới hạn
Không sửa chứng từ đã ghi sổ hay hoá đơn điện tử. Không đổi màn hình. Không gỡ dòng cũ trong `patches.txt`.


## Cách rà và quyết định v1104

- Đọc toàn bộ `execute()`, danh sách `after_migrate` và mọi dòng append trong `hooks.py`, theo tiếp lời gọi nội bộ, hàm callback và hai tác vụ nền gieo thẻ/bù ảnh. Bảng ghi mỗi hàm của repo riêng một dòng, kể cả phép thuần. API Frappe/ERPNext là ranh giới framework, không coi kiểm mô phỏng là nghiệm thu framework.
- Các nhóm `TRUONG_MOI` là dữ liệu khai trường, dùng chung `_dung_nhom`; không phải những hàm gieo riêng. Đã tách các lời gọi nghiệp vụ chen giữa phần khai trường để rà, không chỉ đọc tên hàm `dung`.
- Hai hàm chữa báo giá và chuyển bảng kê cũ cùng các hàm sửa hộp thư cũ vẫn được liệt kê dù đã ngừng gọi tự động. Không chạy chữa dữ liệu lịch sử, không suy rằng số nguồn đang lưu sai thì được tự sửa.
- Mở sổ đầu mùa trước rồi chuyển trong cùng lượt, tránh lượt cập nhật thứ hai mới chuyển số. Không có dấu lịch sử đủ chắc để phân biệt số nhà in 0 do người dùng nhập với số 0 do cột mới tạo. Vì vậy giữ mọi số 0 đã lưu ngay từ lần nâng đầu, không đánh dấu lần đầu bằng cách chuyển trước rồi mới nhớ. Ô đích None mới được xét chuyển; phần theo ngày ở nguyên nguồn bếp, phần đầu mùa phải về 0 cùng lúc ghi nguồn nhà in. Có bảng đợt thì giữ nguyên vì ô nhà in là kết quả tính.
- Thêm/sửa/xoá định mức không tự đổi nguồn bếp thành nguồn nhà in. Số còn bán của mã hộp được bảo toàn; lượng ruột cần dùng và giới hạn ghép hộp vẫn tính theo định mức người dùng vừa chọn.
- Dấu gieo riêng bảo vệ cả bảng rỗng và mục đã xoá. Đã kiểm mã [Frappe v16 installer](https://github.com/frappe/frappe/blob/version-16/frappe/installer.py): `install_app` gọi `set_all_patches_as_completed`, hàm này chèn Patch Log cho mọi patch chưa có, không chạy nội dung patch. Vì vậy tên patch đơn thuần không chứng minh đã gieo. `da_qua` ưu tiên mốc riêng; nếu chưa có mốc, đọc hết log không skipped của `vagabond.patches.%`, lấy thời điểm đầu app và dòng của bản nhỏ nhất >= ngưỡng gieo (so số, không so chuỗi). Chỉ khoảng cách trên 1 giờ chứng tỏ lần nâng theo quy ước này; đúng 1 giờ còn trong lô cài. Lô cài có v1104 trở lên chưa chứng minh đã gieo, kể cả đã nâng thêm bản sau đó: phải gieo và chỉ ghi mốc sau thành công. Lô cài sau bản giới thiệu nhưng trước v1104 có thể đã được mã cũ gieo, nên giữ cả phần người dùng đã xoá khi nâng dần. Mốc phân biệt 1104 là bản phát hành cơ chế này, cố định sau khi phát hành, không tăng theo APPVER. Log đủ bản nhưng thiếu/hỏng creation thì giữ dữ liệu cũ, cần đối chiếu riêng; không có bản đủ ngưỡng thì cho gieo. Đây là cách suy từ lịch sử, không phải bằng chứng bước gieo cũ thành công; cài kéo dài quá 1 giờ hoặc log bị sửa cần đối chiếu riêng. Không commit ở helper.
- Màn mới: không. Không thêm chặn người dùng. Không đổi quyền, workflow, số tiền hay ánh xạ kế toán trên chứng từ.

## Cần anh Việt chốt

1. Quyền AP, xuất Excel và vai trong hồ sơ: hiện mã nguồn tự cấp lại quyền đã gỡ. Giữ chính sách quyền tối thiểu từ repo hay cho phép lần thu hồi trên Desk thắng? Chưa sửa các hàm quyền.
2. Workflow chi: hiện luôn dựng lại bước/đường đi và bật `is_active=1`. Cho phép tắt/sửa trên Desk hay luôn áp khuôn từ repo? Chưa sửa.
3. Mục sidebar, nhóm/mẫu CRM và Quà chào mừng: xoá hẳn có nghĩa là không được tạo lại hay đó là danh mục phải có? Chưa sửa các nhánh này.
4. `nghiep_vu_tien.nap_lai_hang_loat` hiện điền nhãn máy tính cho cả phiếu đã ghi sổ. Không đổi tiền hay tài khoản, nhưng cần chốt có tiếp tục điền nhãn lịch sử trong mỗi lượt cập nhật không. Không chạy hoặc sửa chứng từ trong phiên.


### Bổ sung P1: cài mới có sẵn Patch Log

- Thêm 6 ca trong bộ v1104 đã đăng ký: bốn nơi gọi chạy hàm nghiệp vụ thật với biên CSDL giả, các ca giờ/ngưỡng/thiếu ngày/skipped/phân trang, và danh sách tên phương thức mặc định. Bốn nơi gồm giá sỉ, gợi ý mua, Mode of Payment và tài khoản Shinhan. Mỗi nơi xét cài mới, cài mới nâng thêm bản trước khi gieo, site cài trước v1104 và nâng dần, giữ dữ liệu sau nâng, xoá không gieo lại.
- Trên mã trước sửa P1: 5 ca đỏ, ca chốt danh sách tên xanh. Phương thức thanh toán chạy qua `_mo_loi_next` thật, kiểm có tạo dòng, không chỉ mock lời gọi.
- Ca tên MAC_DINH chặn thêm tên mà chưa cập nhật mốc gieo và ca chuyển tiếp, thông báo nói rõ các việc đó. Không đổi APPVER 1104.
- Kết quả bổ sung P1: 89/89 ca liên quan xanh (28 ca v1104, gợi ý mua, Shinhan và ghi mốc). Pyflakes hai tệp Python sửa: mã 0. Bắt 11/11 đột biến bằng python3 -B: bỏ mốc riêng, đổi ngưỡng phiên bản, lấy bản lớn nhất, đổi ranh giới 1 giờ, bỏ bảo vệ lô cài cũ, bỏ bảo vệ thiếu ngày, nhận skipped, giới hạn trang, thu hẹp sai tập log của app, gom cả bản nâng vào lô cài và thêm tên phương thức chưa có mốc mới. Đã trả mã về đúng sau mỗi lượt; log ở /tmp/v1104-p1-mutation-*.log. Không chạy cổng đầy đủ, Claude chạy sau khi rà.


### Bổ sung sau bench: cài đặt ERPNext có sẵn trong Singles

- Nguyên nhân: ERPNext cài mới đã lưu các ô mặc định vào Singles. Chỉ xét dòng chưa tồn tại bỏ sót cả sáu cài đặt của tiệm. Dùng `gieo_mot_lan` cho từng ô; chỉ ghi mốc sau khi đặt thành công và xoá bộ đệm. Vai chưa có thì bỏ qua đúng ô vai, không ghi mốc, lượt sau thử lại. Site đã qua bản giới thiệu giữ mọi lựa chọn đã lưu.
- Mốc theo lịch sử mã: [v316](https://github.com/thevagabondpatisserie/vagabond/commit/b984f38fbc5897f6a579e6962d18e0473d64ce39) đặt `role_to_override_stop_action`; [v318](https://github.com/thevagabondpatisserie/vagabond/commit/d929446046c516edd3fc6c5d5d76a8211ab93838) đặt `maintain_same_rate_action=Warn` và `over_delivery_receipt_allowance=10`; [v338](https://github.com/thevagabondpatisserie/vagabond/commit/c06f6fa2702c8d0a97364a53213d54cbdebda474) đặt `over_billing_allowance=10`, `role_allowed_to_over_bill=Accounts Manager` và `set_landed_cost_based_on_purchase_invoice_rate=1`. Mỗi ô có khoá `vgb_cai_dat_<field>_v<ban>`, không gộp các mốc khác bản.
- Rà lại site mới: `hop_thu.dung` vẫn dựng tài khoản chưa có bằng `_khai`; `gioi_thieu.gieo_mac_dinh` vẫn gieo ba ô 1/2/2 khi chưa có dòng, khai trường cũng có đúng mặc định này. Hai hàm mở sổ/chuyển số mùa vụ không có mùa nào cần chuyển trên site trắng, không bỏ mất dữ liệu khởi tạo. Giá sỉ, gợi ý mua và phương thức thanh toán dùng nhận diện lô cài đã sửa P1, vẫn gieo từ rỗng. `_mo_loi_next` tạo Mode of Payment trong lần gieo đó. Shinhan vẫn đòi có Bank Account và công ty để nối, thiếu thì chưa ghi mốc, giống điều kiện trước PR. Không thấy phần gieo site mới bị mất thêm trong các hàm này.
- Đường bench thật trong `khung/bench_thu/dung_ci.sh`: cài ERPNext, cài app, dựng nền, `nang_cap_ci.chuan_bi`, rồi migrate hai lượt. [Frappe đúng SHA bench](https://github.com/frappe/frappe/blob/f33ac3f00ab818e21b25ddbec93efb653fd9aa1b/frappe/installer.py) chèn toàn bộ Patch Log liên tiếp khi cài app, không chạy từng patch. `chuan_bi` xoá một số dấu lịch sử, trong đó dòng đồng bộ duy nhất là v460. Lượt migrate đầu vì thế chạy `dong_bo_cau_truc.execute`: gọi `truong_tu_them.dung` trước (gồm gieo Mode of Payment), rồi gieo sáu cài đặt. [Migrate cùng SHA](https://github.com/frappe/frappe/blob/f33ac3f00ab818e21b25ddbec93efb653fd9aa1b/frappe/migrate.py) chạy patch trước `after_migrate`; hook lại gọi dựng trường rồi gieo cài đặt. Lượt hai giữ mốc, không ghi đè. Site mới thông thường không xoá v460 nên cần lời gọi mới trong after_migrate, dù không chạy execute.
- Khi v460 được ghi lại muộn, các dòng v316/v318/v338/v668/v678/v890 vẫn thuộc lô cài đầu. `da_qua` chọn bản nhỏ nhất đủ ngưỡng, không chọn dòng v460 vừa ghi hay bản lớn nhất. Lô đầu chứa v1104 nên chưa bị coi là đã gieo. Khoảng cách từ cài app tới migrate không gây nhận nhầm. Giới hạn vẫn như trên: log thiếu/hỏng ngày hoặc chính lô ghi Patch Log kéo dài quá một giờ cần đối chiếu riêng.
- Kết luận trên mã cho 72 ca đỏ: 70 ca có đường tạo phương thức còn thiếu; hai ca v666 có ngưỡng và vai vượt hoá đơn. [ERPNext đúng SHA bench](https://github.com/frappe/erpnext/blob/de591661b9ba0bd3f62ac25b99b5c85c723515f6/erpnext/controllers/status_updater.py) cho người có vai được cấu hình vượt ngưỡng bằng cảnh báo, nên 15% không còn bị chặn chỉ vì lớn hơn ngưỡng 10%. Đây là đối chiếu điều kiện đầu vào, chưa phải kết quả chạy lại 72 ca trên ERPNext thật.
- Ca bench `_cai_dat` thử cả lịch sử đã nâng và lô cài mới, dùng Singles tên giả, mốc có tiền tố ngẫu nhiên riêng và xoá mốc trong finally; khung bench rollback toàn bộ ca và dọn cache. Không sửa Patch Log, cài đặt hay mốc thật. Ca khung thêm mặc định ERPNext có sẵn, mốc từng bản, vai xuất hiện muộn, lỗi ghi, đường hook cài mới và v460 được ghi lại muộn.
- Kiểm lượt bổ sung này với `TZ=UTC`: ba ca mới đỏ trên mã cũ (không ghi ô nào khi Singles đã có mặc định), sau sửa 94/94 ca liên quan xanh. Pyflakes bốn tệp Python sửa trả mã 0. Bắt 14/14 đột biến bằng `python3 -B`: bỏ kiểm mốc, bỏ kiểm vai, bỏ ghi mốc, ghi mốc trước khi ghi ô, đổi sai từng nhóm mốc v316/v318/v338, bỏ ghi từng ô trong sáu ô và bỏ hook cài mới. Đã trả mã về đúng. Đã sửa ca bench nhưng chưa chạy bench ERPNext thật hay cổng đầy đủ trong lượt này.
