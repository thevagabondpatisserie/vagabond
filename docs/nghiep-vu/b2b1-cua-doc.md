# B2b.1: cửa đọc và phạm vi công bố

## Đã công bố

30 ô mới, cộng 12 ô B2a thành 42 ô trong O_THU_DUOC:
BCSANG, BCHUB, BC:BC03, BC:BC04, BC:BC05, BC:BC08, BC:BC07,
BGIA, TRUKHO, CP242, DSMETA, GVT, BGSI, TS và 16 ô DM (DMSP, DMNSP, DMDVT, DMQD,
DMKHO, DMBOM, DMNCC, DMNNCC, DMGIA, DMKH, DMNKH, DMPT, DMNH, DMTK,
DMTHUE, DMTHUEM). Ảnh chụp cũ 12 ô vẫn chỉ tác động đúng 12 ô đó.

- Đọc dấu B3a được phép thêm một SQL, nhớ trong request: cửa thật lần đầu
  +1, lần hai +0. Kiểm cả chưa bật và bản 12 ô cũ với đệm ảnh chụp trống:
  ngoài phạm vi không tải ảnh chụp. Kết quả/lỗi và truy vấn nghiệp vụ giữ nguyên.
- PHAM_VI_SU_CO_B3A cố định 12 ô ban đầu, không tăng cùng O_THU_DUOC.
  Mất phạm vi chỉ chặn 12 ô đó; có phạm vi thì dùng đúng dấu. Boot, cửa đọc,
  trạng thái và xem trước tắt dùng cùng phép tính.
- BC20: bo_ho_so.tai kiểm BCHUB trước quyền tải bộ cũ. Thêm ô không mở xuất
  hàng loạt. Tệp vẫn chọn từ chứng từ của kỳ và File.is_downloadable;
  không nhận đường dẫn tuỳ ý, không sửa quyền tệp sẵn có.
- B3a đã lấy số mục từ phạm vi bản. Kịch bản ảnh chuyển số cố định sang
  đọc hằng thật; mẫu kiểm ảnh chụp cũ vẫn giữ 12.

## Chưa hoàn tất, để ngoài (18 ô)

Đây là phần còn thiếu của lượt 2, không phải kết luận không thể tách được.
Không đổi các đường sản phẩm này để tránh công bố cửa chưa đủ bằng chứng.

| Ô | Cửa còn phải tách và kiểm |
|---|---|
| BNTM, NQ | nop_quy.danh_sach/chi_tiet/xuat_pdf dùng hai lối vào; PDF và ảnh phải theo đúng phiếu |
| CN, CNPT | cong_no.xem_phieu/xuat_phieu, cong_no_ncc.danh_sach còn dùng ở tài chính; giữ pháp nhân và che thông tin theo vai |
| SODU | tra_truoc_khach và luồng thu tiền dùng chung, phải tách cửa đọc khỏi đối chiếu/ghi nhận |
| SOTANG, DUYETTANG | hang_tang.chi_tiet/xuat_ds dùng cả sổ và duyệt; chưa kiểm đầy đủ phạm vi tệp |
| DUCHI, APPTT, DSTTNB | Lịch dự chi đi tới ho_so_tt.chi_tiet/xuat_ho_so/xem_to_app; de_nghi_chi.chi_tiet còn set_value bù nội dung chuyển khoản |
| NCC | ncc.tai_khoan dùng cả Supplier Desk, danh_sach dùng ô chọn; không được mở số tài khoản theo ô đọc |
| HDMUA, DCM | hoá đơn thư, PDF/XML và frappe.client; doc_ngay/tai_xml là kéo và cập nhật, không phải đọc |
| DSVN | doi_soat_vendor.chi_tiet được gọi sau ghi ở dòng 716, 1419, 1437; còn thư gốc và tệp cần ràng nguồn |
| GHDSI | ds_hd trả URL tệp hợp đồng trực tiếp, chưa có cửa hẹp theo hợp đồng |
| HT | hoan_tien.ds bù so_hddt; don_huy.ds_phieu bù diem_ban; tai_unc/tai_tep dùng chung nhiều ô |
| BT, SKCHO | Bút toán, gắn sao kê và bộ chọn động scrKhopSepay dùng chung; chưa tách hồ sơ hẹp theo từng ô |

## Tệp và kiểm

- Sản phẩm lượt này: quyen_vao_thuan.py, quyen_vao.py, quyen_hieu_luc.py,
  bao_cao.py, bo_ho_so.py. Không đổi vai, màn, phiên bản hoặc đường ghi sổ.
- thu_quyen_b2b1.py: so nền có dòng cho bảy họ cửa; 224 cặp tập rỗng
  vẫn giữ; kiểm +1/+0, phạm vi sự cố, trạng thái, xem trước tắt, tải BC20.
- Máy quét JS và cua_doc_b2b1.json từ lượt 1 giữ chốt thêm API phải khai;
  bổ sung cửa tải BC20 do máy chủ trả về, bench gọi trực tiếp cửa đó.
- Bench bổ sung đọc khoản 242 giả thật rồi chặn lập/ghi sổ/chi/bỏ nháp,
  so số chứng từ/GL và Has Role/Role Profile. Chưa chạy ERPNext trong hộp cát;
  chưa có ca duyệt/chi/huỷ phiếu cho các ô chưa triển khai.
- dot_bien_b2b1.py: thêm đổi phạm vi sự cố thành toàn bộ hằng và bỏ cửa tải
  BC20, đọc thừa ảnh chụp ngoài đợt. Không sửa nguồn trên đĩa để thử đột biến.

Kết quả hộp cát (TZ=UTC): chay.py một lượt, 10.021 đạt, 5 hỏng đã biết
(ba ca máy in bị cấm localhost, v631 AST trên Python 3.9, v807 Chromium).
Bộ liên quan sau sửa nhánh đọc ảnh chụp: 89/89; đột biến 11/11;
chot_chan không có lỗi. Pyflakes còn cảnh báo import tái xuất VAI_BAO_VE
đã có từ trước. Chưa chạy bench ERPNext.

Ngoài năm tệp sản phẩm ở trên, sửa hai thu_quyen_b2b1.py (khung/bench),
hai thu_quyen_vao_b2a.py (chốt tập ô công bố), cua_doc_b2b1.json,
dot_bien_b2b1.py và ui_b/kich_ban_quyen_ap_dung.cjs; cùng tài liệu này là
13 tệp. Không sửa bep/, không cần ghép lại app.

Màn mới: không. Không gọi site/GitHub/mạng; không commit, push, đổi nhánh.

## Nhánh b2b1b: trạng thái thực hiện

Đã thêm GVT: tinh, chi_tiet, ds_thu, tinh_thu, tim_nl đều kiểm đúng ô.
Không gắn vào _doc, _bang, _tinh_cac_phieu hay validate. Bốn cửa ghi vẫn
kiểm QUYEN_CHOT. Không có tệp riêng ở màn này. Kiểm kê scrGiaVonTam
đặt da_ra=true; giữ nguyên việc bỏ qua màn da_ra=false của phiên khác.

TCQUY giữ luật riêng, ngoài phạm vi công bố: quy_tien_mat._duoc_xem
là vai kế toán HOẶC tai_chinh.co_quyen, không phải chỉ quyền cá nhân.
Danh bạ TCQUY hiện lấy vai kế toán; không được dùng bảng thay cửa cá nhân.
Không sửa đường kiểm quỹ/nộp quỹ.

Chưa hoàn thành chín ô khác trong lượt được giao. Các bước dưới đây là
việc còn phải làm, KHÔNG phải bằng chứng chúng không thể tách an toàn:

| Ô | Chỗ còn thiếu và cách tách tối giản |
|---|---|
| GHDSI | gia_si.ds_hd trả tep; cần cửa nhận mã hợp đồng, kiểm File gắn đúng hợp đồng trước tải; giữ URL cũ cho vai cũ |
| SOTANG, DUYETTANG | hang_tang.ds_don/chi_tiet/xuat_ds chung hai ô; tách mã ô cố định và kiểm chặng ở máy chủ, tách hồ sơ đơn đọc khỏi đường quầy |
| SODU | tra_truoc_khach.ds/so_khach dùng cả tài chính; cần cửa riêng và hồ sơ hẹp cho lần nạp/hoàn, giữ so_du cho thu tiền |
| CN | cong_no.xem_phieu được gọi sau ghi ở dòng 642, 1088, 1462 và xuất ở 1736; tách lõi và cửa PDF theo phiếu |
| CNPT | cong_no_ncc.danh_sach trả file_url của Journal Entry; cần cửa tải UNC theo hoá đơn và bút toán liên kết, giữ kiểm pháp nhân |
| NCC | ncc.chi_tiet gọi _tai_khoan không che, tai_khoan còn phục vụ Desk; phải giữ quyền cũ cho tài khoản ngân hàng, tách dữ liệu đọc mới không có số tài khoản |

Ca mới: ba ca khung GVT (so nền có dòng, chặn ghi, giữ lõi), một ca bench
đọc Item giả thật và kiểm GL/Item Price/phiếu thử/vai không đổi, hai đột biến.
Bench chưa chạy trên ERPNext. Không sửa bep/, phiên bản hoặc bản vá.

Kết quả lượt b2b1b: bộ liên quan 45/45; đột biến 13/13 (hai đột biến GVT
mới); pyflakes và chot_chan không lỗi. chay.py chạy một lần: 10.063 đạt,
6 hỏng. Ngoài năm lỗi môi trường đã biết còn ca v1133 mã ngừng trong kế
hoạch sản xuất: Frappe giả thiếu table_exists khi chạy chung. Nhóm này chạy
riêng đạt 5/5; nạp toàn bộ bộ kiểm rồi chạy riêng ca lỗi cũng đạt. Chưa chốt
nguyên nhân phụ thuộc thứ tự, không sửa mã kế hoạch sản xuất để lách ca.
Lượt này chưa hoàn tất phạm vi 11 ô, chưa đủ để báo sẵn sàng PR cho cả nhóm.

## Lượt BGSI, TS, SOTANG, DUYETTANG

Đã công bố BGSI và TS. BGSI chỉ gác ds_bang/xem_bang/xuat_excel_bang;
ds_bang_chon và các phép chọn giá Sales giữ nguyên. Người chỉ thêm ô không
chạy dam_bao; cờ sua vẫn theo quyền giám đốc cũ.

TS gác danh_sach, chi_tiet, so_tai_san, xem_truoc_khau_hao. Hai nhánh xem
trước cấu hình (cai_dat/mo_khoa_ccdc, that_su=0) gác ô nhưng vẫn đòi quyền
cấu hình cũ. Nhánh ghi that_su=1 giữ cổng cũ. chay_khau_hao gọi lõi riêng
_doc_khau_hao, giữ cả hai lần kiểm quyền xem và quyền chạy cũ. Người chỉ
thêm ô đọc chi tiết/lịch theo công ty hiện tại. Không đổi dữ liệu hay vai.

SOTANG và DUYETTANG CHƯA công bố. Ca thu_cua_tang_co_dinh thử tách thân
ds_don thật thành lõi và hai cửa cố định trong bộ nhớ: cửa thêm đọc được,
cửa bị thu bị từ chối. Nhưng tài khoản Quản lý cửa hàng vẫn đọc lại chính
phiếu đó qua hang_tang.ds_don cũ của DTQ. DTQ cho chọn Mọi chặng, không
chỉ đọc phiếu chờ quản lý. Gác đường cũ bằng một trong hai ô thì lại chặn
DTQ. Đây là phần khảo sát trước còn thiếu: không thể chỉ tách cửa mới và
giữ nguyên toàn bộ phạm vi đọc của DTQ mà tuyên bố đã thu hai ô này.

Điểm vướng cụ thể: hang_tang.ds_don/_tap và xuat_ds không phân biệt lối
vào; chi_tiet trả _anh_cua_to (URL File trực tiếp); bao_cao và
_da_tang_thang cộng rộng hơn phiếu đang mở. Chưa sửa sản phẩm hang_tang.
Cách tiếp tối giản: xử lý chung DTQ với hai ô, xác định rõ tập phiếu DTQ
còn được đọc khi cả hai ô bị bỏ, rồi áp cùng tập đó cho danh sách, chi
tiết, số tổng, Excel và ảnh. Cửa ảnh nhận mã phiếu và File, kiểm quan hệ
cùng pháp nhân. Không thay cửa duyệt/từ chối/đổi người duyệt. Bản thử chỉ
ở ca khung, không thêm whitelist chưa an toàn. Chưa hoàn tất cả bốn ô.

Kiểm lượt này: 70 ca liên quan đạt, 17/17 đột biến (bốn mới cho BGSI/TS).
Ca app chạy cả hai màn chỉ đọc và so HTML chưa hiệu lực với HEAD. Đã ghép
app_bep.js. Chốt chặn không lỗi; pyflakes còn ba cảnh báo có sẵn: json,
nowdate trong tai_san.py và VAI_BAO_VE được xuất lại từ quyen_vao_thuan.py
cho quyen_vao dùng. Có hai ca bench mới; chưa chạy ERPNext.
Bench TS dựng hai tài sản và lịch trong DB, hai pháp nhân giả riêng, kiểm
SQL chỉ trả một lịch đúng phạm vi. Fixture dùng db_insert để không kích
hoạt ghi sổ; ca này không kiểm luồng tạo/submit Asset của ERPNext. Chưa
chạy hai ca bench trên ERPNext. Không chạy chay.py đầy đủ theo yêu cầu.
