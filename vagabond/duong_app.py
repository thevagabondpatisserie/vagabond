"""Danh mục màn hình app Bếp: MỘT nguồn, máy sinh ra địa chỉ cho cả hai bên.

VÌ SAO CÓ TỆP NÀY
-----------------
Anh Việt 23/08/2026: *"click vào bất kỳ menu nào URL cũng đứng im, F5 là bị
văng về trang chủ"*.

App Bếp KHÔNG dùng Vue, cũng không có Vue Router. Nó là JavaScript thuần,
ghép từ các phần trong `public/js/bep/`. Việc đi lại giữa các màn do một
chồng hàm `S.stack` lo, và `go()` có gọi `history.pushState` nhưng luôn
truyền `location.href`, tức là ĐỊA CHỈ KHÔNG ĐỔI. Nhờ vậy nút Back của trình
duyệt lui đúng từng màn, nhưng địa chỉ trên thanh vẫn là `/bep`, nên F5 chỉ
nạp lại `/bep` và về màn chủ.

Muốn F5 đứng nguyên màn thì cần hai vế, thiếu một vế là hỏng:
  1. Máy khách phải ĐỔI địa chỉ khi mở màn (`vgbDatDuong` trong
     02-trang-chu.js).
  2. Máy chủ phải TRẢ VỀ chính app đó khi trình duyệt hỏi địa chỉ mới. Không
     có vế này thì F5 ra trang 404.

VÌ SAO PHẢI MÁY SINH CHỨ KHÔNG GÕ TAY HAI BẢNG (v288, 23/08/2026)
------------------------------------------------------------------
Bản đầu (v284) có HAI bảng gõ tay: `DUONG` bên Python và `VGB_DUONG` bên
JavaScript. Ca kiểm đối chiếu hai bảng, nhưng ca kiểm chỉ bắt được lúc hai
bảng LỆCH nhau, không bắt được lúc cả hai cùng SAI. Và đó đúng là chuyện đã
xảy ra: v284 gán slug `don-da-huy` cho khoá `DTREO`, mà `DTREO` là màn "Đơn
còn treo". Hai bảng khớp nhau tuyệt đối, ca kiểm xanh, nhân viên bấm "đơn đã
huỷ" thì ra "đơn còn treo". Phải sửa lại ở v286.

Nay chỉ còn MỘT nguồn là bảng `MAN` bên dưới, và slug do máy sinh từ chính
TÊN màn hình bằng `slugify`. Đặt sai tên thì địa chỉ sai theo đúng cùng một
kiểu, nên nhìn bảng là thấy, không cần F5 từng màn mới biết.

Bảng bên JavaScript nay do `sinh_duong.py` viết vào giữa hai dấu mốc trong
02-trang-chu.js. Có ca kiểm đối chiếu từng byte, y như cách `dung_app_bep.py`
canh `app_bep.js`.

VÌ SAO LIỆT KÊ TỪNG ĐƯỜNG CHỨ KHÔNG BẮT TẤT
-------------------------------------------
Bắt tất kiểu `/<path:duong>` thì mọi địa chỉ lạ trên site đều rơi vào app
Bếp, kể cả các trang khách như `banh`, `btp`, `kiem-banh`, `tt`, và cả những
trang chưa ai dựng. Đó đúng là loại hook rộng mà quy tắc 6 của repo cấm.
Liệt kê từng đường thì va chạm lộ ra ngay lúc chạy ca kiểm.

THÊM MỘT MÀN MỚI THÌ LÀM GÌ
---------------------------
  1. Thêm một dòng vào `MAN` bên dưới: khoá và TÊN TIẾNG VIỆT của màn.
  2. Chạy `python3 sinh_duong.py` để máy viết lại bảng bên JavaScript.
  3. Bảo đảm `vgbGo` có nhánh cho khoá đó, nếu chưa có thì thêm.
  4. Chạy `python3 dung_app_bep.py` rồi `sh kiem_truoc_deploy.sh`.

Không phải gõ slug, không phải sửa hai chỗ.
"""

import unicodedata

# Cac ky tu tieng Viet khong tach duoc bang NFD.
DOI_RIENG = {"đ": "d", "Đ": "D", "ð": "d", "Ð": "D"}


def khong_dau(s):
	"""Bỏ dấu tiếng Việt. THUẦN.

	Dùng NFD để tách dấu ra khỏi chữ rồi bỏ phần dấu. Riêng chữ đ và Đ thì
	NFD không tách được vì nó là một chữ cái khác chứ không phải o có dấu,
	nên phải đổi tay trước.
	"""
	t = "".join(DOI_RIENG.get(c, c) for c in str(s or ""))
	t = unicodedata.normalize("NFD", t)
	return "".join(c for c in t if not unicodedata.combining(c))


def slugify(ten):
	"""Tên tiếng Việt -> slug không dấu, gạch nối, chữ thường. THUẦN.

	    "Kiểm bánh hàng ngày"  ->  "kiem-banh-hang-ngay"
	    "Hoá đơn mua"          ->  "hoa-don-mua"
	    "Đơn còn treo"         ->  "don-con-treo"

	Mọi ký tự không phải chữ hoặc số đều thành gạch nối, gạch nối liền nhau
	gộp làm một, và cắt sạch gạch nối ở hai đầu. Nhờ vậy dấu chấm, dấu phẩy,
	ngoặc, khoảng trắng kép đều không lọt vào địa chỉ.
	"""
	t = khong_dau(ten).lower()
	ra, truoc_gach = [], True
	for c in t:
		if ("a" <= c <= "z") or ("0" <= c <= "9"):
			ra.append(c)
			truoc_gach = False
		elif not truoc_gach:
			ra.append("-")
			truoc_gach = True
	return "".join(ra).rstrip("-")


# ---------------------------------------------------------------- danh mục
#
# (khoa trong vgbGo, TEN MAN HINH, slug ghi de)
#
# Slug de None thi may tu sinh tu ten. Chi ghi de khi ten tu sinh ra dung
# voi mot slug khac, hoac khi slug cu DA CHAY THAT roi nen khong duoc doi.
# Doi mot slug dang chay la lam chet moi duong dan nhan vien da luu.
#
# CHI khai nhung man mo THANG duoc, khong can du lieu cua man cha. Man chi
# tiet mot phieu thi khong khai: mo thang vao do ma khong co phieu la vo man.
MAN = (
	# --- Bán hàng và đơn khách
	("DTREO", "Đơn còn treo", None),
	("DHUY", "Đơn đã huỷ", None),
	("PHHUY", "Danh sách phiếu hoàn tiền", "phieu-hoan-tien"),
	("DUYETTANG", "Duyệt đơn hàng tặng", None),
	# v838: quản lý mở từ tin Zalo, duyệt hàng tặng tại quầy (hang_tang.ql_duyet).
	("DTQ", "Duyệt hàng tặng tại quầy", "duyet-tang-tai-quay"),
	# v607: khách nạp tiền trước, các đơn sau trừ dần (tra_truoc_khach.py).
	("SODU", "Số dư trả trước của khách", "so-du-tra-truoc"),
	# v610: bill quầy chuyển khoản chưa khớp tiền (doi_soat_ck.py).
	("DSCK", "Đối soát chuyển khoản", "doi-soat-chuyen-khoan"),
	# v611: đặt bàn khách gửi từ web (dat_ban.py, 57-dat-ban.js).
	("DATBAN", "Thông tin đặt bàn", "thong-tin-dat-ban"),
	# v630: bánh thiết kế riêng đặt và cọc trên web (thiet_ke_rieng.py, 63-don-dat-truoc.js).
	# v914 đổi tên màn (trùng chữ với Quản lý đơn hàng đặt trước) nhưng GIỮ slug
	# cũ: đường dẫn /don-dat-truoc đã chạy thật từ v630, nhân viên đã lưu.
	("DDT", "Đơn bánh thiết kế riêng", "don-dat-truoc"),
	# v630: bánh sỉ trên web (banh_si.py, 64-banh-si.js): đơn sỉ theo ngày giao,
	# và màn Sales duyệt đăng ký, bật công nợ, khai giá riêng từng khách.
	("BSI", "Đơn sỉ web", None),
	("BSIKH", "Khách sỉ web", None),
	# v890: giá sỉ ba tầng (gia_si.py, 64-banh-si.js): bảng giá sỉ có tên và giá hợp đồng chờ Kế toán duyệt.
	# Slug ghi đè: tên tự sinh "bang-gia-si" trùng trang khách /bang-gia-si (www/bang-gia-si.html).
	("BGSI", "Bảng giá sỉ", "quan-ly-bang-gia-si"),
	("GHDSI", "Giá hợp đồng sỉ", None),
	# v638: in mã QR dán bàn để khách gọi món (goi_mon_ban.py, 66-goi-mon-tai-ban.js).
	("GMBQR", "In QR tại bàn", None),
	# v640: biên tập menu theo điểm bán (bien_tap_menu.py, 68-bien-tap-menu.js).
	("BTM", "Biên tập menu", None),
	# v732: đề xuất món mới, mọi tài khoản gửi, Kế toán duyệt là máy cấp mã (de_xuat_mon.py, 96-de-xuat-mon.js).
	("DXMON", "Đề xuất món mới", None),
	# v838: sổ tủ đông, tủ mát, máy lạnh của Kho; tem QR mở ?mo=<mã máy> (bao_tri.py, 45-xuat-kho-them.js).
	("TBI", "Thiết bị và bảo trì", None),
	# v930: đơn event, tea break có chi tiết gói (don_event.py, 33-don-tiec.js); Event sắp tới mở ?mo=<đơn>.
	# v1019 (anh Việt 24/12): đổi tên "Đơn event, bánh công ty" để Sales biết đơn sỉ làm riêng (Bûche cắt
	# nhỏ theo ngân sách) lên ở đây; giữ slug cũ don-event cho link đã gửi.
	("EVT", "Đơn event, bánh công ty", "don-event"),
	("EVSAP", "Event sắp tới", None),
	# v614 phân hệ Khách hàng (crm.py, 58-crm.js).
	("CRMGOI", "Danh sách gọi của tôi", None),
	("CRMNHOM", "Nhóm khách", None),
	("CRMDY", "Sổ đồng ý nhận tin", None),
	("CRMCD", "Chiến dịch", None),
	("CRMHQ", "Hiệu quả chiến dịch", None),
	# v621 Tin Zalo tự động (zalo_kich_ban.py, 58-crm.js).
	("CRMZL", "Tin Zalo tự động", None),
	# v964 Mẫu tin Zalo (mau_zalo.py, 58-crm.js).
	("MAUZL", "Mẫu tin Zalo", None),
	# v662 Bài đăng mạng xã hội (bai_dang.py, 75-bai-dang.js).
	("BAIDANG", "Bài đăng mạng xã hội", None),
	# v949 Brief thiết kế (brief_thiet_ke.py, 75-bai-dang.js); tin Zalo mở ?mo=<mã brief>.
	("BRIEF", "Brief thiết kế", None),
	# v954 Kế hoạch marketing (ke_hoach_marketing.py, 75-bai-dang.js); tin Zalo mở ?mo=<mã kế hoạch>.
	("KHMKT", "Kế hoạch marketing", None),
	# v956 Tìm khách sỉ (tim_khach_si.py, 64-banh-si.js); tin Zalo mở ?mo=<mã quán>.
	("TIMSI", "Tìm khách sỉ", None),
	# v668 Gợi ý mua thêm: duyệt bảng Món đi kèm, mức giữ tại bếp (goi_y_mua.py, 78-mon-di-kem.js).
	("MONDK", "Món đi kèm", None),
	# v674 Chi phí quảng cáo Meta theo ngày cho Marketing (quang_cao_meta.py, 80-chi-phi-meta.js).
	("QCMETA", "Quảng cáo Meta", None),
	# v818 Hôm nay: cơ hội bán hàng máy tự tìm, chỉ mô phỏng (co_hoi.py, 58-crm.js, #760 M01, M02).
	("HOMNAY", "Hôm nay", "co-hoi-hom-nay"),
	# v1127 Đánh giá Google (danh_gia_google.py, 58-crm.js); chuông app mở ?mo=<mã đánh giá>.
	("DGGOOG", "Đánh giá Google", "danh-gia-google"),
	# v829 #760 M06a, v834 gộp ShopeeFood (grab_lai.py, 80-chi-phi-meta.js): máy tính từ báo cáo sàn, chỉ xem.
	("GRABLAI", "Lãi và quảng cáo Food App", "lai-food-app"),
	# v958 Giảm giá Food App (giam_gia_app.py, 80-chi-phi-meta.js); tin Zalo mở ?mo=<mã đợt>.
	("GIAMGIA", "Giảm giá Food App", None),
	# v822 Hôm nay của giám đốc (hom_nay_gd.py, 58-crm.js; anh Việt chọn phương án B 15/12/2026).
	("HNGD", "Hôm nay của giám đốc", "hom-nay-giam-doc"),
	# v890 Vagabond Atelier (#825): màn Tạo app của Thu mua. App đã lưu mở bằng ô ghim, không có slug riêng.
	("ATTAO", "Tạo app Vagabond Atelier", "atelier-tao-app"),
	# v900 ô App trên trang chủ: app của tôi, app bộ phận chia sẻ, gợi ý (70-gom-mua.js).
	("ATAPP", "App", "app-atelier"),
	("TRUKHO", "Hoá đơn chưa trừ kho", None),
	# --- Nhan su (HRM). Anh Viet chot 01/09/2026, lam trong app Vagabond
	# chu chua cai phan he HR cua Frappe.
	("KPI", "KPI và hoa hồng", "kpi"),
	("KPICD", "Bảng chỉ tiêu và bậc hoa hồng", "kpi-bang-chi-tieu"),
	("KPITOI", "KPI của tôi", "kpi-cua-toi"),
	# v638: hoa hồng giới thiệu (gioi_thieu.py, 67-hoa-hong-gioi-thieu.js).
	("HHGT", "Hoa hồng giới thiệu", None),
	# v622: phân hệ Tuyển dụng (tuyen_dung.py, 60-tuyen-dung.js).
	("TD", "Tuyển dụng", None),
	# v699: Cài đặt nhân sự (onboard.py, 82-onboard.js).
	("NSCD", "Cài đặt nhân sự", None),
	# v701: hồ sơ nhân sự người mới tự hoàn thiện (ho_so_nhan_su.py, 83-ho-so-nhan-su.js).
	("HSNS", "Hồ sơ nhân sự của tôi", "ho-so-nhan-su"),
	("NSNV", "Nhân viên", "nhan-vien"),
	# v741: mời nhân viên (moi_nhan_vien.py, 98-moi-nhan-vien.js).
	("NSMOI", "Mời nhân viên", "moi-nhan-vien"),
	# v703: chấm công, lịch làm việc, duyệt, xếp lịch, bảng công (cham_cong.py, yeu_cau_ns.py, 87 tới 91).
	("NSCC", "Chấm công", "cham-cong"),
	("NSLV", "Lịch làm việc", "lich-lam-viec"),
	("NSDY", "Cấp quản lý duyệt đơn", "duyet-nhan-su"),
	("NSXL", "Xếp lịch", "xep-lich"),
	("NSBC", "Bảng chấm công", "bang-cham-cong"),
	("NSCDC", "Cài đặt chấm công", "cai-dat-cham-cong"),
	# v706: nhân viên tự đăng ký ca; Kế toán, giám đốc gán quyền nhân sự cho từng người.
	("NSDK", "Đăng ký ca", "dang-ky-ca"),
	("NSQ", "Quyền nhân sự", "quyen-nhan-su"),
	# v712: báo cáo nhân sự tổng quan (bao_cao_ns.py, 94-nhan-su-them.js).
	("NSBAO", "Báo cáo nhân sự", "bao-cao-nhan-su"),
	# v794: phiếu biến động nhân sự (bien_dong_ns.py, 94-nhan-su-them.js).
	("NSBD", "Biến động nhân sự", "bien-dong-nhan-su"),
	# v752: Công việc của ca, điểm hoàn thành việc (cong_viec.py, 87-cham-cong.js, 94-nhan-su-them.js).
	("NSCV", "Công việc", "cong-viec"),
	("NSCVD", "Điểm hoàn thành việc", "diem-viec"),
	# v802: tập việc trong tin Zalo Việc cần làm (nhac_viec.py, 59-chuong.js), mở từ link trong tin.
	("VDN", "Việc được nhắc", "viec-duoc-nhac"),
	("VD", "Vận đơn", None),
	("CPX", "Chi phí vận đơn", None),
	("DSCOD", "Đối soát COD", None),
	("PHIAPP", "Phí giao hàng book app", "phi-book-app"),
	("DS", "Doanh số", None),
	("POS", "Bán tại quầy", None),
	("KH", "Khách hàng", None),
	("KM", "Khuyến mãi", None),
	("HDG", "Hợp đồng", None),
	("KBM", "Kiểm bánh theo mùa", None),

	# --- Thanh toán, công nợ, kế toán
	("APPTT", "Hồ sơ thanh toán", None),
	("PAY", "Thanh toán", None),
	("CN", "Công nợ", None),
	("CNPT", "Công nợ phải trả", None),
	("HT", "Hoàn tiền", None),
	# Slug "nop-quy" da chay that tu v228 nen giu nguyen, chi doi nhan.
	("NQ", "Biên nhận nộp tiền mặt (kế toán)", "nop-quy"),
	("BNTM", "Biên nhận nộp tiền mặt", None),
	("HDMUA", "Hoá đơn mua", None),
	("HDBAN", "Hoá đơn bán", None),
	("DCM", "Đối chiếu mua", None),
	("CBTT", "Cảnh báo thanh toán", None),
	("PTDON", "Đơn chứng từ thu", None),
	("NHAPSK", "Nhập sao kê", None),
	("TS", "Tài sản", None),
	# v674 Bảng kê 242 và đối soát chi phí Meta (chi_phi_242.py, chi_phi_meta.py, 79-chi-phi-242.js, 80-chi-phi-meta.js).
	("CP242", "Bảng kê chi phí trả trước", None),
	("DSMETA", "Đối soát chi phí Meta", None),
	("BT", "Bút toán", None),
	# v715 Sao kê chưa có chứng từ (sao_ke_cho.py, 21-ke-toan-khac.js); tin 08:00 của Kế toán trỏ về đây.
	("SKCHO", "Sao kê chưa có chứng từ", None),
	("GVT", "Giá vốn tạm tính", None),
	("DNC", "Thanh toán nội bộ", None),
	# Loi tat ben Ke toan sang cung man (anh Viet 17/09/2026).
	("DSTTNB", "Danh sách thanh toán nội bộ", None),

	# --- Tài chính (v626, tai_chinh.py, 61-tai-chinh.js)
	("TCTQ", "Tổng quan tài chính", None),
	("TCTIEN", "Tiền hiện có", None),
	("TCDONG", "Dòng tiền", None),
	("TCDB", "Dự báo 30 ngày", None),
	("TCLL", "Lãi lỗ tháng", None),
	("TCTL", "Tỉ lệ giá vốn và hao hụt", None),
	("TCCD", "Cài đặt tài chính", None),
	("TCQUY", "Quỹ tiền mặt công ty", None),

	# --- Mua hàng và kho
	("PO", "Đơn mua hàng", None),
	# v646: gom yêu cầu mua các bộ phận thành đơn mua theo nhà cung cấp (gom_mua.py, 70-gom-mua.js).
	("GOMMUA", "Gom yêu cầu mua", None),
	# v653: đợt trả nhà cung cấp ngày 10 và 20 (du_chi.py, 71-du-chi.js).
	("DUCHI", "Dự chi công nợ", None),
	# v859: kế hoạch mua hàng bánh theo mùa (ke_hoach_mua.py, cuối 70-gom-mua.js).
	("KHMUA", "Kế hoạch mua hàng", None),
	("NCC", "Nhà cung cấp", None),
	("NCCTAO", "Tạo nhà cung cấp", None),
	("BGIA", "Bảng giá", None),
	("RCV", "Nhập kho", None),
	("NHANDC", "Hàng chuyển về kho tôi", None),
	("XKH", "Xuất huỷ", None),
	# Ba man con lai cua phan he Xuat kho (anh Viet chot 02/09/2026).
	# Ten dat sao cho slug doc ra dung viec: "xuat-dung-noi-bo" chu khong
	# phai "xuat-khac", vi "khac" la cai ten da lam iPOS hong - phieu nao
	# khong biet xep dau thi nem vao do, va cuoi thang khong doc duoc gi.
	("XKNB", "Xuất dùng nội bộ", None),
	# v1343 Phân hệ R&D (thu_mon.py, 53-gia-von-tam.js). Hàng dùng thử là màn Xuất dùng nội bộ lọc sẵn Mẫu thử.
	("MTHU", "Món đang thử", None),
	("HTHU", "Hàng dùng thử", None),
	# v507 quen khai o day nen may sinh bang xoa mat slug; F5 tren man roi ve phan he.
	("XKPV", "Xuất kho phục vụ bán hàng", None),
	("XKD", "Xuất điều chuyển", None),
	("XKTRA", "Xuất trả nhà cung cấp", None),
	("KK", "Kiểm kê", None),
	("STOCK", "Tồn kho", None),
	# Ton kho theo chang, them 28/08/2026. Khac man STOCK: man kia tra loi
	# "kho nay dang co gi", man nay tra loi "hang cua bep dang dung o chang
	# nao". Hai cau khong thay the nhau duoc.
	("TONCHANG", "Tồn kho theo chặng", None),
	("PTCH", "Chuyển phantom", None),

	# --- Sản xuất
	# Ten man that la "Bang bep hom nay". De ten "Bep" thi slug ra dung "bep",
	# ma "bep" chinh la route cua Web Page chua ca app. Trung la app tu nuot
	# chinh minh. Day la lan dau ca kiem trung route can duoc viec.
	("KIT", "Bảng bếp hôm nay", None),
	# v1073: tin Zalo Bánh chụp hình đã xong mở thẳng phiếu (?mo=).
	("Manufacture", "Phiếu yêu cầu sản xuất", None),
	("MFG", "Sản xuất", None),
	("CTBOM", "Công thức", None),
	("CTNHATKY", "Nhật ký sửa công thức", None),
	# v880 (anh Việt 16/12/2026): thẻ riêng ở Trang chủ, Bếp chụp trang sổ công thức thành phiếu.
	("DXCT", "Đề xuất công thức", None),
	# v929 (anh Việt 21/12/2026): bếp ghi giấy, chụp gửi, máy nhập; tự in mẫu giấy.
	("INGIAY", "In giấy cho bếp", None),
	("BILLBEP", "Bill bếp", None),
	# Ke hoach san xuat trong ngay (anh Viet giao 28/08/2026). Dung Production
	# Plan co san cua ERPNext, khong de them doctype.
	("KHSX", "Lập kế hoạch sản xuất", None),
	# Don tiec va B2B (them 25/08/2026). Lam theo don, khong dinh muc,
	# nen khong nam trong luong Lenh san xuat.
	("TIEC", "Đơn tiệc", None),
	# Huong dan che bien di kem moi cong thuc (them 25/08/2026). Mo tu
	# nut tren tung the o man Danh muc cong thuc, va co dia chi rieng de
	# bep truong luu dau trang tren dien thoai.
	("HDCB", "Hướng dẫn chế biến", None),
	("RND", "Nghiên cứu phát triển", None),

	# --- Báo cáo
	("BCHUB", "Báo cáo", None),
	("BCSANG", "Việc hôm nay", None),
	# v619: đủ danh sách của tin "Dữ liệu hao hụt" (báo cáo BC18, tin_hao_hut.py).
	("BCHH", "Dữ liệu hao hụt", None),

	# --- Cài đặt và quản trị
	("CDDB", "Điểm bán", None),
	# v631: giá riêng từng điểm bán (NVH), sửa một lượt hoặc qua Excel.
	("BGDB", "Bảng giá theo điểm bán", None),
	("CDKS", "Khoá sổ", None),
	("CDPT", "Phương thức thanh toán", None),
	("CDTK", "Tài khoản kế toán", None),
	("CDSP", "Danh mục sản phẩm", None),
	("CDMI", "Máy in", None),
	("CDMU", "Mẫu in ấn", "mau-in"),
	("CDQQ", "Quyền quầy", None),
	("CDHT", "Hạng khách", None),
	("CDCN", "Cài đặt cuối ngày", None),
	("CDTL", "Trợ lý", None),
	("CDSE", "SePay", None),
	("CDTB", "Thông báo", None),
	("CDZR", "Nhận tin việc qua Zalo", None),
	("CDZRDS", "Ai đã nhận tin Zalo", None),
	("DSVN", "Đối soát nhà cung cấp", None),
	("CDLOI", "Cài đặt lõi và API", None),
	# v646: việc máy soạn sẵn cho từng bộ phận (viec_tu_dong.py, 69-tu-dong-hoa.js).
	("CDTDH", "Cài đặt tự động hoá", None),
	("QLND", "Người dùng", None),
	("QLQ", "Phân quyền", None),
	("ACC", "Tài khoản của tôi", None),
	("OTP", "Mã OTP", None),
	("TQV", "Tặng quà khách VIP", None),
	# v729: Chat tư vấn khách đa kênh (hop_thu_khach.py, 97-hop-thu.js).
	("HTK", "Madeleine", "chat-tu-van-khach"),
	# v745: mọi đơn theo ngày nhận và điểm bán (so_don.py, 63-don-dat-truoc.js, cuối tệp).
	("QLDT", "Đơn hàng Madeleine", "quan-ly-don-hang-dat-truoc"),

	# --- Man chung
	("VCL", "Việc cần làm", None),
	# v619: chuông thông báo, gộp tin Zalo của bộ phận và Việc cần làm (chuong.py).
	("CHUONG", "Chuông thông báo", None),
	# v554: so tay viet tay, ai dang nhap cung xem (anh Viet 02/10/2026).
	("SOTAY", "Sổ tay", None),
)

# Muoi sau man Danh muc di chung mot nhanh `DM:` trong vgbGo. Ten lay dung
# nhu bang VGB_DM ben 02-trang-chu.js.
#
# VI SAO CA HO PHAI CO TIEN TO: ba cai ten o day TRUNG voi ten cua man khac
# trong bang MAN, va trung ten thi trung slug, ma trung slug thi mot man
# lang le nuot mat man kia:
#
#   "Nha cung cap"            DMNCC   dung voi NCC
#   "Phuong thuc thanh toan"  DMPT    dung voi CDPT
#   "Danh muc san pham"       DMSP    dung voi CDSP
#   "Tai khoan ke toan"       DMTK    dung voi CDTK
#   "Cong thuc dinh muc"      DMBOM   gan voi CTBOM
#
# Trung ten khong phai loi go nham: that su co hai man khac nhau cung ten.
# Vi du DMSP la man DUYET danh sach mat hang, con CDSP la man MO ma hang moi.
# Ho `DM:` deu la man tra cuu do khung danh sach chung dung ra, nen tien to
# "tra-cuu" vua tach duoc ten vua noi dung man do lam gi.
DANH_MUC = (
	("DMSP", "Danh mục sản phẩm"),
	("DMNSP", "Nhóm sản phẩm"),
	("DMDVT", "Đơn vị tính"),
	("DMQD", "Quy đổi đơn vị tính"),
	("DMKHO", "Kho hàng"),
	("DMBOM", "Công thức định mức"),
	("DMNCC", "Nhà cung cấp"),
	("DMNNCC", "Nhóm nhà cung cấp"),
	("DMGIA", "Bảng giá mua vào"),
	("DMKH", "Danh mục khách hàng"),
	("DMNKH", "Nhóm khách hàng"),
	("DMPT", "Phương thức thanh toán"),
	("DMNH", "Danh mục ngân hàng"),
	("DMTK", "Tài khoản kế toán"),
	("DMTHUE", "Thuế bán ra"),
	("DMTHUEM", "Thuế mua vào"),
)

# Tien to dat truoc slug cua 16 man Danh muc. Xem chu thich ngay tren.
TIEN_TO_DANH_MUC = "tra-cuu"


# Muoi hai O LON tren trang chu, tuc PHAN HE. Bam vao mot o lon thi ra danh
# sach o nho cua phan he do.
#
# VI SAO CHUNG PHAI CO MAT O DAY (anh Viet 24/08/2026)
# ----------------------------------------------------
# Anh Viet: *"anh bam vao phan he ke toan, url khong co ke-toan"*.
#
# Truoc v292 chi cac O NHO moi di qua `vgbGo`, con o lon thi man trang chu
# tu goi thang `go(function () { scrNhom(nh) })`. Khong qua vgbGo nghia la
# khong qua bang duong dan, nen dia chi dung im. Nay ca hai deu di chung mot
# cua, va khoa cua o lon mang tien to `PH:`.
#
# VI SAO PHAI CO TIEN TO `phan-he` TRONG SLUG
# --------------------------------------------
# Bon trong muoi hai ten phan he TRUNG NGUYEN VAN voi ten mot man trong bang
# MAN, va trung ten thi trung slug, ma trung slug thi mot man lang le nuot
# mat man kia - dung cai bay da phai dat tien to `tra-cuu` cho ho DM:
#
#     "San xuat"   phan he SX  dung voi man MFG
#     "Nhap kho"   phan he NK  dung voi man RCV
#     "Kiem ke"    phan he KK  dung voi man KK
#     "Bao cao"    phan he BC  dung voi man BCHUB
#
# Dat tien to cho CA MUOI HAI chu khong rieng bon cai dung: mot bang nua
# theo nua khong la bang khong ai doc duoc, va them phan he thu muoi ba
# trung ten thi lai phai nho sua tay. Co tien to thi khong bao gio trung,
# va do la mot su that may bao dam chu khong phai nguoi phai nho.
TIEN_TO_PHAN_HE = "phan-he"

# Khoa phan he phai TRUNG KHIT voi truong `k` cua VGB_NHOM ben
# 02-trang-chu.js. Co ca kiem doi chieu hai ben, doc thang tu ma nguon JS.
# v661: phân hệ đổi TÊN HIỂN THỊ thì đường dẫn đã chạy phải giữ nguyên, không thì
# link nhân viên đã lưu và link trong tin Zalo cũ mở ra trang chủ. Khai slug cũ ở
# đây; phân hệ không có trong bảng này thì slug sinh từ tên như trước.
SLUG_PHAN_HE_GIU = {"KHG": "khach-hang", "BH": "ban-hang", "RD": "rd"}

PHAN_HE = (
	("DH", "Đặt hàng"),
	("SX", "Sản xuất"),
	("RD", "R&D"),
	("NK", "Nhập kho"),
	("XK", "Xuất kho"),
	("KK", "Kiểm kê"),
	("BH", "Đơn hàng và Sales"),
	("TN", "Thu ngân POS"),
	("KHG", "Khách hàng"),
	("MKT", "Marketing"),
	("GH", "Giao hàng"),
	("BC", "Báo cáo"),
	("TM", "Thu mua"),
	("KT", "Kế toán"),
	("TC", "Tài chính"),
	("NS", "Nhân sự"),
	("DM", "Danh mục"),
	("KHAC", "Cài đặt"),
)

# Nhung slug DA CHAY THAT tren site tu v284 den v287. Doi bat ky dong nao o
# day la lam chet duong dan nhan vien da luu va da gui cho nhau. Ca kiem
# `thu_duong_app.py` chot cung bang nay, sua bang thi ca kiem do ngay.
SLUG_DA_CHAY = {
	"don-con-treo": "DTREO",
	"don-da-huy": "DHUY",
	"ho-so-thanh-toan": "APPTT",
	"cong-no-phai-tra": "CNPT",
	"hoa-don-mua": "HDMUA",
	"hoa-don-ban": "HDBAN",
	"doi-chieu-mua": "DCM",
	"don-mua-hang": "PO",
	# v1035: màn Duyệt yêu cầu gộp vào Gom yêu cầu mua, địa chỉ cũ mở màn đó.
	"duyet-yeu-cau": "GOMMUA",
	"nha-cung-cap": "NCC",
	"bang-gia": "BGIA",
	"nhap-kho": "RCV",
	"kiem-ke": "KK",
	"san-xuat": "MFG",
	"cong-thuc": "CTBOM",
	"ton-kho": "STOCK",
	"doanh-so": "DS",
	"bao-cao": "BCHUB",
	"cong-no": "CN",
	"hoan-tien": "HT",
	"nop-quy": "NQ",
	"khach-hang": "KH",
	"van-don": "VD",
	"khuyen-mai": "KM",
	"hop-dong": "HDG",
	"thanh-toan": "PAY",
}

# Màn đã gộp vào màn khác: địa chỉ cũ vẫn mở được, trỏ về màn đang dùng.
# v1290 (anh Việt 31/12/2026): bỏ màn Xuất bán sỉ, đơn sỉ đi qua Đơn sỉ web.
SLUG_DA_GOP = (("duyet-yeu-cau", "GOMMUA"), ("xuat-ban-si", "BSI"))

# Web Page dang co tren site, KHONG duoc dat slug trung. Lay tu ban ghi that
# ngay 23/08/2026, ke ca trang chua xuat ban, vi trang chua xuat ban van giu
# cho duong dan do.
ROUTE_DA_CO = (
	"banh", "bep", "btp", "cuon-ma", "in-tem", "kho-moi", "kho-v2",
	"kiem-banh", "luu-banh-20260806-v3", "ong-trang", "sop-san-xuat",
	"suc-khoe", "tt", "xhd",
	"zz-sao-luu-app-bep-03082026-1600",
	"zz-sao-luu-banh-20260822-truoc-v272",
	"zz-sao-luu-banh-20260822-truoc-v273",
	"zz-sao-luu-bep-04-08",
	"zz-sao-luu-bep-v73-07-08",
)

# Web Page chua chinh app Bep. F5 tai bat ky slug nao deu duoc tra ve trang
# nay, roi may khach doc location.pathname de mo dung man.
TRANG_APP = "bep"


def _cap_duong():
	"""Sinh từng cặp (slug, khoá) từ danh mục. THUẦN.

	Tách riêng để `bang_duong()` và ca kiểm trùng slug dùng chung, và để ca
	kiểm nhìn được TỪNG cặp trước khi chúng bị gộp vào dict, vì gộp vào dict
	là lúc một slug trùng lặng lẽ nuốt mất slug kia.
	"""
	for khoa, ten, ghi_de in MAN:
		yield (ghi_de or slugify(ten)), khoa
	for slug, khoa in SLUG_DA_GOP:
		yield slug, khoa
	for ma, ten in DANH_MUC:
		yield "%s-%s" % (TIEN_TO_DANH_MUC, slugify(ten)), "DM:" + ma
	for ma, ten in PHAN_HE:
		yield "%s-%s" % (TIEN_TO_PHAN_HE, SLUG_PHAN_HE_GIU.get(ma) or slugify(ten)), "PH:" + ma


def bang_duong():
	"""Bảng slug -> khoá màn hình. THUẦN, không chạm Frappe."""
	return dict(_cap_duong())


def ten_man(khoa):
	"""Tên màn theo khoá, rỗng khi không có màn đó. THUẦN."""
	return {**{"PH:" + m: t for m, t in PHAN_HE}, **{"DM:" + m: t for m, t in DANH_MUC}, **{k: t for k, t, _s in MAN}}.get(khoa) or ""


# Giu ten cu de moi cho goi tu truoc khong phai sua.
DUONG = bang_duong()


def luat_dinh_tuyen():
	"""Danh sách cho hook `website_route_rules`. THUẦN, không chạm Frappe.

	v1057: mỗi màn thêm đường /bep/<màn>. Tin Zalo và thông báo của Nhân sự gửi link dạng đó mà site trả 404."""
	return [{"from_route": dau + s, "to_route": TRANG_APP} for dau in ("/", "/bep/") for s in sorted(DUONG)]


# ------------------------------------------------------------ sinh bảng JS

MOC_DAU = "/* === BANG DUONG DAN: MAY SINH RA, DUNG SUA TAY === */"
MOC_CUOI = "/* === HET BANG DUONG DAN === */"


def sinh_js():
	"""Đoạn JavaScript khai bảng đường dẫn, kể cả hai dấu mốc. THUẦN.

	`sinh_duong.py` ghi đoạn này vào 02-trang-chu.js, và ca kiểm đối chiếu
	đoạn đang nằm trong tệp với đoạn hàm này sinh ra. Lệch một byte là ca
	kiểm đỏ, y như cách `dung_app_bep.py --kiem` canh `app_bep.js`.
	"""
	dong = [MOC_DAU]
	dong.append("/* Nguon that: vagabond/duong_app.py, bang MAN va DANH_MUC.")
	dong.append("   Sua ben do roi chay: python3 sinh_duong.py")
	dong.append("   Sua tay o day thi ca kiem thu_duong_app.py do ngay. */")
	dong.append("var VGB_DUONG = {")
	cap = sorted(bang_duong().items())
	for i, (slug, khoa) in enumerate(cap):
		dau_phay = "," if i < len(cap) - 1 else ""
		dong.append("  '%s': '%s'%s" % (slug, khoa, dau_phay))
	dong.append("};")
	dong.append(MOC_CUOI)
	return "\n".join(dong)
