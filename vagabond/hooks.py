# Ham dung duoc trong MOI mau in Jinja cua tiem. Khai o day thi mau in goi
# thang code39_img(...) chu khong phai viet duong dan module dai loong ngoong.
#
# Vi sao ma vach phai la HAM chu khong phai font: xem vagabond/ma_vach.py.
# Dia chi that cho tung man cua app Bep, de F5 dung nguyen man do thay vi
# vang ve trang chu. Xem vagabond/duong_app.py de biet vi sao liet ke tung
# duong chu khong bat tat bang <path:...>.
from vagabond.duong_app import luat_dinh_tuyen

website_route_rules = luat_dinh_tuyen()

# Moi subdomain mot viec: app / erp / order. Xem vagabond/ten_mien.py, doc
# ba dieu can than o dau tep truoc khi sua.
def _dinh_tuyen_ten_mien(context=None):
	from vagabond.ten_mien import ap_luat

	ap_luat()
	return context


jinja = {
	"methods": [
		"vagabond.ma_vach.code39_img",
		"vagabond.ma_vach.code39_svg",
		"vagabond.mau_in.phieu_nhap.pnk_so_in",
		# v928: dị ứng, hạn dùng, bảo quản từ nguồn chung cho bản in Hướng dẫn chế biến.
		"vagabond.an_toan_mon.chu_in",
		# v1054: thuế từng món trên bản in Đơn đặt hàng đúng mức đơn đã tính.
		"vagabond.in_don_mua.vgb_thue_in",
		# v1142: đơn về nhiều kho thì ghi kho nhận dưới từng món.
		"vagabond.in_don_mua.vgb_kho_giao",
		# v1183: Nhãn hiệu, Xuất xứ, Quy cách dưới từng món; số trên bản in có dấu chấm hàng nghìn.
		"vagabond.dac_diem_hang.vgb_dac_diem_in",
		"vagabond.in_don_mua.vgb_so_in",
		# v1329: chữ ký của đúng người đã bấm trên app.
		"vagabond.chu_ky_nguoi.vgb_chu_ky",
		# v1329: mẫu Đơn đặt hàng theo khuôn chung giấy tờ A4.
		"vagabond.don_dat_hang.vgb_giay_don_mua",
		"vagabond.giay_noi_bo.vgb_giay_nhap_kho",
		"vagabond.giay_noi_bo.vgb_giay_chi_tien",
		"vagabond.giay_noi_bo.vgb_giay_noi_bo",
		"vagabond.giay_noi_bo.vgb_giay_ke_hoach",
		"vagabond.mau_giay.vgb_phong_dau",
	]
}

app_name = "vagabond"
app_title = "Vagabond"
app_publisher = "Cong ty TNHH Patisserie Vagabond"
app_description = "Cong dat banh online: noi Frappe voi Goong va Ahamove"
app_email = "thevagabondbakery@gmail.com"
app_license = "MIT"

# Cac endpoint deu nam o vagabond/api.py va da co @frappe.whitelist,
# khong can khai bao them o day.

# Ban quan tri tren may tinh: bo nut Xoa khoi cac man chung tu va thay bang
# nut Huy phieu. Chan that nam o hook on_trash duoi day, file js chi lo phan
# nguoi dung nhin thay.
app_include_js = "/assets/vagabond/js/vgb_khoa_xoa.js"

# Danh sach Cong thuc tren Desk: chip trang thai co kem SO PHIEN BAN, vi
# cot ten dang bi cat mat duoi so (ban Khai xin 25/08/2026). Doc ly do
# day du o dau tep bom_list.js.
#
# `doctype_list_js` chi nap dung mot man danh sach do, khong phai hook
# rong tren "*". Dat hep nhu the la co y: quy tac 6 cua repo.
# Man Hoa don mua: bo nut "Lay mat hang tu" tren nhung to sinh tu hoa don
# dien tu. Nut do chep de dong hang cua phieu nhap len dong hang cua hoa don,
# lam mat cac dong khong di qua kho (phi dich vu, phi giao hang). Xem dau tep
# purchase_invoice.js de biet ca that cua Kamereo 271846.
#
# Dat HEP tren dung mot doctype, khong phai hook rong tren "*" (quy tac 6).
doctype_js = {
	"Stock Entry": "public/js/san_xuat_phieu.js",
	"Item": ["public/js/san_xuat_mon.js", "public/js/ma_hang.js"],
	"Work Order": "public/js/san_xuat_lenh.js",
	"Purchase Order": "public/js/purchase_order.js",
	"Sales Invoice": ["public/js/minvoice_phieu.js", "public/js/sua_pkt_tang.js"],
	"Purchase Invoice": "public/js/purchase_invoice.js",
	# Core kiem hai o so/ngay tham chieu ngay tren trinh duyet, truoc khi
	# hook Python co co hoi chay. Dien khi validate de man Desk cua Dung va
	# Uyen khong con bi chan; hook may chu van giu duong API. Issue #252.
	"Payment Entry": "public/js/payment_entry.js",
	# An o don gia khoi man phieu nhap voi nguoi thuan lam kho, va noi ro gia
	# von cuoi cung lay theo hoa don (anh Viet hoi 31/08/2026: "PNK anh tuong
	# chi quan so luong, HSD?"). Xem dau tep purchase_receipt.js.
	"Purchase Receipt": "public/js/purchase_receipt.js",
	# Tai khoan nhan tien nhap ngay tren form NCC Desk (v515). Truoc do chi
	# app co cho nhap, Desk thi the "Tai khoan ngan hang" khong co nut them.
	"Supplier": "public/js/supplier.js",
	# Nút "Bỏ qua việc này" trên Task sinh từ màn Việc hôm nay (v516, Codex
	# #356): ô lý do là ô chỉ đọc, bỏ qua phải đi qua nút có chọn lý do.
	"Task": "public/js/task_bang_sang.js",
}

# Nut "Dong bo M-Invoice" tren ba man danh sach (anh Viet xin 31/08/2026).
# Cung MOT tep dung chung cho ca ba, xem dau tep minvoice_list.js.
doctype_list_js = {
	"Work Order": "public/js/san_xuat_list.js",
	"Production Plan": "public/js/san_xuat_list.js",
	"Item Alternative": "public/js/san_xuat_list.js",
	"BOM": ["public/js/bom_list.js", "public/js/san_xuat_list.js"],
	"Purchase Invoice": "public/js/minvoice_list.js",
	"Sales Invoice": "public/js/minvoice_list.js",
	"MInvoice Invoice": "public/js/minvoice_list.js",
	# Man phieu thu / phieu chi: sau nghiep vu khac nhau lau nay do chung
	# mot man ma khong co o nao noi ra la loai gi (anh Viet 05/09/2026).
	"Payment Entry": "public/js/payment_entry_list.js",
}

# Chip trang thai cho cac man danh sach rieng cua Vagabond (anh Viet
# 05/09/2026). Ra soat ngay do: 23 tren 76 doctype rieng co mot truong
# trang thai day du y nghia, ma KHONG doctype nao to no ra tren man danh
# sach. Muoi hai man dong viec nhat dung chung MOT tep khai, chep muoi
# hai ban la muoi hai ban se lech nhau. Doc dau tep vagabond_list.js.
for _dt_vgb in (
	"Vagabond De Nghi Chi", "Vagabond Ho So TT", "Vagabond KPI Phieu",
	"Vagabond Cong No", "Vagabond Hoan Tien", "Vagabond Nop Quy",
	"Bao Gia Ban Hang", "Hop Dong Ban Hang", "Vagabond Don Huy",
	"Vagabond Yeu Cau TT", "Vagabond Kiem Kho Diem", "Vagabond Nhan Banh",
	"Vagabond Don Web",
):
	doctype_list_js[_dt_vgb] = "public/js/vagabond_list.js"
del _dt_vgb

# Kiem banh ngay: 5 phut keo don Pancake mot lan de cot "da dat" va
# "phat sinh" tu chay, sales khoi dem tay.
scheduler_events = {
	"cron": {
		# Moi phut: keo don Pancake ve cho cac mua vu DANG BAN. Anh Viet
		# 18/08/2026: "de kip thoi bat don moi (va nhung don bi chinh sua,
		# them san pham...) cung kip thoi day ve de khong bi lech so".
		# Mua vu la hang co han muc cung, mot don ve muon la mot lan sales
		# hua nham voi khach, nen nhip nay dat sat hon 5 phut cua kiem banh
		# theo ngay. Ham tu bo qua khi khong co mua nao dang ban.
		"* * * * *": ["vagabond.mua_vu.dong_bo_tu_dong"],
		# Khach sua don ben Pancake (dia chi, mon, tien) luc nao cung duoc,
		# nen ca kiem banh lan van don phai tu bam theo, khong doi ai bam nut.
		"*/5 * * * *": [
			# v719: đối chiếu đơn web với đúng đơn Pancake của nó (huỷ, xoá, sửa
			# món, dời ngày) TRƯỚC nhịp đếm Kiểm bánh, để chỗ giữ bánh đi theo đơn thật.
			"vagabond.doi_chieu_don_web.chay",
			"vagabond.kiem_banh.dong_bo_tu_dong",
			"vagabond.van_don.dong_bo_tu_dong",
			# Chuoi cuoi ngay go cua o day. Ham tu kiem gio va moi ngay chi
			# lam mot lan, nen de chung nhip 5 phut la du.
			"vagabond.ban_hang.tu_ghi_so_cuoi_ngay",
			# Trang thai gui email tren don mua hang va phieu yeu cau vat tu:
			# chi doi sang "Da gui" khi hang doi that su bao Sent. Nhip 5 phut
			# la du sat, vi bo lap lich cua Frappe cung nhat thu theo nhip do.
			"vagabond.trang_thai_thu.soat_tu_dong",
			# v621: tin Zalo tự động cho khách (sau mua hàng, sinh nhật, lâu
			# chưa quay lại). Hàm tự kiểm công tắc, giờ gửi và trần từng
			# kịch bản; quét sinh nhật, quay lại mỗi ngày một lần.
			"vagabond.zalo_kich_ban.chay_tu_dong",
			# v662: bài đăng mạng xã hội đã hẹn tới giờ thì chuyển sang Chờ đăng
			# tay và nhắn nhóm Marketing (bai_dang.py). v664: kênh đã nối thì xếp
			# lượt tự đăng cho từng bài.
			"vagabond.bai_dang.quet_den_gio",
		],
		"*/30 * * * *": [
			# v1047: bản ảnh nhỏ cho bảng Chọn món (anh_nho.py).
			"vagabond.anh_nho.tao_thieu",
			# v1336: bản ảnh nhẹ cho trang khách quét QR trên bàn.
			"vagabond.anh_nho.tao_khach",
			"vagabond.ban_hang.dong_bo_doanh_so_tu_dong",
			# Don khach HUY ben Pancake: tien khach van nam o minh nen khong
			# duoc cho ai bam nut. Truoc 31/08/2026 mo dun nay khong co nhip
			# tu dong nao, va nut bam tay o chan man lai chua bao gio bam
			# duoc, nen lan dong bo cuoi cung la 21/08 - muoi ngay khong mot
			# don huy nao ve he.
			"vagabond.don_huy.dong_bo_tu_dong",
		],
		# KHONG CON NHIP 06:00 CHO TANG QUA VIP.
		#
		# Truoc 26/08/2026 o day chay `tang_qua.quet_dem_tu_dong`: moi sang
		# ra phieu chua ai lien he roi nhac nguoi phu trach. Go bo cung lan
		# tat giao viec tu dong, vi nhip do nhac bang cach goi
		# `giao_viec.giao`, tuc la no khong chi ban mot cai chuong ma con de
		# ra phan cong cho ca bo phan. Xem ghi chu o muc doc_events cua
		# "Vagabond Tang Qua VIP".
		# Keo hoa don M-Invoice, ban trong ma nguon (truoc 20/08/2026 nam
		# trong Server Script tren site va da sot hoa don dau vao tu 14/08,
		# xem dau tep minvoice_dong_bo.py). Cung nhip 15 phut voi kich ban
		# cu; hai duong idempotent nen chay song song mot thoi gian de doi
		# chieu roi tat kich ban cu.
		"7,22,37,52 * * * *": ["vagabond.minvoice_dong_bo.dong_bo_tu_dong"],
		# v745 Quản lý đơn hàng đặt trước: kéo đơn Pancake từ ngày kia tới 30
		# ngày tới về Van Don (nhịp 5 phút chỉ kéo hôm nay và ngày mai). Lệch
		# phút với nhịp 5 phút để ít đụng khoá chung vagabond_van_don_pancake.
		"18,48 * * * *": ["vagabond.so_don.dong_bo_xa"],
		# BUOC HAI, va no da tung bi quen mat (them 31/08/2026).
		#
		# Keo ve moi la nua viec: hoa don nam trong bang MInvoice Invoice
		# van chua phai la chung tu trong so. Buoc bien no thanh Hoa don
		# mua hang truoc day do mot Server Script tren site chay moi 5 phut.
		# Ngay 26/08/2026 luc 16h28 Server Script do bi tat de nhuong cho
		# ban trong ma nguon, nhung ban trong ma nguon KHONG AI KHAI VAO DAY.
		#
		# Ket qua: suot nam ngay buoc keo van chay deu moi 15 phut nen nhin
		# vao dau cung thay "dang chay", trong khi 69 to hoa don mua dung
		# ngoai so. Chi lo ra khi anh Viet ngoi so tay mot to cua Tac Khi
		# Viet tren trang m-invoice voi man Hoa don mua hang.
		#
		# Dat LECH 5 phut sau nhip keo, de to vua keo ve la co luot dung ngay.
		"12,27,42,57 * * * *": ["vagabond.minvoice_chung_tu.chay_tu_dong"],
		# BO NHIP KEO PDF (21/08/2026). Duong tai ban the hien cua API
		# qlhd tra 400 o moi bien the ten tep da thu, va tai lieu cong khai
		# cua M-Invoice khong noi dinh dang dung. Anh Viet chot: *"Phan ban
		# the hien hoa don chac thoi khoi keo api... Em cho nut tai len luc
		# lam APP la duoc roi"*. Nut do nam o man Ho so APP, xem
		# ho_so_tt.dinh_tep. Ham keo_pdf_thieu giu lai trong ma nguon de
		# ngay nao co duong dung thi bat lai bang mot dong.
		# 1h10 dem: quet lui 30 ngay de lanh not "vo ruot" va vet sot cu.
		"10 1 * * *": ["vagabond.minvoice_dong_bo.tu_lanh_hang_dem"],
		# 8h25 sang: nhip dung chung tu ma tac thi gui thu cho ke toan.
		# Lop con thieu cua vu 26/08: khong lop nao keu len, vi khong lop
		# nao co viec keu. Xem canh_bao_tac_nhip.
		"25 8 * * *": ["vagabond.minvoice_chung_tu.canh_bao_tac_nhip"],
		# 7h sang: dung bang Viec hom nay (#351) tu so ban va so kho toi het
		# hom qua. Man chi DOC ban da dung, khong quet lai moi lan mo. Ham tu
		# nuot loi va ghi log. Xem dau tep phan_tich.py.
		"0 7 * * *": ["vagabond.phan_tich.dung_bang_sang_tu_dong"],
		# 01:40 moi dem: tinh lai bang Nguyen lieu thay the. Ton kho, gia von
		# va so cong thuc doi hang ngay ma khong ai mo lai cap thay the de luu,
		# nen khong co nhip nay thi cac o do dung im o con so ngay khai.
		"40 1 * * *": ["vagabond.nvl_thay_the.quet_tu_dong"],
		# Moi 15 phut: duong thu di co dang hong khong. Tu 16/08/2026 ca tiem
		# khong gui duoc mot email nao suot nhieu ngay, va minh chi biet vi
		# Uyen di hoi. Khong co nhip nay thi lan sau cung the.
		"*/15 * * * *": ["vagabond.gui_thu.canh_bao_email_loi"],
		# Moi gio: don da ghi so ma chua co hoa don dien tu thi xuat bu. Tu
		# 03/09/2026 di cung duong kich ban m-invoice voi chuoi cuoi ngay,
		# cung mot cong tac, cung mot khoa. Xem xuat_hddt_con_thieu_tu_dong.
		"15 * * * *": ["vagabond.ban_hang.bu_hddt_tu_dong"],
		# v527: ba nhip vet hoa don cua hom nay truoc nua dem, doi khoa lau
		# hon nhip bu. Xem ban_hang.bu_truoc_nua_dem.
		"25,40,52 23 * * *": ["vagabond.ban_hang.bu_truoc_nua_dem"],
		# v1132: đơn Sales hôm trước nay đã đủ điều kiện (tiền về sau nửa đêm) thì máy chuyển sang hôm nay
		# rồi ghi sổ. Sau chuông 07:30, trước bản tin kế toán 22:00 và chuỗi 23:00.
		"35 7,13,21 * * *": ["vagabond.ban_hang.tu_keo_don_hom_truoc"],
		# Moi 30 phut: bill quay da chot va nam yen du 4 gio thi ghi so va
		# xuat hoa don luon, khong doi 23h (anh Viet 03/09/2026). Lech nhip
		# bu moi gio (phut 15) va nhip khop SePay (phut 0, 15, 30, 45) de
		# hai viec cham m-invoice khong cung gio, va SePay da khop truoc.
		"10,40 * * * *": ["vagabond.ban_hang.xuat_rai_trong_ngay_tu_dong"],
		# Moi gio: doi soat lenh chi hoan tien voi sao ke SePay.
		"35 * * * *": ["vagabond.hoan_tien.doi_soat_tu_dong"],
		# Doi soat phieu thanh toan noi bo voi dong tien ra (OCB, MB...).
		# Lech 20 phut so voi nhip hoan tien de hai nhip khong cung luc quet
		# ca bang Bank Transaction.
		"55 * * * *": ["vagabond.de_nghi_chi.doi_soat_tu_dong"],
		# Gio chay chuoi cuoi ngay khai trong Vagabond Settings, sua duoc
		# ngay tren app (mac dinh 23:00, ca ba buoc xong truoc 23h30). Chi
		# Dung so xuat hoa don sat 24h, lo nghen mang la to hoa don lot
		# sang ngay hom sau, sai luat ke toan (anh Viet 12/08/2026).
		# 23h55: chuoi cuoi ngay va cac nhip vet da xong. Con don nao chua ghi
		# so duoc thi gui thu bao ngay trong dem. Truoc 13/08/2026 loi chi rot
		# vao Error Log ma khong ai mo, nen 149 don nam nhap nua thang (114
		# trieu) khong ai hay.
		# 23h55 con mot chuong nua: to DA GHI SO ma CHUA CO hoa don dien tu.
		# Vu 01-02/09/2026: chuoi bi cat o 300 giay giua luc phat hanh, 95 to
		# nam lai hai ngay, khong lop nao keu vi chuong don treo chi dem don
		# con nhap. Xem canh_bao_hddt_sot.
		"55 23 * * *": [
			"vagabond.ban_hang.canh_bao_don_treo",
			"vagabond.ban_hang.canh_bao_hddt_sot",
		],
		# 2h sang: ra don bi lap hai hoa don, co thi gui thu bao.
		"0 2 * * *": ["vagabond.ban_hang.ra_trung_hang_dem"],
		# 2h20 sang: don tep TREO cua cong tai tep dinh kem. Tep treo la tep
		# nguoi lap da chon len nhung roi bo man giua chung, khong buoc vao
		# chung tu nao. Khong don thi moi lan ai do mo man roi thoat la mot
		# tam anh nam lai vinh vien.
		#
		# Nhip nay CHI dung tep mang dau rieng cua cong do, va chi khi tra
		# loi duoc ca ba cau hoi cua bai hoc 24/08/2026. Xem tep_dinh_kem.py
		# va khung/kiem_thu/thu_don_rac_tep.py.
		"20 2 * * *": ["vagabond.tep_dinh_kem.don_rac"],
		# Xet lai hang thanh vien theo chi tieu ky. Chay sau nua dem, truoc
		# gio mo cua, de sang ra quay da thay dung hang cua khach.
		"30 4 * * *": ["vagabond.khach_hang.xet_lai_tu_dong"],
		# 5h sang: dot diem qua han theo chu ky khai trong Cai dat.
		#
		# Chay SAU xet lai hang: xet hang doc chi tieu tu hoa don chu khong
		# doc so diem, nen thu tu khong doi ket qua - nhung neu sau nay ai
		# gan hai viec vao nhau thi thu tu dung la xet hang truoc, dot diem
		# sau. Ham tu kiem cau hinh va thoat ngay khi dang Tat (mac dinh).
		"0 5 * * *": [
			"vagabond.diem_han.het_han_tu_dong",
			# 5h sang bep vao ca: rung dien thoai bep truong bao ke hoach
			# hom nay da san. Ham tu thoat khi ngay do chua co phieu.
			"vagabond.ke_hoach_sx.nhac_bep_sang",
		],
		# 0h00: lap san phieu ke hoach san xuat cho ngay vua sang, gom moi
		# phieu YCSX cac ben da gui. Phieu de dang NHAP, 5h sang bep doc roi
		# tu bam Chot. Ham tu bo qua khi ngay do da co phieu, nen chay lai
		# khong sinh phieu thu hai.
		"0 0 * * *": ["vagabond.ke_hoach_sx.tu_lap_nua_dem"],
		# 3h sang: xoa anh giao hang cua van don qua 30 ngay cho nhe he thong
		"0 3 * * *": [
			"vagabond.van_don.don_dep_anh_giao",
			"vagabond.dang_nhap.don_dep_phien",
			"vagabond.trang_doi_tac_ns.don_dep",
			# Nhat ky dong bo la vet ky thuat, khong phai chung tu ke toan,
			# nen don sau 90 ngay. Cac dong dang cho nguoi xem thi giu lai.
			"vagabond.nhat_ky_dong_bo.don_cu",
			# PDF ban the hien hoa don qua 60 ngay: xoa cho nhe he thong.
			# La ban cache, ban goc van nam ben M-Invoice (anh Viet duyet
			# 20/08/2026).
			"vagabond.minvoice_tep.don_dep_pdf",
		],
		# 03:20: dọn theo lô/trần và giữ lịch sử, payload chứng từ bảo vệ.
		# LogType là Protocol; Notification Log và Deleted Document dùng được
		# Log Settings, nhưng clear_old_logs dọn phẳng theo tuổi. Không đăng ký
		# thêm hai bảng này vào Log Settings để tránh bỏ qua phạm vi dọn riêng.
		# Lệch 20 phút giảm khả năng chồng nhịp 03:00, không bảo đảm không trùng.
		"20 3 * * *": ["vagabond.don_dep_db.don_dep_hang_ngay"],
	},
}

# Mot don Pancake chi duoc mot hoa don ban hang. Kiem o day de bat duoc moi
# duong tao hoa don, khong rieng man Doanh thu Sales.
doc_events = {
	"Vagabond Dat Ban": {"after_insert": "vagabond.dat_ban.bao_dat_ban_moi"},
	"Vagabond Dang Ky Tiec": {"after_insert": "vagabond.tiec_web.bao_moi"},
	"MInvoice NCC Map": {"validate": "vagabond.quy_cach_ncc.kiem"},
	# #351: Task sinh tu man Viec hom nay khong duoc danh dau xong ma thieu
	# ket qua, ke ca khi bam tren Desk. Ham tu bo qua Task khong phai cua minh.
	"Task": {"before_validate": "vagabond.phan_tich.kiem_nguoi_sua_task", "validate": "vagabond.phan_tich.kiem_task",
		"on_update": "vagabond.phan_tich.dong_todo_khi_huy"},
	# Khoa xoa vinh vien chung tu, dat o "*" chu khong liet ke tung doctype:
	# liet ke thi hom nao them mot loai chung tu moi la lai quen, ma quen o
	# day thi khong ai biet cho den luc mat chung tu. Ham tu kiem doctype va
	# thoat ngay neu khong phai chung tu, xem vagabond/chung_tu.py.
	"*": {
		"on_trash": "vagabond.chung_tu.chan_xoa",
		# Huy mem ma khong chan ghi so thi chi la mot cai nhan: phieu da huy
		# van submit duoc, van vao so cai, van phat hanh hoa don dien tu.
		"before_submit": [
			"vagabond.chung_tu.chan_ghi_so",
			"vagabond.chung_tu.chan_ngay_khoa",
		],
		# Khoa so theo ngay: khong ghi so, khong huy, khong sua duoc chung tu
		# cua ky da chot. Chi bat ba cua nay chu khong bat before_save: ban
		# nhap cu sua lai khong dung den so sach, ma bat before_save la dinh
		# ca nhung lan he thong tu cap nhat hoa don cu.
		"before_cancel": "vagabond.chung_tu.chan_ngay_khoa",
		# before_update_after_submit chu KHONG phai on_update_after_submit:
		# cai sau chay SAU khi Frappe da ghi xuong co so du lieu roi, nem loi
		# luc do van kip rollback ca yeu cau nhung cho nao boc try/except roi
		# tu commit thi ban sua lau van nam lai ma may van bao la da chan.
		"before_update_after_submit": "vagabond.chung_tu.chan_ngay_khoa",
		# MOT O EMAIL GO SAI KHONG DUOC LAM ROT CHUNG TU.
		#
		# Ngay 16/08/2026 mot khach go "...@gmail" thieu ".com", Frappe nem
		# InvalidEmailAddressError va CA DON HANG khong vao duoc he - tien
		# thu that ma doanh thu khong co. Dat o "*" chu khong liet ke tung
		# doctype: co it nhat bon duong dat email vao mot hoa don, cong
		# them Contact sinh tu nhap khach, va liet ke thi hom nao them
		# duong thu sau la quen.
		"before_validate": "vagabond.email_sach.don",
		"after_insert": "vagabond.email_sach.ghi_vet",
	},
	# O NGUOI GUI RONG LAM CHET CA DUONG THU DI.
	#
	# Tu 16/08/2026, 117 tren 118 email cua ca tiem mat o `sender`,
	# `smtplib.quoteaddr(None)` no, va 26 don mua hang cua Uyen khong toi tay
	# nha cung cap. Goc la hook `email_sach.don` ngay tren, da va.
	#
	# `bu_nguoi_gui` la luoi hung, cho moi ly do khac lam o do rong: ai do
	# goi `frappe.sendmail` quen truyen `sender`, hop thu mac dinh bi tat,
	# hoac mot hook nao do sau nay lai dung vao.
	#
	# `danh_dau_cho_gui` la nhip MOT trong ba nhip cua trang thai gui thu:
	# dat "Dang cho gui" ngay luc thu vao hang doi. Hai nhip sau do
	# `trang_thai_thu.soat_tu_dong` lo, vi Frappe doi trang thai hang doi
	# bang db.set_value nen khong no hook.
	#
	# Ca hai deu o `after_insert` chu khong `before_insert`: ghi o
	# `before_insert` thi tang `validate` chay sau do xoa lai duoc, va do
	# dung la chuyen da xay ra hom 17/08.
	"Email Queue": {
		"after_insert": [
			"vagabond.gui_thu.bu_nguoi_gui",
			"vagabond.trang_thai_thu.danh_dau_cho_gui",
		]
	},
	# Ma khach hang sinh theo nhom (KL, SI, DN, SA, NB). Dat o autoname chu
	# khong o before_insert: before_insert chay SAU khi Frappe da chot ten,
	# doi ten o do la khong an.
	"Customer": {"autoname": "vagabond.ma_khach.dat_ma"},
	# Chan don mua dat qua so thu mua da duyet tren phieu yeu cau. App khong
	# tao don mua tu phieu yeu cau, nhung nut "Create > Purchase Order" cua
	# ERPNext tren Desk thi co, va no doc `qty` chu khong biet gi ve
	# `sl_duyet`. Khong chan o day thi mot dong da tu choi van len duoc don,
	# va ca man Duyet yeu cau mua thanh vo nghia.
	# Don mua hang: PHAI theo so thu mua da duyet, bam tu dau cung vay.
	#
	# before_validate ha so va bo dong bi tu choi roi KE RA cho nguoi bam
	# nhin thay; validate la hang rao cuoi, con lech thi nem loi. Hai lop
	# chu khong mot: lop tren lo cho nguoi dung khoi phai tu sua tay, lop
	# duoi lo cho khong duong nao lot qua. Doc dau ham
	# `dong_bo_don_mua_theo_duyet` de biet ca that ngay 27/08/2026.
	"Purchase Order": {
		"before_validate": ["vagabond.duyet_ycmh.dong_bo_don_mua_theo_duyet",
			# v1148: dòng gộp hai phiếu xin cũng theo số Thu mua duyệt.
			"vagabond.gop_dong_mua.theo_so_duyet",
			"vagabond.thue_don_mua.theo_mau_dau_phieu",
			# v1035: dòng 0 đ điền giá lần mua trước. Đứng SAU hai hàm trên vì
			# chúng còn bỏ bớt dòng (gia_don_mua.py).
			"vagabond.gia_don_mua.dien_gia_trong"],
		"on_update": "vagabond.gia_don_mua.ghi_vet",
		"validate": [
			"vagabond.duyet_ycmh.chan_don_mua_trai_duyet",
			# v930: món hàng cân (trái cây giao theo thùng nặng khác nhau)
			# chỉ đặt theo Kg/Gram. Đọc đầu tệp hang_can.py.
			"vagabond.hang_can.kiem",
			# HANG RAO DON VI, them 27/08/2026 sau khi ra 43 mau lenh Desk.
			# Mau "Goi y gia mua" ghi thang don vi vao dong don mua, ke ca
			# don vi ma danh muc Mon chua khai. Da co that: DMH-2026-00127
			# ghi 1 "Box" he so 1 trong khi mon chi khai Gram/Kg/Lon, tuc
			# mot thung hang vao kho thanh mot gram.
			#
			# Chan o tang duoi chu khong di sua mau lenh: mau lenh nam trong
			# co so du lieu, git khong quan, khong ca kiem nao soi. Chan o
			# day thi ca nut ben app lan nut ben Desk deu chiu chung mot luat,
			# va nhung duong minh chua biet cung bi chan luon.
			"vagabond.he_so_chung_tu.kiem",
			# v991: một mã nhiều hãng, điền tên hàng nhà cung cấp cho mọi đường lập đơn.
			# Đặt ở validate vì cần đơn vị, hệ số ERPNext vừa điền để so cỡ hộp.
			"vagabond.ten_hang_ncc.dien_don_mua",
			# v1183: Nhãn hiệu, Xuất xứ, Quy cách theo tên hàng vừa điền.
			"vagabond.dac_diem_hang.dien_don_mua",
			"vagabond.ten_hang_ncc.ghi_mo_ta",
			# v1013: đơn mới điền sẵn lời dặn nhà cung cấp, bộ phận nhận (bao_bi.py).
			"vagabond.bao_bi.dien_don_mua",
		],
		# v930 (anh Việt họp Kho 21/12/2026): món còn đơn cũ quá hẹn chưa giao thì
		# nhắc khi ghi sổ đơn mới, mọi đường lập đơn; KHÔNG chặn (don_mua_cho.py).
		"before_submit": ["vagabond.he_so_chung_tu.kiem",
			# v1021: hãng ngoài danh sách được mua thì nhắc, không chặn.
			"vagabond.hang_duoc_mua.nhac_don_mua",
			# v1060: ngày giao rơi vào kỳ nghỉ nhà cung cấp báo trên Cổng nhà cung cấp thì nhắc, không chặn.
			"vagabond.ncc_tra_loi.nhac_nghi", "vagabond.don_mua_cho.chan_dat_trung",
			# 30/12/2026: hộp, cup bánh mùa đặt vượt số cần thì giữ lý do, người đặt; chỉ nhắc, không chặn.
			"vagabond.nen_dat.ghi_vet_don_mua"],
		# v1304: hàng in để tặng không nhập kho, xác nhận xong là không còn gì phải nhận (in_tang.py).
		"on_submit": "vagabond.in_tang.khi_xac_nhan_don",
	},
	# Tu chon lo cho nguyen lieu bi tru. Xem dau tep lo_hang.py: bep khong
	# the go so lo tren dien thoai, va ba luong khac nhau cua app cung sinh
	# ra phieu san xuat nen phai va o mot cho duy nhat.
	# Hai viec, dung thu tu: mo chot lo qua han TRUOC roi moi gan lo. Ham
	# mo_chot thay validate_batch cua ERPNext ngay truoc khi ERPNext goi no
	# trong cung mot lan luu; dat sau gan_lo thi gan_lo thoat som la khong
	# ai thay. Doc dau tep vagabond/lo_het_han.py.
	#
	# HAI PHIEN CUNG THEM VAO DAY trong ngay 03/09/2026, giu CA HAI theo quy
	# tac 8: cung them vao mot cho thi khong ai duoc chon bo ai.
	"Stock Reconciliation": {
		# v547: gia von trong hoac 0 thi dien theo so kho, go o lo cu sau v545.
		# Mot luat chung cho Desk va app, doc dau tep gia_von_kiem_ke.py.
		"before_validate": ["vagabond.gia_von_kiem_ke.dien_gia"],
		"validate": ["vagabond.kho_san_xuat.canh_bao_kiem_ke_sai_kho"],
	},
	"Stock Entry": {
		"validate": ["vagabond.hang_tang_kho.chan_xuat_tay", "vagabond.he_so_chung_tu.kiem", "vagabond.kho_san_xuat.nhac_nhap_sai_kho"],
		"before_validate": [
			"vagabond.nhan_dieu_chuyen.dien_kho_dau_phieu",
			"vagabond.tai_khoan_chi_phi.kiem",
			"vagabond.lo_het_han.mo_chot",
			"vagabond.kho_san_xuat.gan_kho_thanh_pham",
			# v1023: SAU gan_kho_thanh_pham (đọc kho nhập bánh đã chốt) và TRƯỚC hai hook
			# lô, mã thay thế, để chúng đọc tồn ở kho đã đổi (bao_bi_sx.py, Codex PR 990).
			"vagabond.bao_bi_sx.phieu_dat_kho",
			# v552: mã KHÔNG theo lô thiếu thì lấy mã thay thế đã khai, trước
			# gan_lo (gan_lo chỉ xét dòng theo lô). Đọc lo_hang.thay_ma_khong_lo.
			"vagabond.lo_hang.thay_ma_khong_lo",
			"vagabond.lo_hang.gan_lo",
			# SAU hai hook thay mã: ERPNext từ 20/10/2026 chặn dòng thay thế khi lệnh
			# chưa bật cho phép dùng hàng thay thế.
			"vagabond.lo_hang.mo_lenh_cho_thay",
		],
		# Dong bang so sach khi dang kiem ke: khong cho chung tu nao cham vao
		# ma dang duoc dem tai kho do. Doc dau `kiem_ke.chan_khi_dang_kiem`.
		"before_submit": ["vagabond.he_so_chung_tu.kiem", "vagabond.hang_tang_kho.chan_xuat_tay", "vagabond.tai_khoan_chi_phi.kiem", "vagabond.kiem_ke.chan_khi_dang_kiem"],
		# Huy phieu dieu chuyen thi van don di kem phai tat theo. Ngay
		# 04/09/2026 co hai to van don nam "Cho giao" trong khi phieu goc da
		# huy tu lau, khong ai bat duoc vi van don khong biet gi ve phieu goc.
		# v1172: phần giao bù cộng ngay trên dòng yêu cầu, để hai người giao cùng lúc không giao hai lần.
		"on_submit": ["vagabond.phieu_xin.khi_ghi_so_chuyen",
			# v1183: phiếu sản xuất bị xoá dòng bao bì thì báo chuông Kế toán.
			"vagabond.bao_bi_sx.phieu_thieu_bao_bi"],
		"on_cancel": "vagabond.van_don.dong_van_don_khi_huy_phieu",
	},
	# Cùng bảng chi phí với Phiếu kho: bảo vệ cả nhập gia công và phân bổ.
	"Subcontracting Order": {"before_validate": "vagabond.tai_khoan_chi_phi.kiem",
		"validate": "vagabond.he_so_chung_tu.kiem",
		"before_submit": ["vagabond.tai_khoan_chi_phi.kiem", "vagabond.he_so_chung_tu.kiem"]},
	"Subcontracting Receipt": {"before_validate": "vagabond.tai_khoan_chi_phi.kiem",
		"validate": "vagabond.he_so_chung_tu.kiem",
		"before_submit": ["vagabond.tai_khoan_chi_phi.kiem", "vagabond.he_so_chung_tu.kiem"]},
	"Subcontracting Inward Order": {"validate": "vagabond.he_so_chung_tu.kiem",
		"before_submit": "vagabond.he_so_chung_tu.kiem"},
	# v993: công thức món của điểm bán, máy đặt ô Không triển khai từng dòng
	# (tru_nvl_cong_thuc.co_dong_diem_ban), người không phải tích tay.
	"BOM": {"before_validate": ["vagabond.gram_bom_252.truoc_khi_luu", "vagabond.tru_nvl_cong_thuc.dat_co_dong",
		# v1073: bánh con trong hộp theo mùa trừ bằng chính cái bánh, không phân rã.
		"vagabond.hop_qua.giu_dong_banh_con"],
		"validate": "vagabond.he_so_chung_tu.kiem",
		"before_submit": "vagabond.he_so_chung_tu.kiem"},
	"Landed Cost Voucher": {"before_validate": "vagabond.tai_khoan_chi_phi.kiem",
		"before_submit": "vagabond.tai_khoan_chi_phi.kiem"},
	# Co "Lam tuoi" chi danh cho chang BTP thanh phan. Ngay 28/08/2026 do
	# duoc 23 tren 23 ma Banh khuon C2 mang co nay, tuc ca lo bi bat chu
	# khong phai lo tay mot lan. Xem dau muc trong phantom.py.
	"Item": {
		# v1004: số mã do máy cấp, không lấy chữ gõ ở ô Mã hàng (quy_tac_ma.py).
		"before_naming": "vagabond.quy_tac_ma.cap_so",
		"validate": [
		# v994: tên BTP theo khuôn "Anh, Việt", kho mặc định theo bếp (ten_btp.py).
		"vagabond.ten_btp.khi_luu_mon",
		"vagabond.phantom.chan_lam_tuoi_sai_chang",
		"vagabond.san_xuat_desktop.kiem_mon", "vagabond.gram_bom_252.kiem_mon",
		# #307: o Chang ban thanh pham dien tai khoan ton kho vao Item Default.
		"vagabond.tai_khoan_btp.khi_luu_mon",
		# v524: nhom CCDC dung ngay luon khong quan kho, di 242; va khong cho
		# tat mon con anh xa hoa don mua tro vao (ca Kahlua 23/09/2026).
		"vagabond.ccdc_dung_ngay.khi_luu_mon", "vagabond.quy_cach_ncc.chan_tat_mon",
		# v930: tích Hàng cân thì đơn vị mua mặc định về Kg (hang_can.py).
		"vagabond.hang_can.kiem_mon",
		# v992: chặn mã trùng ở mọi cửa tạo, kể cả Desk (ma_trung.py).
		"vagabond.ma_trung.kiem_mon",
		# v1021: ô Đã gom vào mã trỏ đúng mã chung đang dùng (hang_duoc_mua.py).
		"vagabond.hang_duoc_mua.kiem_mon"]},
	# Nguyen lieu thay the: may soat cap va dien cac o cot ngay luc luu.
	# Chi la o tro giup, hong thi ghi Error Log chu KHONG chan ai luu.
	"Item Alternative": {"validate": "vagabond.nvl_thay_the.khi_luu"},
	# GAN ASSIGNEE THAT vao phieu luc phieu sinh ra (anh Viet 21/08/2026).
	#
	# Dat o hook chu khong sua muoi cho tao phieu: phieu sinh ra tu app, tu
	# Desk, tu nut Create cua ERPNext va tu dong bo - sua cho tao thi luon
	# sot mot duong. Luat ai phai lam nam trong vagabond/giao_viec.py va soi
	# dung vao bo loc cua man Viec can lam.
	#
	# on_update_after_submit chu khong on_update: yeu cau mua doi status
	# (Pending -> Ordered) SAU khi da ghi so, va do la luc phai go viec ra
	# khoi hop cua thu mua.
	"Material Request": {
		# v1021: xin mua mang mã theo hãng thì về mã chung, mọi cửa lập phiếu.
		# v1073: mục đích làm bánh hợp lệ, bánh chụp hình nằm lại kho thành phẩm của bếp.
		"before_validate": ["vagabond.hang_duoc_mua.ve_ma_chung", "vagabond.banh_chup_hinh.chuan"],
		# v930: phiếu xin mua món hàng cân theo Kg/Gram (hang_can.py).
		"validate": ["vagabond.he_so_chung_tu.kiem", "vagabond.hang_can.kiem"],
		"before_submit": "vagabond.he_so_chung_tu.kiem",
		"after_insert": "vagabond.giao_viec.khi_sinh_phieu",
		# 30/12/2026: xin thêm bao bì bánh mùa thì tự mở phiếu đếm đúng vài mã đó.
		"on_submit": ["vagabond.giao_viec.khi_sinh_phieu", "vagabond.nen_dat.khi_xin_mua"],
		"on_update_after_submit": "vagabond.giao_viec.khi_xong",
		"on_cancel": "vagabond.giao_viec.khi_xong",
	},
	"Purchase Receipt": {
		"after_insert": "vagabond.giao_viec.khi_sinh_phieu",
		# HAI PHIEN CUNG THEM VAO DAY trong ngay 27/08/2026, giu CA HAI theo
		# quy tac 8: cung them vao mot cho thi khong ai duoc chon bo ai.
		"before_validate": [
			"vagabond.lo_het_han.mo_chot_mua_ban",
			# Cung hang rao don vi nhu ben don mua. Phieu nhap la cho hang THAT
			# vao kho, sai don vi o day la sai ton kho va sai gia von ngay lap tuc.
			# Cau bao tieng Viet khi ngay don mua muon hon ngay phieu nhap. Dat o
			# before_validate vi `validate_posting_date_with_po` cua ERPNext nam
			# ngay dong dau `validate()`, nen minh phai noi truoc no. KHONG noi
			# chot nao, chi doi cau chu. Xem dau tep ngay_don_mua.py.
			"vagabond.ngay_don_mua.bao_ngay_don_mua",
		],
		# Ghi lai gia va so luong da doi so voi don mua hang. CHI GHI CHU,
		# khong chan ai - doc `vagabond/gia_khi_nhan.py` de biet vi sao noi
		# hai cai chan cua ERPNext ra ma van con kiem soat.
		# v930: hàng cân chỉ nhận theo Kg/Gram, kho cân rồi nhập số kí.
		"validate": ["vagabond.gia_khi_nhan.ghi_vet", "vagabond.he_so_chung_tu.kiem",
			"vagabond.hang_can.kiem"],
		# Chan ghi so khi kho nhan hang tro vao tai khoan thanh pham 155x.
		# Chi Dung 28/08/2026: "phieu nhap kho phai vao 152 chu khong phai
		# vao 155, 155 la thanh pham khi minh xuat ban thoi". Dat o
		# before_submit chu khong phai validate: luu nhap thi cu cho luu,
		# chi chan dung luc con so sap cham so cai. Doc dau tep gac_tk_kho.py.
		"before_submit": [
			"vagabond.he_so_chung_tu.kiem",
			"vagabond.gac_tk_kho.chan_nhap_vao_thanh_pham",
			"vagabond.kiem_ke.chan_khi_dang_kiem",
		],
		"on_submit": "vagabond.giao_viec.khi_xong",
		"on_cancel": "vagabond.giao_viec.khi_xong",
	},
	"Phieu Kiem Ke": {
		# Codex #527 vòng 4: giữ ảnh chụp cũ trước, rồi phiếu đếm hằng ngày chụp
		# lại tồn sổ đúng lúc bếp chốt (phiếu đó không khoá nhập xuất).
		"before_validate": ["vagabond.kiem_ke.giu_anh_chup_ton", "vagabond.kiem_ke.chup_lai_khi_chot",
			"vagabond.kiem_ke.giu_dau_may_chia", "vagabond.kiem_ke.giu_dau_cua_hang"],
		"after_insert": [
			"vagabond.giao_viec.khi_sinh_phieu",
			# Ghi lai thoi diem chup ton so: chenh lech dem ra la chenh lech so
			# voi thoi diem nay chu khong phai so voi luc ghi so.
			"vagabond.kiem_ke.chup_ton_so",
		],
		# Chot phieu thi moi dong lech phai co ly do chuan. Dat o validate chu
		# khong o luc dem: dang dem ma bat khai la vuong tay nguoi dem.
		"validate": "vagabond.kiem_ke.soat_truoc_khi_chot",
		# v1185: phieu Dem hom nay chot ma lech thi bao giam doc.
		"on_update": ["vagabond.giao_viec.khi_sinh_phieu", "vagabond.kiem_ke.bao_lech_khi_chot"],
	},
	# Tang qua khach VIP: KHONG CON HOOK GIAO VIEC TU DONG.
	#
	# Anh Viet chot 26/08/2026 sau khi chi Dung nhan duoc phan cong mot phieu
	# tang qua khong lien quan gi toi chi. Nguyen nhan: `_ai_phai_lam` giao
	# cho MOI nguoi giu mot trong ba vai Sales User, Sales Manager, Bo phan
	# dat hang - ma ba vai do phu rat rong, cham ca ke toan va bep. Nhap mot
	# lo 34 phieu la ban ra hang tram phan cong cung mot luc.
	#
	# Nay chi con phan cong TAY: ai can thi bam nut Phan cong tren Desk.
	# Dung them lai hook o day. Bo phan lam la Sales hay Marketing van la mot
	# o de LOC va de biet ai lo, khong phai lenh giao viec cho ca bo phan.
	# Cay kho bon chang cua bep (Khai chot 21/08/2026): moi dong nguyen lieu
	# cua lenh san xuat lay dung kho cua chang no.
	#
	# Dat o hook chu khong o cho tao lenh tren app: lenh san xuat sinh ra tu
	# it nhat bon duong - man Tao lenh, man Ban thanh pham can lam, mo dun
	# phantom, va tay nguoi tren Desk. Sua mot duong la ba duong kia van lay
	# sai kho, ma sai kho thi tru nham ton cua bep khac, khong ai thay cho
	# toi luc kiem ke.
	"Work Order": {
		# Ma lenh LSX-ddmmyy-nnnnnn, duoi so tang LIEN TUC qua ngay (anh Viet
		# 06/09/2026, #206). Dat o autoname chu khong o before_insert:
		# before_insert chay SAU khi Frappe da chot ten, doi ten o do la
		# khong an. Doc dau tep vagabond/ma_phieu_sx.py de biet vi sao chuoi
		# naming_series khong lam duoc viec nay.
		"autoname": "vagabond.ma_phieu_sx.dat_ten_lenh",
		# Dien san ba o kho theo mon va bep, chi dien o dang TRONG. Dat o
		# before_validate vi ERPNext dung ba o do de dung bang nguyen lieu
		# NGAY TRONG validate; dien muon hon la bang do da dung xong.
		"before_validate": "vagabond.kho_san_xuat.gan_kho_lenh",
		"validate": ["vagabond.kho_san_xuat.gan_kho_nguon", "vagabond.he_so_chung_tu.kiem_bom_lenh",
			# v1023, v1183: dự kiến kho trừ bao bì theo tồn hai kho (bao_bi_sx.py).
			"vagabond.bao_bi_sx.lenh_dat_kho"],
		"before_submit": "vagabond.he_so_chung_tu.kiem_bom_lenh",
	},
	# Ma lo LO-yymmdd-nnnnnn, cung mot bo dem lien tuc, dung chung cho thanh
	# pham va ban thanh pham.
	#
	# HAI hook chu khong mot: before_naming ghi nho NGUOI co go so lo hay
	# khong, vi toi luc autoname chay thi ERPNext da tu dien `batch_id` tu
	# chuoi cua ma hang roi, khong con phan biet duoc nua. Lo mang so nha
	# cung cap (661 tren 750 lo dang co) phai duoc giu nguyen.
	"Batch": {
		"before_validate": "vagabond.lo_het_han.mo_han_lo",
		"before_naming": "vagabond.ma_phieu_sx.nho_nguoi_go_lo",
		"autoname": "vagabond.ma_phieu_sx.dat_ten_lo",
	},
	# Hoa don mua DICH VU: gom ve mot dong, so lay tu DAU hoa don dien tu.
	#
	# Dat o before_validate chu khong o validate: ERPNext tinh lai tong tien
	# SAU buoc nay, dat o validate thi con so khong an - cung ly do voi hang
	# OWNER ben Sales Invoice.
	#
	# Chan lech tong dat o before_submit: ban nhap con dang go thi cu de go,
	# ghi so moi la luc so that su vao sach.
	#
	# giu_tk_theo_phieu_nhap dat o "validate" chu khong "before_validate":
	# no phai chay SAU set_expense_account cua ERPNext de sua lai con so ham
	# do vua dien. Frappe chay phuong thuc cua lop truoc roi moi toi cac hook
	# cung ten, nen "validate" la dung nhip. Dat truoc la bi ghi de lai ngay.
	"Purchase Invoice": {
		"before_validate": [
			"vagabond.lo_het_han.mo_chot_mua_ban",
			"vagabond.mua_dich_vu.truoc_khi_luu",
			# DONG BO HAI MAN VE MOT BAN CHAT (anh Viet 26/08/2026): to sinh
			# tu hoa don dien tu ma dong hang bi de lech di - du do nut "Noi
			# phieu nhap kho" ben Desk, nut "Lay mat hang tu", hay tay go -
			# thi may dung lai dung ban goc NGAY TRONG LAN LUU va giu lien
			# ket phieu nhap. Ban v318 chi canh bao roi dan mieng "dung bam
			# nut ben Desk", anh Viet bac: va bang loi dan khong phai va he
			# thong. Dat o before_validate vi ERPNext tinh lai tong tien SAU
			# buoc nay - cung ly do voi hook ngay tren.
			"vagabond.dung_lai_hddt.dong_bo_luc_luu",
			"vagabond.do_chinh_xac_mua.truoc_khi_tinh",
			# Cau bao tieng Viet khi ngay don mua muon hon ngay hoa don. Xem
			# ghi chu cung ten o khoi Purchase Receipt phia tren.
			"vagabond.ngay_don_mua.bao_ngay_don_mua",
		],
		"validate": [
			"vagabond.he_so_chung_tu.kiem",
			"vagabond.ke_toan_mua.giu_tk_theo_phieu_nhap",
			# Ghi lai to nay dang cho ai lam gi, de man danh sach noi duoc
			# ra thay vi 3.170 to cung mot chu "Nhap". Doc dau tep
			# vagabond/buoc_hoa_don_mua.py.
			"vagabond.buoc_hoa_don_mua.dat_buoc",
			# To may dung thi tai khoan chi phi cua dong DICH VU di theo khai
			# bao cua danh muc Mon (tiep khach di 64183, chi Dung chot
			# 26/08/2026). Chi cham dong khong quan kho va chua noi phieu
			# nhap, de khong dam len luat tai khoan cho 3311 cua hang kho.
			"vagabond.dung_lai_hddt.tk_theo_mon",
			"vagabond.mua_dich_vu.gan_tai_khoan_chi_phi",
			# v526 (Codex #368 vong 5): to da noi lam hoa don den sau thi
			# khong doi nha cung cap, cong ty khi luu nhap.
			"vagabond.ho_so_bo_sung.giu_hd_da_noi",
			# v531: không cho ghi mã hồ sơ (APP...) vào ô số hoá đơn nhà cung
			# cấp. Tờ cũ đã mang số như vậy vẫn lưu được (chỉ xét khi đổi).
			"vagabond.ho_so_bo_sung.chan_so_hd_gia",
		],
		"before_submit": [
			# Codex #358 P1: dòng máy đoán Món mà người chưa chốt thì chưa ghi sổ.
			"vagabond.doi_chieu_mua.chan_ghi_so_may_doan",
			# v930: hoá đơn ghi món hàng cân theo thùng thì không ghi sổ,
			# Thu mua yêu cầu nhà cung cấp xuất lại theo kí (hang_can.py).
			"vagabond.hang_can.kiem",
			# v526: tờ đã nối làm hoá đơn đến sau của hồ sơ chi từ TK công ty
			# thì chi phí đã vào sổ qua hồ sơ, không ghi sổ lần hai.
			"vagabond.ho_so_bo_sung.chan_ghi_so_hd_da_chi",
			"vagabond.luong_hoa_don_goc.kiem_truoc_ghi_so",
			"vagabond.sua_ma_hoa_don.nhac_nguon",
			"vagabond.he_so_chung_tu.kiem",
			"vagabond.mua_dich_vu.gan_tai_khoan_chi_phi",
			"vagabond.doi_chieu_mua.chan_vuot_luong_da_nhan",
			"vagabond.mua_dich_vu.chan_lech_tong",
		],
		# BANG GIA NHAP DUOI THEO GIA THAT (anh Viet duyet 31/08/2026).
		#
		# Truoc ban nay bang gia dong bang o gia lan mua dau: thiet lap kho
		# dat "chi ghi khi thieu, khong cap nhat lai". Don mua keo gia tu bang
		# gia xuong, phieu nhap ke thua tu don mua, nen ca day chuyen chay
		# bang mot con so khong ai soat. Ca that: mon NVLT00116 trai cherry,
		# bang gia 420.000 mot Kg dat 30/07, hoa don thuc 19/08 la 480.000.
		#
		# Chi nghe HOA DON luc ghi so, va chi nhan dong co don vi sach. Doc
		# dau tep bang_gia_nhap.py de biet vi sao khong bat thang o cua
		# ERPNext.
		"on_submit": [
			"vagabond.bang_gia_nhap.cap_nhat_tu_hoa_don",
			# v1202: hàng đặt lúc chưa có hoá đơn, nay có tên thật thì nhớ nhãn hiệu theo tên đó.
			"vagabond.dac_diem_hang.chep_tu_phieu_nhap",
			# v551: tờ nối làm hoá đơn đến sau của hồ sơ đã chi trả trước NCC
			# thì máy tự phân bổ phiếu chi trả trước vào tờ ngay lúc ghi sổ.
			"vagabond.tra_truoc_ncc.khi_ghi_so_hd",
		],
	},
	# De nghi chi noi bo: dien ho tai khoan hach toan va tai khoan nhan tien,
	# chan thang phan loai tai san co dinh. Luat nam o de_nghi_chi.py.
	# Thu gui nha cung cap tu don mua hang. CHI dong vao thu co chung tu goc
	# dung la Don mua hang va dang gui DI; moi thu khac di qua khong sut me
	# gi. Doc dau tep gac_thu_ncc.py truoc khi sua: ngay 16/08/2026 mot hook
	# dat tren "*" da lam ca tiem khong gui duoc thu nao suot bon ngay.
	"Communication": {
		"before_insert": [
			"vagabond.gac_thu_ncc.chan_thu_don_hong",
			# Banner cho thu don mua, bao gia gui bang nut Email. Chi dung toi
			# cac loai khai trong thu_banner.THEO_CHUNG_TU, loi thi thu van di.
			"vagabond.thu_banner.gan_thu_desk",
		],
	},
	"Vagabond De Nghi Chi": {
		"before_validate": "vagabond.de_nghi_chi.truoc_khi_luu",
	},
	# Phieu chi hoan tien khach: chua dinh kem uy nhiem chi thi khong ghi so
	# duoc. Chan o backend chu khong chi nhac tren man - day la chung tu goc
	# de giai trinh, nhac tren man thi bo qua duoc.
	"Payment Entry": {
		# Phai dien TRUOC controller validate cua ERPNext. Neu dat trong
		# validate thi core chay truoc doc_event va nem loi hai o tham chieu,
		# hook cua minh khong bao gio toi luot. Issue #252, bench run #95.
		"before_validate": [
			"vagabond.tham_chieu_tien.dien_khi_trong",
			# O dinh UNC khach gui tren Desk gop vao o danh sach UNC (anh Viet
			# 29/09/2026, #380). Doc thu_tien.gop_unc_desk.
			"vagabond.thu_tien.gop_unc_desk",
		],
		"before_save": "vagabond.coc_app.chan_sua_lich_su",
		"before_update_after_submit": "vagabond.coc_app.chan_sua_lich_su",
		# Ten goi dung theo tai khoan tien: 111 la Phieu thu/Phieu chi, 112
		# la Giay bao Co / Uy nhiem chi (chi Dung chot 16/08/2026).
		"validate": [
			"vagabond.chung_tu_tien.dat_ten",
			# Phieu nay thuoc viec gi: thu tien khach, tra nha cung cap,
			# tra truoc, hoan ung nhan vien, hoan tien khach hay chuyen noi
			# bo. Sau nghiep vu do lau nay do chung mot man ma khong co o
			# nao noi ra (anh Viet 05/09/2026). Doc dau tep
			# vagabond/nghiep_vu_tien.py.
			"vagabond.nghiep_vu_tien.dat_nghiep_vu",
			# v576 (Codex #443): o nhom chia giao dich chi may ghi. Doc
			# thu_tien.chan_ghi_tay_nhom.
			"vagabond.thu_tien.chan_ghi_tay_nhom",
			# v577 (Codex #444 vong 3): phieu thu nhap hong da GO khi huy phieu
			# doi no (khoa GO:THU:) khong ghi so duoc, khong doi khoa lai duoc.
			# Doc thu_tien.chan_nhap_da_go.
			"vagabond.thu_tien.chan_nhap_da_go",
			# v1292: giu dau phieu thu phan khach tra ngay luc ghi so hoa don.
			"vagabond.thu_tien.giu_dau_ghi_so",
		],
		"before_submit": [
			# Chung tu qua NGAN HANG phai co Uy nhiem chi dinh kem. Chi Dung
			# KHONG cong nhan dong sao ke SePay thay cho tep nay.
			"vagabond.chung_tu_tien.chan_thieu_dinh_kem",
			# Phieu thu tien khach chuyen khoan co gan hoa don: phai co tep
			# trong o UNC khach gui, Desk hay app cung vay (anh Viet 29/09/2026,
			# Codex #382 vong 3). Doc thu_tien.chan_thieu_unc_khach.
			"vagabond.thu_tien.chan_thieu_unc_khach",
			"vagabond.hoan_tien.chan_thieu_uy_nhiem_chi",
			# Phieu chi tra truoc: duyet chi va ghi so la HAI viec. Chan ghi
			# so khi chua qua chu ky giam doc, chua dinh dung to uy nhiem
			# chi, hoac tien chua thuc su roi khoi tai khoan. Doc dau tep
			# vagabond/duyet_chi.py.
			"vagabond.duyet_chi.chan_ghi_so_som",
			# Phieu thu tien dat banh o phai co CA o quay thu lan o phieu
			# dat. Thieu mot trong hai thi khoan tien do khong vao duoc ca
			# nao ca, va chot ca thieu dung so tien do ma khong ai biet vi
			# sao. Chan o may chu chu khong tin o chi doc tren giao dien:
			# o chi doc chan duoc nguoi go, khong chan duoc duong tao bang
			# ma. Codex bat o PR #197.
			"vagabond.dat_banh.chan_phieu_dat_banh",
		],
		"on_submit": [
			"vagabond.hoan_tien.khi_ghi_so_phieu_chi",
			# v577 (Codex #444 vong 4): phieu thu vao so tren Desk hay app deu
			# xep thu bao "da nhan thanh toan" khi phieu doi no sach so. Doc
			# thu_tien.gui_thu_khi_ghi_so.
			"vagabond.thu_tien.gui_thu_khi_ghi_so",
		],
	},
	# Phieu dat banh o cua khach (anh Viet chot 05/09/2026, issue #195).
	#
	# Codex bat o PR #197: khong co muc nay thi cot "Giu cho" tren bang kiem
	# banh khong bao gio duoc do. Lap mot phieu dat hop le xong, bang van
	# hien du so ban duoc, va cung mot cai banh ban duoc hai lan cho hai
	# khach. Loi im lang tuyet doi: khong cau bao nao keu, chi lo ra khi co
	# khach den lay banh ma het.
	#
	# Bat DU CA SAU cua vi phieu dat co the doi so hoac doi ngay nhan o bat
	# ky cua nao. Ham tu do lai ca ngay cu lan ngay moi, va tu nuot loi de
	# khong chan sales luu phieu cua khach.
	"POS Invoice": {"validate": "vagabond.he_so_chung_tu.kiem",
		"before_submit": "vagabond.he_so_chung_tu.kiem"},
	"Delivery Note": {"before_validate": "vagabond.lo_het_han.mo_chot_mua_ban",
		"validate": "vagabond.he_so_chung_tu.kiem",
		"before_submit": "vagabond.he_so_chung_tu.kiem"},
	"Sales Order": {
		"validate": "vagabond.he_so_chung_tu.kiem",
		"before_submit": "vagabond.he_so_chung_tu.kiem",
		"on_update": "vagabond.kiem_banh.khi_doi_phieu_dat",
		"on_submit": "vagabond.kiem_banh.khi_doi_phieu_dat",
		"on_update_after_submit": "vagabond.kiem_banh.khi_doi_phieu_dat",
		"on_cancel": "vagabond.kiem_banh.khi_doi_phieu_dat",
		"on_trash": "vagabond.kiem_banh.khi_doi_phieu_dat",
	},
	"Sales Invoice": {
		# Hang OWNER: tu ap giam 100%, bat co don noi bo. Dat o
		# before_validate vi ERPNext tinh lai tong tien SAU buoc nay; dat o
		# validate thi con so khong an. Va dat o hook chu khong o tung ham
		# cua POS, vi co it nhat nam duong tao hoac sua mot hoa don.
		# Hai viec, chay theo thu tu: don o email sai truoc (de chung tu con
		# luu duoc), roi moi ap giam gia noi bo.
		"before_validate": [
			"vagabond.lo_het_han.mo_chot_mua_ban",
			"vagabond.email_sach.don",
			"vagabond.combo_mon.truoc_khi_luu",
			"vagabond.noi_bo.truoc_khi_luu",
			# Nguoi ban: dien tai khoan dang dang nhap luc TAO to hoa don.
			# May dong bo ve thi de trong chu khong dien bua, xem dau tep
			# vagabond/nguoi_ban.py.
			"vagabond.nguoi_ban.truoc_khi_luu",
			# v638 người giới thiệu: tờ sửa lại mang người của tờ gốc, tờ đơn
			# web lấy từ bản ghi Don Web; thu ngân đổi ô thì máy trả giá trị
			# cũ. Xem dau tep vagabond/gioi_thieu.py.
			"vagabond.gioi_thieu.truoc_khi_luu",
			# v1183: đơn Hàng tặng bỏ mọi khoản giảm và lấy giá bảng giá TRƯỚC khi ERPNext cộng tổng. Đặt ở
			# validate thì lần lưu đầu tổng vẫn là số đã giảm, lần sau mới đủ, dấu vân lệch.
			"vagabond.hang_tang.truoc_khi_cong_tong",
		],
		"before_save": ["vagabond.ban_hang.chan_trung_ma_pancake", "vagabond.bao_ve_hddt.chan_huy_mem"],
		# Chan sai NGAY LUC LUU: thieu nguon don, thieu phuong thuc thanh
		# toan, hay phuong thuc khong dung duoc cho nguon do (anh Viet
		# 13/08/2026). Nhip dong bo Pancake duoc mien - xem ghi chu trong
		# vagabond.ban_hang.kiem_truoc_khi_luu.
		# Hai viec o validate, chay theo thu tu:
		#   1. Luat ban hang cu: nguon don, phuong thuc thanh toan.
		#   2. Hang rao qua tang VIP: to co gan phieu qua thi phieu phai co
		#      that, dot phai Dang chay, dung khach, chua tang lan nao, va moi
		#      dong hang phai nam trong danh sach qua da duyet.
		#
		# Dat o validate chu khong o before_submit vi anh Viet yeu cau "vang
		# loi chan cung khong cho xuat" - chan ngay luc luu thi nhan vien biet
		# sai trong luc con dang go.
		#   3. Hang tang khong thu tien: bat khai loai tang va ly do tang,
		#      xoa moi khoan giam de giu nguyen gia va thue, va dat trang thai
		#      duyet. Sua ruot don sau khi da duyet thi don tu roi ve Cho
		#      duyet - xem dau van don trong vagabond/hang_tang.py.
		#   4. Mot don tra bang NHIEU phuong thuc (anh Viet 01/09/2026): o
		#      `vgb_pt_thanh_toan` luon mang dong LON NHAT cua bang con.
		#      Dat CUOI cung trong day validate, sau `kiem_truoc_khi_luu`:
		#      dat truoc thi luat cu doc o phuong thuc luc no con la gia tri
		#      nguoi go, roi bang con doi no ngay sau, thanh ra to di vao so
		#      mang mot phuong thuc chua qua phep kiem nao.
		"before_cancel": "vagabond.bao_ve_hddt.chan_huy",
		"before_update_after_submit": "vagabond.bao_ve_hddt.chan_huy_mem",
		"validate": [
			"vagabond.he_so_chung_tu.kiem",
			"vagabond.ban_hang.kiem_truoc_khi_luu",
			"vagabond.qua_tang_hoa_don.truoc_khi_luu",
			# v607 Codex #493 vòng 3: đơn đã tách số dư trả trước mà người
			# dùng chọn phương thức khác cho cả đơn thì bỏ bảng dòng tách
			# TRƯỚC hang_tang và dat_pt_chinh, không thì dat_pt_chinh dựng lại
			# phép tách cũ (và Hàng tặng vấp chặn dòng tay).
			"vagabond.tra_truoc_khach.bo_dong_tach_khi_doi_pt",
			# v607 Codex #493 vòng 7: đơn tách số dư mà tổng đơn đổi (sửa món,
			# giảm giá) thì giữ phần trừ số dư, phần còn lại theo tổng mới.
			"vagabond.tra_truoc_khach.khop_dong_tach_theo_tong",
			"vagabond.hang_tang.truoc_khi_luu",
			"vagabond.thanh_toan_nhieu.dat_pt_chinh",
			# v607: đơn trả bằng số dư trả trước phải gắn khách thật và đủ số
			# dư. Sau dat_pt_chinh vì cần phương thức chính đã chốt.
			"vagabond.tra_truoc_khach.kiem_khi_luu",
		],
		# Chan ban lo han muc mua vu (anh Viet chot 18/08/2026: "tuyet doi
		# khong cho phep ban lo").
		#
		# Dat o before_submit chu khong o validate: bill con nhap la sales
		# dang go, chan giua luc go la lam ho ket khong luu duoc gi. Ghi so
		# moi la luc so that su vao sach.
		# Hai viec o before_submit:
		#   1. KHONG co buoc nao doc so Kiem banh o day (QT-35, 23/12/2026):
		#      so bep lam chi de tham chieu, khong chan ghi so hay xuat hoa don.
		#   2. Noi ghi chu "(Hang tang khong thu tien)" vao dien giai tung
		#      dong cua hoa don qua, va kiem tai khoan chi phi bieu tang da
		#      khai chua TRUOC khi to vao so.
		#   3. Don hang tang chua duoc Giam doc duyet thi KHONG cho ghi so.
		#      Day la cua chan that cua luong duyet; giau nut tren man hinh
		#      khong phai la chan.
		#   4. Cac dong thanh toan phai cong du tong don. Cho qua mot to
		#      lech thi dung cai sai cu quay lai, ma lan nay con kho thay
		#      hon vi nhin vao tuong da tach roi.
		"before_submit": [
			"vagabond.he_so_chung_tu.kiem",
			"vagabond.qua_tang_hoa_don.truoc_khi_ghi_so",
			"vagabond.hang_tang.truoc_khi_ghi_so",
			"vagabond.thanh_toan_nhieu.kiem_truoc_ghi_so",
			# v607: cấn phần trả bằng số dư vào phiếu nạp của khách, cũ trước.
			"vagabond.tra_truoc_khach.can_tru_khi_ghi_so",
			"vagabond.hang_tang_so_cai.truoc_khi_ghi_so",
			# v1401: để lại điều còn thiếu của tờ xuất theo đường không chặn. Sau mọi phép kiểm.
			"vagabond.xuat_khong_chan.ghi_dau",
			# v1266: khách trả qua Grab, thẻ... thì ghi Nợ đối tác. CUỐI cùng: cần dư nợ sau cấn ứng trước.
			"vagabond.hach_toan_ban.dat_phai_thu",
		],
		# Tich diem cho khach theo hang. Dat o on_submit chu khong o
		# before_submit: chi cong diem khi hoa don da that su vao so.
		"on_submit": [
			"vagabond.khach_hang.cong_diem_hoa_don",
			# Hoa don qua: dong dau Da tang len phieu (chong nhan hai lan) va
			# gat cong no sang chi phi bieu tang de khach tra 0 dong.
			"vagabond.qua_tang_hoa_don.sau_khi_ghi_so",
			# Don tra bang Hang tang: gat cong no sang chi phi bieu tang de
			# khach tra 0 dong, con hoa don van giu nguyen gia va thue.
			"vagabond.hang_tang.sau_khi_ghi_so",
			# To co BANG DONG THANH TOAN thi sinh chung tu thu tien cho phan
			# da thu that, de du no so cai dung ngay tu dau. Dat CUOI cung
			# trong day on_submit: hai ham tren co the gat cong no sang chi
			# phi bieu tang, chay truoc chung la ghi thu mot khoan roi bi
			# gat di ngay sau. Xem dau tep vagabond/thu_tien.py.
			# v638 hoa hồng giới thiệu: tính khi hoá đơn đã vào sổ, tờ trả hàng
			# đưa hoa hồng tờ gốc về 0. Không chạm tiền, sổ cái hay công nợ,
			# nuốt mọi lỗi; đứng trước dòng thanh_toan_nhieu để dòng đó vẫn cuối.
			"vagabond.gioi_thieu.khi_ghi_so",
			"vagabond.thanh_toan_nhieu.sau_khi_ghi_so",
		],
		# Huy hoa don kenh khac thi tra so lai cho bang kiem banh. Truoc day
		# co ca after_delete o day, nay bo di: khong ai xoa duoc hoa don nua
		# nen no la ma chet, de lai chi lam nguoi doc tuong con duong xoa.
		"on_cancel": [
			"vagabond.kiem_banh.khi_doi_hoa_don",
			# Huy hoa don thi rut lai dung so diem da cong cho hoa don do.
			"vagabond.khach_hang.hoan_diem_hoa_don",
			# ... va tra lai dung so diem khach DA TIEU tren hoa don do.
			#
			# Hai viec nguoc chieu nhau nen phai la hai ham: mot cai rut ve
			# diem quan da tang, mot cai tra lai diem khach da mat. Day chi la
			# MOT trong ba duong mot don co the chet - duong huy mem vgb_huy
			# KHONG di qua day, xem chung_tu.danh_dau_huy.
			"vagabond.diem_otp.hoan_khi_huy_hoa_don",
			# Huy hoa don qua thi tra phieu ve Chua tang va HUY (khong xoa)
			# but toan gat cong no. Khong tra lai thi phieu ket vinh vien o
			# Da tang ma khach chua he nhan duoc gi.
			"vagabond.qua_tang_hoa_don.khi_huy",
			# Huy don hang tang thi HUY (khong xoa) but toan gat cong no.
			"vagabond.hang_tang.khi_huy",
			# v638: huỷ hoá đơn thì hoa hồng giới thiệu về 0; huỷ tờ trả hàng
			# thì tính lại hoa hồng tờ gốc.
			"vagabond.gioi_thieu.khi_huy",
		],
	},
	# v638: % hoa hồng giới thiệu trong Cài đặt phải từ 0 tới 100.
	"Vagabond Settings": {"validate": "vagabond.gioi_thieu.kiem_cai_dat"},
}

# app.thevagabondpatisserie.com va order.thevagabondpatisserie.com tro chung
# mot site nen mac dinh dung chung mot anh xem truoc. Hook nay doi bo the og
# rieng cho ten mien app.*, xem vagabond/lib.py.
# MOT khai bao duy nhat cho update_website_context. Khai hai lan trong cung
# mot tep thi lan sau DE lan truoc va hook kia im lang khong chay - Python
# khong bao gi ca. Da suyt dinh dung bay nay ngay 23/08/2026.
#
# Dinh tuyen ten mien dat TRUOC: no co the chuyen huong, chay xong viec khac
# roi moi chuyen huong la phi cong.
update_website_context = [
	"vagabond.hooks._dinh_tuyen_ten_mien",
	"vagabond.lib.og_theo_ten_mien",
	# v1251: thẻ xem trước của trang đơn hàng, thanh toán gửi khách.
	"vagabond.xem_truoc_link.ngu_canh",
	# v664: thẻ Google Analytics cho các trang khách (chỉ trang chèn {{ vgb_ga_head }}).
	"vagabond.do_luong_ga.ngu_canh",
	# UI Nghệ sĩ công nghệ (PR 1): trạng thái giao diện mới của trang app /bep,
	# quyết định trước lần vẽ đầu. Chỉ đụng trang app, hỏng thì ra giao diện cũ.
	"vagabond.giao_dien.ngu_canh",
]

# Thu moi nhan vien: thay thu chao mung mac dinh cua Frappe (dan vao ban quan
# tri tren may tinh) bang thu chi huong dan mo app dien thoai.
override_doctype_class = {
	"Sales Invoice": "vagabond.hoa_don_hang_tang.HoaDonHangTang",
	# v1020: phiếu đặt giao sau hạn 8% hiện đúng phần thuế 10% trong giá.
	"Sales Order": "vagabond.tinh_thue_ban_ra.PhieuDatBan",
	# v1054: đơn mua cần hàng sau hạn 8% tính 10%. Phiếu nhập kho KHÔNG ghi đè lớp
	# (bài học 21/08/2026 bên dưới), đổi trong hook thue_don_mua.bo_thue_ra_chung_tu_mua.
	"Purchase Order": "vagabond.tinh_thue_ban_ra.DonMua",
	"User": "vagabond.nhan_su.NguoiDung",
	# 21/08/2026: DA GO hai lop PhieuNhapKho va HoaDonMua o day. Chung dinh
	# doi tac vao dong so cai cua tai khoan cho hoa don, ma ERPNext chi cho
	# dinh doi tac len tai khoan loai Receivable/Payable/Equity, nen moi
	# lan Xac nhan nhap kho deu bi chan cung va CA TIEM khong nhap duoc
	# hang. DUNG DUNG LAI. Chi tiet theo nha cung cap lay tu chung tu, xem
	# cua `vagabond.ke_toan_mua.so_chi_tiet_ncc`. Ly do day du o dau tep
	# vagabond/ke_toan_mua.py.
}


# Dung lai cac truong tu them do ma nguon khai, sau moi lan deploy. Thao tac
# lap lai duoc: khai lai lan hai khong doi gi.
# O CHON DON VI TINH: khop ca ten luu lan ten da dich.
#
# UOM la doctype co dich (translated_doctype), nen o chon san cua Frappe
# khop theo ten DA DICH. Site nay nap ban dich tieng Viet nen go "Box",
# "Nos", "Set" deu ra rong du danh muc co du ba don vi do, va nhan vien
# bam "Tao moi" thanh ra danh muc sinh trung. Xem vagabond/tim_don_vi.py.
standard_queries = {"UOM": "vagabond.tim_don_vi.tim_uom"}

# v1022: ô chọn mã hàng tìm theo từng chữ, không cần liền nhau, nhận chính tả
# quen sai (24/12/2026: gõ "pitaschio s" không ra "Pistachio sponge"). Hàm gốc
# của ERPNext vẫn chạy y nguyên, chỉ tìm thêm khi gõ nhiều chữ. Xem vagabond/tim_mon.py.
override_whitelisted_methods = {
	"erpnext.controllers.queries.item_query": "vagabond.tim_mon.tim_mon",
	"erpnext.manufacturing.doctype.bom.bom.item_query": "vagabond.tim_mon.tim_mon_bom",
}

after_migrate = ["vagabond.truong_tu_them.dung",
	"vagabond.patches.dong_bo_cau_truc.gieo_cai_dat_con_thieu", "vagabond.quy_cach_ncc.dung", "vagabond.doi_soat_thu.gieo_mac_dinh",
	"vagabond.banh_web.gieo", "vagabond.banh_web.xep_bu_anh", "vagabond.hang_can.gieo"]

# #262: nối vào chuỗi hiện có, không thay hook bảo vệ chứng từ trước đó.
for _dt_ct, _su_kien_ct, _ham_ct in (
    ("Journal Entry", "validate", "vagabond.can_tru_san.kiem_but_toan"),
    ("Purchase Invoice", "on_submit", "vagabond.can_tru_san.khi_ghi_so"),
    ("Sales Invoice", "on_submit", "vagabond.can_tru_san.khi_ghi_so"),
    ("Sales Invoice", "on_update_after_submit", "vagabond.can_tru_san.khi_ghi_so"),
    ("Purchase Invoice", "before_cancel", "vagabond.can_tru_san.chan_huy_nguon"),
    ("Sales Invoice", "before_cancel", "vagabond.can_tru_san.chan_huy_nguon"),
    ("Journal Entry", "before_cancel", "vagabond.can_tru_san.chan_huy_but_toan"),
):
    _cu_ct = doc_events.setdefault(_dt_ct, {}).get(_su_kien_ct, [])
    doc_events[_dt_ct][_su_kien_ct] = ([ _cu_ct ] if isinstance(_cu_ct, str) else list(_cu_ct)) + [_ham_ct]
scheduler_events.setdefault('hourly', []).append('vagabond.can_tru_san.xep_hang_cho')

# Quỹ tạm ứng: giữ nguồn cấp và cấn ở cửa chứng từ lõi.
for _event, _fn in (("validate", "kiem_je"), ("before_update_after_submit", "kiem_je"), ("before_cancel", "truoc_huy")):
    _old = doc_events.setdefault("Journal Entry", {}).get(_event, [])
    doc_events["Journal Entry"][_event] = ([_old] if isinstance(_old, str) else list(_old)) + ["vagabond.tam_ung_app." + _fn]
del _event, _fn, _old

# #367 don dat banh tu website. Noi vao chuoi san co, khong thay hook cu.
#  - Hoa don ban cua don web ghi so thi bao Meta su kien Purchase. Chi mot
#    cau truy van co chi muc, nuot moi loi: ghi so quan trong hon do quang cao.
#  - Nhip 5 phut tim don Pancake cho ban ghi Cho doi soat, qua 30 phut bao
#    nhom Sales qua Lark (anh Viet chon Lark 25/09/2026).
_cu_dw = doc_events.setdefault("Sales Invoice", {}).get("on_submit", [])
doc_events["Sales Invoice"]["on_submit"] = ([_cu_dw] if isinstance(_cu_dw, str) else list(_cu_dw)) + [
	"vagabond.don_web.khi_ghi_so_hoa_don",
	# v762: hoá đơn đơn chat, đơn quầy (không phải đơn web) báo Meta lượt mua thật,
	# chỉ kèm số điện thoại đã băm; hai công tắc trong Cài đặt, mặc định tắt.
	"vagabond.meta_don_that.khi_ghi_so_hoa_don",
	# v1161: nối lượt quà tặng kèm của đơn với hoá đơn. Một câu cập nhật có chỉ mục, nuốt mọi lỗi.
	"vagabond.qua_tang_don.khi_ghi_so_hoa_don",
	# v1365: lượt bán combo của đơn Sales lên từ thẻ Tạo đơn. Nuốt mọi lỗi.
	"vagabond.combo_don.khi_ghi_so_hoa_don",
]
del _cu_dw
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.don_web.doi_soat_tu_dong")
# v965: tiền chuyển khoản mang mã đơn ERP thì ghi số đã trả lên đơn (việc Pancake từng làm).
scheduler_events["cron"]["*/5 * * * *"].append("vagabond.cua_don.quet_tien")
# v1350: chép đơn và ảnh còn bên Pancake về ERP rồi ngắt; xong thì mỗi nhịp chỉ còn một câu đọc.
scheduler_events["cron"]["*/5 * * * *"].append("vagabond.chuyen_pancake.chay")
# Trang bien nhan /banh/xong/<token> va ba trang chinh sach. Noi them vao
# luat dinh tuyen cua app, KHONG thay: bo luat do mang moi man hinh cua /bep.
website_route_rules = list(website_route_rules) + [
	{"from_route": "/banh/xong/<token>", "to_route": "banh/xong"},
	# Frappe khong doc khoa defaults cua luat: trang chinh_sach tu suy khoa tu duong dan.
	{"from_route": "/chinh-sach-bao-mat", "to_route": "chinh-sach"},
	{"from_route": "/dieu-khoan", "to_route": "chinh-sach"},
	{"from_route": "/giao-hang-doi-tra", "to_route": "chinh-sach"},
	# v633: trang khách trả phiếu đề nghị thanh toán bằng thẻ OnePay (mã QR trên phiếu).
	{"from_route": "/tra-the/<ma>", "to_route": "tra-the"},
	# v1082: link ngắn của trang Thông tin thanh toán đơn hàng (link_ngan.py); /tt?m=... cũ vẫn mở.
	{"from_route": "/thanh-toan-don/<ma>", "to_route": "tt"},
	# v1085: một link cho cả đơn chat, thanh toán xong thành trang trạng thái (trang_don.py).
	{"from_route": "/don-hang/<ma>", "to_route": "tt"},
]
# v530 (Codex #373 vòng 2): bút toán bù trừ hoá đơn đến sau chỉ huỷ qua nút Gỡ
# trên hồ sơ. Huỷ thẳng trên Desk là công nợ tờ sống lại, chi phí hai lần,
# trong khi hồ sơ vẫn giữ dòng nối và nhãn hợp lệ tính thuế.
_cu_bt = doc_events.setdefault("Journal Entry", {}).get("before_cancel", [])
doc_events["Journal Entry"]["before_cancel"] = ([_cu_bt] if isinstance(_cu_bt, str) else list(_cu_bt)) + [
	"vagabond.ho_so_bo_sung.chan_huy_bu_tru"]
del _cu_bt
# v851: hoàn cọc khách vào TK cá nhân Giám đốc. Mỗi giờ phút 47 dò sao kê tiền
# ra có mã phiếu (lệch nhịp hoàn tiền phút 35, đề nghị chi phút 55).
scheduler_events.setdefault("cron", {}).setdefault("47 * * * *", []).append("vagabond.hoan_coc.quet")
# v1268: 7 giờ 15 sáng so số dư ngân hàng báo (Shinhan) với số app tính, lệch mới báo Kế toán.
scheduler_events.setdefault("cron", {}).setdefault("15 7 * * *", []).append("vagabond.so_phu.soat_hang_ngay")
# v536: mã khách kế toán (mã Fast) trên hoá đơn bán và cấp mã nối tiếp cho
# khách hoặc NCC có MST mà chưa có mã. Nối vào chuỗi sẵn có, không thay hook
# cũ. Đặt CUỐI dãy validate của Sales Invoice: ô Xuất HĐ cho đã qua các phép
# kiểm trước đó. Hàm không bao giờ chặn lưu, lỗi ghi Error Log.
for _dt_mk, _sk_mk, _ham_mk in (
	("Sales Invoice", "validate", "vagabond.ma_ke_toan.dien_ma_khach_hoa_don"),
	("Customer", "after_insert", "vagabond.ma_ke_toan.cap_ma_khi_luu"),
	("Customer", "on_update", "vagabond.ma_ke_toan.cap_ma_khi_luu"),
	("Supplier", "after_insert", "vagabond.ma_ke_toan.cap_ma_khi_luu"),
	("Supplier", "on_update", "vagabond.ma_ke_toan.cap_ma_khi_luu"),
	# v1297: đổi qua lại Hàng tặng ở Doanh số thì đơn, link thanh toán đổi theo.
	("Sales Invoice", "on_update", "vagabond.hang_tang.khi_doi_cach_tra"),
):
	_cu_mk = doc_events.setdefault(_dt_mk, {}).get(_sk_mk, [])
	doc_events[_dt_mk][_sk_mk] = ([_cu_mk] if isinstance(_cu_mk, str) else list(_cu_mk)) + [_ham_mk]
del _dt_mk, _sk_mk, _ham_mk, _cu_mk

# v542: hạch toán kho theo sơ đồ Khải (anh Việt chốt 30/09/2026), từ 01/10.
#  - Hoá đơn bán trừ kho điểm bán, giá vốn 632. Thiếu hàng thì ghi sổ không
#    trừ kho và đánh dấu "Chưa trừ kho", không bao giờ chặn bán. Chạy TRƯỚC
#    hang_tang_so_cai để đơn vừa đổi sang Hàng tặng trả về luồng tặng.
#  - Phiếu Sản xuất: dòng nguyên liệu 621, dòng thành phẩm 154, trung tâm chi
#    phí theo bếp. Đặt ở validate, chạy sau validate của lõi.
_ds_bs = doc_events["Sales Invoice"]["before_submit"]
_ds_bs = [_ds_bs] if isinstance(_ds_bs, str) else list(_ds_bs)
_ds_bs.insert(_ds_bs.index("vagabond.hang_tang_so_cai.truoc_khi_ghi_so"), "vagabond.hach_toan_kho.ban_truoc_ghi_so")
doc_events["Sales Invoice"]["before_submit"] = _ds_bs
_ds_se = doc_events["Stock Entry"]["validate"]
doc_events["Stock Entry"]["validate"] = ([_ds_se] if isinstance(_ds_se, str) else list(_ds_se)) + [
	"vagabond.hach_toan_kho.sx_gan_tai_khoan"]
del _ds_bs, _ds_se

# v550: trừ kho từng món và trừ bù khi hàng về (anh Việt chốt 01/10/2026).
# Nối vào chuỗi sẵn có, không thay hook cũ. Xem đầu tệp vagabond/tru_kho_bu.py.
#  - Hoá đơn bán ghi sổ thiếu hàng: trừ ngay những món đang có (CUỐI dãy
#    on_submit, sau khi lõi đã ghi sổ cái). Không bao giờ chặn ghi sổ.
#  - Huỷ hoá đơn: huỷ theo phiếu bù. Huỷ tay phiếu bù: hoá đơn về Chưa trừ kho.
#  - Phiếu nhập vào kho điểm bán: xếp việc trừ bù sau khi phiếu commit.
for _dt_tb, _sk_tb, _ham_tb in (
	("Sales Invoice", "on_submit", "vagabond.tru_kho_bu.khi_ghi_so_hd"),
	("Sales Invoice", "on_cancel", "vagabond.tru_kho_bu.khi_huy_hd"),
	("Stock Entry", "on_cancel", "vagabond.tru_kho_bu.khi_huy_phieu"),
	("Stock Entry", "on_submit", "vagabond.tru_kho_bu.khi_nhap_kho"),
	("Stock Reconciliation", "on_submit", "vagabond.tru_kho_bu.khi_nhap_kho"),
	("Purchase Receipt", "on_submit", "vagabond.tru_kho_bu.khi_nhap_kho"),
):
	_cu_tb = doc_events.setdefault(_dt_tb, {}).get(_sk_tb, [])
	doc_events[_dt_tb][_sk_tb] = ([_cu_tb] if isinstance(_cu_tb, str) else list(_cu_tb)) + [_ham_tb]
del _dt_tb, _sk_tb, _ham_tb, _cu_tb

# v573 (Codex #438): ô Ngày bán tại quầy chỉ máy được ghi, Desk/API gửi vào bị bỏ.
# Chèn TRƯỚC hàm cuối (v536 chốt dien_ma_khach_hoa_don phải đứng cuối chuỗi).
_cu_nb = doc_events.setdefault("Sales Invoice", {}).get("validate", [])
_cu_nb = [_cu_nb] if isinstance(_cu_nb, str) else list(_cu_nb)
_cu_nb.insert(max(len(_cu_nb) - 1, 0), "vagabond.ngay_ban.chan_ghi_tay")
doc_events["Sales Invoice"]["validate"] = _cu_nb
del _cu_nb
# v1233: hai lượt nặng mỗi giờ (tru_kho_bu, doi_soat_vendor) đi hàng long. Site chỉ có hai máy chạy việc nền, để ở hàng
# default thì chúng chiếm luôn máy còn lại đầu mỗi giờ, tin báo tiền phải chờ tới 85 giây (30/12/2026 10:00).
scheduler_events.setdefault("hourly_long", []).append("vagabond.tru_kho_bu.quet_moi_gio")
scheduler_events.setdefault("hourly", []).append("vagabond.don_web.doi_soat_uu_dai_hoa_don")

# v562 (#410): bắn tin Zalo. Mỗi giờ gửi bản gộp tin hoãn trong giờ im.
scheduler_events.setdefault("hourly", []).append("vagabond.kenh_zalo.xa_gio_im")
# Codex #425: gửi bù tin Zalo còn Chờ gửi (hàng đợi hỏng lúc xếp).
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.kenh_zalo.quet_cho_gui")
# v817: gửi tin gom tới giờ (việc kho 06:00, kế toán 09:00, nhật ký kho 22:00, bản tin tối 23:50).
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.kenh_zalo.xa_tin_gom")
# v1005: đếm tin bot Zalo đã gửi trong tháng, gần chạm hạn mức thì báo giám đốc trước.
scheduler_events.setdefault("cron", {}).setdefault("5 8,17 * * *", []).append("vagabond.han_muc_bot.kiem")
# v606: báo cáo cuối ngày cho chủ vào nhóm Zalo đã tích tin "Báo cáo cuối ngày".
scheduler_events.setdefault("cron", {}).setdefault("30 23 * * *", []).append("vagabond.bao_cao_chu.gui_cuoi_ngay")
# v585: bản tin phát hành (cùng nguồn [ĐÃ DEPLOY] với Telegram) vào nhóm Zalo.
scheduler_events.setdefault("cron", {}).setdefault("*/15 * * * *", []).append("vagabond.zalo_phat_hanh.quet")
# v645: thứ Hai 09:07 báo cáo ưu đãi Zalo cho nhóm Marketing.
scheduler_events.setdefault("cron", {}).setdefault("7 9 * * 1", []).append("vagabond.zalo_kich_ban.bao_cao_tuan")

# v577 (Codex #444 vong 7): luoi an toan cho thu bao nhan tien khi viec nen
# xep sau commit bi mat (Redis loi). Doc cong_no.quet_thu_bao_bo_lo.
scheduler_events.setdefault("hourly", []).append("vagabond.cong_no.quet_thu_bao_bo_lo")

# v579 (#420 doi soat vendor): thu tu ten mien vendor thi xep viec doc dinh
# kem sau commit; luoi quet moi gio doc lai 2 ngay (trung ma bam thi bo qua).
# Noi vao chuoi san co cua Communication (gac_thu_ncc), KHONG dat tren "*".
_cu_ds = doc_events.setdefault("Communication", {}).get("after_insert", [])
doc_events["Communication"]["after_insert"] = ([_cu_ds] if isinstance(_cu_ds, str) else list(_cu_ds)) + [
    "vagabond.doi_soat_vendor.khi_co_thu"]
del _cu_ds
scheduler_events.setdefault("hourly_long", []).append("vagabond.doi_soat_vendor.quet_moi_gio")
# Codex #460: đơn web đã huỷ mà còn giữ lượt ưu đãi hoặc mã dùng một lần thì trả lại.
scheduler_events.setdefault("cron", {}).setdefault("*/15 * * * *", []).append("vagabond.don_hang.tra_uu_dai_don_huy")
# v1117: đơn chat đã huỷ hoặc quá ngày nhận mà chưa trả tiền, còn giữ điểm khách dùng trên link thì trả lại.
scheduler_events["cron"]["*/15 * * * *"].append("vagabond.diem_don.quet_tra_diem")
# v1218: quà trên mã QR, bù đơn còn sót, hết hạn, thu hồi, đối chiếu giá vốn. Chưa chương trình nào bật thì gần như không làm gì.
scheduler_events["cron"]["*/15 * * * *"].append("vagabond.qua_qr.quet")
# v1219: Hộ chiếu bánh, thưởng khách vừa đủ dấu. Chưa chương trình nào bật thì không làm gì.
scheduler_events["cron"]["*/15 * * * *"].append("vagabond.ho_chieu.quet")

# Bộ sao kê chỉ được ghi qua cửa có khóa và kiểm quyền, không từ payload Desk.
for _dt_bo_sk in ("Vagabond Ho So TT", "Vagabond De Nghi Chi", "Vagabond Hoan Tien", "Vagabond Cong No", "Journal Entry",
        "Vagabond Hoan Coc"):
    _cu_bo_sk = doc_events.setdefault(_dt_bo_sk, {}).get("before_validate", [])
    doc_events[_dt_bo_sk]["before_validate"] = ([_cu_bo_sk] if isinstance(_cu_bo_sk, str) else list(_cu_bo_sk)) + ["vagabond.bo_sao_ke_db.bao_ve"]

for _su_kien_bo_sk in ("before_update_after_submit", "before_submit"):
    _cu_bo_sk = doc_events.setdefault("Bank Transaction", {}).get(_su_kien_bo_sk, [])
    doc_events["Bank Transaction"][_su_kien_bo_sk] = ([_cu_bo_sk] if isinstance(_cu_bo_sk, str) else list(_cu_bo_sk)) + ["vagabond.bo_sao_ke_db.bao_ve_bt"]

_cu_bo_sk = doc_events.setdefault("Payment Entry", {}).get("on_submit", [])
doc_events["Payment Entry"]["on_submit"] = ([_cu_bo_sk] if isinstance(_cu_bo_sk, str) else list(_cu_bo_sk)) + ["vagabond.bo_sao_ke_luong.noi_hoan_tien"]

_cu_bo_sk = doc_events.setdefault("Payment Entry", {}).get("before_validate", [])
doc_events["Payment Entry"]["before_validate"] = ([_cu_bo_sk] if isinstance(_cu_bo_sk, str) else list(_cu_bo_sk)) + ["vagabond.bo_sao_ke_luong.nguon_hoan_tien"]

# v729 (Codex #670 vòng 3): huỷ phiếu nạp lập từ sao kê thì trừ lại phiếu thanh toán hợp đồng.
_cu_huy_pe = doc_events.setdefault("Payment Entry", {}).get("on_cancel", [])
doc_events["Payment Entry"]["on_cancel"] = ([_cu_huy_pe] if isinstance(_cu_huy_pe, str) else list(_cu_huy_pe)) + ["vagabond.sao_ke_duyet.khi_huy_phieu_nap"]
# v1019: ghi sổ phiếu nạp gắn phiếu thanh toán hợp đồng (sao kê, đơn event) thì cộng tiền vào phiếu đó.
_cu_ghi_pe = doc_events["Payment Entry"].get("on_submit", [])
doc_events["Payment Entry"]["on_submit"] = ([_cu_ghi_pe] if isinstance(_cu_ghi_pe, str) else list(_cu_ghi_pe)) + ["vagabond.sao_ke_duyet.khi_ghi_so_phieu_nap"]

# Frappe khóa phiếu trước validate, nên phải xin khóa BT ở biên Document.
extend_doctype_class = {dt: ["vagabond.bo_sao_ke_document.KhoaBoSaoKe"] for dt in (
    "Vagabond Ho So TT", "Vagabond De Nghi Chi", "Vagabond Hoan Tien", "Vagabond Cong No", "Vagabond Hoan Coc")}

_cu_chu_bt = doc_events.setdefault("Bank Transaction", {}).get("before_validate", [])
doc_events["Bank Transaction"]["before_validate"] = ([_cu_chu_bt] if isinstance(_cu_chu_bt, str) else list(_cu_chu_bt)) + ["vagabond.bo_sao_ke_db.bao_ve_chu_bt"]
extend_doctype_class['Payment Entry'] = ['vagabond.bo_sao_ke_document.KhoaBoHoanTien', 'vagabond.bo_sao_ke_document.KhoaBoThu']
doc_events['Payment Entry']['before_validate'].append('vagabond.bo_sao_ke_thu.bao_ve')
doc_events['Payment Entry']['on_submit'].append('vagabond.bo_sao_ke_thu.khi_ghi_so')

# v1198: phiếu Đếm hôm nay ghi hàng thiếu vào 1381, hàng thừa vào 3381.
extend_doctype_class["Stock Reconciliation"] = ["vagabond.hach_toan_kiem_ke.ThieuThua"]
extend_doctype_class["Journal Entry"] = ["vagabond.bo_sao_ke_document.KhoaBoCapQuy"]

_old_cap_cancel = doc_events.setdefault("Journal Entry", {}).get("on_cancel", [])
doc_events["Journal Entry"]["on_cancel"] = ([_old_cap_cancel] if isinstance(_old_cap_cancel, str) else list(_old_cap_cancel)) + ["vagabond.bo_sao_ke_cap.sau_huy"]

# #470: chỉ thêm route thử song song, chưa tráo /banh công khai.
website_route_rules = list(website_route_rules) + [
    {"from_route": "/web_moi/banh/xong/<token>", "to_route": "web_moi/xong"},
    {"from_route": "/web_moi/banh/xong", "to_route": "web_moi/xong"},
] + [{"from_route": "/web_moi/" + duong, "to_route": "web_moi/chinh-sach"}
     for duong in ("chinh-sach-bao-mat", "dieu-khoan", "giao-hang-doi-tra")]

# v602: đêm 17/10/2026 chuỗi ghi sổ kẹt từ 23:03, lớp kêu đầu tiên là thư 23:56.
# Báo Zalo (chủ đề Hoá đơn) 20 và 45 phút sau giờ chuỗi (mặc định 23:20, 23:45)
# khi còn đơn hôm nay chưa ghi sổ, và 07:30 sáng hôm sau cho đơn của hôm qua.
# Cron 5 phút cả ngày (giờ chuỗi khai được ngoài giờ 23), hàm tự chọn mốc
# theo giờ chuỗi đã khai và chỉ đọc một ô cài đặt khi chưa tới mốc.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.ban_hang.bao_dong_ghi_so_toi")
scheduler_events.setdefault("cron", {}).setdefault("30 7 * * *", []).append("vagabond.ban_hang.bao_dong_ghi_so_sang")

# 17/10/2026: /banh phát bản Vue khi bật công tắc "Dùng trang đặt bánh bản mới"
# (Cài đặt > Web & quảng cáo). Tắt là về Web Page "banh" cũ, không cần deploy.
# v930 (anh Việt 21/12/2026): trang theo dõi giao hàng cho khách,
# delivery.thevagabondpatisserie.com/<mã> và đường dự phòng /theo-doi/<mã>, đặt TRƯỚC
# bộ dựng trang đặt bánh. Xem vagabond/theo_doi_giao.py.
# v944 (anh Việt 22/12/2026): trang Biến động nhân sự cho Phòng Nhân sự, hr.thevagabondpatisserie.com.
# v977 (anh Việt 22/12/2026): trang đối chiếu công nợ cho nhà cung cấp, supplier.thevagabondpatisserie.com.
# v1271 (anh Việt 31/12/2026): /manifest.json mang logo theo dịp cho app nhân viên, xem vagabond/logo_dip.py.
page_renderer = ["vagabond.theo_doi_giao.TrangTheoDoi", "vagabond.trang_doi_tac_ns.TrangDoiTacNS", "vagabond.cong_ncc.TrangCongNCC", "vagabond.trang_nha_in.TrangNhaIn", "vagabond.logo_dip.TrangManifest", "vagabond.trang_banh_vue.TrangBanhVue"]

# v605 (anh Việt 18/10/2026): tên miền chính thevagabondpatisserie.com phát
# trang đặt bánh, order. và www. chuyển 301 về đó. Chạy ở before_request để
# không bị bộ đệm trang nuốt mất; chỉ chạy khi công tắc "Dùng tên miền chính"
# trong Cài đặt bật. Xem vagabond/ten_mien.py mục v605.
# v930: cùng hàm này lo tên miền delivery (chỉ phát trang theo dõi giao hàng).
# v1022: thay hai hàm tìm mã hàng của ERPNext cho ô chọn (Frappe 16.36 không áp
# override_whitelisted_methods cho search_link). Xem vagabond/tim_mon.py.
# v1340: bảng đường dẫn dựng một lần cho mỗi tiến trình. Xem vagabond/dinh_tuyen_nhanh.py.
before_request = ["vagabond.ten_mien.truoc_request", "vagabond.app_ngung.truoc_request", "vagabond.dinh_tuyen_nhanh.gan_vao_frappe", "vagabond.tim_mon.gan_vao_erpnext", "vagabond.may_quet.truoc_request"]
# v1146: Facebook quét dồn một trang khách thì trả bản đã dựng. Xem vagabond/may_quet.py.
after_request = ["vagabond.may_quet.sau_request", "vagabond.dinh_tuyen_nhanh.sau_request"]

# v1148: dòng đơn mua gộp hai phiếu xin. Chạy ngay sau lõi để số đã đặt, đã nhận của phiếu xin đủ cả hai nguồn.
for _dt_gd, _sk_gd, _ham_gd in (
	("Purchase Order", "on_submit", "vagabond.gop_dong_mua.khi_doi_don"),
	("Purchase Order", "on_cancel", "vagabond.gop_dong_mua.khi_doi_don"),
	("Purchase Order", "on_update_after_submit", "vagabond.gop_dong_mua.khi_doi_don"),
	("Purchase Receipt", "on_submit", "vagabond.gop_dong_mua.khi_doi_phieu_nhap"),
	("Purchase Receipt", "on_cancel", "vagabond.gop_dong_mua.khi_doi_phieu_nhap"),
	("Material Request", "before_cancel", "vagabond.gop_dong_mua.giu_phieu_xin"),
):
	_cu_gd = doc_events.setdefault(_dt_gd, {}).get(_sk_gd, [])
	doc_events[_dt_gd][_sk_gd] = [_ham_gd] + ([_cu_gd] if isinstance(_cu_gd, str) else list(_cu_gd))

# v609: tin Zalo cho kho, thu mua, sản xuất, đơn web (anh Việt duyệt mẫu 22/10/2026).
# Nối vào CUỐI chuỗi hook sẵn có, không đụng thứ tự các hàm cũ.
for _dt_tk, _sk_tk, _ham_tk in (
	("Material Request", "after_insert", "vagabond.tin_kho.khi_co_yeu_cau_mua"),
	("Material Request", "on_submit", "vagabond.tin_kho.khi_co_yeu_cau_mua"),
	("Purchase Order", "on_submit", "vagabond.tin_kho.khi_ghi_so_don_mua"),
	# v1420: Thu mua xác nhận đơn phần giao dư ở nút nào thì máy cũng nhập kho phần dư.
	("Purchase Order", "on_submit", "vagabond.nhan_du.khi_xac_nhan_don"),
	("Purchase Receipt", "after_insert", "vagabond.tin_kho.khi_lap_phieu_nhap"),
	("Purchase Receipt", "on_submit", "vagabond.tin_kho.khi_ghi_so_phieu_nhap"),
	# v1294: hàng về thì tự có dòng thiết bị; chỉ xếp việc nền, không chặn nhận hàng.
	("Purchase Receipt", "on_submit", "vagabond.thiet_bi_mua.khi_phieu_nhap"),
	("Purchase Receipt", "on_cancel", "vagabond.thiet_bi_mua.khi_phieu_nhap"),
	# v1308: báo ngay người đặt hàng, chỉ trong app.
	("Purchase Receipt", "on_submit", "vagabond.tin_kho.bao_nguoi_dat_da_nhap"),
	("Stock Entry", "after_insert", "vagabond.tin_kho.khi_lap_phieu_kho"),
	("Stock Entry", "on_submit", "vagabond.tin_kho.khi_ghi_so_phieu_kho"),
	# v668: phiếu chuyển từ bếp ra cửa hàng làm tồn bếp dưới Mức giữ cho đơn web: cảnh báo, không chặn.
	("Stock Entry", "validate", "vagabond.goi_y_mua.canh_bao_muc_giu"),
	("Delivery Note", "on_submit", "vagabond.tin_kho.khi_ghi_so_giao_si"),
	("Phieu Kiem Ke", "on_update", "vagabond.tin_kho.khi_doi_phieu_kiem_ke"),
	# v1172: đóng mã lần gửi lên phiếu kho, bấm lại sau khi rớt mạng không lập thêm phiếu.
	("Stock Entry", "before_insert", "vagabond.chong_gui_hai.dong_dau"),
	("Purchase Receipt", "before_insert", "vagabond.chong_gui_hai.dong_dau"),
	("Delivery Note", "before_insert", "vagabond.chong_gui_hai.dong_dau"),
):
	_cu_tk = doc_events.setdefault(_dt_tk, {}).get(_sk_tk, [])
	doc_events[_dt_tk][_sk_tk] = ([_cu_tk] if isinstance(_cu_tk, str) else list(_cu_tk)) + [_ham_tk]
del _dt_tk, _sk_tk, _ham_tk, _cu_tk

# v650: chứng từ mua không mang dòng thuế đầu ra 33311 do máy tự thêm từ mẫu thuế
# của món (thuế bị tính hai lần). Nối CUỐI chuỗi validate, sau khi ERPNext đã tự
# thêm dòng thuế. Chỉ bốn loại chứng từ mua, không đặt trên "*".
for _dt_tm in ("Purchase Order", "Purchase Receipt", "Purchase Invoice", "Supplier Quotation"):
	_cu_tm = doc_events.setdefault(_dt_tm, {}).get("validate", [])
	doc_events[_dt_tm]["validate"] = ([_cu_tm] if isinstance(_cu_tm, str) else list(_cu_tm)) + [
		"vagabond.thue_don_mua.bo_thue_ra_chung_tu_mua"]
del _dt_tm, _cu_tm
# v1054: hook trên cũng đổi thuế phiếu nhập kho theo ngày nhập, sau khi bỏ dòng thừa.
scheduler_events.setdefault("cron", {}).setdefault("25 1 * * *", []).append("vagabond.thiet_bi_mua.quet")
# v817: tin kho đầu ngày gom một tin lúc 06:00 (anh Việt chốt 14/12/2026), nên nơi phát chạy 05:40.
scheduler_events.setdefault("cron", {}).setdefault("40 5 * * *", []).append("vagabond.tin_kho.nhac_lo_sap_het_han")
# v660: đợt refill vừa qua ngày nhận đơn thì chốt số đã nhận một lần, giữ 60 ngày.
scheduler_events.setdefault("cron", {}).setdefault("20 0 * * *", []).append("vagabond.refill.chot_dot_da_qua_nen")
scheduler_events.setdefault("cron", {}).setdefault("40 5 * * *", []).append("vagabond.tin_kho.nhac_ton_duoi_muc")
scheduler_events.setdefault("cron", {}).setdefault("0 8 * * *", []).append("vagabond.tin_kho.nhac_don_mua_tre_hen")
# v930: bộ phận đã xin (Bếp, Bán hàng) biết món mình xin đã đặt mà trễ hẹn (don_mua_cho.py).
scheduler_events.setdefault("cron", {}).setdefault("0 8 * * *", []).append("vagabond.don_mua_cho.nhac_bo_phan_tre_hen")
# v1053: máy tự nối hoá đơn mua khớp hẳn với phiếu nhập (không ghi sổ), rồi báo Thu mua đúng món lệch.
scheduler_events.setdefault("cron", {}).setdefault("35 * * * *", []).append("vagabond.chon_phieu_nhap.tu_noi")
scheduler_events.setdefault("cron", {}).setdefault("50 8 * * *", []).append("vagabond.lech_phieu_giao.bao")
# v1356 (anh Việt 01/01/2027): hoá đơn về hoặc Kho ghi sổ phiếu nhập thì máy nối ngay, không chờ nhịp mỗi giờ ở trên.
# Chỉ xếp việc chạy sau khi lưu xong. Ghi sổ tờ chưa nối mà có phiếu khớp thì nhắc, không chặn.
for _dt_tn, _sk_tn, _ham_tn in (
	("Purchase Invoice", "after_insert", "vagabond.chon_phieu_nhap.khi_co_hoa_don"),
	("Purchase Receipt", "on_submit", "vagabond.chon_phieu_nhap.khi_ghi_so_phieu"),
	("Purchase Invoice", "on_submit", "vagabond.chon_phieu_nhap.nhac_chua_noi"),
):
	_cu_tn = doc_events.setdefault(_dt_tn, {}).get(_sk_tn, [])
	doc_events[_dt_tn][_sk_tn] = ([_cu_tn] if isinstance(_cu_tn, str) else list(_cu_tn)) + [_ham_tn]
del _dt_tn, _sk_tn, _ham_tn, _cu_tn
scheduler_events.setdefault("hourly", []).append("vagabond.tin_kho.nhac_chuyen_chua_nhan")
# v1420 (anh Việt chọn 02/01/2027 "Máy lo giấy tờ, Kho đếm một lần"): hàng có dấu hiệu đã về thì báo người giữ kho trong
# app; phiếu chuyển quá 48 giờ không ai báo thiếu thì máy đóng việc.
scheduler_events.setdefault("cron", {}).setdefault("10 7-20 * * *", []).append("vagabond.hang_ve.bao_can_dem")
scheduler_events.setdefault("hourly", []).append("vagabond.nhan_dieu_chuyen.tu_dong")

# v611 (anh Việt 25/10/2026): tắt thư nội bộ, thay bằng tin Zalo cho yêu cầu sản
# xuất, yêu cầu điều chuyển; thêm nhắc đặt bàn, tiền chưa gắn, điều chuyển treo.
for _dt_v611, _sk_v611, _ham_v611 in (
	("Material Request", "on_submit", "vagabond.tin_kho.khi_co_yeu_cau_sx"),
	("Material Request", "on_submit", "vagabond.tin_kho.khi_co_yeu_cau_chuyen"),
	("Material Request", "on_cancel", "vagabond.tin_kho.khi_huy_yeu_cau_sx"),
	# v964: đánh dấu Đã lên YCSX trên đơn đặt trước, huỷ hay xoá phiếu thì bỏ dấu.
	("Material Request", "after_insert", "vagabond.don_ve_erp.khi_ycsx"),
	("Material Request", "on_submit", "vagabond.don_ve_erp.khi_ycsx"),
	("Material Request", "on_cancel", "vagabond.don_ve_erp.khi_ycsx"),
	("Material Request", "on_trash", "vagabond.don_ve_erp.khi_ycsx"),
	# v1271: lúc gửi phiếu, để biết bếp làm hôm nay hay ngày mai (danh sách món phải ghi giấy).
	("Material Request", "before_submit", "vagabond.giay_nop.ghi_luc_gui"),
	# v948: Yêu cầu sản xuất tự in ra bill ở bếp.
	("Material Request", "on_submit", "vagabond.in_bep.khi_gui"),
	("Material Request", "on_cancel", "vagabond.in_bep.khi_huy"),
	# v1172: huỷ phiếu xin kho khác thì phần đó quay lại phiếu gốc.
	("Material Request", "on_cancel", "vagabond.phieu_xin.khi_huy"),
	("Stock Entry", "on_cancel", "vagabond.phieu_xin.khi_ghi_so_chuyen"),
	# v1073: bánh chụp hình, bếp làm xong thì soạn phiếu xuất dùng nháp và báo người xin.
	("Stock Entry", "on_submit", "vagabond.banh_chup_hinh.khi_san_xuat"),
	("Material Request", "on_update_after_submit", "vagabond.banh_chup_hinh.khi_sua"),
	("Material Request", "on_cancel", "vagabond.banh_chup_hinh.khi_huy"),
):
	_cu_v611 = doc_events.setdefault(_dt_v611, {}).get(_sk_v611, [])
	doc_events[_dt_v611][_sk_v611] = ([_cu_v611] if isinstance(_cu_v611, str) else list(_cu_v611)) + [_ham_v611]
del _dt_v611, _sk_v611, _ham_v611, _cu_v611
scheduler_events.setdefault("cron", {}).setdefault("*/15 * * * *", []).append("vagabond.dat_ban.nhac_sap_toi")
scheduler_events.setdefault("cron", {}).setdefault("30 20 * * *", []).append("vagabond.tin_kho.nhac_ycsx_ngay_mai")
scheduler_events.setdefault("cron", {}).setdefault("40 5 * * *", []).append("vagabond.tin_kho.nhac_ycdc_treo")
scheduler_events.setdefault("cron", {}).setdefault("0 8 * * *", []).append("vagabond.tin_ban_hang.nhac_tien_chua_gan")

scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.in_bep.kiem_ket")
scheduler_events.setdefault("cron", {}).setdefault("30 3 * * *", []).append("vagabond.in_bep.don_so")

# v613 (anh Việt 27/10/2026): tin Zalo tồn kho, sản xuất (có ảnh bảng) và từng bước duyệt
# phiếu chi APP. Phiếu chi báo ở cả on_update (app lưu bước rồi mới ghi sổ) lẫn on_submit
# (Desk bấm bước cuối đi thẳng ghi sổ); khoá tin chống báo hai lần.
for _dt_v613, _sk_v613, _ham_v613 in (
	("Payment Entry", "on_update", "vagabond.duyet_chi.bao_doi_buoc"),
	("Payment Entry", "on_submit", "vagabond.duyet_chi.bao_doi_buoc"),
):
	_cu_v613 = doc_events.setdefault(_dt_v613, {}).get(_sk_v613, [])
	doc_events[_dt_v613][_sk_v613] = ([_cu_v613] if isinstance(_cu_v613, str) else list(_cu_v613)) + [_ham_v613]
del _dt_v613, _sk_v613, _ham_v613, _cu_v613
for _gio_v613, _ham_v613 in (
	("0 23 * * *", "vagabond.tin_ton_sx.gui_ton_quay_cuoi_ngay"),
	# v817: vào tin kho đầu ngày 06:00.
	("40 5 * * *", "vagabond.tin_ton_sx.nhac_ton_am"),
	("5 8 * * 1", "vagabond.tin_ton_sx.nhac_hang_nam_im"),
	("45 20 * * *", "vagabond.tin_ton_sx.nhac_thieu_nvl_ngay_mai"),
	("0 21 * * *", "vagabond.tin_ton_sx.gui_san_luong_bep"),
	("0 8 * * *", "vagabond.tin_ton_sx.nhac_lenh_chua_xong"),
	("10 3 * * *", "vagabond.anh_bang.don_anh_cu"),
	# v619: tin tuần "Dữ liệu hao hụt" cho nhóm kế toán (anh Việt duyệt 28/10/2026).
	("0 8 * * 1", "vagabond.tin_hao_hut.gui_tuan"),
	("0 8 * * 1", "vagabond.tin_hao_hut.gui_tuan_bep"),
):
	scheduler_events.setdefault("cron", {}).setdefault(_gio_v613, []).append(_ham_v613)
del _gio_v613, _ham_v613
# v614 phân hệ Khách hàng (CRM): tính lại nhóm khách mỗi đêm 02:30, lúc site
# vắng nhất. Hai câu gom và ghi theo lô, xem vagabond/crm.py tinh_nhom_dem.
scheduler_events.setdefault("cron", {}).setdefault("30 2 * * *", []).append("vagabond.crm.tinh_nhom_dem")
# v622 phân hệ Tuyển dụng (anh Việt 30/10/2026, tuyen_dung.py): báo Zalo khi có
# hồ sơ mới, nhắc mỗi giờ hồ sơ quá 24 giờ chưa ai gọi, và 03:40 xoá thông tin
# cá nhân của hồ sơ không được nhận đã qua hạn lưu (Luật BVDLCN 2025).
doc_events.setdefault("Vagabond Ung Vien", {})["after_insert"] = "vagabond.tuyen_dung.bao_moi"
# v625 (anh Việt 31/10/2026): AI đọc CV và chấm mức phù hợp, chạy nền sau khi có hồ sơ.
doc_events["Vagabond Ung Vien"]["after_insert"] = [doc_events["Vagabond Ung Vien"]["after_insert"],
	"vagabond.tuyen_dung_ai.xep_doc"]
scheduler_events.setdefault("hourly", []).append("vagabond.tuyen_dung.nhac_qua_han")
scheduler_events.setdefault("cron", {}).setdefault("40 3 * * *", []).append("vagabond.tuyen_dung.xoa_het_han")
# v628 (anh Việt duyệt mẫu 02/11/2026): tin Zalo Tài chính cho Ban giám đốc, kế toán, và
# tin kiểm kê sáng cho bếp (tin_tai_chinh.py). Tin két lệch gọi thẳng từ ca_quay.chot_ca.
for _gio_v628, _ham_v628 in (
	# v817: vào tin kho đầu ngày 06:00 (nhóm bếp).
	("45 5 * * *", "vagabond.tin_tai_chinh.nhac_kiem_ke_sang"),
	("0 8 * * *", "vagabond.tin_tai_chinh.nhac_tien_ra"),
	("0 8 * * 1", "vagabond.tin_tai_chinh.gui_tuan"),
	("0 8 5 * *", "vagabond.tin_tai_chinh.gui_thang"),
	# v817: cùng giờ báo cáo cuối ngày, hai tin gom thành một bản tin tối lúc 23:50.
	("30 23 * * *", "vagabond.tin_tai_chinh.gui_cuoi_ngay"),
	# Quỹ tiền mặt: nhắc kế toán phiếu nộp ngân hàng quá 2 ngày chưa thấy tiền về.
	("10 8 * * *", "vagabond.quy_tien_mat.nhac_nop_chua_khop"),
):
	scheduler_events.setdefault("cron", {}).setdefault(_gio_v628, []).append(_ham_v628)
del _gio_v628, _ham_v628
# Quỹ tiền mặt (v628): mỗi giờ ghép phiếu nộp ngân hàng với giao dịch SePay vừa về.
scheduler_events.setdefault("hourly", []).append("vagabond.quy_tien_mat.lich_khop")
# v630 bánh thiết kế riêng (thiet_ke_rieng.py): mỗi 5 phút tìm tiền cọc về trên
# sao kê SePay theo mã đơn TKR, chiếm dòng sao kê và lập phiếu thu nháp trỏ
# đúng phiếu đặt. Khách hỏi trạng thái trên web cũng khớp ngay đơn của mình.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.thiet_ke_rieng.quet")
# v630 bánh sỉ (banh_si.py): trang khách /banh-si là bản Vue trong web_moi; mỗi
# 5 phút tìm tiền về cho đơn sỉ trả trước theo mã BSI (bộ máy chung với thiết
# kế riêng, ung_truoc_don.khop), khách hỏi trạng thái cũng khớp ngay đơn mình.
website_route_rules = list(website_route_rules) + [
	{"from_route": "/banh-si", "to_route": "web_moi/banh-si"},
]
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.banh_si.quet")
# v1254: vận đơn của đơn event đồng bộ hỏng thì nhịp này đưa về đúng đơn.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.event_van_don.quet")
# v890 giá sỉ ba tầng (gia_si.py): 08:00 nhắc Sales giá hợp đồng sắp hết hạn trong 15 ngày.
scheduler_events.setdefault("cron", {}).setdefault("0 8 * * *", []).append("vagabond.gia_si.nhac_het_han")
# v747 đơn chat lên thẳng ERP: khớp tiền chuyển khoản mang mã CHT (bộ máy chung ung_truoc_don.khop).
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.don_chat_erp.quet")
# v633: giao dịch thẻ OnePay chưa có kết quả sau 15 phút thì hỏi lại OnePay (QueryDR).
scheduler_events.setdefault("cron", {}).setdefault("*/15 * * * *", []).append("vagabond.onepay.quet")
# v638: khách đặt bánh trên web trả ngay. Mỗi 5 phút khớp sao kê cho đơn chọn
# chuyển khoản, làm nốt việc sau thu (ghi Pancake, báo Sales) nếu lượt trước hỏng.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.thanh_toan_web.quet")
# v684: tin Zalo xác nhận đơn web chờ giờ gửi (22h tới 6h) hay lần trước hỏng mạng.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.tin_xac_nhan_don.quet")
# v1141: đơn web đã phân công giao thì gửi người đặt tin Zalo kèm link theo dõi.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.tin_giao_web.quet")
# v638: đơn gọi món tại bàn chờ quá 10 phút không ai nhận thì chuyển Hết hạn.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.goi_mon_ban.quet_het_han")
# v1408: bàn gọi món, bàn cần trợ giúp chờ quá 3 phút chưa ai nhận thì báo lại điện thoại người trong ca.
scheduler_events.setdefault("cron", {}).setdefault("* * * * *", []).append("vagabond.bao_ban.quet")

# v641 (anh Việt duyệt 06/11/2026): đối soát qua hộp thư doisoat@ (doi_soat_thu.py).
# Đọc hộp thư mỗi 15 phút (Cài đặt tắt thì không làm gì); 08:30 nhắc một lần những việc máy không tự xử
# được: thư quá hạn, lệch tiền, tiền chưa về, giao dịch đối tác chưa có đơn. v1383 (anh Việt 01/01/2027
# "máy lo hết mấy này đi chứ em") bỏ hai lượt nhắc thư trong ngày 12:30 và 18:30.
for _gio_v641, _ham_v641 in (
	("*/15 * * * *", "vagabond.doi_soat_thu.doc_dinh_ky"),
	("30 8 * * *", "vagabond.doi_soat_thu.nhac_sang"),
):
	scheduler_events.setdefault("cron", {}).setdefault(_gio_v641, []).append(_ham_v641)
# v643 (còn tồn v605): /sitemap.xml mặc định của Frappe ghi địa chỉ nội bộ
# vagabond.s.frappe.cloud và cả trang nhân viên. Trỏ về sơ đồ của tiệm, chỉ
# trang khách trên tên miền chính (so_do_web.py).
website_route_rules = list(website_route_rules) + [
	{"from_route": "/sitemap.xml", "to_route": "vgb-sitemap.xml"},
	# v708: /robots.txt của tiệm, thêm dòng Sitemap (xem www/vgb_robots.py).
	{"from_route": "/robots.txt", "to_route": "vgb-robots.txt"},
	# v728: trang Blog (xem blog.py). Chủ đề đứng trước luật một bài.
	{"from_route": "/blog", "to_route": "vgb-blog"},
	{"from_route": "/blog/chu-de/<vgb_chu_de>", "to_route": "vgb-blog"},
	{"from_route": "/blog/<vgb_slug>", "to_route": "vgb-blog-bai"},
	# v728: /llms.txt cho trợ lý AI (xem llms_web.py). Đứng TRƯỚC luật /<khoá>.txt của IndexNow.
	{"from_route": "/llms.txt", "to_route": "vgb-llms.txt"},
	# v716: tệp khoá IndexNow /<khoá>.txt (xem www/vgb_indexnow.py). Tên không trùng khoá thì 404.
	{"from_route": "/<vgb_khoa>.txt", "to_route": "vgb-indexnow.txt"},
	# v672 (anh Việt duyệt 18/11/2026): tệp bánh nổi bật và theo mùa cho Google Merchant
	# Center, và trang từng bánh làm trang đích (google_merchant.py).
	{"from_route": "/google-merchant.xml", "to_route": "vgb-google-merchant.xml"},
	{"from_route": "/mon/<ma>", "to_route": "mon"},
]

# v644 (anh Việt duyệt 07/11/2026): nhắc Marketing bánh đã đưa lên web mà còn Chờ ảnh.
scheduler_events.setdefault("cron", {}).setdefault("41 8 * * *", []).append("vagabond.banh_web.nhac_cho_anh")

# v646 (anh Việt duyệt bản vẽ 09/11/2026): Cài đặt tự động hoá, việc máy soạn sẵn
# (viec_tu_dong.py). Mỗi 15 phút đọc giờ chạy, giờ hạn anh đặt trong Cài đặt rồi
# làm việc nào tới giờ; việc đang tắt thì bỏ qua.
scheduler_events.setdefault("cron", {}).setdefault("*/15 * * * *", []).append("vagabond.viec_tu_dong.chay")
# v653: tin Zalo "Bánh có sẵn hôm nay" kèm ảnh, khi số bán được trên bảng Kiểm bánh đổi.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.tin_banh_co_san.quet")
# v653: đọc hộp thư hoá đơn nhà cung cấp hoadon@ (chỉ đọc), đính PDF, XML vào hoá đơn mua.
# v654: mỗi 15 phút (trước là mỗi giờ), thư mới nhất trước.
scheduler_events.setdefault("cron", {}).setdefault("7,22,37,52 * * * *", []).append("vagabond.hoa_don_thu.doc_dinh_ky")
# v768: kéo XML hoá đơn mua còn thiếu từ M-Invoice, ghi ô Chữ ký CQT (kế toán 10/12/2026).
# Chạy sau nhịp đọc hộp thư (7,22,37,52) và nhịp dựng chứng từ (12,27,42,57) vài phút.
scheduler_events.setdefault("cron", {}).setdefault("4,19,34,49 * * * *", []).append("vagabond.chu_ky_cqt.quet")
# v768 (Codex #705): XML đính vào hoá đơn mua bất kỳ đường nào thì ghi lại ô Chữ ký CQT.
# Chỉ trên doctype File, hàm tự lọc đúng hoá đơn mua và tệp .xml, nuốt mọi lỗi.
_cu_tep = doc_events.setdefault("File", {}).get("after_insert", [])
doc_events["File"]["after_insert"] = ([_cu_tep] if isinstance(_cu_tep, str) else list(_cu_tep)) + ["vagabond.chu_ky_cqt.sau_dinh_tep",
	# v1056: tệp đã nằm trong chứng từ thì có tên hồ sơ theo quy ước ngay. Chỉ ghi ô tên riêng, nuốt mọi lỗi.
	"vagabond.ten_ho_so.sau_them_tep"]
del _cu_tep
# v1056: đặt tên hồ sơ cho tệp cũ và tệp gắn vào chứng từ bằng đường khác, mỗi lượt một ít.
scheduler_events.setdefault("cron", {}).setdefault("9,24,39,54 * * * *", []).append("vagabond.ten_ho_so.quet")

# v664: token Threads sống 60 ngày, hệ thống tự gia hạn (mxh.py).
scheduler_events.setdefault("cron", {}).setdefault("17 3 * * *", []).append("vagabond.mxh.gia_han_threads")

# v674 (anh Việt 18/11/2026): Bảng kê 242 và chi phí quảng cáo Meta.
#  - 07:13 mỗi sáng đọc số Meta đã tiêu hôm qua (quang_cao_meta.py, chỉ đọc).
#  - 02:47 quét sổ cái 242 dựng dòng Bảng kê cho chứng từ mới (chi_phi_242.py).
#  - Mọi bút toán có dòng gắn khoản 242 (app, Desk, Hạch toán tay): không cho
#    phân bổ vượt nguyên giá. Bút toán không gắn khoản thì hook không làm gì.
scheduler_events.setdefault("cron", {}).setdefault("13 7 * * *", []).append("vagabond.quang_cao_meta.dong_bo_tu_dong")
# v762: sáng thứ Hai 08:17 gửi nhóm Zalo Marketing tối đa 3 gợi ý quảng cáo Meta từ số 14 ngày (chỉ đọc).
scheduler_events.setdefault("cron", {}).setdefault("17 8 * * 1", []).append("vagabond.quang_cao_meta_gio.gui_goi_y_tuan")
# v805 (#760): bản tin sáng Telegram cho giám đốc 08:00, thử lại 08:20, 08:40 nếu chưa gửi được.
# Đọc số của lượt 07:13 (không gọi Meta thêm) và tiến độ #760 trên GitHub. Công tắc mặc định tắt.
scheduler_events.setdefault("cron", {}).setdefault("0,20,40 8 * * *", []).append("vagabond.bao_cao_sang_meta.chay")
# v818 (#760 nền + M01): mỗi 15 phút tìm khách chưa chốt từ chat, form khách, đơn web; chỉ mô phỏng,
# mọi quy tắc mặc định Tắt, dừng khẩn thì không làm gì. Tự đóng cơ hội khi khách đã mua.
scheduler_events.setdefault("cron", {}).setdefault("3,18,33,48 * * * *", []).append("vagabond.co_hoi.quet")
# v1127: mỗi 15 phút đọc đánh giá Google, mỗi ngày một lượt đọc đủ; AI soạn sẵn câu trả lời, không tự gửi.
# Chưa nối Google thì không làm gì. Hàng đợi dài vì lượt đầu có thể đọc nhiều trang.
scheduler_events.setdefault("cron", {}).setdefault("11,26,41,56 * * * *", []).append("vagabond.danh_gia_google.quet_nen")
# v1250 (anh Việt 30/12/2026, máy chăm kênh): mỗi 15 phút đọc bình luận Facebook, Instagram, Threads; 05:23 đọc số các
# bài đã đăng 30 ngày; 06:37 lập đề xuất bài của tuần nếu tuần này chưa có (tức sáng thứ Hai).
scheduler_events.setdefault("cron", {}).setdefault("6,21,36,51 * * * *", []).append("vagabond.binh_luan.quet_nen")
scheduler_events.setdefault("cron", {}).setdefault("23 5 * * *", []).append("vagabond.so_bai_dang.doc_so_nen")
scheduler_events.setdefault("cron", {}).setdefault("37 6 * * *", []).append("vagabond.de_xuat_tuan.chay")
scheduler_events.setdefault("cron", {}).setdefault("47 2 * * *", []).append("vagabond.chi_phi_242.quet_tu_dong")
# v1229 trưởng phòng Sales ảo: 30 phút một lần tính lại bánh mùa ở Việc hôm nay; chế độ Tự giao mới giao, nhắc (mặc định Chỉ hiện).
scheduler_events.setdefault("cron", {}).setdefault("9,39 8-20 * * *", []).append("vagabond.dieu_hanh_sales.quet")
scheduler_events.setdefault("cron", {}).setdefault("5 21 * * *", []).append("vagabond.dieu_hanh_sales.gui_toi")
for _event in ("before_submit", "before_update_after_submit"):
    _old = doc_events.setdefault("Journal Entry", {}).get(_event, [])
    doc_events["Journal Entry"][_event] = ([_old] if isinstance(_old, str) else list(_old)) + ["vagabond.chi_phi_242.kiem_je"]
# Codex #590 vòng 2: bút toán nháp máy lập (242, Meta) đã cũ thì không ghi sổ được ở mọi đường.
_old = doc_events["Journal Entry"].get("before_submit", [])
doc_events["Journal Entry"]["before_submit"] = ([_old] if isinstance(_old, str) else list(_old)) + ["vagabond.but_toan_nhap.kiem_je_tu_lap"]
del _event, _old

# Anh Việt 19/11/2026: nối đối chiếu lõi cho phiếu chi đã có mã dòng sao kê,
# chạy trước tin "Tiền ra chưa có chứng từ" 08:00.
scheduler_events.setdefault("cron", {}).setdefault("40 7 * * *", []).append("vagabond.duyet_chi.noi_sao_ke_con_thieu")

# v675: bút toán Meta máy lập ghi sổ xong thì nối dòng sao kê thẻ Visa MB vào Đối chiếu ngân hàng.
_cu_meta_mb = doc_events.setdefault("Journal Entry", {}).get("on_submit", [])
doc_events["Journal Entry"]["on_submit"] = ([_cu_meta_mb] if isinstance(_cu_meta_mb, str) else list(_cu_meta_mb)) + [
	"vagabond.chi_phi_meta.noi_sao_ke_mb"]

# v680 (anh Việt chốt 21/11/2026): mã chứng từ chung MÃ-yymmdd-nnnnnn từ
# 01/12/2026, số liên tục theo tiền tố. Danh sách doctype MỘT nguồn trong
# vagabond/ma_chung_tu.py. Nối vào chuỗi autoname sẵn có, không thay hook cũ.
from vagabond.ma_chung_tu import DT_THEO_CHUOI as _dt_ma_ct, DT_TIEN_TO as _dt_tt_ct

for _dt_ma in tuple(_dt_ma_ct) + tuple(_dt_tt_ct):
	_cu_ma = doc_events.setdefault(_dt_ma, {}).get("autoname", [])
	doc_events[_dt_ma]["autoname"] = ([_cu_ma] if isinstance(_cu_ma, str) else list(_cu_ma)) + [
		"vagabond.ma_chung_tu.dat_ten"]
after_migrate.append("vagabond.ma_chung_tu.dung")
# v687 (anh Việt 23/11/2026): gỡ mã tin Zalo đã bỏ khỏi các nhóm, để một mã cũ
# không chặn lưu cả trang Cài đặt (sự cố tin Zalo ngừng từ 22/11).
after_migrate.append("vagabond.kenh_zalo.don_tin_da_bo")
# v975 (anh Việt 22/12/2026): ẩn ô Kho đích mặc định trên form công thức (BOM).
after_migrate.append("vagabond.tru_nvl_cong_thuc.an_kho_dich")
# v991 (anh Việt 23/12/2026): bản in đơn mua gửi nhà cung cấp ghi rõ hãng đang đặt.
after_migrate.append("vagabond.ten_hang_ncc.them_vao_mau_in")
# v1013: phải sau dòng trên, lời dặn in ngay dưới tên hàng.
after_migrate.append("vagabond.bao_bi.them_vao_mau_in")
# v1054: bản in đơn mua ghi đúng thuế đã tính (10% khi cần hàng từ 01/01/2027).
after_migrate.append("vagabond.in_don_mua.sua_mau_in_tren_site")
# v992: chỉ mục cho phép đọc mã hàng vừa sửa khi chặn mã trùng.
after_migrate.append("vagabond.ma_trung.dung_chi_muc")
# v1304 (31/12/2026): mã mua chung cho hàng in để tặng, ghi thẳng chi phí 6418.
after_migrate.append("vagabond.in_tang.sau_cap_nhat")
# v1009 (anh Việt 24/12/2026): thêm lựa chọn "Quầy D1" vào ô Bếp phụ trách của Món, Nhóm hàng
# (Custom Field tạo trên Desk). Chỉ chèn lựa chọn thiếu, không đổi giá trị nào.
after_migrate.append("vagabond.bep_phu_trach.dung")
del _dt_ma, _cu_ma, _dt_ma_ct, _dt_tt_ct

# v701 (nhân sự đợt 1b): nhân viên đã nghỉ quá số ngày giữ trong Cài đặt nhân sự thì xoá
# ảnh và tệp giấy tờ (anh Việt chốt 30 ngày, tài liệu nhân sự 8.1).
scheduler_events.setdefault("cron", {}).setdefault("35 2 * * *", []).append("vagabond.ho_so_nhan_su.xoa_giay_to_nghi_viec")
# v943 (anh Việt 22/12/2026): 08:20 báo Kế toán nhân viên quá hạn bổ sung hồ sơ (ho_so_qua_han.py).
scheduler_events.setdefault("cron", {}).setdefault("20 8 * * *", []).append("vagabond.ho_so_qua_han.bao_ke_toan")

# v702 (nhân sự đợt 1c): tạo phiếu đánh giá thử việc khi còn số ngày nhắc trong Cài đặt nhân sự
# tới ngày hết thử việc, để phiếu vào Việc cần làm của trưởng bộ phận đầu buổi sáng.
scheduler_events.setdefault("cron", {}).setdefault("40 6 * * *", []).append("vagabond.thu_viec.tao_phieu_den_han")
# v703: xoá ảnh chấm công quá số tháng giữ trong Cài đặt chấm công (mặc định 6).
scheduler_events.setdefault("cron", {}).setdefault("20 3 * * *", []).append("vagabond.cham_cong.xoa_anh_cu")
# v712: nhắc quên chấm công qua nhóm Zalo (mặc định tắt, bật ở Cài đặt chấm công).
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.cham_cong.nhac_quen_cham")
# v1183: mạng Wifi điểm làm vừa đổi thì báo trong vài phút, không đợi 08:15 hôm sau.
scheduler_events["cron"]["*/5 * * * *"].append("vagabond.cham_cong.bao_mang_doi")
# v953: ca đang nhường sắp tới giờ mà chưa ai nhận thì báo người phụ trách (chỉ bộ phận bật tự lo lịch mới có).
scheduler_events.setdefault("cron", {}).setdefault("*/15 * * * *", []).append("vagabond.tu_lo_lich.bao_chua_ai_nhan")
# Nhắc người phụ trách duyệt đơn nhân sự trong 24 giờ (anh Việt 29/12/2026); 08:30 báo giám đốc đơn đã quá hạn.
scheduler_events.setdefault("cron", {}).setdefault("*/10 * * * *", []).append("vagabond.nhac_duyet_ns.quet")
scheduler_events.setdefault("cron", {}).setdefault("30 8 * * *", []).append("vagabond.nhac_duyet_ns.bao_giam_doc")
# v876: soát điểm làm (mạng đổi, ghim lệch) mỗi sáng 08:15 giờ site.
scheduler_events.setdefault("cron", {}).setdefault("15 8 * * *", []).append("vagabond.cham_cong.bao_soat_diem")
# v978: xét lại đơn Xác nhận lượt chấm đang chờ, tự duyệt đơn đủ bằng chứng, trước giờ quản lý mở màn.
scheduler_events.setdefault("cron", {}).setdefault("5 8 * * *", []).append("vagabond.tu_duyet_cham.chay")
# v752: Công việc của ca (cong_viec.py): dựng việc hôm qua, hôm nay; xoá video quá hạn giữ; nhắc trước hạn.
scheduler_events.setdefault("cron", {}).setdefault("40 3 * * *", []).extend(["vagabond.cong_viec.dung_hang_ngay", "vagabond.cong_viec.xoa_video_cu"])
# v1163: việc trên hệ thống còn sót lúc Ra ca mà đã xử lý xong trong 24 giờ thì thành Xong muộn; người quên Ra ca cũng được tính.
scheduler_events.setdefault("hourly", []).append("vagabond.viec_he_thong.quet")
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.cong_viec.nhac_truoc_han")
# v794 (anh Việt chốt 11/12/2026): tự khoá kỳ công tháng trước vào ngày khoá trong Cài đặt chấm công
# (mặc định ngày 2) rồi gửi tệp tính lương; hằng giờ đọc lại thư còn Đang gửi; 00:20 áp phiếu biến
# động nhân sự đã duyệt tới hạn (nghỉ việc từ hôm sau ngày làm cuối, thay đổi từ ngày hiệu lực).
scheduler_events.setdefault("cron", {}).setdefault("10 7 * * *", []).append("vagabond.luong_ky.tu_khoa")
scheduler_events.setdefault("hourly", []).append("vagabond.luong_ky.kiem_dang_gui")
scheduler_events.setdefault("cron", {}).setdefault("20 0 * * *", []).append("vagabond.bien_dong_ns.ap_den_han")
# v714: đơn tặng khách VIP tự cập nhật Đã nhận (vận đơn Đã giao) và tự gắn Hàng tặng cho hoá đơn nháp.
scheduler_events.setdefault("hourly", []).append("vagabond.tang_qua_don.dong_bo_moi_gio")

# v716 (anh Việt 04/12/2026): IndexNow cho Bing. Nhịp 10 phút gửi các trang khách vừa đổi; đổi Mùa
# vụ, chương trình khuyến mãi, vị trí tuyển thì xếp trang liên quan vào hàng chờ (lưu Biên tập web
# của một bánh gọi thẳng trong banh_web.luu). Hàm tự nuốt lỗi, không làm hỏng việc lưu.
scheduler_events.setdefault("cron", {}).setdefault("*/10 * * * *", []).append("vagabond.indexnow.gui_hang_cho")
# v728: bài Blog hẹn giờ vừa tới giờ thì xếp vào hàng chờ báo Bing (gửi ở nhịp IndexNow).
scheduler_events.setdefault("cron", {}).setdefault("*/10 * * * *", []).append("vagabond.blog.bao_bai_toi_gio")
for _dt_in, _ham_in in (("Vagabond Mua Vu", "vagabond.indexnow.khi_doi_mua"), ("Vagabond CTKM", "vagabond.indexnow.khi_doi_uu_dai"),
		("Vagabond Vi Tri Tuyen", "vagabond.indexnow.khi_doi_tuyen_dung")):
	for _sk_in in ("on_update", "on_trash"):
		_cu_in = doc_events.setdefault(_dt_in, {}).get(_sk_in, [])
		doc_events[_dt_in][_sk_in] = ([_cu_in] if isinstance(_cu_in, str) else list(_cu_in)) + [_ham_in]

# v727 (Felix 07/12/2026): mỗi phút hỏi GreenSM chuyến đơn giao của quầy còn tài xế
# không; huỷ thì báo quầy ngay. Không có chuyến đang chạy thì dừng sau một câu đếm.
scheduler_events.setdefault("cron", {}).setdefault("* * * * *", []).append("vagabond.don_quay.soat_tai_xe")
# v1371 (Loan Anh 01/01/2027): mỗi phút hỏi GreenSM chuyến của vận đơn đang giao: tài xế là ai, giao xong chưa. Không có chuyến thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("* * * * *", []).append("vagabond.tai_xe_gsm.quet")
# v757 Chat tư vấn khách: đơn đã trả đủ tiền (sao kê hay phiếu thu) thì hội thoại rời giai đoạn Thanh toán.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.hop_thu_don.quet_tien_chat")
# v772 Gợi ý cho Sales (Chat tư vấn khách): mỗi phút gom hội thoại khách đã ngừng nhắn để trợ lý đọc một lượt.
scheduler_events.setdefault("cron", {}).setdefault("* * * * *", []).append("vagabond.hop_thu_goi_y.quet")
# v1219 Nhắn lại khách hỏi dở (Madeleine): mỗi 10 phút soạn sẵn câu cho Sales bấm gửi, máy không tự gửi. Chưa bật thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("4-59/10 * * * *", []).append("vagabond.nhac_khach.quet")
# v964 Facebook, Instagram chọn nguồn Pancake: mỗi phút hỏi Pancake tin mới. Không kênh nào chọn Pancake thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("* * * * *", []).append("vagabond.pancake_tin.quet")
# v1192 Zalo của giám đốc (Hôm nay của giám đốc): mỗi phút đọc, soạn sẵn câu trả lời, không tự gửi. Chưa bật thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("* * * * *", []).append("vagabond.zalo_gd.quet")
# v1251 Giấy bếp gửi trong nhóm Zalo: 10 phút lấy ảnh một lần, đọc số để sẵn ở Kiểm bánh, không ghi. Chưa chọn nhóm thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("7-59/10 * * * *", []).append("vagabond.giay_bep_zalo.quet")
# Giấy bếp phải nộp: 10 phút so ảnh vừa đọc với tờ đã in, nhắc bếp đang trong ca hai lần mỗi ca. Chưa bật đọc ảnh thì không nhắc.
scheduler_events.setdefault("cron", {}).setdefault("2-59/10 * * * *", []).append("vagabond.giay_nop.quet")
# Bảng thông báo: 9 giờ sáng nhắc riêng người còn việc tới hạn hôm nay, ngày mai. Không có tin nào có hạn thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("0 9 * * *", []).append("vagabond.bang_tin.nhac_han")
scheduler_events.setdefault("cron", {}).setdefault("0 9 * * *", []).append("vagabond.mon_moi.nhac_sang")
# Món mới đủ ảnh, giá, mô tả, dị ứng, bảo quản thì tự hiện trên web đúng ngày mở bán. Không còn thẻ món nào thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("3 * * * *", []).append("vagabond.mon_moi_web.quet")
# Chuẩn chung bảo quản, hạn dùng, dị ứng: món mới và món đổi công thức được soát lại mỗi sáng, món Bếp tự chọn thì không đụng.
scheduler_events.setdefault("cron", {}).setdefault("40 4 * * *", []).append("vagabond.chuan_bao_quan.ap")
# v1213 Thư của giám đốc: mỗi sáng đọc thư mới (chỉ đọc) và tóm tắt. Xong trong ngày rồi, hay chưa bật, thì dừng ngay.
scheduler_events.setdefault("cron", {}).setdefault("5 7-12 * * *", []).append("vagabond.thu_gd.chay_sang")
# v1059 chuông Chat khách: khách chờ quá 2 phút thì báo gộp cho vai Sales, cách nhau ít nhất 10 phút.
scheduler_events.setdefault("cron", {}).setdefault("* * * * *", []).append("vagabond.chuong_chat.quet")
# v1074 Món trên Grab, ShopeeFood: món vừa hết hoặc có lại ở Kiểm bánh thì báo Sales đang trong ca tắt, mở trên từng sàn.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.nhac_mon_san.quet")
# v1136 Tin tự động gửi khách: đơn chat đã phân công, đã gọi xe, đang chờ khách lấy mà chưa có tin thì máy tự gửi.
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.tin_tu_dong.quet_giao")
# v811 Trợ lý trả lời khách: mỗi ngày câu trợ lý Sales sửa rồi gửi thành câu mẫu chờ duyệt.
scheduler_events.setdefault("daily", []).append("vagabond.tro_ly_hoc.gom_cau_sua")

# v829 #760 M06a: lãi GrabFood theo ngày từ báo cáo Grab đã đọc qua hộp thư đối soát.
# Chỉ đọc và ghi số vào Vagabond Grab Lai Ngay, không tạo chứng từ, không gọi Grab.
scheduler_events.setdefault("cron", {}).setdefault("27 * * * *", []).append("vagabond.grab_lai.quet")
# #793 Sức khoẻ hệ thống (Hôm nay của giám đốc): máy kiểm nền mỗi 15 phút, lệch phút 7 để không chồng các lịch */15.
scheduler_events.setdefault("cron", {}).setdefault("7,22,37,52 * * * *", []).append("vagabond.suc_khoe.quet")
# #825 Vagabond Atelier: app cá nhân bật cảnh báo, mỗi giờ phút 41 kiểm và báo riêng chủ app (chỉ đọc).
scheduler_events.setdefault("cron", {}).setdefault("41 * * * *", []).append("vagabond.atelier.chay_canh_bao")
# v917 App AI tự do (#825 đợt 2): mỗi giờ phút 47 xếp App AI tới lịch (mỗi kỳ một lần, chạy bằng quyền chủ app).
scheduler_events.setdefault("cron", {}).setdefault("47 * * * *", []).append("vagabond.atelier_ai.chay_lich")

# v889 Vagabond Atelier (#825, Codex #848): app và nhật ký chỉ chủ app đọc được, kể cả qua Desk, /api/resource.
permission_query_conditions = {
	"Vagabond Atelier App": "vagabond.atelier.dieu_kien_doc_app",
	"Vagabond Atelier Nhat Ky": "vagabond.atelier.dieu_kien_doc_nk",
	"Vagabond Atelier Lan Chay": "vagabond.atelier_ai.dieu_kien_doc_lan",
	# v942: nhân viên giao hàng chỉ đọc vận đơn của mình, kể cả mở bằng link.
	"Van Don": "vagabond.van_don.dieu_kien_doc",
	# v1200: Thu mua chỉ đọc brief Bao bì, In ấn, kể cả qua Desk và cửa đọc chuẩn (Codex #1219).
	"Vagabond Brief Thiet Ke": "vagabond.brief_thiet_ke.dieu_kien_doc",
	# v1144: chat Zalo riêng chỉ chủ số Zalo đọc được, chặn cả System Manager.
	"Vagabond Hoi Thoai": "vagabond.chat_rieng.dieu_kien_ht",
	"Vagabond Tin Nhan": "vagabond.chat_rieng.dieu_kien_tin",
	# v1418: lương, thưởng, hoa hồng chỉ kế toán trưởng, giám đốc và chính chủ đọc được (anh Việt 02/01/2027).
	"Vagabond De Nghi Chi": "vagabond.luong_kin.dieu_kien_phieu",
	"Vagabond De Nghi Chi Dong": "vagabond.luong_kin.dieu_kien_dong",
	"Vagabond KPI Phieu": "vagabond.luong_kin.dieu_kien_kpi",
	"Vagabond KPI Dong": "vagabond.luong_kin.dieu_kien_kpi_dong",
	# Việc được giao và sổ tin chép lại số tiền của phiếu: khoá theo phiếu. Phiếu khác không đổi gì.
	"ToDo": "vagabond.luong_kin.dieu_kien_viec",
	"Vagabond Tin Kenh": "vagabond.luong_kin.dieu_kien_tin",
}
has_permission = {
	"Vagabond Atelier App": "vagabond.atelier.co_quyen_doc_app",
	"Vagabond Atelier Nhat Ky": "vagabond.atelier.co_quyen_doc_nk",
	"Vagabond Atelier Lan Chay": "vagabond.atelier_ai.co_quyen_doc_lan",
	"Van Don": "vagabond.van_don.co_quyen_doc",
	"Vagabond Brief Thiet Ke": "vagabond.brief_thiet_ke.co_quyen_doc",
	"Vagabond Hoi Thoai": "vagabond.chat_rieng.co_quyen",
	"Vagabond Tin Nhan": "vagabond.chat_rieng.co_quyen",
	"Vagabond De Nghi Chi": "vagabond.luong_kin.co_quyen_phieu",
	"Vagabond KPI Phieu": "vagabond.luong_kin.co_quyen_kpi",
	"ToDo": "vagabond.luong_kin.co_quyen_viec",
	"Vagabond Tin Kenh": "vagabond.luong_kin.co_quyen_tin",
}

# v890: từng lần Meta trừ tiền thẻ (nhật ký tài khoản quảng cáo) thành dòng chờ Marketing lập hồ sơ.
scheduler_events.setdefault("hourly", []).append("vagabond.meta_tru_the.dong_bo_tu_dong")

# v949 Brief thiết kế: 08:20 nhắc brief tới hạn, quá hạn cho đúng người đang giữ.
scheduler_events.setdefault("cron", {}).setdefault("20 8 * * *", []).append("vagabond.brief_thiet_ke.nhac_han")

# v954 Kế hoạch marketing: 08:20 mỗi người một tin gom việc tới hạn, việc trễ.
scheduler_events.setdefault("cron", {}).setdefault("20 8 * * *", []).append("vagabond.ke_hoach_marketing.nhac_han")

# v956 Tìm khách sỉ: 08:20 mỗi người một tin gom quán tới hẹn liên hệ.
scheduler_events.setdefault("cron", {}).setdefault("20 8 * * *", []).append("vagabond.tim_khach_si.nhac_hen")

# v1035: 17:00 một tin gộp hồ sơ thanh toán chờ giám đốc, thay cho mỗi hồ sơ một tin (anh Việt 24/12/2026).
scheduler_events.setdefault("cron", {}).setdefault("0 17 * * *", []).append("vagabond.tin_ho_so_tt.tin_gop_giam_doc")

# v1046 Bốn số lãi (Hôm nay của giám đốc): 05:10 mỗi sáng tính lại, màn chỉ đọc kết quả.
scheduler_events.setdefault("cron", {}).setdefault("10 5 * * *", []).append("vagabond.bon_so_lai.tinh_va_luu")

# Điểm sáng trong tuần (Hôm nay của giám đốc): 05:20 mỗi sáng tính lại tuần trọn gần nhất, thứ Sáu thì sang tuần mới.
scheduler_events.setdefault("cron", {}).setdefault("20 5 * * *", []).append("vagabond.diem_sang_tuan.tinh_va_luu")
# Thứ Sáu 08:00 gửi Điểm sáng trong tuần vào nhóm Zalo Ban giám đốc (anh Việt 30/12/2026).
scheduler_events.setdefault("cron", {}).setdefault("0 8 * * 5", []).append("vagabond.diem_sang_tuan.gui_nhom")

# v1093: 03:25 mỗi đêm xoá ảnh, video, tài liệu đã gửi khách trong chat quá 30 ngày (anh Việt 27/12/2026).
scheduler_events.setdefault("cron", {}).setdefault("25 3 * * *", []).append("vagabond.tep_khach.don_cu")

# v1288: 03:40 mỗi đêm xoá video brief đã hết việc, giữ app nhẹ (anh Việt 31/12/2026).
scheduler_events.setdefault("cron", {}).setdefault("40 3 * * *", []).append("vagabond.video_brief.don_dem")

# v1100 Menu đặt trước theo tháng: 08:40 nhắc người giữ mảng duyệt menu nửa tháng kế tiếp (trước 7 ngày, 3 ngày một lần).
scheduler_events.setdefault("cron", {}).setdefault("40 8 * * *", []).append("vagabond.menu_dat_truoc.nhac_duyet")

# v1130: dữ liệu quyền đề xuất chỉ đi qua dịch vụ, không mở Desk/API tài liệu.
for _dt_b1 in ("Vagabond Bang Quyen", "Vagabond Phan Cong Quyen", "Vagabond Bang Quyen Dong",
               "Vagabond Quyen Kiem Nhiem", "Vagabond Quyen Ngoai Le"):
    permission_query_conditions[_dt_b1] = "vagabond.quyen_bo_phan.loc_tai_lieu"
    has_permission[_dt_b1] = "vagabond.quyen_bo_phan.quyen_tai_lieu"

# v1134 máy tự ghi sản xuất bánh theo số bán và Kiểm bánh: 23:35, sau chuỗi ghi sổ hoá đơn 23:00 (anh Việt 28/12/2026).
scheduler_events.setdefault("cron", {}).setdefault("35 23 * * *", []).append("vagabond.may_ghi_sx.xep")

# Hỏi khách xác nhận trước khi giao: nhắn mỗi 5 phút trong giờ; 07:05 báo Sales yêu cầu đổi khách gửi ban đêm (anh Việt 28/12/2026).
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.hoi_truoc_giao.quet")
scheduler_events.setdefault("cron", {}).setdefault("5 7 * * *", []).append("vagabond.hoi_truoc_giao.bao_dem")

# v1159: đơn sắp tới giờ mà chưa phân công thì báo Sales trong ca. Chỉ báo điện thoại, mỗi đơn một lần.
scheduler_events.setdefault("cron", {}).setdefault("*/15 * * * *", []).append("vagabond.nhac_phan_cong.quet")

# v1329: chữ ký gắn tay trên Desk từng để tệp công khai, đưa về riêng tư. Sau truong_tu_them (ô chữ ký).
after_migrate.append("vagabond.chu_ky_nguoi.dua_ve_rieng_tu")

# v1344 (anh Việt 01/01/2027): 07:40 nhắc riêng người giữ xe giao hàng khi tới hạn nhớt, kiểm tra, giấy tờ (so_xe.py).
scheduler_events.setdefault("cron", {}).setdefault("40 7 * * *", []).append("vagabond.so_xe.nhac")

# v1348: 07:20 mỗi sáng soạn sẵn bút toán NHÁP chi phí Meta của tháng đã hết, kế toán ghi sổ (anh Việt 01/01/2027).
scheduler_events.setdefault("cron", {}).setdefault("20 7 * * *", []).append("vagabond.chi_phi_meta.tu_lap")

# v1384: 06:40 mỗi sáng máy lập phiếu hoa hồng tháng trước cho Sales, Marketing, Quản lý cửa hàng (anh Việt 01/01/2027).
scheduler_events.setdefault("cron", {}).setdefault("40 6 * * *", []).append("vagabond.hoa_hong_lap.chay")
# v1372 (anh Việt 01/01/2027): không để mất, không để sót tin khách. Đọc lại tin trên Facebook, Instagram, Zalo OA để ghi bù; khách đã đọc mà
# chưa ai trả lời thì về lại Chưa trả lời.
scheduler_events.setdefault("cron", {}).setdefault("*/10 * * * *", []).append("vagabond.doi_chieu_tin.quet")
scheduler_events.setdefault("cron", {}).setdefault("27 * * * *", []).append("vagabond.doi_chieu_tin.quet_ngay")
scheduler_events.setdefault("cron", {}).setdefault("25 6 * * *", []).append("vagabond.doi_chieu_tin.quet_tuan")
# v1398 (anh Việt chọn 02/01/2027 "Chỉ khoản anh đã duyệt chi"): sau lượt nối sao kê 07:40, trước tin sáng của Kế toán.
scheduler_events.setdefault("cron", {}).setdefault("50 7 * * *", []).append("vagabond.may_ghi_khoan_duyet.chay")
scheduler_events.setdefault("cron", {}).setdefault("*/5 * * * *", []).append("vagabond.khach_bo_quen.quet")
# v1411 (anh Việt 02/01/2027): khách điền form quảng cáo mà không nhắn tin thì vào thẳng Chưa trả lời của Madeleine.
scheduler_events.setdefault("cron", {}).setdefault("3-58/5 * * * *", []).append("vagabond.form_quang_cao.quet")
