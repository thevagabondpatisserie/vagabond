# B2b.1: cửa đọc và phạm vi công bố

## Đã công bố

39 ô mới, cộng 12 ô B2a thành 51 ô trong O_THU_DUOC:
BCSANG, BCHUB, BC:BC03, BC:BC04, BC:BC05, BC:BC08, BC:BC07,
BGIA, TRUKHO, CP242, DSMETA, GVT, BGSI, TS, NCC, GHDSI, SODU, CN, CNPT, SOTANG, DUYETTANG, BNTM, NQ và 16 ô DM (DMSP, DMNSP, DMDVT, DMQD,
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

## Chưa hoàn tất, để ngoài (9 ô)

Đây là phần còn thiếu của lượt 2, không phải kết luận không thể tách được.
Không đổi các đường sản phẩm này để tránh công bố cửa chưa đủ bằng chứng.

| Ô | Cửa còn phải tách và kiểm |
|---|---|
| DUCHI, APPTT, DSTTNB | Lịch dự chi đi tới ho_so_tt.chi_tiet/xuat_ho_so/xem_to_app; de_nghi_chi.chi_tiet còn set_value bù nội dung chuyển khoản |
| HDMUA, DCM | hoá đơn thư, PDF/XML và frappe.client; doc_ngay/tai_xml là kéo và cập nhật, không phải đọc |
| DSVN | doi_soat_vendor.chi_tiet được gọi sau ghi ở dòng 716, 1419, 1437; còn thư gốc và tệp cần ràng nguồn |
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

## Nhánh b2b1b: các lượt trước (lịch sử)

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
| CN | cong_no.xem_phieu được gọi sau ghi ở dòng 642, 1088, 1462 và xuất ở 1736; tách lõi và cửa PDF theo phiếu |
| CNPT | cong_no_ncc.danh_sach trả file_url của Journal Entry; cần cửa tải UNC theo hoá đơn và bút toán liên kết, giữ kiểm pháp nhân |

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

## Lượt NCC, GHDSI, SODU, CN, CNPT

NCC đã công bố: danh_sach, chi_tiet, mon_chua_gan, xuat_excel gác ô cố định.
Người chỉ thêm ô không đọc Bank Account; lịch sử mua và số nợ giới hạn công ty
mặc định. Cờ gán/sửa giữ vai cũ. tai_khoan cho Supplier Desk và tk_mac_dinh
cho phiếu chi giữ nguyên. Bộ chọn danh_sach hiện chỉ gọi trong scrNccGan,
là màn con của NCC; không có caller ở màn khác trong nguồn hiện tại.
Ca so nền có dòng, lỗi, truy vấn; ca thu, thêm, ghi, Desk và app thật đã đạt.
Có ca bench dữ liệu giả, chưa chạy ERPNext. Màn mới: không.

GHDSI đã công bố: ds_hd và tai_tep_hd gác mã cố định. Người chỉ thêm ô nhận
URL cửa hẹp theo mã hợp đồng; máy chủ tra lại trường tep và quan hệ File.
Tệp cũ chưa gắn đúng hợp đồng bị từ chối ở cửa hẹp; không đổi File/URL cũ.
Vai Sales/Kế toán vẫn dùng URL cũ; hd_cua_khach, lịch nhắc hạn và cửa ghi
không đổi. Giá hợp đồng không có trường công ty, vẫn là bảng giá dùng chung.
Ca khung có dòng và tệp, so nền, ghi, quan hệ tệp và app đạt; có ca bench
SQL quan hệ thật, nội dung tệp giả trong bộ nhớ, chưa chạy ERPNext.

SODU đã công bố: ds, so_khach và xem_hoan_coc gác ô. Tài chính gọi _doc_ds
sau cửa vai bán hàng cũ; so_du, cai_dat của form nạp và các cửa ghi giữ nguyên.
Sổ và hồ sơ hoàn của người thêm ô chỉ truy vấn O_DOC_SO, không có tài khoản,
sao kê, diễn giải chuyển tiền. Hồ sơ hẹp lọc mã phiếu, khách và công ty app.
Màn phiếu hoàn đang có nhận lối đọc từ sổ; luồng tạo/chi từ hồ sơ thanh toán
vẫn dùng cửa cũ. Không có ảnh/PDF trả về trong hồ sơ SODU này.
Ca nền có phiếu nạp/hoàn, thu/thêm, cửa ghi, luồng tài chính và app đã đạt.
Có ca bench dùng phiếu giả trong DB và so GL, chưa chạy ERPNext.

CN chưa công bố. Đã viết và chạy bản thử tách thân ds_khach_no,
ds_tien_da_ve thật thành lõi không whitelist và cửa CN cố định trong bộ nhớ.
Cửa thu chặn trước dữ liệu, cửa thêm đọc được, lập phiếu vẫn từ chối.
Tuy nhiên ca cn_thu_pham_vi dựng hai hoá đơn cùng khách thuộc hai công ty:
cong_no._hd_no_tho/bang_khach_no trả tổng 300 gồm cả 100 của A và 200 của B;
TRUONG_NO không có company. Ca cn_thu_tep chạy _tap_tien_da_ve thật và nhận
tep_unc là URL gốc do thu_tien.phieu_thu_nhap trả, không qua quan hệ phiếu.
Bản thử chưa an toàn, không sửa sản phẩm cong_no.py, không thêm CN vào hằng.
Cần tiếp tục truyền phạm vi từ cửa đọc xuống hai đường hoá đơn và tổng trước
khi cộng; cửa UNC nhận phiếu thu + hoá đơn và kiểm cùng công ty. Còn phải tách
xem_phieu khỏi tao_phieu/kiem_sepay và _phieu_html, che QR/link nhận tiền cho
người thêm ô. Đây là phần còn thiếu của bản thử, không kết luận không thể làm.

CNPT chưa công bố. Ca cnpt_thu_cua biên dịch _doc, _ket_qua và danh_sach thật
thành bản thử trong bộ nhớ: tách get_list dành cho vai mua sang get_all chỉ
trong lõi thử, bộ chọn giới hạn một công ty cố định, cửa CNPT chặn trước đọc.
Ca đọc được hoá đơn đúng công ty, từ chối công ty khác và từ chối lập/duyệt;
nhưng cong_no_ncc.danh_sach vẫn trả cho_duyet[].unc là URL File trực tiếp
của Journal Entry. Chưa có cửa tải kiểm lại hoá đơn cùng pháp nhân, dòng
Journal Entry Account tham chiếu hoá đơn và File gắn đúng Journal Entry.
Bản thử chưa an toàn nên không sửa sản phẩm cong_no_ncc.py, không thêm CNPT
vào hằng. Còn phải xử lý các cửa con khoản đã trả/xem trước ERP và thẻ đối
chiếu trong scrNoPhaiTra, giữ nguyên cửa ghi. Không gọi đây là đã hoàn thành
phân quyền CNPT; bằng chứng hiện tại là bản thử chạy được và tái hiện lỗ hở.

Kết quả cuối lượt: 265/265 ca liên quan đạt, gồm so nền dữ liệu và lỗi,
so HTML sáu màn với HEAD, dấu chỉ đọc một lần mỗi yêu cầu, phạm vi công ty,
quan hệ phiếu/tệp, cửa ghi và caller dùng chung. Đột biến bắt 26/26, trong
đó chín ca mới của NCC/GHDSI/SODU. Không chạy chay.py đầy đủ. Ba ca bench
đã viết nhưng chưa chạy trên ERPNext, chưa xác nhận hành vi DB thật.
Chốt chặn và git diff --check đạt. Pyflakes không có cảnh báo mới trong
mã sản phẩm/ca kiểm; chay.py thêm một cảnh báo import chưa dùng do đăng ký
module bằng import, cùng mẫu sẵn có. Ba cảnh báo sản phẩm có sẵn ở HEAD:
getdate trong ncc.py, datetime trong tai_chinh.py, VAI_BAO_VE xuất lại trong
quyen_vao_thuan.py. Cú pháp tất cả tệp Python đã sửa đạt.

Tệp sản phẩm đã sửa: ncc.py, gia_si.py, tra_truoc_khach.py, hoan_coc.py,
tai_chinh.py, quyen_vao_thuan.py; bep/20-danh-muc-quyen.js,
bep/55-so-du-tra-truoc.js, bep/64-banh-si.js và app_bep.js đã ghép.
Kiểm kê cua_doc_b2b1.json đánh da_ra=true cho các màn đã công bố, hai
whitelist mới đã đăng ký thu_cua_ngo.py. Màn mới: không.

Bản sửa còn ở working tree để Claude rà và commit. Nhánh
codex/phan-quyen-b2b1b; SHA nền/HEAD không đổi:
9c503bb373cc3d346a0bf72cb905ca43afaf9545. Chưa có SHA cho phần sửa này.
Không gọi mạng/site/GitHub; không commit, push, merge, deploy hoặc đổi
APPVER, patches.txt, _phien-ban.md. Chưa hoàn tất phân quyền CN/CNPT.

## Lượt CN, CNPT, SOTANG, DUYETTANG, BNTM, NQ

CN đã thêm vào phạm vi mã nguồn. Người chỉ thêm ô đọc mọi tổng, danh sách
và tab tiền về theo công ty mặc định. Phiếu gom chỉ đọc khi mọi hoá đơn
cùng công ty và đúng khách của dòng. UNC qua cửa tai_unc nhận phiếu thu,
hoá đơn và mã File, kiểm khách/công ty/quan hệ. QR, link trả thẻ, thông tin
giao dịch và nút ghi không mở cho người chỉ thêm ô. Vai cũ giữ tổng gộp và
URL cũ. Tài chính, khách sỉ và phản hồi sau ghi dùng lõi không gác ô.
Ca khung có hai công ty, so nền, thu/thêm, cửa ghi và tệp đã đạt. Có ca
bench dùng dữ liệu giả trong DB, chưa chạy ERPNext. Màn mới: không.

CNPT đã thêm vào phạm vi mã nguồn, gồm thẻ hoá đơn và Đối chiếu. Vai cũ
vẫn dùng get_list và User Permission; người chỉ thêm ô dùng công ty mặc
định, không trả tài khoản hay diễn giải chuyển tiền. UNC chờ duyệt nhận
mã hoá đơn và File, kiểm Journal Entry cùng công ty, dòng tham chiếu đúng
hoá đơn/nhà cung cấp/tài khoản nguồn. Thẻ Đối chiếu gác riêng bốn cửa đọc,
không gác doc_so/bien_ban_pdf mà web nhà cung cấp dùng. Cửa tệp kiểm File
gắn đúng biên bản. Không mở gửi, cấp link hay duyệt. Có ca khung so nền,
phạm vi, ghi và tệp; có ca bench SQL thật, chưa chạy ERPNext.

SOTANG và DUYETTANG đã thêm vào phạm vi mã nguồn. Mỗi ô có cửa danh sách,
chi tiết, báo cáo, Excel và ảnh cố định. Người chỉ thêm ô đọc đúng công ty,
không nhận mã bảo mật hoá đơn, không mở duyệt/nhắc. Cửa DTQ cũ tự thu phạm
vi khi Sổ hoặc Duyệt bị bỏ: chỉ đơn chưa ghi sổ, chưa huỷ, đang chờ quản lý
và xin chính người đang xem duyệt, loại đơn tự xin. Mọi tổng, chi tiết,
Excel và báo cáo của cửa cũ theo cùng tập này. DTQ không bị chặn theo ô
Sổ/Duyệt. Trước khi áp dụng hoặc ngoài ảnh chụp, cửa cũ giữ truy vấn và
kết quả cũ. Ảnh của người thêm ô đi qua cửa theo đơn và File. Ca khung so
nền, thu/thêm độc lập, DTQ và tệp đạt; có ca bench, chưa chạy ERPNext.

BNTM và NQ đã thêm vào phạm vi mã nguồn. BNTM có cửa danh sách/chi tiết/
Excel/PDF/ảnh/bộ chọn điểm riêng; NQ giữ tên API cũ và gác mã NQ cố định.
Người chỉ thêm ô đọc các điểm bán đang có trong cấu hình, kể cả điểm tắt;
BNTM thêm điều kiện người giao là mình, cả khi sửa chi_toi từ client.
Chi tiết, ảnh minh chứng, chữ ký và PDF kiểm lại cùng phạm vi phiếu.
Ảnh lưu trong trường được trả qua cửa hẹp; ảnh File phải gắn đúng phiếu,
không thay quyền File cũ. PDF đọc ảnh tại máy chủ sau kiểm phiếu, không
kéo URL riêng qua HTTP. Cửa sửa giám đốc và bộ chọn doanh thu của màn lập
phiếu giữ quyền thao tác cũ. Ca nền có ảnh/PDF/Excel, thu/thêm, ghi, đổi
người/điểm và File đạt. Có ca bench dữ liệu giả, chưa chạy ERPNext.

Kết quả kiểm lượt này: 500/500 ca khung liên quan đạt; lượt kiểm riêng
kiểm kê/cửa đọc B2b và hồi quy NCC/GHDSI/SODU đạt 54/54. Đột biến bắt
41/41. 15 bộ ca Node liên quan đạt, gồm ca mới nạp toàn app để đi qua
sáu ô, chi tiết, tab Đối chiếu, ảnh/PDF, cờ thao tác và đổi ngữ cảnh quyền.
Các bộ ca cũ chỉ nạp vài phần app đã nạp thêm phần quyền thật, không thay
hàm quyền bằng giá trị giả. Không chạy chay.py đầy đủ. Bench đã viết cho
sáu ô với chứng từ giả, so số chứng từ/GL và vai, không commit; chưa chạy
trên ERPNext. Chưa kiểm được hành vi DB thật và kết xuất PDF thật.
Pyflakes không có trong môi trường này; kiểm cú pháp Python/JavaScript,
chốt chặn và git diff --check đạt.

Tệp sản phẩm: cong_no.py, cong_no_ncc.py, doi_chieu_ncc.py, hang_tang.py,
nop_quy.py, thu_tien.py, tai_chinh.py, quyen_vao_thuan.py,
khung/cong_cu_ds.py; bep/02, 11, 16, 21, 39, 41 và app_bep.js đã ghép.
Ca mới: thu_quyen_cn_tang_quy.py, bốn mẫu mau_b2b_*.json, ca giao diện
quyen_cn_tang_quy.cjs; bổ sung bench thu_quyen_b2b1.py, sổ cửa
cua_doc_b2b1.json, thu_cua_ngo.py và dot_bien_b2b1.py. Sáu ô đều đã có
trong O_THU_DUOC, các màn đã công bố được đánh da_ra=true. Không để ô
nào ngoài danh sách lượt này. Màn mới: không.

Bản sửa còn ở working tree để Claude rà và commit; SHA nền/HEAD:
3b6be87162ea0cce3dc7bcc5b5a7ef43b023eb94. Chưa có SHA cho phần sửa này.
Không gọi mạng/site/GitHub; không commit, push, đổi nhánh, merge, deploy
hoặc đổi APPVER, patches.txt, _phien-ban.md.
