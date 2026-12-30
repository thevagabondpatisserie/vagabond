"""Kiem banh theo MUA: hang san xuat mot lo, ban het la thoi.

Anh Viet dat ngay 17/08/2026, mua Trung thu 2026.

Vi sao khong dung duoc bang kiem banh theo ngay
-----------------------------------------------
Bang theo ngay tra loi cau hoi "hom nay con bao nhieu cai de ban". Moi
sang dem lai tu dau, vi bep lam moi ngay.

Hang mua vu tra loi mot cau khac han: "ca mua nay con bao nhieu cai".
Hop MOONLAPIS in 100 hop la 100, khong co chuyen mai lam them. Khach dat
giao ngay 25/09 va khach dat giao ngay 02/10 deu an vao cung mot con so
100 do. Nen:

  - Nguon hang khong phai ton dau cong bep lam, ma la MOT HAN MUC nhap tay.
    Nha in giao them thi sua len, hop hong thi sua xuong - anh Viet noi ro
    "de cac ban tu nhap tu theo doi".
  - Pham vi dem khong phai mot ngay ma la CA KHOANG MUA.
  - Va can them mot thu bang ngay khong co: LICH THEO NGAY, de sales nhin
    ra ngay nao dang don nhieu ma con lieu chia banh.

Ke thua nguyen si tu bang theo ngay (chot voi anh Viet 01/08, van dung):
  - "Da dat"   = don DA CHOT trong khoang mua.
  - "Cho chot" = don con trang thai Moi - sales dang tu van, giu cho mem.
    TRU AO vao con ban duoc. Voi hang gioi han thi cang phai tru: mot don
    giu cho chua chot van la mot hop khong con de ban cho nguoi khac.
  - "Kenh khac" = ban qua Grab, Shopee, quay - khong di qua Pancake nen
    dem thang tu hoa don ban ra.
  - Trang thai 6 (huy) va 7 (xoa) khong dem.
  - Loc don theo ngay giao bang updateStatus=estimate_delivery_date, moc
    thoi gian la UNIX GIAY (truyen ISO thi Pancake tra 0 don ma khong bao
    loi - he nay da nga o do mot lan).

Ma hang mua vu mang tien to BASS
--------------------------------
Kiem tren he 17/08/2026: toan bo hang mua vu deu la BASS - hai hop
MOONGARDEN va MOONLAPIS, tam banh le 110g, hai banh deo 150g, va ca banh
Ba Trang, Khuc Cay, Panettone cua cac mua truoc.

Nghia la bang kiem banh theo ngay (chi dem BAWC va BAWS) chua bao gio dem
banh trung thu, va do chinh la cho trong ma bang nay lap vao.
"""

import json
import time
from datetime import datetime, timedelta

import frappe

from vagabond import cua_don, pancake_nhip, tat_ban_web
from vagabond.anh_web import chon_anh
from frappe.utils import cint, getdate, now_datetime

from vagabond.lib import PANCAKE, TIMEOUT, cfg, giau_khoa, key

DT = "Vagabond Mua Vu"
SI = "Sales Invoice"

# Con duoi bao nhieu phan tram han muc thi hien chip do tren trang chu.
# Anh Viet chot 10 phan tram ngay 18/08/2026.
NGUONG_CANH_BAO = 10.0
BO_QUA_TT = {6, 7}  # da huy, da xoa

# Hang mua vu tren he deu mang tien to BASS.
#
# Chay thu that 17/08/2026 va sua ngay
# ------------------------------------
# Ban dau em cho ca BAWC va BAWS vao day, nghi rang "mot mua co the ban kem
# banh thuong". Dong bo thu mua Trung thu 2026 thi bang phinh ra 67 dong -
# toan bo banh o ban trong ba thang - trong khi hang trung thu chi co 12.
# Sales mo ra phai cuon qua 55 dong khong lien quan moi thay hop MOONLAPIS.
#
# Nen tach lam hai muc:
#   TU_THEM  - chi BASS moi duoc may TU dua vao bang.
#   DEM_CHO  - dong da nam trong bang thi dem, du mang tien to gi. Sales
#              bam Them san pham keo mot banh o vao mua qua tang thi no
#              van duoc dem binh thuong.
TU_THEM = ("BASS",)
TIEN_TO_MA = ("BASS", "BAWC", "BAWS")

MAX_TRANG = 30  # ca mua vai thang, nhieu don hon mot ngay
GIAN_CACH_DONG_BO = 20  # giay. Man tu xin moi 30 giay nen gian cach phai nho hon.

# Tran ngay cua mot mua. Mot mua dai hon nua nam thi gan nhu chac la go
# nham ngay, va keo Pancake ca nam la mot cu goi rat nang.
SO_NGAY_TOI_DA = 200


# ===================================================================
# PHEP THUAN - bo kiem thu chay duoc khong can site
# ===================================================================
#
# Ba phep duoi day la LOI cua ca phan he, va chung nam o day chu khong nam
# trong lop Document. Ly do: lop Document can mot site that moi chay duoc,
# nen neu de phep o do thi bo kiem thu phai co ban sao rieng - dung cai bay
# "hai ban song song" da lam hong ba viec ngay 16/08/2026.
#
# Lop Document GOI ba ham nay. Mot cho tinh, mot cho kiem.


def han_muc_tu_dot(cac_dot):
	"""Han muc that theo tung ma hang, tinh tu cac dot nha in. THUAN.

	cac_dot: list dict co ma_hang, so_luong, da_ve.

	Tra dict RONG neu khong khai dot nao - luc do o go tay giu nguyen hieu
	luc. Mot ma DA khai dot nhung chua dot nao ve thi tra 0, va do la dung:
	hang chua co trong tay.

	Vi sao chi dot DA VE moi cong (anh Viet chot 18/08/2026): mot dot hen
	25/09 ma hom nay moi 20/09 thi so hop do CHUA co that. Cong truoc la ban
	tren mot con so chua ton tai, den 25/09 nha in giao thieu thi hop da vao
	tay khach het roi, khong con duong lui.
	"""
	ra = {}
	for x in cac_dot or []:
		ma = str((x or {}).get("ma_hang") or "").strip()
		if not ma:
			continue
		ra.setdefault(ma, 0)
		if cint((x or {}).get("da_ve")):
			ra[ma] += cint((x or {}).get("so_luong"))
	return ra


def banh_le_trong_hop(dinh_muc, ban_theo_hop):
	"""So banh le bi cac hop an di, theo tung ma banh le. THUAN.

	dinh_muc: list dict co ma_hop, ma_banh, so_luong.
	ban_theo_hop: dict {ma_hop: so hop da ban va dang giu}.

	Vi sao can (anh Viet chot 18/08/2026): ban mot hop MOONGARDEN la lay di
	may cai banh 110g ben trong. Truoc day hai thu dem doc lap, nen ban 2000
	hop van thay banh le "con 192" trong khi lo banh do da vao het trong hop.
	"""
	ra = {}
	for m in dinh_muc or []:
		m = m or {}
		hop = str(m.get("ma_hop") or "").strip()
		banh = str(m.get("ma_banh") or "").strip()
		sl = cint(m.get("so_luong"))
		if not hop or not banh or sl <= 0:
			continue
		ra[banh] = ra.get(banh, 0) + cint((ban_theo_hop or {}).get(hop)) * sl
	return ra


def gom_doi_ruot(cac_dong, ngay=None):
	"""Gộp các dòng đổi ruột thành mức điều chỉnh theo từng mã bánh. THUẦN.

	cac_dong: list dict có ngay, ma_hop, so_hop, ma_banh_bot, sl_bot,
	          ma_banh_them, sl_them.
	ngay: chỉ lấy các dòng của đúng ngày đó. None thì lấy hết cả mùa.

	Trả {ma_banh: mức chênh}, trong đó số DƯƠNG nghĩa là hộp ăn THÊM bánh
	đó, số ÂM nghĩa là hộp KHÔNG ăn bánh đó nữa.

	VÌ SAO CẦN (anh Việt 28/08/2026): phép đếm trừ bánh lẻ theo định mức
	CHUẨN của mã hộp. Bán 25 hộp Moongarden là máy trừ 25 lần ruột chuẩn,
	bất kể bên trong thật sự là gì. Đơn khách xin đổi bánh vì thế sai hai
	chiều cùng lúc: trừ oan số bánh khách không lấy, và không trừ số bánh
	bếp đã thật sự bỏ vào hộp. Càng nhiều đơn đổi ruột thì hai con số càng
	lệch, mà không có dấu hiệu gì trên màn hình để ai nhận ra.
	"""
	ra = {}
	for x in cac_dong or []:
		x = x or {}
		if ngay is not None and str(x.get("ngay") or "") != str(ngay):
			continue
		so_hop = cint(x.get("so_hop"))
		if so_hop <= 0:
			continue
		bot = str(x.get("ma_banh_bot") or "").strip()
		them = str(x.get("ma_banh_them") or "").strip()
		if bot:
			n = cint(x.get("sl_bot"))
			if n > 0:
				ra[bot] = ra.get(bot, 0) - so_hop * n
		if them:
			n = cint(x.get("sl_them"))
			if n > 0:
				ra[them] = ra.get(them, 0) + so_hop * n
	return ra


def ap_doi_ruot(trong_hop, chenh):
	"""Áp mức điều chỉnh đổi ruột lên số bánh lẻ bị hộp ăn. THUẦN.

	Trả về một dict MỚI, không sửa dict truyền vào: hai chỗ gọi cùng một
	bảng gốc, sửa tại chỗ là chỗ thứ hai đọc phải số đã bị chỉnh một lần.

	Kẹp sàn ở 0. Khai nhiều hơn số hộp thật sự đã bán thì con số âm sẽ
	biến thành bánh lẻ tự mọc ra, mà bánh không tự mọc. Chỗ khai lố được
	`soat_doi_ruot` kể riêng ra cho người khai thấy.
	"""
	ra = dict(trong_hop or {})
	for ma, d in (chenh or {}).items():
		ma = str(ma or "").strip()
		if not ma:
			continue
		ra[ma] = max(0, cint(ra.get(ma)) + cint(d))
	return ra


def soat_doi_ruot(cac_dong, dinh_muc, ban_theo_hop):
	"""Dòng đổi ruột nào khai lố so với số hộp đã bán. THUẦN.

	Trả list câu nhắc. Rỗng nghĩa là mọi dòng đều nằm trong số hộp đã bán.

	Không chặn người khai: đơn có thể vừa chốt xong mà bảng chưa đồng bộ
	kịp, chặn ở đó là bắt người ta chờ. Chỉ nói ra để họ nhìn lại.
	"""
	da_khai = {}
	for x in cac_dong or []:
		hop = str((x or {}).get("ma_hop") or "").strip()
		if hop:
			da_khai[hop] = da_khai.get(hop, 0) + cint((x or {}).get("so_hop"))
	nhac = []
	for hop in sorted(da_khai):
		ban = cint((ban_theo_hop or {}).get(hop))
		if da_khai[hop] > ban:
			nhac.append(
				"Đã khai đổi ruột %d hộp %s nhưng bảng chỉ ghi nhận bán %d hộp. "
				"Anh chị kiểm lại số hộp trên dòng khai."
				% (da_khai[hop], hop, ban)
			)
	return nhac


def san_luong_theo_ma(cac_dong):
	"""Tong san luong bep lam duoc, cong theo tung ma hang. THUAN.

	cac_dong: list dict co ma_hang, so_luong.

	Tra dict RONG neu chua ai nhap ngay nao - luc do o "San xuat" go tay giu
	nguyen hieu luc, giong het cach o "Tong nha in giao" ung xu voi cac dot.
	"""
	ra = {}
	for x in cac_dong or []:
		ma = str((x or {}).get("ma_hang") or "").strip()
		if not ma:
			continue
		ra[ma] = ra.get(ma, 0) + cint((x or {}).get("so_luong"))
	return ra


def nguon_cung(san_xuat, nha_in_giao):
	"""Tong nguon cung cua mot dong. THUAN.

	Anh Viet chot 21/08/2026: **cong hai nguon**, vi chung khong trung nhau.
	Nha in giao VO HOP, bep lam RUOT BANH. Mot dong hop thi o bep bang 0,
	mot dong banh le thi o nha in bang 0. Cong lai la con so dung cho ca hai.

	Truoc ban nay chi co mot o "San xuat" gom ca hai thu, nen khong nhin ra
	duoc hop dang thieu vi nha in giao thieu hay vi bep chua lam kip.
	"""
	return cint(san_xuat) + cint(nha_in_giao)


def ma_la_hop(dinh_muc):
	"""Tap cac ma hang la HOP, tuc co mat o cot ma_hop cua dinh muc. THUAN."""
	ra = set()
	for m in dinh_muc or []:
		hop = str((m or {}).get("ma_hop") or "").strip()
		if hop:
			ra.add(hop)
	return ra


def tach_ma_loai_tru(chuoi):
	"""Doc o Ma loai tru thanh mot tap ma, viet HOA het. THUAN.

	O do la Small Text, moi dong mot ma, nguoi go tay duoc nen phai chiu duoc
	dong trong, khoang trang thua, dau phay, va chu thuong.
	"""
	ra = set()
	for khuc in str(chuoi or "").replace(",", "\n").split("\n"):
		ma = khuc.strip().upper()
		if ma:
			ra.add(ma)
	return ra


def them_ma_loai_tru(chuoi, ma):
	"""Them mot ma vao o Ma loai tru, tra ve chuoi moi. THUAN.

	Giu nguyen thu tu cac ma da co roi moi noi ma moi vao cuoi, de nguoi doc
	thay duoc cai nao bi loai truoc cai nao sau. Ma da co thi khong them lan
	hai.
	"""
	ma = str(ma or "").strip().upper()
	cu = []
	for khuc in str(chuoi or "").replace(",", "\n").split("\n"):
		x = khuc.strip().upper()
		if x and x not in cu:
			cu.append(x)
	if ma and ma not in cu:
		cu.append(ma)
	return "\n".join(cu)


def ma_co_nguon_cung(dong):
	"""Tap ma hang DA duoc khai nguon cung. THUAN.

	dong: list dict co ma_hang, san_xuat, nha_in_giao.

	"Da khai" nghia la co nguoi go mot con so lon hon 0 vao mot trong hai o
	nguon cung. Khac han "con lai bang 0": con 0 la biet ro khong con cai
	nao, chua khai la KHONG BIET. Hai chuyen do phai xu ly nguoc nhau, xem
	ghep_duoc_tu_ruot.
	"""
	ra = set()
	for d in dong or []:
		d = d or {}
		ma = str(d.get("ma_hang") or "").strip()
		if ma and nguon_cung(d.get("san_xuat"), d.get("nha_in_giao")) > 0:
			ra.add(ma)
	return ra


def ruot_thieu_nguon(dinh_muc, khong_tran=None, co_nguon=None):
	"""Moi hop con bao nhieu ruot chua khai nguon cung. THUAN.

	Tra {ma_hop: so ruot bi bo qua}. Chi cac hop co ruot bi bo qua moi co mat.

	Man hinh PHAI hien con so nay khi no lon hon 0: luc do phep ghep dang
	tinh thieu mot thanh phan, nen so hop ghep duoc la so LAC QUAN chu chua
	chac dung. Im lang o day la dung cai bay ma ca muc nay sinh ra de chan.
	"""
	khong_tran = khong_tran or set()
	co_nguon = co_nguon or set()
	ra = {}
	for m in dinh_muc or []:
		m = m or {}
		hop = str(m.get("ma_hop") or "").strip()
		banh = str(m.get("ma_banh") or "").strip()
		if not hop or not banh or cint(m.get("so_luong")) <= 0:
			continue
		if banh in khong_tran and banh not in co_nguon:
			ra[hop] = ra.get(hop, 0) + 1
	return ra


def ghep_duoc_tu_ruot(dinh_muc, con_cua_banh, khong_tran=None, co_nguon=None):
	"""Ruot con lai ghep duoc THEM bao nhieu hop nua, theo tung ma hop. THUAN.

	dinh_muc      : list dict co ma_hop, ma_banh, so_luong
	con_cua_banh  : dict {ma_banh: so con ban duoc cua banh le do}
	khong_tran    : tap ma banh mang co "khong dat tran"
	co_nguon      : tap ma banh DA khai nguon cung (xem ma_co_nguon_cung)

	Tra dict {ma_hop: so hop}. Ma hop nao KHONG co rang buoc ruot nao thi
	KHONG co mat trong dict - de ben goi phan biet duoc "ghep duoc 0 hop" voi
	"khong biet, khong rang buoc".

	LUAT BO QUA, sua ngay 24/08/2026
	--------------------------------
	Anh Viet: *"so ban duoc ma de la 1557 la sai ban chat roi, so ban duoc
	xem o tab Co the ban la so hop con du co the ban duoc trong ngay hom do
	ma thoi, tinh tu may cai banh san xuat ben duoi, ghep duoc tong bao
	nhieu hop, roi tru di cac so da dat."*

	Ban truoc bo qua MOI ruot mang co khong_tran. Ly do luc do la that: banh
	80g trong MOONGARDEN va MOONLAPIS chua co lo rieng nen nguon cung cua
	chung bang 0, de vao phep lay nho nhat thi moi hop deu ra 0 - chan sai
	chu khong phai chan dung.

	Nhung tu khi bep nhap san luong theo tung ngay thi nhung banh do CO so
	that. Bo qua chung nua la bo qua dung cai rang buoc chat nhat: ngay
	24/08/2026 vo hop con 1.557 ma ruot chi ghep duoc 15, man hinh bay 1.557
	cho sales up sale - lech 1.542 hop.

	Luat moi tach dung hai chuyen ma ban cu gop lam mot:

	    chua khai nguon cung  -> KHONG BIET  -> bo qua, va dem vao
	                                            ruot_thieu_nguon de man hinh
	                                            noi ro la so dang lac quan
	    da khai nguon cung    -> BIET ro     -> chan, du con 0 hay am

	Co khong_tran van giu nguyen viec cu cua no o cho khac: khong cho mot
	banh chi lam theo hop lam hong phep chan ban lo (con_sau_khi_them) va
	phep canh bao sap het. Hai viec do khac han viec dem xem ghep duoc may
	hop, va gop chung lai chinh la loi cua ban cu.

	Khong tru hai lan: con_cua_banh da tru phan nam trong hop da ban roi
	(cot trong_hop), nen day dung la so banh le CON TU DO.
	"""
	khong_tran = khong_tran or set()
	co_nguon = co_nguon or set()
	ra = {}
	for m in dinh_muc or []:
		m = m or {}
		hop = str(m.get("ma_hop") or "").strip()
		banh = str(m.get("ma_banh") or "").strip()
		sl = cint(m.get("so_luong"))
		if not hop or not banh or sl <= 0:
			continue
		if banh in khong_tran and banh not in co_nguon:
			continue
		co = cint((con_cua_banh or {}).get(banh))
		duoc = co // sl if co > 0 else 0
		ra[hop] = duoc if hop not in ra else min(ra[hop], duoc)
	return ra


def con_hop_thuc_te(con_cua_hop, ghep):
	"""So hop THAT SU con ban duoc. THUAN.

	Lay so nho hon giua hai rang buoc:
	  - vo hop con bao nhieu (con_cua_hop, tinh tu o Tong nha in giao)
	  - ruot con ghep duoc bao nhieu (ghep, tra ve tu ghep_duoc_tu_ruot)

	ghep la None nghia la hop chua khai dinh muc, khong co rang buoc ruot nao,
	luc do chi con vo hop noi len. Man hinh phai hien chip canh bao cho truong
	hop do, vi im lang o day la ban lo ma khong ai biet.
	"""
	if ghep is None:
		return cint(con_cua_hop)
	return min(cint(con_cua_hop), cint(ghep))


def con_ban_duoc(san_xuat, da_dat, cho_chot, don_khac, trong_hop=0):
	"""Con ban duoc cua mot dong. THUAN.

	Tra ve so co the AM: am nghia la da ban lo, va con so am do chinh la
	thu de man hinh to do va nhac. Ep ve 0 la giau mat mot
	su that dang co.
	"""
	return (
		cint(san_xuat)
		- cint(da_dat)
		- cint(cho_chot)
		- cint(don_khac)
		- cint(trong_hop)
	)


def con_sau_khi_them(dong, dinh_muc, ma_hang, so_them, doi_ruot=None):
	"""Neu them so_them cai ma_hang nua thi con lai bao nhieu. THUAN.

	Dung de nhac ban lo va de web thoi nhan don moi; khong chan ghi so (QT-35).

	Tra (con_lai, cac_dong_bi_am):
	  con_lai       - so con lai cua CHINH ma do sau khi them
	  cac_dong_bi_am - list (ma, con_lai) cua MOI ma bi am, ke ca banh le bi
	                   hop an di. Ban mot hop co the lam am mot banh le chu
	                   khong am chinh cai hop, va do la cho de bo sot nhat.

	Dong bat co "khong_tran" thi KHONG bao gio vao danh sach am (anh Viet
	chot 18/08/2026). Do la banh chi lam theo hop: banh 80gr trong
	MOONGARDEN va MOONLAPIS khong co lo rieng, tran that nam o so hop. De
	chung mang tran 0 thi ban bat cu hop nao cung bi chan, va day la chan
	sai chu khong phai chan dung.
	"""
	so_them = cint(so_them)
	ban_truoc = {}
	theo_ma = {}
	for d in dong or []:
		d = d or {}
		ma = str(d.get("ma_hang") or "").strip()
		if not ma:
			continue
		theo_ma[ma] = d
		ban_truoc[ma] = (
			cint(d.get("da_dat")) + cint(d.get("cho_chot")) + cint(d.get("don_khac"))
		)
	if ma_hang not in theo_ma:
		# Ma khong nam trong mua nay thi khong bi rang buoc han muc.
		return None, []
	ban_sau = dict(ban_truoc)
	ban_sau[ma_hang] = ban_sau.get(ma_hang, 0) + so_them

	# Phai tinh CA HAI moc, truoc va sau khi them (sua 18/08/2026 sau khi
	# nghiem thu bat duoc). Ban dau chi tinh moc sau roi bao moi dong am, va
	# nhu the la sai nang: HOP MOONGARDEN dang -62 vi chua khai dot nha in,
	# nen ban mot HOP MOONLAPIS cung bi chan kem cau "se lay het HOP
	# MOONGARDEN ben trong hop" - mot cau vo nghia vi MOONGARDEN khong nam
	# trong MOONLAPIS. Mot ma ban lo se chan ca mua.
	#
	# Luat dung: don nay chi bi chan boi nhung dong ma CHINH NO lam xau di.
	# Dong da am san tu truoc va don nay khong dung toi thi khong lien quan.
	# Doi ruot ap len CA HAI moc bang nhau, nen no khong lam lech phep so
	# truoc voi sau. Nhung no lam doi MUC TUYET DOI cua tung dong, ma
	# `con_ban_duoc` doc dung muc do de biet dong nao am.
	chenh = gom_doi_ruot(doi_ruot)
	trong_truoc = ap_doi_ruot(banh_le_trong_hop(dinh_muc, ban_truoc), chenh)
	trong_sau = ap_doi_ruot(banh_le_trong_hop(dinh_muc, ban_sau), chenh)
	am, con_cua_ma = [], None
	for ma, d in theo_ma.items():
		# Nguon cung gop hai o: bep lam va nha in giao (anh Viet chot 21/08/2026).
		sx = nguon_cung(d.get("san_xuat"), d.get("nha_in_giao"))
		dat = d.get("da_dat")
		cho, khac = d.get("cho_chot"), d.get("don_khac")
		con_truoc = con_ban_duoc(sx, dat, cho, khac, trong_truoc.get(ma, 0))
		con_sau = con_ban_duoc(sx, dat, cho, khac, trong_sau.get(ma, 0))
		# v1229: phần chỉnh theo số đếm cộng như nhau vào cả hai mốc.
		con_truoc, con_sau = con_truoc + cint(d.get("bu_dem")), con_sau + cint(d.get("bu_dem"))
		if ma == ma_hang:
			con_sau -= so_them
			con_cua_ma = con_sau
		if con_sau < 0 and con_sau < con_truoc and not cint(d.get("khong_tran")):
			am.append((ma, con_sau))
	return con_cua_ma, am


# --------------------------------------------- bang CO THE BAN theo tung ngay
#
# Anh Viet 22/08/2026: "Cau hinh cac cot y chang nhu man kiem banh hang ngay
# cua banh o va dong bo api de tinh ra so hop banh MOONLAPIS va MOONGARDEN, va
# cac vi banh le co san xuat du cho ngay do de up sale cho khach. So san xuat
# duoc hom do bao nhieu thi bep nhap vao."
#
# Phep o day CHINH LA phep cua vagabond/kiem_banh.py, tung cot mot:
#
#   Ton dau + Bep lam - Da dat - Phat sinh - Cho chot - Kenh khac = Co the ban
#
# Khac dung mot cho, va cho do la ly do phai co ham rieng chu khong goi thang
# ham ben kia: ben theo ngay, ton dau ngay do NGUOI GO TAY theo tung lo NSX,
# vi banh o lam moi sang va de hong. Ben mua vu khong ai go ton dau, vi banh
# trung thu lam mot lot an ca mua - nen may phai CUON tu ngay dau mua den ngay
# dang xem, ngay hom truoc con lai bao nhieu thi ngay hom sau bat dau tu do.
#
# Cuon chu khong lay tong ca mua tru di: sales can biet NGAY DO con du bao
# nhieu de up sale. Ngay 20/09 dat kin ma 21/09 con trong la hai con so khac
# han nhau, tong ca mua khong noi len duoc dieu do.


def cuon_ton_theo_ngay(cac_ngay, mo_so, them_ngay, cam_ngay, dinh_muc,
		chot_ton=None, doi_ruot=None):
	"""Cuon ton qua tung ngay cua mua. THUAN.

	cac_ngay  : list "YYYY-MM-DD" tang dan, tu ngay dau mua den ngay can xem.
	mo_so     : {ma: so co san truoc ngay dau danh sach}
	            banh le -> o "Bep lam truoc khi mo so"
	            hop     -> cac dot nha in da ve TRUOC ngay dau danh sach
	them_ngay : {(ma, ngay): so vao them dung ngay do}
	            banh le -> bep nhap o tab Co the ban
	            hop     -> vo hop nha in giao dung ngay do
	cam_ngay  : {(ma, ngay): {"da_dat", "phat_sinh", "cho_chot", "don_khac"}}
	dinh_muc  : list dict co ma_hop, ma_banh, so_luong
	chot_ton  : {(ma, ngay): so nguoi dem tay} - xem phan duoi

	Tra ve {ngay: {ma: {ton_dau, them, da_dat, phat_sinh, cho_chot, don_khac,
	                    trong_hop, co_the_ban, chot_tay}}}

	Am la duoc phep va la CO Y: am nghia la ngay do da nhan qua tay, va con so
	am chinh la thu can hien mau do. Ep ve 0 la giau mat mot su that dang co.

	CHOT TON DAU NGAY (23/08/2026)
	------------------------------
	Anh Viet: *"cai so ton dau o man kiem banh trung thu CHO PHEP SUA SO DUOC
	de Loan Anh sua so cho khop so ton hien tai"*.

	Co mot dong chot cho (ma, ngay) thi ngay do KHONG cuon tu hom truoc nua ma
	lay thang con so nguoi dem duoc, roi cuon tiep tu do. Nghia la mot lan chot
	cat dut phep cuon tai dung ngay do, y het mot lan kiem ke.

	VI SAO PHAI CHOT CHU KHONG PHAI LUU THANG O "ton_dau": vi ton_dau khong he
	duoc luu o dau ca, no la ket qua cua phep cuon. Ghi len no thi lan cuon ke
	tiep xoa mat, va nguoi go khong hieu vi sao so minh vua nhap bien di.

	O "chot_tay" bat len cho ben goi biet o do la nguoi dem chu khong phai may
	tinh. Man hinh PHAI hien dau do: khong co no thi ba hom sau so venh voi
	phep cuon va khong ai truy duoc vi sao.
	"""
	hop = ma_la_hop(dinh_muc)
	chot = chot_ton or {}
	ma_tat_ca = set(mo_so or {})
	for k in list(them_ngay or {}) + list(cam_ngay or {}) + list(chot):
		ma_tat_ca.add(k[0])

	ton = {ma: cint((mo_so or {}).get(ma)) for ma in ma_tat_ca}
	ra = {}
	for ng in cac_ngay or []:
		# Hop ban trong NGAY NAY an ruot cua chinh ngay nay. Phai tinh truoc
		# vong lap duoi, vi banh le can biet no bi hop an mat bao nhieu.
		ban_hop = {}
		for m in hop:
			c = (cam_ngay or {}).get((m, ng)) or {}
			ban_hop[m] = (
				cint(c.get("da_dat")) + cint(c.get("phat_sinh"))
				+ cint(c.get("cho_chot")) + cint(c.get("don_khac"))
			)
		# Doi ruot cua RIENG ngay nay. Khai ngay 04/09 thi chi ngay 04/09
		# duoc chinh; cac ngay khac giu nguyen dinh muc chuan.
		trong_hop = ap_doi_ruot(
			banh_le_trong_hop(dinh_muc, ban_hop), gom_doi_ruot(doi_ruot, ng)
		)

		o_ngay = {}
		for ma in ma_tat_ca:
			c = (cam_ngay or {}).get((ma, ng)) or {}
			them = cint((them_ngay or {}).get((ma, ng)))
			dd, ps = cint(c.get("da_dat")), cint(c.get("phat_sinh"))
			cc, dk = cint(c.get("cho_chot")), cint(c.get("don_khac"))
			th = 0 if ma in hop else cint(trong_hop.get(ma))
			# Co nguoi dem tay thi lay so cua ho, cat dut phep cuon tai day.
			co_chot = (ma, ng) in chot
			dau = cint(chot[(ma, ng)]) if co_chot else cint(ton.get(ma))
			con = dau + them - dd - ps - cc - dk - th
			o_ngay[ma] = {
				"ton_dau": dau, "them": them, "da_dat": dd, "phat_sinh": ps,
				"cho_chot": cc, "don_khac": dk, "trong_hop": th, "co_the_ban": con,
				"chot_tay": 1 if co_chot else 0,
			}
			ton[ma] = con
		ra[ng] = o_ngay
	return ra


def ghep_theo_ngay(o_ngay, dinh_muc, khong_tran=None, co_nguon=None):
	"""Them hai cot ghep_duoc va con_thuc_te cho cac dong HOP cua mot ngay. THUAN.

	o_ngay: mot ngay lay ra tu cuon_ton_theo_ngay. Sua tai cho roi tra ve chinh
	no, de ben goi khoi phai gan lai.

	Vi sao hop phai co hai cot: vo hop con 300 ma ruot chi ghep duoc 40 thi so
	ban duoc that la 40. Chi nhin mot cot la ban lo ma khong ai biet - dung cai
	bay ma con_hop_thuc_te sinh ra de chan.
	"""
	hop = ma_la_hop(dinh_muc)
	con_banh = {
		ma: cint(o.get("co_the_ban")) for ma, o in (o_ngay or {}).items() if ma not in hop
	}
	ghep = ghep_duoc_tu_ruot(dinh_muc, con_banh, khong_tran or set(), co_nguon or set())
	thieu = ruot_thieu_nguon(dinh_muc, khong_tran or set(), co_nguon or set())

	# Hop nao CO khai dinh muc, du ruot cua no co dat tran hay khong. Phai tach
	# ra khoi co "ruot_khong_rang_buoc", vi hai chuyen nay khac han nhau ma ban
	# truoc gop lam mot va noi SAI (anh Viet bat duoc 22/08/2026):
	#
	#   chua khai gi ca        -> canh bao that, phai di khai dinh muc
	#   khai roi, ruot khong dat tran -> binh thuong, banh 80g chi lam theo hop
	#                                    nen chi so vo hop chan duoc
	#
	# MOONGARDEN khai du 5 ruot, ca 5 deu mang co khong_tran. Ban truoc 24/08/2026
	# thi ghep_duoc_tu_ruot bo qua het va tra ve None, man hinh doc None thanh
	# "chua khai dinh muc" - noi oan cho nguoi da khai. Tu 24/08 thi nam ruot do
	# deu da co san luong bep nhap nen chung chan binh thuong, va None chi con
	# nghia la that su khong co rang buoc nao.
	co_dinh_muc = set()
	for m in dinh_muc or []:
		h = str((m or {}).get("ma_hop") or "").strip()
		if h:
			co_dinh_muc.add(h)

	for ma, o in (o_ngay or {}).items():
		if ma in hop:
			g = ghep.get(ma)
			o["la_hop"] = 1
			o["ghep_duoc"] = cint(g) if g is not None else 0
			o["con_thuc_te"] = con_hop_thuc_te(o.get("co_the_ban"), g)
			o["ruot_khong_rang_buoc"] = 1 if g is None else 0
			o["chua_khai_dinh_muc"] = 0 if ma in co_dinh_muc else 1
			# So ruot bi bo qua vi chua ai khai nguon cung. Lon hon 0 nghia la
			# so ghep duoc dang LAC QUAN, con thieu mot thanh phan chua biet.
			o["ruot_thieu_nguon"] = cint(thieu.get(ma))
		else:
			o["la_hop"] = 0
			o["ghep_duoc"] = 0
			o["con_thuc_te"] = cint(o.get("co_the_ban"))
			o["ruot_khong_rang_buoc"] = 0
			o["chua_khai_dinh_muc"] = 0
			o["ruot_thieu_nguon"] = 0
	return o_ngay


def day_ngay(tu_ngay, den_ngay, toi_da=SO_NGAY_TOI_DA):
	"""Danh sach ngay lien tuc "YYYY-MM-DD" tu tu_ngay den den_ngay. THUAN.

	Cat bot dau danh sach neu dai qua toi_da: cuon mot mua vai thang la vai
	tram vong lap tren mot dict nho, khong nang, nhung van phai co tran de
	mot o ngay go nham nam 2019 khong lam treo may chu.
	"""
	a, b = getdate(tu_ngay), getdate(den_ngay)
	if b < a:
		return []
	ra = []
	x = a
	while x <= b:
		ra.append(str(x))
		x = x + timedelta(days=1)
	return ra[-toi_da:] if len(ra) > toi_da else ra


# Anh Viet chot 18/08/2026: "1 ngay toi da co the lam duoc 150-200 hop
# MOONGARDEN thoi, em warning thanh do voi nhung ngay gan full".
#
# 150 dung bang 75 phan tram cua 200, nen thay vi dong cung hai con so vao
# ma nguon, moi dong mang mot o "Tran moi ngay". Sang nam doi hop khac,
# doi so trong o la xong, khong phai sua code va deploy lai.
TY_LE_VANG = 0.75


def muc_tran(so, tran):
	"""0 binh thuong, 1 gan day (vang), 2 day hoac qua (do). THUAN.

	tran <= 0 nghia la dong nay khong theo doi tran ngay.
	"""
	tran = cint(tran)
	so = cint(so)
	if tran <= 0 or so <= 0:
		return 0
	if so >= tran:
		return 2
	if so >= tran * TY_LE_VANG:
		return 1
	return 0


_BO_TU = ("HOP", "BANH", "TRUNG", "THU", "NHAN", "NAM", "GRAM", "GR")


def _khong_dau(s):
	import unicodedata

	s = unicodedata.normalize("NFD", str(s or ""))
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	s = s.replace("đ", "d").replace("Đ", "D").upper()
	# Dau phay dinh vao chu bien "XIU," thanh mot tu khong phai chu cai va
	# lam mat luon chu do. Tach dau ra thanh khoang trang truoc.
	return "".join(c if c.isalnum() else " " for c in s)


def nhan_tu_ten(ten, da_dung=None):
	"""Vai chu ngan de hien trong o lich thang. THUAN.

	O lich thang tren dien thoai rong chung 48 diem anh, khong ke duoc
	"Thap Cam Hai San Sot XO" vao do. Nhung "sales nhin o la biet ngay do
	lam gi" moi la thu anh Viet can, nen phai co nhan ngan.

	da_dung: cac nhan da phat cho dong khac trong cung mua, de khong trung.
	"""
	da_dung = set(da_dung or ())
	tu = [t for t in _khong_dau(ten).split() if t.isalpha() and t not in _BO_TU]
	if not tu:
		tu = [t for t in _khong_dau(ten).split() if t.isalpha()] or ["X"]
	goc = "".join(t[0] for t in tu[:3]) if len(tu) >= 2 else tu[0][:3]
	goc = goc[:4] or "X"
	if goc not in da_dung:
		return goc
	# Trung thi noi dan chu tu chinh cai ten, het chu moi danh so.
	nguon = "".join(tu)
	for n in range(len(goc) + 1, min(len(nguon), 6) + 1):
		if nguon[:n] not in da_dung:
			return nguon[:n]
	for i in range(2, 40):
		if goc[:3] + str(i) not in da_dung:
			return goc[:3] + str(i)
	return goc


def _khoang_unix(tu_ngay, den_ngay):
	"""Tu 0h ngay dau den 23h59 ngay cuoi, gio Viet Nam, ra unix giay."""
	from zoneinfo import ZoneInfo

	vn = ZoneInfo("Asia/Ho_Chi_Minh")
	a, b = getdate(tu_ngay), getdate(den_ngay)
	dau = datetime(a.year, a.month, a.day, tzinfo=vn)
	cuoi = datetime(b.year, b.month, b.day, tzinfo=vn) + timedelta(days=1)
	return int(dau.timestamp()), int(cuoi.timestamp()) - 1


def _keo_don(c, k, dau, cuoi):
	"""Keo het don giao trong khoang mua, lat qua tung trang.

	requests nap TRONG ham chu khong o dau tep, va do la co y (QT-5): may
	chay CI cua GitHub tay khong, khong co requests. Nap o dau tep thi moi ca
	kiem thu nao cham vao mo dun nay deu no ngay tu luc import, du ca do khong
	he goi mang. Ngay 20/08/2026 CI do ba lan vi dung chuyen nay.
	"""
	import requests

	ra = []
	for trang in range(1, MAX_TRANG + 1):
		r = cua_don.qua(requests).get(
			"%s/shops/%s/orders" % (PANCAKE, c.pancake_shop_id),
			params={
				"api_key": k,
				"updateStatus": "estimate_delivery_date",
				"startDateTime": dau,
				"endDateTime": cuoi,
				"page_size": 100,
				"page_number": trang,
			},
			timeout=TIMEOUT,
		)
		r.raise_for_status()
		ds = (r.json() or {}).get("data") or []
		ra.extend(ds)
		if len(ds) < 100:
			break
	return ra


def _ngay_giao(o):
	"""Ngày giao của một đơn Pancake, theo GIỜ VIỆT NAM. Rỗng là không đọc được.

	SỬA 23/08/2026. Hàm này trước đây cắt thẳng `str(v)[:10]` của chuỗi ISO.
	Pancake trả giờ UTC và không khai múi giờ, nên một đơn giao 00:00 ngày
	24/08 giờ Việt Nam mang chuỗi `2026-08-23T17:00:00` và bị xếp vào 23/08.

	Anh Việt bắt được sáng 23/08: đơn trung thu đặt cho ngày 24/08 hiện ở tab
	23/08, ô "Đã đặt" của 23/08 nuốt 37 hộp của ngày hôm sau. Đúng loại lỗi
	đã làm lệch 75 vận đơn hôm 19/08, chỉ khác tệp.

	Nay cả tiệm dùng chung một hàm đọc ngày. Xem vagabond/ngay_pancake.py.
	"""
	from vagabond.ngay_pancake import ngay_giao

	return ngay_giao(o)


def _ngay_tao(o):
	"""Ngày TẠO đơn theo giờ Việt Nam. Rỗng là không đọc được.

	Dùng để tách "Phát sinh" khỏi "Đã đặt": đơn giao hôm nay mà cũng tạo
	trong hôm nay là PHÁT SINH, tạo từ hôm trước là ĐÃ ĐẶT.
	"""
	from vagabond.ngay_pancake import ngay_tao

	return ngay_tao(o)


def _dem(dons):
	"""Gop don thanh bon bang. THUAN tren du lieu Pancake, khong doc CSDL.

	Tra ve:
	  dem_chot  {ma: so}          don da chot
	  dem_cho   {ma: so}          don con trang thai Moi
	  theo_ngay {(ma, ngay): {"chot", "cho", "phat_sinh", "khach", "khach_ps"}}
	  ten, hinh {ma: ...}

	O "chot" van la TONG don da chot cua ngay do, khong tru phan phat sinh -
	bang Lich thang va phep muc_tran dung con so nay tu truoc den nay. O
	"phat_sinh" la phan cua "chot" duoc tao dung trong ngay giao, nen ben goi
	lay "Da dat" bang chot tru phat_sinh. Lam vay de them cot moi ma khong doi
	nghia cua cot cu, tranh phai sua hai noi.
	"""
	dem_chot, dem_cho, theo_ngay, ten, hinh = {}, {}, {}, {}, {}
	for o in dons:
		if o.get("status") in BO_QUA_TT:
			continue
		cho = o.get("status") == 0
		ngay = _ngay_giao(o)
		ps = (not cho) and bool(ngay) and _ngay_tao(o) == ngay
		ten_khach = (o.get("bill_full_name") or "").strip()
		for it in o.get("items") or []:
			vi = it.get("variation_info") or {}
			ma = str(vi.get("display_id") or it.get("variation_id") or "").strip()
			if not ma.upper().startswith(TIEN_TO_MA):
				continue
			sl = int(it.get("quantity") or 0)
			if cho:
				dem_cho[ma] = dem_cho.get(ma, 0) + sl
			else:
				dem_chot[ma] = dem_chot.get(ma, 0) + sl
			if vi.get("name"):
				ten[ma] = vi["name"]
			anh = vi.get("images") or []
			if anh and anh[0]:
				hinh[ma] = anh[0]
			if ngay:
				o_l = theo_ngay.setdefault(
					(ma, ngay),
					{"chot": 0, "cho": 0, "phat_sinh": 0, "khach": [], "khach_ps": []},
				)
				o_l["cho" if cho else "chot"] += sl
				if ps:
					o_l["phat_sinh"] += sl
					if ten_khach and ten_khach not in o_l["khach_ps"]:
						o_l["khach_ps"].append(ten_khach)
				if ten_khach and ten_khach not in o_l["khach"]:
					o_l["khach"].append(ten_khach)
	return dem_chot, dem_cho, theo_ngay, ten, hinh


def _dem_kenh_khac(tu_ngay, den_ngay):
	"""Banh mua vu ban qua kenh khong di qua Pancake, dem tu hoa don ban ra.

	Giong het cach bang theo ngay dang lam, va co y giong den tung dieu kien:

	  docstatus < 2  - bill con NHAP cung tru. Sales bam don giu cho khach
	                   thi cai hop do khong con de ban cho nguoi khac, du
	                   ke toan chua ghi so.
	  vgb_huy = 0    - bill da huy khong con la hang ban ra, khong duoc tru,
	                   khong thi sales dem thieu hang trong kho.
	  nguon khac Pancake - don Pancake da dem tu API o tren roi, dem lai o
	                   day la tru hai lan.
	"""
	ra = {}
	for (ma, _ng), o in _dem_kenh_khac_ngay(tu_ngay, den_ngay).items():
		ra[ma] = ra.get(ma, 0) + cint(o.get("so"))
	return ra


def _dem_kenh_khac_ngay(tu_ngay, den_ngay, tung_bill=None):
	"""Nhu tren nhung TACH THEO TUNG NGAY, kem nhan de sales biet so tu don nao.

	Tra ve {(ma, "YYYY-MM-DD"): {"so": n, "mo_ta": ["GrabFood #GF-441 (2)", ..]}}

	tung_bill (v1229): danh sách để nhận thêm từng dòng [{id, tao, ma, sl, ngay}] cho phép trừ theo số đếm.
	Đọc hỏng thì danh sách nhận {"loi": 1}: không biết khác với không có bill nào.

	Mot nguon duy nhat cho ca hai bang: tong ca mua o tren CONG tu day ra chu
	khong hoi co so du lieu lan hai. Hai duong dem doc lap la hai luat, va hai
	luat se lech nhau vao mot ngay khong ai doan truoc.
	"""
	# v576 (Codex #440): đếm theo NGÀY BÁN GỐC, không theo posting_date.
	# Bill hàng tặng duyệt hôm sau (hay kế toán ghi sổ bill cũ) đổi
	# posting_date sang ngày ghi sổ; đọc posting_date thì bánh đã bán biến
	# khỏi tổng mùa vụ khi ngày ghi sổ ra ngoài mùa, và lại mở bán thêm.
	from vagabond import ngay_ban

	ngay = ngay_ban.bieu_ngay_sql("si")
	try:
		r = frappe.db.sql(
			"""select sii.item_code as ma, """ + ngay + """ as ngay,
			       sum(sii.qty) as sl, si.custom_nguon as nguon,
			       si.custom_pancake_display_id as ma_don, si.name as bill, si.creation as tao
			from `tabSales Invoice Item` sii
			join `tabSales Invoice` si on si.name = sii.parent
			where si.docstatus < 2
			  and ifnull(si.vgb_huy, 0) = 0
			  and """ + ngay_ban.dk_khoang_sql("si") + """
			  and lower(ifnull(si.custom_nguon, '')) not in ('', 'pancake')
			group by sii.item_code, """ + ngay + """, si.name,
			         si.custom_nguon, si.custom_pancake_display_id, si.creation""",
			{"tu": getdate(tu_ngay), "den": getdate(den_ngay)},
			as_dict=True,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "mua_vu: dem kenh khac theo ngay loi")
		if tung_bill is not None:
			tung_bill.append({"loi": 1})
		return {}
	ra = {}
	for d in r:
		ma = str(d.get("ma") or "").strip()
		if not ma.upper().startswith(TIEN_TO_MA):
			continue
		sl = cint(d.get("sl"))
		if sl <= 0:
			continue
		khoa = (ma, str(getdate(d.get("ngay"))))
		if tung_bill is not None:
			tung_bill.append({"id": d.get("bill"), "tao": str(d.get("tao") or "")[:19], "ma": ma, "sl": sl, "ngay": khoa[1]})
		o = ra.setdefault(khoa, {"so": 0, "mo_ta": []})
		o["so"] += sl
		nhan = str(d.get("nguon") or "Kenh khac")
		if d.get("ma_don"):
			nhan += " #" + str(d["ma_don"])
		if sl > 1:
			nhan += " (%d)" % sl
		if nhan not in o["mo_ta"]:
			o["mo_ta"].append(nhan)
	return ra


# ------------------------------------------------------------------ mua vu


@frappe.whitelist()
def danh_sach():
	"""Cac mua vu da lap, mua dang chay len dau."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	ds = frappe.get_all(
		DT,
		fields=["name", "ten_mua", "tu_ngay", "den_ngay", "tinh_trang", "dong_bo_luc"],
		order_by="tu_ngay desc",
		limit_page_length=50,
	)
	hom_nay = getdate()
	for d in ds:
		d["dang_chay"] = 1 if (d["tu_ngay"] <= hom_nay <= d["den_ngay"]) else 0
		d["so_sp"] = frappe.db.count("Vagabond Mua Vu Dong", {"parent": d["name"]})
	return {"ds": ds}


@frappe.whitelist()
def tao_mua(ten_mua=None, tu_ngay=None, den_ngay=None):
	"""Lap mot mua vu moi."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	ten = (ten_mua or "").strip()
	if not ten:
		frappe.throw('Vui lòng đặt tên cho mùa vụ, ví dụ "Trung thu 2026".')
	if frappe.db.exists(DT, ten):
		frappe.throw(
			"Đã có mùa vụ tên \"%s\" rồi. Mở mùa đó ra dùng tiếp, hoặc đặt tên khác." % ten
		)
	a, b = getdate(tu_ngay), getdate(den_ngay)
	if b < a:
		frappe.throw("Ngày kết thúc đang trước ngày bắt đầu. Vui lòng chọn lại hai mốc ngày.")
	if (b - a).days > SO_NGAY_TOI_DA:
		frappe.throw(
			"Mùa vụ dài %d ngày, quá %d ngày nên nhiều khả năng gõ nhầm năm. Vui lòng chọn lại ngày kết thúc." % ((b - a).days, SO_NGAY_TOI_DA)
		)
	doc = frappe.get_doc(
		{"doctype": DT, "ten_mua": ten, "tu_ngay": a, "den_ngay": b, "tinh_trang": "Dang ban"}
	)
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "mua": doc.name}


KHOA_KEO = "vagabond_mua_vu_dang_keo"


def _gianh_khoa(mua, giay=180):
	"""Chi mot luot keo Pancake duoc chay tai mot thoi diem cho mot mua.

	Vi sao can (anh Viet bao 18/08/2026: "bam Dong bo Pancake thi bi dung
	im"): man cu, scheduler va nut bam co the cung goi mot luc. Hai luot
	cung save mot tai lieu thi luot sau nam cho khoa dong CSDL cua luot
	truoc, va nguoi dung ngoi nhin dong ho cat. Gap nhau thi luot sau tra
	so hien co luon, vi no khong them duoc thong tin gi ma van bat cho.
	"""
	try:
		c = frappe.cache()
		k = "%s:%s" % (KHOA_KEO, mua)
		if c.get_value(k):
			return False
		c.set_value(k, "1", expires_in_sec=giay)
		return True
	except Exception:
		# Cache hong thi cu cho chay, khong lay cai phanh de chan ca viec.
		return True


def _tha_khoa(mua):
	try:
		frappe.cache().delete_value("%s:%s" % (KHOA_KEO, mua))
	except Exception:
		pass


@frappe.whitelist()
def xin_dong_bo(mua=None):
	"""Man hinh XIN may chu keo Pancake, va tra ve NGAY, khong doi.

	Anh Viet bao 18/08/2026: bam Dong bo Pancake thi man dung im mai. Doc
	lai ban ghi thi thay may chu chay xong ca ba lan anh bam, ma man van
	nam o khung cho. Nguyen nhan goc: man cu DOI ca luot keo Pancake moi ve
	duoc, ma luot do di ra Internet - mot lan mang chap la trinh duyet treo
	vinh vien vi tu no khong bo cuoc bao gio.

	Nay man ve NGAY bang so trong CSDL, con viec keo giao cho hau truong.
	Man khong con duong nao de treo nua.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not mua or not frappe.db.exists(DT, mua):
		return {"ok": 0}
	# Nhieu may cung mo man thi cung xin moi 30 giay, va man nao cung xin
	# cho cung mot mua. Chan o day de hang doi khong phinh ra vo ich.
	try:
		c = frappe.cache()
		kx = "vagabond_mua_vu_da_xin:%s" % mua
		if c.get_value(kx):
			return {"ok": 1, "da_xin": 1}
		c.set_value(kx, "1", expires_in_sec=15)
	except Exception:
		pass
	frappe.enqueue(
		"vagabond.mua_vu.dong_bo_mot_mua",
		queue="short",
		timeout=300,
		mua=mua,
	)
	return {"ok": 1}


def dong_bo_mot_mua(mua=None):
	"""Cho hang doi nen goi. Nuot loi de khong lam ban nhat ky moi phut."""
	try:
		_keo_ve(mua)
	except Exception:
		frappe.log_error(
			title="Vagabond: dong bo mua vu %s loi" % mua, message=frappe.get_traceback()
		)


# Nhip THAT SU di ra Pancake, tinh bang giay. Bo lap lich van goi ham nay
# moi phut, nhung ham tu bo qua neu chua toi nhip - de khi Pancake vua mo
# lai thi lan keo dau tien den som chu khong phai doi het mot chu ky dai.
NHIP_TU_DONG = 300  # 5 phut


def dong_bo_tu_dong():
	"""Cho scheduler goi moi phut: quet moi mua DANG BAN.

	Anh Viet 18/08/2026: "cai dum anh ham de dong bo tu dong tu Pancake ve
	de kip thoi bat don moi (va nhung don bi chinh sua, them san pham...)".
	Keo lai ca mua moi lan chu khong keo them, nen don sua o Pancake cung
	ve dung so - khong co duong nao lech.

	PHAI NOI RO: NHIP THAT DA NOI TU 1 PHUT LEN 5 PHUT (27/08/2026), tuc la
	di nguoc mot phan dieu anh Viet chot 18/08. Ly do la con so, khong phai
	y thich.

	Mot lan keo la keo CA MUA - Trung thu 2026 chay tu 01/08 den 27/09 - va
	moi lan keo la nhieu luot goi Pancake, moi luot mot trang 100 don, tran
	dat o 30 trang. Chay moi phut nghia la:

	    60 luot keo moi gio  x  nhieu trang moi luot
	    = hang nghin luot goi Pancake moi gio, hang chuc nghin moi ngay

	chi rieng nhip nay, chua tinh kiem banh, van don, doanh so va tung man
	hinh dang mo. Ngay 26/08 Pancake bat dau tra 403 va chan suot hai ngay:
	don khong ve, hoa don Sales trong, bang kiem banh dung im, va anh Viet
	tuong du lieu bi mat. Do la cai gia that cua nhip mot phut.

	Nam phut van du sat cho viec anh Viet can - bat don moi de khong hua nham
	voi khach - ma nhe hon nam lan. Va khi Pancake dang tu choi thi ham nay
	NGHI HAN cung ca he, khong dap cua deu tay vao cai cua dang dong.
	"""
	# Ca he dang nghi vi Pancake vua tu choi: bo qua nhip nay.
	if pancake_nhip.con_nghi():
		return
	# Chua toi nhip that thi thoi. Moc giu trong bo nho dem, mat thi cung
	# lam la keo som mot lan, khong hai gi.
	try:
		moc = float(frappe.cache().get_value("vgb_mua_vu_keo_luc") or 0)
		if time.time() - moc < NHIP_TU_DONG:
			return
		frappe.cache().set_value("vgb_mua_vu_keo_luc", time.time())
	except Exception:
		pass
	try:
		for ma in mua_dang_chay():
			dong_bo_mot_mua(ma)
		pancake_nhip.ghi_ok()
	except Exception as e:
		# KHONG NUOT. Mot cai hong khong noi ra thi khong ai chua - bai hoc
		# hai ngay 26 va 27/08/2026.
		pancake_nhip.ghi_hong(_loi_pancake(e))
		frappe.log_error(
			title="Vagabond: nhip dong bo mua vu loi",
			message=giau_khoa(frappe.get_traceback()),
		)


def _loi_pancake(e):
	"""Doi mot ngoai le cua thu vien mang thanh cau nguoi doc, va GIAU KHOA.

	Thong diep goc cong nguyen ca duong dan, trong do co khoa API - ngay
	26/08/2026 Sales chup duoc mot man hinh co khoa cua tiem hien chu to.
	"""
	chuoi = giau_khoa(e)
	if "403" in chuoi or "Forbidden" in chuoi:
		return (
			"Pancake đang từ chối lượt gọi (mã 403), thường là do gọi quá dày. "
			"Số của mùa vụ đang là số của lần kéo được gần nhất."
		)
	if "401" in chuoi or "Unauthorized" in chuoi:
		return "Pancake không nhận khoá API. Vào Cài đặt dán lại khoá Pancake."
	if "429" in chuoi:
		return "Pancake chặn vì gọi quá dày (mã 429). Đợi vài phút rồi thử lại."
	return "Chưa kéo được đơn mùa vụ từ Pancake: %s" % chuoi[:120]


@frappe.whitelist()
def dong_bo(mua=None):
	"""Dem lai ca mua tu Pancake: theo san pham va theo tung ngay giao."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	return _keo_ve(mua)


def _keo_ve(mua=None):
	"""Ruot cua dong bo. KHONG kiem quyen - nguoi goi tu kiem."""
	doc = frappe.get_doc(DT, mua)

	# Man hinh cua nhieu nguoi tu goi lien tuc. Vua dong bo trong vong
	# GIAN_CACH_DONG_BO giay thi tra bang luon - keo ca mua nang hon keo
	# mot ngay nhieu, khong nen goi Pancake lien tuc.
	if doc.dong_bo_luc and (now_datetime() - doc.dong_bo_luc).total_seconds() < GIAN_CACH_DONG_BO:
		return bang(mua)

	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		frappe.throw("Chưa điền khoá Pancake trong Cài đặt. Báo bộ phận kỹ thuật để kiểm tra lại.")

	if not _gianh_khoa(mua):
		# Da co luot keo khac dang chay. Doi no thi cho lau ma khong duoc
		# them gi, nen tra so hien co luon.
		return bang(mua)
	try:
		return _keo_that(doc, mua, c, k)
	finally:
		_tha_khoa(mua)


def _ten_tu_item(ma):
	"""Ten san pham lay ben danh muc Item. Rong thi tra chuoi rong.

	Dung cho dong may TU nhat tu hoa don ban ra: nhung dong do khong di qua
	Pancake nen khong co ten kem theo, va bang se hien tro moi ma hang.
	"""
	try:
		return frappe.db.get_value("Item", ma, "item_name") or ""
	except Exception:
		return ""


def _keo_that(doc, mua, c, k):
	"""Phan that su di ra Pancake va ghi lai. Da nam trong khoa."""
	dau, cuoi = _khoang_unix(doc.tu_ngay, doc.den_ngay)
	luc_doc = now_datetime().replace(microsecond=0)
	dons = _keo_don(c, k, dau, cuoi)
	# v1229: kéo đơn mất vài giây tới vài chục giây. Trong lúc đó người khác có thể vừa lưu số đếm hay sản lượng:
	# giữ khoá rồi đọc lại bản ghi, không lưu bản đọc từ trước khi kéo.
	doc = frappe.get_doc(DT, doc.name, for_update=True)
	dem_chot, dem_cho, theo_ngay, ten, hinh = _dem(dons)
	# Kenh khac tach theo ngay, roi CONG len thanh tong ca mua. Mot nguon duy
	# nhat cho ca bang San pham lan bang Co the ban theo ngay.
	tung_bill = []
	khac_ngay = _dem_kenh_khac_ngay(doc.tu_ngay, doc.den_ngay, tung_bill)
	khac = {}
	for (ma_k, _ng_k), o_k in khac_ngay.items():
		khac[ma_k] = khac.get(ma_k, 0) + cint(o_k.get("so"))

	# Giu nguyen dong san pham nguoi da them va SO LUONG SAN XUAT ho da go.
	# Day la o duy nhat nguoi go, dong bo ma xoa mat no la xoa cong viec
	# cua ho.
	# Ma bi nguoi dung bam X gat ra khoi mua. Khong co danh sach nay thi lan
	# dong bo sau lai keo chinh cai ma vua gat ve, va nguoi dung bam X mai
	# khong xong (anh Viet 22/08/2026 voi Banh Ba Trang trong mua Trung thu).
	loai_tru = tach_ma_loai_tru(doc.get("ma_loai_tru"))

	co = {d.ma_hang: d for d in doc.dong}
	for ma in set(list(dem_chot) + list(dem_cho) + list(khac)):
		if ma not in co:
			# CHI hang mua vu moi duoc tu dua vao. Banh thuong ban trong
			# cung khoang ngay thi khong lien quan den han muc mua nay.
			if not ma.upper().startswith(TU_THEM):
				continue
			if ma.upper() in loai_tru:
				continue
			d = doc.append(
				"dong",
				{"ma_hang": ma, "ten_banh": ten.get(ma) or _ten_tu_item(ma), "san_xuat": 0},
			)
			co[ma] = d
		elif not co[ma].ten_banh:
			# Dong may tu nhat tu hoa don ban ra thi khong di qua Pancake nen
			# khong co ten, bang hien tro moi ma hang. Hoi Item de bu vao.
			co[ma].ten_banh = ten.get(ma) or _ten_tu_item(ma)

	for ma, d in co.items():
		d.da_dat = dem_chot.get(ma, 0)
		d.cho_chot = dem_cho.get(ma, 0)
		d.don_khac = khac.get(ma, 0)
		# Anh tu DON chi de bu cho dong CHUA co anh. Khong ghi de: anh trong
		# don la ban chup luc dat, co the cu hon anh Minh Vu vua doi ben danh
		# muc Pancake, va nut "Dong bo tu Pancake" o man Cai dat web da ghi
		# anh moi vao day roi (03/09/2026). De dong nay ghi de la nut do bam
		# xong lan dong bo don ke tiep lai tra ve anh cu.
		if hinh.get(ma) and not str(d.hinh or "").strip():
			d.hinh = hinh[ma]
		kh = []
		for (m, _ng), o_l in theo_ngay.items():
			if m == ma and o_l["cho"]:
				kh.extend(o_l["khach"])
		d.ten_khach_cho = ", ".join(sorted(set(kh)))[:1000]

	# Dung lai bang lich tu dau moi lan dong bo: don doi ngay giao la
	# chuyen thuong, giu dong cu lai thi bang lich ke ra mot ngay khong con
	# don nao.
	# Don kenh khac cung phai co dong lich cua rieng no: mot ma ban tai quay
	# dung mot ngay khong co don Pancake nao thi ngay do van phai hien tren
	# bang Co the ban, khong thi so ban duoc cua ngay do bao thua.
	for (ma_k, ng_k) in khac_ngay:
		theo_ngay.setdefault(
			(ma_k, ng_k),
			{"chot": 0, "cho": 0, "phat_sinh": 0, "khach": [], "khach_ps": []},
		)

	doc.set("lich", [])
	for (ma, ngay), o_l in sorted(theo_ngay.items(), key=lambda x: (x[0][1], x[0][0])):
		o_k = khac_ngay.get((ma, ngay)) or {}
		if not (o_l["chot"] or o_l["cho"] or cint(o_k.get("so"))):
			continue
		# Lich chi ke san pham CO trong bang. Khong loc thi lich mua trung
		# thu ke ca don banh sinh nhat cua ba thang.
		if ma not in co:
			continue
		doc.append(
			"lich",
			{
				"ngay": ngay,
				"ma_hang": ma,
				# "so_luong" van la TONG don da chot cua ngay, giu nguyen nghia
				# cu vi bang Lich thang va phep muc_tran dang dung no. Phan tao
				# trong ngay giao nam rieng o "phat_sinh", nen Da dat cua bang
				# theo ngay = so_luong tru phat_sinh.
				"so_luong": o_l["chot"],
				"phat_sinh": o_l.get("phat_sinh") or 0,
				"ten_khach_ps": ", ".join(o_l.get("khach_ps") or [])[:500],
				"cho_chot": o_l["cho"],
				"ten_khach": ", ".join(o_l["khach"])[:500],
				"don_khac": cint(o_k.get("so")),
				"ten_khach_khac": ", ".join(o_k.get("mo_ta") or [])[:500],
			},
		)

	# v1229: cất đơn cho lần đếm cuối ngày, tính lại tồn đầu theo số đếm. Hỏng thì giữ số cũ, đơn vẫn về đủ.
	from vagabond import mua_vu_dem

	try:
		if not any(x.get("loi") for x in tung_bill):
			mua_vu_dem.sau_dong_bo(doc, mua_vu_dem.dong_don(dons, tung_bill), luc_doc)
	except Exception:
		frappe.log_error(title="Vagabond: chưa tính lại được số đếm bánh mùa", message=frappe.get_traceback())
	doc.dong_bo_luc = now_datetime()
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	# v1161: đơn Pancake cũ đang giữ lượt quà mà huỷ hoặc bỏ hộp thì trả lượt. Đơn ERP tự xét ngay lúc sửa.
	from vagabond import qua_tang_don

	try:
		qua_tang_don.soat_don_cu(dons)
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Vagabond: chưa soát được lượt quà của đơn cũ, mùa %s" % mua, message=frappe.get_traceback())
	return bang(mua)


@frappe.whitelist()
def bang(mua=None):
	"""Du lieu cho man hinh dien thoai."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not frappe.db.exists(DT, mua):
		return {"co_so": 0}
	doc = frappe.get_doc(DT, mua)

	# Bang lich: moi ngay mot dong, cot la san pham. Dung o may chu chu
	# khong o man hinh, de man chi viec ve.
	ngay_co, theo_ngay = [], {}
	for l in doc.lich:
		ng = str(l.ngay)
		if ng not in theo_ngay:
			theo_ngay[ng] = {}
			ngay_co.append(ng)
		theo_ngay[ng][l.ma_hang] = {
			"chot": l.so_luong or 0,
			"cho": l.cho_chot or 0,
			"khach": l.ten_khach or "",
		}

	# Hinh: uu tien anh Pancake keo ve, thieu thi lay anh trong danh muc Mon.
	# Uyen tao Mon truoc roi moi them anh, nen nhieu dong keo ve dung luc
	# chua co anh nao va se mai mai trong neu khong co duong lui nay.
	thieu_anh = [d.ma_hang for d in doc.dong if not str(d.hinh or "").strip()]
	anh_mon = {}
	if thieu_anh:
		for r in frappe.get_all(
			"Item",
			filters={"name": ["in", thieu_anh]},
			fields=["name", "image"],
			limit_page_length=0,
		):
			if r.get("image"):
				anh_mon[r["name"]] = r["image"]

	# Muc canh bao cua tung ngay TINH O DAY chu khong o man hinh (QT-19).
	# Neu man tu tinh thi hai noi cung giu mot luat va se lech nhau vao mot
	# ngay khong ai doan truoc - dung cai bay da lam hong ba viec 16/08.
	tran = {d.ma_hang: cint(d.tran_ngay) for d in doc.dong if cint(d.tran_ngay) > 0}
	muc_ngay, tai_ngay = {}, {}
	for ng, o in theo_ngay.items():
		m, tai = 0, {}
		for ma, t in tran.items():
			so = cint((o.get(ma) or {}).get("chot")) + cint((o.get(ma) or {}).get("cho"))
			if so:
				tai[ma] = so
			m = max(m, muc_tran(so, t))
		muc_ngay[ng] = m
		if tai:
			tai_ngay[ng] = tai

	# Ma nao la hop, va hop nao da khai dinh muc. Tinh o may chu chu khong o
	# man hinh (QT-19): man tu suy la hai noi cung giu mot luat.
	_la_hop = ma_la_hop([m.as_dict() for m in doc.get("dinh_muc") or []])
	# Hop nao con ruot chua ai khai nguon cung. Lon hon 0 nghia la so
	# "ruot ghep duoc" dang lac quan vi thieu mot thanh phan chua biet.
	_thieu_nguon = ruot_thieu_nguon(
		[m.as_dict() for m in doc.get("dinh_muc") or []],
		{d.ma_hang for d in doc.dong if cint(d.khong_tran)},
		ma_co_nguon_cung([d.as_dict() for d in doc.dong]),
	)

	# San luong bep theo ngay, gom lai cho man hinh ve tab moi.
	sl_theo_ngay = {}
	for x in doc.get("san_luong") or []:
		ng = str(x.ngay)
		sl_theo_ngay.setdefault(ng, []).append(
			{
				"ma_hang": x.ma_hang,
				"ten_banh": x.ten_banh or "",
				"so_luong": cint(x.so_luong),
				"nguoi_nhap": x.nguoi_nhap or "",
				"ghi_chu": x.ghi_chu or "",
			}
		)

	from vagabond import mua_vu_dem, qua_tang_don

	_dem_gan = {
		ma: {"ngay": str(x.dem_ngay), "luc": str(x.luc_chot or "")[:16], "nguoi": mua_vu_dem.ten_nguoi(x.nguoi_chot), "so": cint(x.dem_tu) + cint(x.dem_quay), "cho_chot": cint(x.cho_chot)}
		for ma, x in mua_vu_dem.dem_moi_nhat(doc).items()
	}
	return {
		"co_so": 1,
		"mua": doc.name,
		"qua": qua_tang_don.tinh_trang([d.ma_hang for d in doc.dong]),
		"san_luong": [
			{"ngay": ng, "dong": sl_theo_ngay[ng]}
			for ng in sorted(sl_theo_ngay, reverse=True)
		],
		"ten_mua": doc.ten_mua,
		"ma_loai_tru": sorted(tach_ma_loai_tru(doc.get("ma_loai_tru"))),
		"tu_ngay": str(doc.tu_ngay),
		"den_ngay": str(doc.den_ngay),
		"tinh_trang": doc.tinh_trang,
		"dong_bo_luc": str(doc.dong_bo_luc or ""),
		"dong": [
			{
				"ma_hang": d.ma_hang,
				"ten_banh": d.ten_banh or "",
				"hinh": d.hinh or anh_mon.get(d.ma_hang, ""),
				"nhan_ngan": d.nhan_ngan or "",
				"nhom_web": d.get("nhom_web") or "",
				"nhan_size": d.get("nhan_size") or "",
				"loai_web": d.get("loai_web") or "",
				"khong_tran": cint(d.khong_tran),
				"tran_ngay": cint(d.tran_ngay),
				"san_xuat": d.san_xuat or 0,
				"nha_in_giao": d.nha_in_giao or 0,
				"da_dat": d.da_dat or 0,
				"cho_chot": d.cho_chot or 0,
				"don_khac": d.don_khac or 0,
				"trong_hop": d.trong_hop or 0,
				"co_the_ban": d.co_the_ban or 0,
				"ghep_duoc": d.ghep_duoc or 0,
				"con_thuc_te": d.con_thuc_te or 0,
				"bu_dem": cint(d.get("bu_dem")),
				"dem": _dem_gan.get(d.ma_hang),
				"la_hop": 1 if d.ma_hang in _la_hop else 0,
				"ruot_khong_rang_buoc": cint(d.ruot_khong_rang_buoc),
				# Tinh tai cho chu khong luu them mot truong nua: con so nay
				# suy ra duoc tu dinh muc va hai o nguon cung, ma them mot
				# truong la them mot cho co the venh voi phep tinh.
				"ruot_thieu_nguon": cint(_thieu_nguon.get(d.ma_hang)),
				"ten_khach_cho": d.ten_khach_cho or "",
				"ghi_chu": d.ghi_chu or "",
			}
			for d in doc.dong
		],
		# Bang doi ruot, kem cau nhac neu khai lo so hop da ban.
		"doi_ruot": [
			{
				"dong": x.name,
				"ngay": str(x.ngay or ""),
				"ma_hop": x.ma_hop or "",
				"ten_hop": x.ten_hop or "",
				"so_hop": cint(x.so_hop),
				"ma_banh_bot": x.ma_banh_bot or "",
				"ten_banh_bot": x.ten_banh_bot or "",
				"sl_bot": cint(x.sl_bot),
				"ma_banh_them": x.ma_banh_them or "",
				"ten_banh_them": x.ten_banh_them or "",
				"sl_them": cint(x.sl_them),
				"ghi_chu": x.ghi_chu or "",
				"nguoi_khai": x.nguoi_khai or "",
			}
			for x in sorted(
				doc.get("doi_ruot") or [], key=lambda z: (str(z.ngay or ""), z.ma_hop or "")
			)
		],
		"nhac_doi_ruot": soat_doi_ruot(
			[x.as_dict() for x in doc.get("doi_ruot") or []],
			[m.as_dict() for m in doc.get("dinh_muc") or []],
			{
				d.ma_hang: cint(d.da_dat) + cint(d.cho_chot) + cint(d.don_khac)
				for d in doc.dong
			},
		),
		"lich": {
			"ngay": sorted(ngay_co),
			"o": theo_ngay,
			"muc": muc_ngay,
			"tai": tai_ngay,
			"tran": tran,
			"ty_le_vang": TY_LE_VANG,
			# v697: ngày đã bấm Ngưng nhận trên web (nút trong hộp chi tiết ngày) và
			# số đã nhận từng ngày của mã có trần, MỘT phép với cửa nhận đơn web.
			"ngung": _ngay_ngung(doc),
			"da_nhan": _da_nhan_ngay(doc),
		},
		"dot": [
			{
				"ma_hang": x.ma_hang,
				"ten_banh": x.ten_banh or "",
				"so_luong": x.so_luong or 0,
				"ngay_du_kien": str(x.ngay_du_kien or ""),
				"da_ve": cint(x.da_ve),
				"ngay_ve_that": str(x.ngay_ve_that or ""),
				"ghi_chu": x.ghi_chu or "",
			}
			for x in doc.get("dot") or []
		],
		"dinh_muc": [
			{
				"ma_hop": m.ma_hop,
				"ten_hop": m.ten_hop or "",
				"ma_banh": m.ma_banh,
				"ten_banh": m.ten_banh or "",
				"so_luong": m.so_luong or 0,
			}
			for m in doc.get("dinh_muc") or []
		],
	}


# --------------------------------------------- man CO THE BAN theo tung ngay


# Sales mo man ra la thay hom nay va mot tuan toi. Mot tuan chu khong ba ngay
# nhu ben banh o: banh trung thu khach dat truoc ca tuan, va cai sales can
# nhat la nhin thay ngay nao con trong de goi khach doi ngay giao sang do.
SO_NGAY_CHIP = 7


def _mo_so_va_them(doc, cac_ngay):
	"""Do du lieu cua mot mua vu thanh hai bang dau vao cho cuon_ton_theo_ngay.

	Tra ve (mo_so, them_ngay). Cham CSDL nen KHONG thuan, phep tinh that nam
	ben cuon_ton_theo_ngay - mot cho tinh, mot cho kiem (QT-19).
	"""
	dau = cac_ngay[0] if cac_ngay else str(getdate(doc.tu_ngay))
	trong_khoang = set(cac_ngay or [])

	mo_so, them_ngay = {}, {}

	# Banh le: o go tay la ton mo so, cac dong bep nhap la vao them tung ngay.
	# Ma NAO da khai dot nha in. Ma khong co dot nao thi o "Tong nha in giao"
	# go tay GIU NGUYEN HIEU LUC, y het luat cua han_muc_tu_dot ben bang ca mua.
	#
	# Thieu doan nay thi cac dong HOP hien 0 tren bang theo ngay trong khi bang
	# San pham bao 1600, vi mua Trung thu 2026 khong khai dot nao ca, so vo hop
	# la nguoi go thang vao o. Da gap that ngay 22/08/2026.
	co_dot = {
		str((x.ma_hang or "")).strip()
		for x in (doc.get("dot") or [])
		if str((x.ma_hang or "")).strip()
	}

	# Khai HET ma cua mua, ke ca ma dang bang 0. Bo ma 0 di thi san pham do
	# bien mat khoi bang, va sales tuong mua khong co no chu khong phai no
	# dang het - hai chuyen khac han nhau khi dang tu van khach.
	for d in doc.dong:
		mo_so[d.ma_hang] = cint(d.get("sx_dau_mua"))
		if d.ma_hang not in co_dot:
			mo_so[d.ma_hang] += cint(d.get("nha_in_giao"))
	for x in doc.get("san_luong") or []:
		ma = str(x.ma_hang or "").strip()
		if not ma:
			continue
		ng = str(getdate(x.ngay))
		if ng < dau:
			mo_so[ma] = cint(mo_so.get(ma)) + cint(x.so_luong)
		elif ng in trong_khoang:
			them_ngay[(ma, ng)] = cint(them_ngay.get((ma, ng))) + cint(x.so_luong)
		# Ngay sau ngay dang xem thi bo qua: hang chua lam thi chua ban duoc.

	# Hop: vo hop nha in giao. CHI dot DA VE moi tinh, y het han_muc_tu_dot -
	# mot dot hen 25/09 ma hom nay 20/09 thi so hop do chua co that.
	for x in doc.get("dot") or []:
		if not cint(x.da_ve):
			continue
		ma = str(x.ma_hang or "").strip()
		if not ma:
			continue
		ng = str(getdate(x.ngay_ve_that)) if x.ngay_ve_that else ""
		if not ng or ng < dau:
			mo_so[ma] = cint(mo_so.get(ma)) + cint(x.so_luong)
		elif ng in trong_khoang:
			them_ngay[(ma, ng)] = cint(them_ngay.get((ma, ng))) + cint(x.so_luong)

	return mo_so, them_ngay


def _chot_ton_tu_doc(doc, trong_khoang=None):
	"""Doc bang chot ton cua mot mua thanh {(ma, ngay): so}. Cham CSDL.

	Hai dong cung mot (ma, ngay) thi lay dong GO SAU. Chuyen do khong nen xay
	ra vi dat_ton_dau thay tai cho, nhung neu co ai them tay tren Desk thi
	phai co luat ro rang chu khong de may chon bua.
	"""
	ra = {}
	for x in doc.get("chot_ton") or []:
		if not x.ma_hang or not x.ngay:
			continue
		ng = str(getdate(x.ngay))
		if trong_khoang is not None and ng not in trong_khoang:
			continue
		# v1229: số đếm đang lệch, chờ quản lý Sales chốt thì chưa đổi số nào.
		if cint(x.get("cho_chot")):
			continue
		ra[(x.ma_hang, ng)] = cint(x.so_luong)
	return ra


def _ai_chot(doc, trong_khoang=None):
	"""{(ma, ngay): (nguoi_chot, luc_chot)}. De man hinh noi duoc AI go so nay."""
	ra = {}
	for x in doc.get("chot_ton") or []:
		if not x.ma_hang or not x.ngay:
			continue
		ng = str(getdate(x.ngay))
		if trong_khoang is not None and ng not in trong_khoang:
			continue
		if cint(x.get("cho_chot")):
			continue  # v1229: số này chưa có hiệu lực, đừng ghi tên người đếm cạnh số của người khác
		ra[(x.ma_hang, ng)] = (x.nguoi_chot or "", str(x.luc_chot or ""))
	return ra


def _cam_tu_lich(doc, trong_khoang):
	"""Doc bang lich thanh {(ma, ngay): {da_dat, phat_sinh, cho_chot, don_khac}}.

	Dong lich do dong_bo ghi ra, nen ham nay khong goi Pancake: man hinh mo ra
	la co so ngay, khong phai doi mot luot keo vai chuc giay.
	"""
	ra = {}
	for l in doc.get("lich") or []:
		ma = str(l.ma_hang or "").strip()
		ng = str(getdate(l.ngay))
		if not ma or ng not in trong_khoang:
			continue
		ps = cint(l.get("phat_sinh"))
		o = ra.setdefault(
			(ma, ng),
			{"da_dat": 0, "phat_sinh": 0, "cho_chot": 0, "don_khac": 0,
			 "khach": "", "khach_ps": "", "khach_khac": ""},
		)
		# "so_luong" la TONG don da chot cua ngay do, phat_sinh la phan nam
		# trong tong ay. Tru ra moi la Da dat. Kep xuong 0 phong dong lich cu
		# ghi truoc ban nay chua co cot phat_sinh.
		o["da_dat"] += max(0, cint(l.so_luong) - ps)
		o["phat_sinh"] += ps
		o["cho_chot"] += cint(l.cho_chot)
		o["don_khac"] += cint(l.get("don_khac"))
		o["khach"] = l.ten_khach or o["khach"]
		o["khach_ps"] = l.get("ten_khach_ps") or o["khach_ps"]
		o["khach_khac"] = l.get("ten_khach_khac") or o["khach_khac"]
	return ra


@frappe.whitelist()
def bang_ngay(mua=None, ngay=None):
	"""Bang CO THE BAN cua dung mot ngay, cot y het man kiem banh hang ngay.

	Tra ve moi dong day du cac cot: ton dau ngay, bep lam trong ngay, da dat,
	phat sinh, cho chot, kenh khac, va CO THE BAN. Dong HOP co them hai cot
	ruot ghep duoc va con ban duoc that.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not frappe.db.exists(DT, mua):
		return {"co_so": 0}
	doc = frappe.get_doc(DT, mua)

	ng = getdate(ngay) if ngay else getdate()
	# Ngay ngoai khoang mua thi kep vao trong: sales bam nham mot ngay thang
	# sau khong duoc phep tra ve bang rong khong loi giai thich.
	if ng < getdate(doc.tu_ngay):
		ng = getdate(doc.tu_ngay)
	if ng > getdate(doc.den_ngay):
		ng = getdate(doc.den_ngay)

	cac_ngay = day_ngay(doc.tu_ngay, ng)
	trong_khoang = set(cac_ngay)
	mo_so, them_ngay = _mo_so_va_them(doc, cac_ngay)
	cam = _cam_tu_lich(doc, trong_khoang)

	dm = [m.as_dict() for m in doc.get("dinh_muc") or []]
	khong_tran = {d.ma_hang for d in doc.dong if cint(d.khong_tran)}
	# Ruot da khai nguon cung thi van chan duoc so hop, du mang co khong_tran
	# (anh Viet 24/08/2026). Xem ghep_duoc_tu_ruot.
	co_nguon = ma_co_nguon_cung([d.as_dict() for d in doc.dong])
	chot = _chot_ton_tu_doc(doc, trong_khoang)
	ai = _ai_chot(doc, trong_khoang)
	cuon = cuon_ton_theo_ngay(
		cac_ngay, mo_so, them_ngay, cam, dm, chot,
		[x.as_dict() for x in doc.get("doi_ruot") or []],
	)
	# v1229: tối đã đếm thì số còn bán của ngày đó đi theo số đếm, không đợi sang ngày mai mới đổi.
	mai = str(ng + timedelta(days=1))
	dem_toi = {x.ma_hang: x for x in doc.get("chot_ton") or [] if x.get("dem_ngay") and not cint(x.cho_chot) and str(getdate(x.ngay)) == mai}
	for ma, o in (cuon.get(str(ng)) or {}).items():
		if ma in dem_toi:
			o["co_the_ban"] = cint(dem_toi[ma].so_luong)
	o_ngay = ghep_theo_ngay(cuon.get(str(ng)) or {}, dm, khong_tran, co_nguon)

	# Anh va ten lay tu bang san pham, de man nay khong phai hoi them lan nao.
	thong_tin = {
		d.ma_hang: {
			"ten_banh": d.ten_banh or "",
			"hinh": d.hinh or "",
			"nhan_ngan": d.nhan_ngan or "",
			"khong_tran": cint(d.khong_tran),
		}
		for d in doc.dong
	}
	thieu_anh = [ma for ma, t in thong_tin.items() if not str(t["hinh"]).strip()]
	if thieu_anh:
		for r in frappe.get_all(
			"Item",
			filters={"name": ["in", thieu_anh]},
			fields=["name", "image"],
			limit_page_length=0,
		):
			if r.get("image"):
				thong_tin[r["name"]]["hinh"] = r["image"]

	dong = []
	for ma, o in o_ngay.items():
		# Ma bi go khoi mua roi thi khong con la san pham cua mua nay.
		if ma not in thong_tin:
			continue
		c = cam.get((ma, str(ng))) or {}
		t = thong_tin[ma]
		dong.append(
			{
				"ma_hang": ma,
				"ten_banh": t["ten_banh"] or ma,
				"hinh": t["hinh"],
				"nhan_ngan": t["nhan_ngan"],
				"khong_tran": t["khong_tran"],
				"ton_dau": o["ton_dau"],
				# Ba o nay de man hinh hien duoc dau "chot tay" va noi AI go.
				# Khong co chung thi so venh voi phep cuon ma khong ai truy duoc.
				"ton_dau_chot_tay": o.get("chot_tay") or 0,
				"ton_dau_nguoi": (ai.get((ma, str(ng))) or ("", ""))[0],
				"ton_dau_luc": (ai.get((ma, str(ng))) or ("", ""))[1],
				"dem_toi": str(dem_toi[ma].luc_chot or "")[:16] if ma in dem_toi else "",
				"bep_lam": o["them"],
				"da_dat": o["da_dat"],
				"phat_sinh": o["phat_sinh"],
				"cho_chot": o["cho_chot"],
				"don_khac": o["don_khac"],
				"trong_hop": o["trong_hop"],
				"co_the_ban": o["co_the_ban"],
				"la_hop": o["la_hop"],
				"ghep_duoc": o["ghep_duoc"],
				"con_thuc_te": o["con_thuc_te"],
				"ruot_khong_rang_buoc": o["ruot_khong_rang_buoc"],
				"chua_khai_dinh_muc": o["chua_khai_dinh_muc"],
				"ruot_thieu_nguon": o.get("ruot_thieu_nguon") or 0,
				"ten_khach_ps": c.get("khach_ps") or "",
				"ten_khach_cho": c.get("khach") or "",
				"ten_khach_khac": c.get("khach_khac") or "",
			}
		)
	# Hop len truoc, roi den banh le, trong moi nhom xep theo ten cho de doc.
	dong.sort(key=lambda x: (0 if x["la_hop"] else 1, x["ten_banh"]))
	# Cong tac tam ngung ban tren web, dung chung voi man Kiem banh hang ngay
	# (anh Viet 27/08/2026). Chi BAY trang thai len man, khong dung vao phep
	# dem: bang mua vu van phai hien du so that cho bep va sales, chi rieng
	# web dat banh la khong bay ma dang tat.
	tat = tat_ban_web.bang([x["ma_hang"] for x in dong], ngay)
	for x in dong:
		g = tat.get(x["ma_hang"]) or {}
		x["tat_web"] = g.get("tat", 0)
		x["tat_web_den"] = g.get("den_ngay", "")

	return {
		"co_so": 1,
		"mua": doc.name,
		"ten_mua": doc.ten_mua,
		"ngay": str(ng),
		"tu_ngay": str(doc.tu_ngay),
		"den_ngay": str(doc.den_ngay),
		"hom_nay": str(getdate()),
		"so_ngay_chip": SO_NGAY_CHIP,
		"dong_bo_luc": str(doc.dong_bo_luc or ""),
		"dong": dong,
	}


@frappe.whitelist()
def dat_san_luong(mua=None, ngay=None, ma_hang=None, so_luong=0):
	"""Bep go thang so lam duoc cua mot vi trong mot ngay. DAT LAI, khong cong.

	Khac them_san_luong o chinh cho do: them_san_luong cong don vao dong da co,
	dung cho nut "Nhap san luong" khi bep lam hai me sang chieu. Ham nay dung
	cho o so tren bang Co the ban, noi nguoi go dang nhin thay con so cu va go
	de LAY con so do - cong don o day la con so tu nhan doi truoc mat ho.

	So 0 thi xoa dong, de bang khong day nhung dong 0 vo nghia.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = _ban_ghi_mua(mua)
	ma = str(ma_hang or "").strip()
	if not ma:
		frappe.throw("Chưa chọn mã hàng.")
	if not any(d.ma_hang == ma for d in doc.dong):
		frappe.throw("Không thấy mã %s trong mùa này. Bấm Đồng bộ rồi thử lại." % ma)
	ng = getdate(ngay) if ngay else getdate()
	so = max(0, cint(so_luong))

	con, thay = [], False
	for x in doc.get("san_luong") or []:
		if x.ma_hang == ma and getdate(x.ngay) == ng:
			thay = True
			if so <= 0:
				continue
			con.append(
				{"ngay": ng, "ma_hang": ma, "ten_banh": x.ten_banh, "so_luong": so,
				 "nguoi_nhap": frappe.session.user, "ghi_chu": x.ghi_chu}
			)
		else:
			con.append(
				{"ngay": x.ngay, "ma_hang": x.ma_hang, "ten_banh": x.ten_banh,
				 "so_luong": x.so_luong, "nguoi_nhap": x.nguoi_nhap, "ghi_chu": x.ghi_chu}
			)
	if not thay and so > 0:
		ten = ""
		for d in doc.dong:
			if d.ma_hang == ma:
				ten = d.ten_banh or ""
				break
		con.append(
			{"ngay": ng, "ma_hang": ma, "ten_banh": ten, "so_luong": so,
			 "nguoi_nhap": frappe.session.user, "ghi_chu": ""}
		)
	doc.set("san_luong", [])
	for x in con:
		doc.append("san_luong", x)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang_ngay(doc.name, ng)


@frappe.whitelist()
def dat_ton_dau(mua=None, ngay=None, ma_hang=None, so_luong=0, go=0):
	"""Nguoi dem tay chot ton dau ngay cua mot vi. DAT LAI, khong cong.

	Anh Viet 23/08/2026: *"cho phep sua so duoc de Loan Anh sua so cho khop so
	ton hien tai"*.

	`go=1` thi BO chot, tra o do ve cho may tu cuon. Phai co duong go rieng chu
	khong the muon so 0 lam dau hieu: 0 la mot con so dem duoc that su - het
	sach hang - va lan dau ai do dem ra 0 roi thay o nhay ve so may cuon la
	mat long tin vao ca man hinh.

	KHONG cong don. Nguoi go dang nhin thay con so cu ngay tren o va go de LAY
	con so do; cong don o day la con so tu nhan doi truoc mat ho. Cung ly do
	voi dat_san_luong.

	Ghi kem TEN NGUOI va GIO. Day la con so cat dut phep cuon cua ca nhung ngay
	sau no, nen ba hom sau so co venh thi phai truy duoc ai go, luc nao.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = _ban_ghi_mua(mua)
	ma = str(ma_hang or "").strip()
	if not ma:
		frappe.throw("Chưa chọn mã hàng.")
	if not any(d.ma_hang == ma for d in doc.dong):
		frappe.throw("Không thấy mã %s trong mùa này. Bấm Đồng bộ rồi thử lại." % ma)
	ng = getdate(ngay) if ngay else getdate()
	if ng < getdate(doc.tu_ngay) or ng > getdate(doc.den_ngay):
		frappe.throw("Ngày %s nằm ngoài khoảng của mùa này." % ng)

	bo = cint(go) == 1
	# Dem duoc thi khong the ra so am. Con so am tren man la KET QUA cua phep
	# cuon (ban lo), khong phai thu dem duoc, nen khong nhan o day.
	so = max(0, cint(so_luong))

	ten = ""
	for d in doc.dong:
		if d.ma_hang == ma:
			ten = d.ten_banh or ""
			break

	# v1229: sửa đúng dòng của ô này, không dựng lại cả bảng: các dòng khác mang số đếm gốc và danh sách đơn đang giữ.
	co = [x for x in doc.get("chot_ton") or [] if x.ma_hang == ma and getdate(x.ngay) == ng]
	if bo and not co:
		frappe.throw("Ô này đang do máy cuộn ra, chưa ai chốt tay nên không có gì để gỡ.")
	ghi_chu = next((x.ghi_chu for x in co if x.ghi_chu), "")
	# Ô mang số đếm thì chỉ quản lý sửa tay. Người khác gõ ô thường vẫn được, nhưng chỉ đổi bảng theo ngày, không đổi số cả mùa trên web.
	from vagabond import mua_vu_dem

	ql = mua_vu_dem.la_quan_ly()
	if not ql and any(cint(x.ap_mua) for x in co):
		frappe.throw(mua_vu_dem.CAU_CHAN_SUA, frappe.PermissionError)
	for x in co:
		doc.remove(x)
	if not bo:
		doc.append("chot_ton", {
			"ngay": ng, "ma_hang": ma, "ten_banh": ten, "so_luong": so, "nguoi_chot": frappe.session.user,
			"luc_chot": now_datetime(), "ghi_chu": ghi_chu, "ap_mua": 1 if ql else 0,
		})
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang_ngay(doc.name, ng)


SUA_DUOC = {
	"san_xuat",
	# Cung mot o, ten moi. Xem luu_o() de biet vi sao nhan ca hai ten.
	"sx_dau_mua",
	# Them 21/08/2026: o so hop nha in da giao, tach hoi o San xuat cua bep.
	"nha_in_giao",
	"ghi_chu", "tran_ngay", "nhan_ngan", "khong_tran",
	# v693: ba o quyet cach hien tren tab In season cua web (mua_vu_web.py).
	"nhom_web", "nhan_size", "loai_web",
}
LOAI_WEB = ("", "Panettone", "Bûche", "Khác")


@frappe.whitelist()
def luu_o(mua=None, ma_hang=None, truong=None, gia_tri=None):
	"""Sua o So luong san xuat, Tran moi ngay, Nhan ngan, Khong dat tran, Ghi chu.

	Cac cot may dem KHONG sua tay duoc tu day - do la ca ly do phan he nay
	ton tai, y het bang kiem banh theo ngay.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if truong not in SUA_DUOC:
		frappe.throw(
			"Cột này máy tự đếm từ đơn Pancake nên không sửa tay được. Chỉ sửa được "
			"ô Số lượng sản xuất, Trần mỗi ngày, Nhãn ngắn, Không đặt trần, Ghi chú "
			"và ba ô của web: Nhóm trên web, Nhãn size, Loại trên web."
		)
	doc = frappe.get_doc(DT, mua)
	if doc.tinh_trang == "Da dong":
		frappe.throw("Mùa vụ này đã đóng nên không sửa nữa. Mở lại mùa rồi sửa.")
	for d in doc.dong:
		if d.ma_hang == ma_hang:
			if truong in ("san_xuat", "sx_dau_mua"):
				# Hộp chỉ có vỏ từ nhà in; ruột đã đếm ở các dòng bánh lẻ.
				if cint(gia_tri) > 0 and ma_hang in ma_la_hop([m.as_dict() for m in doc.get("dinh_muc") or []]):
					frappe.throw("Hộp chỉ nhận số nhà in giao. Ruột tính từ các dòng bánh lẻ. Đặt Bếp làm của hộp về 0.")
				# O "San xuat" nay CHI DOC, no la tong cua hai thu. Nguoi go
				# vao o do that ra dang dat lai phan "bep lam truoc khi mo so
				# ngay", nen ghi vao dung o do. Man hinh cu goi ten "san_xuat"
				# van chay dung, khoi phai deploy hai ben cung luc.
				d.sx_dau_mua = max(0, cint(gia_tri))
			elif truong == "tran_ngay":
				d.tran_ngay = max(0, cint(gia_tri))
			elif truong == "nhan_ngan":
				d.nhan_ngan = _khong_dau(gia_tri).replace(" ", "")[:6]
			elif truong == "khong_tran":
				d.khong_tran = 1 if cint(gia_tri) else 0
			elif truong == "nhom_web":
				d.nhom_web = " ".join(str(gia_tri or "").split())[:60]
			elif truong == "nhan_size":
				d.nhan_size = " ".join(str(gia_tri or "").split())[:40]
			elif truong == "loai_web":
				if str(gia_tri or "") not in LOAI_WEB:
					frappe.throw("Loại trên web chỉ chọn Panettone, Bûche, Khác hoặc để trống.")
				d.loai_web = str(gia_tri or "")
			else:
				d.ghi_chu = str(gia_tri or "")[:140]
			doc.save()  # giu quyen that cua nguoi dang sua, de con vet ai sua gi
			frappe.db.commit()
			return {"ok": 1, "co_the_ban": d.co_the_ban, "san_xuat": d.san_xuat}
	frappe.throw("Không thấy mã hàng %s trong mùa này. Bấm Đồng bộ rồi thử lại." % ma_hang)


def _da_nhan_ngay(doc):
	"""{ngày: {mã: số đã nhận}} của các mã có Trần mỗi ngày (mua_vu_web.doc_han_ngay)."""
	from vagabond import mua_vu_web

	try:
		_tran, da, _ngung, _ten = mua_vu_web.doc_han_ngay(doc)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đếm được đơn theo ngày cho trần ngày")
		return {}
	ra = {}
	for (ma, ng), so in da.items():
		ra.setdefault(ng, {})[ma] = so
	return ra


def _ngay_ngung(doc):
	from vagabond import mua_vu_web

	return mua_vu_web.doc_ngay_ngung(doc.get("ngay_ngung_web"))


@frappe.whitelist(methods=["POST"])
def ngung_ngay(mua=None, ngay=None, ngung=1):
	"""v697 (anh Việt 27/11/2026): nút "Ngưng nhận ngày này" ở màn Kiểm bánh theo
	mùa, Lịch tháng. Tắt khẩn cấp cả ngày nhận trên web (mọi bánh của mùa) khi đã
	vượt trần đột xuất; bấm lần nữa là mở lại. Sales vẫn nhận tay ngoài web."""
	from vagabond import mua_vu_web
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	ng = mua_vu_web.ngay_tu_iso(ngay)
	if not ng or not mua or not frappe.db.exists(DT, mua):
		frappe.throw("Ngày hoặc mùa không hợp lệ. Tải lại màn Kiểm bánh theo mùa.")
	# Khoá dòng mùa rồi mới đọc danh sách ngày (hai người bấm cùng lúc không mất lượt nào).
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (mua,))
	doc = frappe.get_doc(DT, mua)
	if doc.tinh_trang == "Da dong":
		frappe.throw("Mùa vụ này đã đóng nên không sửa nữa. Mở lại mùa rồi sửa.")
	if (doc.tu_ngay and ng < getdate(doc.tu_ngay)) or (doc.den_ngay and ng > getdate(doc.den_ngay)):
		frappe.throw("Ngày %s nằm ngoài khoảng của mùa này." % ng.strftime("%d/%m/%Y"))
	ds = set(mua_vu_web.doc_ngay_ngung(doc.get("ngay_ngung_web")))
	if cint(ngung):
		ds.add(ng.isoformat())
	else:
		ds.discard(ng.isoformat())
	doc.ngay_ngung_web = "\n".join(sorted(ds))
	doc.save()  # giu quyen that cua nguoi dang sua, de con vet ai ngung ngay nao
	frappe.db.commit()
	return bang(mua)


@frappe.whitelist()
def them_dong(mua=None, ma_hang=None):
	"""Them mot san pham chua co don nao - de sales dat han muc san xuat truoc."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	ma = str(ma_hang or "").strip().upper()
	if not ma:
		frappe.throw("Vui lòng chọn sản phẩm rồi bấm thêm.")
	doc = frappe.get_doc(DT, mua)
	if any(d.ma_hang == ma for d in doc.dong):
		frappe.throw("Sản phẩm %s đã có trong mùa này rồi." % ma)
	ten = frappe.db.get_value("Item", ma, "item_name") or ""
	doc.append("dong", {"ma_hang": ma, "ten_banh": ten, "san_xuat": 0})
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)


@frappe.whitelist()
def xoa_dong(mua=None, ma_hang=None, dong_y_go=0):
	"""Bo mot san pham khoi mua, va ghi ma do vao danh sach loai tru.

	HAI MUC CHAN, KHONG PHAI MOT (anh Viet chot 22/08/2026)
	-------------------------------------------------------
	Don Pancake, tuc da_dat va cho_chot, la LOI HUA VOI KHACH: khach da bam
	dat, don dang chay. Bo dong di la giau mat mot con so dang co that, nen
	van chan cung, khong co duong vong.

	Rieng don_khac thi khac han. No khong phai don, no la con so MAY TU SUY
	ra tu hoa don ban ra trong khoang ngay cua mua. Chinh cho nay sinh ra
	ca bay: Banh Ba Trang la hang Tet Doan Ngo, ban tai quay dung mot cai
	ngay 18/08, mang tien to BASS nen bi may tu keo vao mua Trung thu, roi
	khoa luon khong cho ai go ra. Voi truong hop nay cho go, nhung phai
	truyen dong_y_go=1 de nguoi dung xac nhan mot cau chu khong bam nham.

	Go xong con ghi ma vao o Ma loai tru, neu khong lan dong bo sau lai keo
	dung cai ma vua go ve.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = frappe.get_doc(DT, mua)
	giu, thay = [], None
	for d in doc.dong:
		if d.ma_hang != ma_hang:
			giu.append(d)
			continue
		thay = d
	if thay is None:
		frappe.throw("Không thấy sản phẩm %s trong mùa này." % ma_hang)

	don_that = cint(thay.da_dat) + cint(thay.cho_chot)
	if don_that:
		frappe.throw(
			"Sản phẩm %s đang có %d đơn Pancake nên không bỏ khỏi mùa được. "
			"Muốn ngừng bán thì đặt số Bếp làm và Tổng nhà in giao về 0."
			% (ma_hang, don_that)
		)
	if cint(thay.don_khac) and not cint(dong_y_go):
		frappe.throw(
			"Sản phẩm %s có %d cái đã bán qua kênh khác trong khoảng ngày của mùa. "
			"Đây là số máy tự đếm từ hoá đơn chứ không phải đơn đặt. Xác nhận một lần nữa "
			"nếu món này thực sự không thuộc mùa." % (ma_hang, cint(thay.don_khac))
		)

	doc.set("dong", giu)
	doc.ma_loai_tru = them_ma_loai_tru(doc.get("ma_loai_tru"), ma_hang)
	# Bang lich ke theo ma, khong don thi lich con dong cua mot ma da bi go.
	doc.set("lich", [d for d in (doc.get("lich") or []) if d.ma_hang != ma_hang])
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	_ghi_vet_go(mua, ma_hang, cint(thay.don_khac))
	return bang(mua)


def _ghi_vet_go(mua, ma_hang, so_kenh_khac):
	"""Ghi mot dong Comment len mua, de sau con truy ai go mon nao luc nao.

	QT-20: khong xoa vinh vien ma khong de lai vet. O Ma loai tru cho biet
	ma nao bi go, nhung khong cho biet ai go va luc nao.
	"""
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": DT,
				"reference_name": mua,
				"content": "Gỡ sản phẩm %s khỏi mùa và thêm vào danh sách loại trừ. "
				"Số đã bán qua kênh khác lúc gỡ: %d." % (ma_hang, so_kenh_khac),
			}
		).insert(ignore_permissions=True)
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "mua_vu: ghi vet go san pham")


@frappe.whitelist()
def doi_tinh_trang(mua=None, tinh_trang=None):
	"""Dong mua khi ban xong, hoac mo lai de sua."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	tt = str(tinh_trang or "").strip()
	if tt not in ("Dang ban", "Da dong"):
		frappe.throw("Tình trạng phải là Đang bán hoặc Đã đóng.")
	frappe.db.set_value(DT, mua, "tinh_trang", tt)
	frappe.db.commit()
	return {"ok": 1, "tinh_trang": tt}


@frappe.whitelist()
def tim_san_pham(tu_khoa="", mua=None):
	"""Goi y san pham de them vao mua. Uu tien hang mua vu (BASS)."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	from vagabond import tim_kiem

	q = str(tu_khoa or "").strip()
	loc = {"disabled": 0}
	if not q:
		loc["item_code"] = ["like", "BASS%"]
	ds = frappe.get_all(
		"Item",
		# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
		filters=tim_kiem.them_loc(loc, "Item", q, ["name", "item_name"]),
		fields=["name", "item_name"],
		limit_page_length=40,
		order_by="name desc",
	)
	da_co = set()
	if mua and frappe.db.exists(DT, mua):
		da_co = {
			d["ma_hang"]
			for d in frappe.get_all(
				"Vagabond Mua Vu Dong", filters={"parent": mua}, fields=["ma_hang"], limit_page_length=0
			)
		}
	return {
		"ds": [
			{"ma": d["name"], "ten": d["item_name"], "da_co": 1 if d["name"] in da_co else 0}
			for d in ds
			if str(d["name"]).upper().startswith(TIEN_TO_MA)
		]
	}


# ===================================================================
# CHOT CHAN BAN LO (anh Viet chot 18/08/2026)
# ===================================================================
#
# "Tuyet doi khong cho phep ban lo. Muon ban them thi phai cap nhat so
# luong cua cac loai hop de co so ma ban tiep."
#
# Chan o dau, va mot chuyen phai noi ro
# -------------------------------------
# Tu 23/12/2026 (QT-35) so o Kiem banh theo mua chi de THAM CHIEU: bep lam gia
# giam duoc, nen no khong duoc chan luu bill, ghi so hay xuat hoa don dien tu.
# Truoc do co hook chan_ban_lo o before_submit cua Sales Invoice: mot don Buche
# vuot so da khai lam ca bill khong len so va khong ra hoa don. Phep kiem con
# lai chi de nhac tren man va de web thoi nhan don moi cua mon da het.

TT_DANG_BAN = "Dang ban"


def mua_dang_chay(ngay=None):
	"""Cac mua vu dang ban co ngay do nam trong khoang. Tra list ma mua."""
	ng = getdate(ngay) if ngay else getdate()
	return [
		d["name"]
		for d in frappe.get_all(
			DT,
			filters={
				"tinh_trang": TT_DANG_BAN,
				"tu_ngay": ["<=", ng],
				"den_ngay": [">=", ng],
			},
			fields=["name"],
			limit_page_length=0,
		)
	]


def giu_du_ban(doc):
	"""Đặt lại ba ô Dự bán của từng dòng theo cơ sở dữ liệu ngay trước khi lưu.

	Dự bán do màn Kế hoạch mua hàng ghi thẳng từng ô (ke_hoach_mua._ghi_du_ban),
	không qua bản ghi mùa vụ. Mọi đường lưu bản ghi (đồng bộ Pancake, sửa ô, thêm
	sản phẩm, Desk) đều đi qua validate, gọi hàm này, nên không đường nào lưu đè
	số Sales vừa nhập bằng số cũ nó đang cầm. Dòng mới chưa lưu thì bỏ qua.
	"""
	if not doc.get("name") or doc.is_new():
		return
	co = {
		r["name"]: r
		for r in frappe.get_all(
			"Vagabond Mua Vu Dong",
			filters={"parent": doc.name, "parenttype": DT},
			fields=["name", "du_ban", "du_ban_luc", "du_ban_boi"],
			limit_page_length=0,
		)
	}
	for d in doc.get("dong") or []:
		r = co.get(d.get("name"))
		if r:
			d.du_ban = cint(r.get("du_ban"))
			d.du_ban_luc = r.get("du_ban_luc")
			d.du_ban_boi = r.get("du_ban_boi") or ""


def _doc_mua(ma_mua):
	"""Doc dong va dinh muc cua mot mua thanh dict thuan.

	TRA VE MOT BO BA `(dong, dinh_muc, doc)`, khong phai mot ban ghi.
	Cai ten khong noi ra dieu do, va do la mot cai bay that: xem
	`_ban_ghi_mua` ngay ben duoi.
	"""
	doc = frappe.get_doc(DT, ma_mua)
	return (
		[d.as_dict() for d in doc.dong],
		[m.as_dict() for m in doc.get("dinh_muc") or []],
		doc,
	)


def _ban_ghi_mua(ma_mua):
	"""Ban ghi mua vu, de sua roi luu. Nem loi ro neu khong co mua nao.

	VI SAO TACH RIENG KHOI `_doc_mua`
	----------------------------------
	`_doc_mua` tra ve mot BO BA. Cai ten "doc" o dau ham lam nguoi doc tuong
	no tra ve mot ban ghi, va bon ham da viet dung nhu vay:

	    doc = _doc_mua(mua)
	    ... doc.dong ...

	Ket qua: `'tuple' object has no attribute 'dong'`, loi 500. Bon ham
	`dat_san_luong`, `them_san_luong`, `sua_san_luong`, `xoa_san_luong` them
	tu v272 va v274, CHUA TUNG chay duoc mot lan nao. Anh Viet go so san
	xuat tren man Kiem banh theo mua ngay 23/08/2026 moi lo ra.

	Ham nay noi ro no tra cai gi ngay tu ten. Ca kiem trong
	`thu_mua_vu_ngay.py` chot rang moi cho goi `_doc_mua` phai mo ra ba
	bien, de cai bay do khong quay lai duoc.
	"""
	ma = str(ma_mua or "").strip()
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw(
			'Chưa chọn mùa vụ, hoặc mùa "%s" không còn trên hệ thống. Quay lại màn Kiểm bánh theo mùa, vui lòng chọn lại mùa rồi thử lại.' % (ma or "")
		)
	return frappe.get_doc(DT, ma)


def kiem_han_muc(cac_dong_ban, ngay=None, khi_loi=None):
	"""Cac dong hang nay co vuot han muc mua vu nao khong.

	cac_dong_ban: list dict co item_code va qty.

	Tra list cau canh bao, rong nghia la ban duoc. KHONG nem loi o day -
	nguoi goi quyet dinh.

	QT-35 (anh Viet 23/12/2026): so o Kiem banh theo mua chi de THAM CHIEU,
	bep lam gia giam duoc. Khong duoc noi phep nay vao duong ghi so hay xuat
	hoa don cua Sales Invoice; chi dung de nhac va de web thoi nhan don moi.
	"""
	gop = {}
	for r in cac_dong_ban or []:
		ma = str((r or {}).get("item_code") or "").strip()
		sl = cint((r or {}).get("qty"))
		if ma and sl > 0:
			gop[ma] = gop.get(ma, 0) + sl
	if not gop:
		return []

	nhac = []
	for ma_mua in mua_dang_chay(ngay):
		try:
			dong, dinh_muc, _doc = _doc_mua(ma_mua)
			doi_ruot = [x.as_dict() for x in _doc.get("doi_ruot") or []]
		except Exception:
			frappe.log_error(frappe.get_traceback(), "mua_vu: doc mua %s loi" % ma_mua)
			if khi_loi:
				khi_loi()
			continue
		ma_trong_mua = {str(d.get("ma_hang") or "") for d in dong}
		for ma, sl in gop.items():
			if ma not in ma_trong_mua:
				continue
			con, am = con_sau_khi_them(dong, dinh_muc, ma, sl, doi_ruot)
			if con is None:
				continue
			for ma_am, con_am in am:
				ten = _ten_dong(dong, ma_am)
				if ma_am == ma:
					nhac.append(
						"%s chỉ còn %d cái bán được mà đơn này lấy %d cái, thiếu %d. "
						"Vào màn Kiểm bánh theo mùa, thêm đợt hàng mới cho %s nếu "
						"bếp làm thêm."
						% (ten, cint(con) + sl, sl, -cint(con_am), ten)
					)
				else:
					nhac.append(
						"Bán %d %s sẽ lấy hết %s bên trong hộp và thiếu %d cái. Vào màn "
						"Kiểm bánh theo mùa, thêm đợt hàng mới cho %s nếu bếp làm thêm."
						% (sl, _ten_dong(dong, ma), ten, -cint(con_am), ten)
					)
	return nhac


def _ten_dong(dong, ma):
	for d in dong or []:
		if str(d.get("ma_hang") or "") == ma:
			return str(d.get("ten_banh") or ma)
	return ma


@frappe.whitelist()
def kiem_truoc_khi_ban(items=None, ngay=None):
	"""Man POS va man tao don goi truoc khi luu, de nhac som.

	Tra {"duoc": 1} hoac {"duoc": 0, "nhac": [...]}. Chi de NHAC tren man,
	khong noi nao duoc dua vao day de chan ghi so (QT-35).
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if isinstance(items, str):
		try:
			items = json.loads(items)
		except Exception:
			return {"duoc": 1}
	nhac = kiem_han_muc(items, ngay)
	return {"duoc": 0 if nhac else 1, "nhac": nhac}


@frappe.whitelist()
def canh_bao():
	"""Chip do tren trang chu: ma nao con duoi 10 phan tram han muc.

	Anh Viet chot 18/08/2026. Tra ca ma da BAN LO (con so am) len dau, vi do
	la viec phai goi khach ngay hom nay chu khong phai viec de mai.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	ra = []
	for ma_mua in mua_dang_chay():
		try:
			dong, _dm, doc = _doc_mua(ma_mua)
		except Exception:
			continue
		for d in dong:
			# Banh chi lam theo hop khong co tran rieng, nen khong bao gio
			# la "sap het" - tran that cua no nam o dong cai hop.
			if cint(d.get("khong_tran")):
				continue
			sx = cint(d.get("san_xuat"))
			con = cint(d.get("co_the_ban"))
			if sx <= 0 and con >= 0:
				continue
			pt = (con * 100.0 / sx) if sx > 0 else -1
			if con < 0 or pt < NGUONG_CANH_BAO:
				ra.append(
					{
						"mua": ma_mua,
						"ma_hang": d.get("ma_hang"),
						"ten": d.get("ten_banh") or d.get("ma_hang"),
						"san_xuat": sx,
						"con": con,
						"phan_tram": round(pt, 1) if sx > 0 else 0,
						"ban_lo": 1 if con < 0 else 0,
					}
				)
	# Ban lo len truoc, roi den cai con it nhat.
	ra.sort(key=lambda x: (0 if x["ban_lo"] else 1, x["con"]))
	return {
		"so": len(ra),
		"so_ban_lo": len([x for x in ra if x["ban_lo"]]),
		"ds": ra[:20],
		"nguong": NGUONG_CANH_BAO,
	}


# ------------------------------------------------------- dot va dinh muc


@frappe.whitelist()
def them_dot(mua=None, ma_hang=None, so_luong=0, ngay_du_kien=None, ghi_chu=""):
	"""Khai mot dot nha in giao (anh Viet chot 18/08/2026).

	Dot moi khai mac dinh CHUA VE. Sales bam Da ve khi hang that su den kho,
	va chi luc do han muc moi nhich len.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	ma = str(ma_hang or "").strip().upper()
	if not ma:
		frappe.throw("Vui lòng chọn sản phẩm cho đợt này.")
	sl = cint(so_luong)
	if sl <= 0:
		frappe.throw("Số lượng đợt phải lớn hơn 0. Vui lòng nhập lại.")
	doc = frappe.get_doc(DT, mua)
	if doc.tinh_trang != TT_DANG_BAN:
		frappe.throw("Mùa vụ này đã đóng nên không thêm đợt nữa. Mở lại mùa rồi thêm.")
	if not any(x.ma_hang == ma for x in doc.dong):
		frappe.throw(
			"Sản phẩm %s chưa có trong mùa này. Bấm Thêm sản phẩm trước rồi khai đợt." % ma
		)
	ten = frappe.db.get_value("Item", ma, "item_name") or ""
	doc.append(
		"dot",
		{
			"ma_hang": ma,
			"ten_banh": ten,
			"so_luong": sl,
			"ngay_du_kien": getdate(ngay_du_kien) if ngay_du_kien else None,
			"da_ve": 0,
			"ghi_chu": str(ghi_chu or "")[:140],
		},
	)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)


@frappe.whitelist()
def danh_dau_dot_ve(mua=None, chi_so=None, da_ve=1):
	"""Bam Da ve cho mot dot. Day la luc han muc that nhich len."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = frappe.get_doc(DT, mua)
	i = cint(chi_so)
	cac = doc.get("dot") or []
	if i < 0 or i >= len(cac):
		frappe.throw("Không thấy đợt này. Bấm Đồng bộ rồi thử lại.")
	cac[i].da_ve = 1 if cint(da_ve) else 0
	cac[i].ngay_ve_that = getdate() if cint(da_ve) else None
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)


@frappe.whitelist()
def xoa_dot(mua=None, chi_so=None):
	"""Bo mot dot khai nham. Dot DA VE thi khong bo duoc.

	Vi sao chan: dot da ve la hang da nam trong kho va co the da ban ra.
	Bo di la han muc tut xuong duoi so da ban, va bang lap tuc bao ban lo
	mot con so khong ai hieu tu dau ra.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = frappe.get_doc(DT, mua)
	i = cint(chi_so)
	cac = doc.get("dot") or []
	if i < 0 or i >= len(cac):
		frappe.throw("Không thấy đợt này. Bấm Đồng bộ rồi thử lại.")
	if cint(cac[i].da_ve):
		frappe.throw(
			"Đợt này đã đánh dấu hàng về nên không bỏ được. Bấm bỏ dấu Đã về trước, "
			"rồi mới xoá."
		)
	doc.set("dot", [x for k, x in enumerate(cac) if k != i])
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)


@frappe.whitelist()
def them_dinh_muc(mua=None, ma_hop=None, ma_banh=None, so_luong=0):
	"""Khai ruột hộp, không chuyển nguồn bếp thành nguồn nhà in.

	Đổi định mức chỉ đổi lượng ruột cần dùng. Nguồn đã nhập giữ nguyên ở
	validate và các lần migrate sau, kể cả thêm, sửa, xoá qua Desk.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	hop = str(ma_hop or "").strip().upper()
	banh = str(ma_banh or "").strip().upper()
	sl = cint(so_luong)
	if not hop or not banh:
		frappe.throw("Vui lòng chọn cả hộp và bánh lẻ.")
	if hop == banh:
		frappe.throw("Hộp và bánh lẻ không thể là cùng một mã.")
	if sl <= 0:
		frappe.throw("Số bánh trong một hộp phải lớn hơn 0. Vui lòng nhập lại.")
	doc = frappe.get_doc(DT, mua)
	co = {d.ma_hang for d in doc.dong}
	thieu = [x for x in (hop, banh) if x not in co]
	if thieu:
		frappe.throw(
			"Chưa có %s trong mùa này. Bấm Thêm sản phẩm cho nó trước rồi khai định mức."
			% ", ".join(thieu)
		)
	for m in doc.get("dinh_muc") or []:
		if m.ma_hop == hop and m.ma_banh == banh:
			m.so_luong = sl
			doc.flags.ignore_permissions = True
			doc.save(ignore_permissions=True)
			frappe.db.commit()
			return bang(mua)
	doc.append(
		"dinh_muc",
		{
			"ma_hop": hop,
			"ten_hop": frappe.db.get_value("Item", hop, "item_name") or "",
			"ma_banh": banh,
			"ten_banh": frappe.db.get_value("Item", banh, "item_name") or "",
			"so_luong": sl,
		},
	)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)


@frappe.whitelist()
def xoa_dinh_muc(mua=None, ma_hop=None, ma_banh=None):
	"""Bo mot dong dinh muc."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = frappe.get_doc(DT, mua)
	doc.set(
		"dinh_muc",
		[
			m
			for m in (doc.get("dinh_muc") or [])
			if not (m.ma_hop == ma_hop and m.ma_banh == ma_banh)
		],
	)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)
# ===================================================================
# DOI RUOT HOP THEO DON
# ===================================================================
#
# Anh Viet 28/08/2026: *"nhung don hang bi doi ruot do khach yeu cau doi
# banh ben trong thi em huong dan cach xu ly the nao de may dem cho dung
# so banh?"*
#
# Bang dinh muc chi ta duoc hop ban NGUYEN RUOT. Don nao khach doi banh
# thi khai mot dong o day, may cong tru lai phep dem. Xem `gom_doi_ruot`
# de biet vi sao thieu no la sai hai chieu cung luc.


@frappe.whitelist()
def them_doi_ruot(mua=None, ngay=None, ma_hop=None, so_hop=0,
		ma_banh_bot=None, sl_bot=1, ma_banh_them=None, sl_them=1, ghi_chu=""):
	"""Khai mot don doi ruot.

	Bot hoac them deu duoc de trong mot ben: khach chi bo bot mot vi ma
	khong lay gi thay the thi chi khai ben bot.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = _ban_ghi_mua(mua)
	hop = str(ma_hop or "").strip()
	bot = str(ma_banh_bot or "").strip()
	them = str(ma_banh_them or "").strip()
	so = cint(so_hop)
	if not hop:
		frappe.throw("Chưa chọn mã hộp bị đổi ruột.")
	if so <= 0:
		frappe.throw("Số hộp phải lớn hơn 0.")
	if not bot and not them:
		frappe.throw(
			"Phải khai ít nhất một bên: bánh bớt ra, hoặc bánh thêm vào, hoặc cả hai."
		)
	if bot and bot == them:
		frappe.throw("Bánh bớt ra và bánh thêm vào đang là cùng một mã, không có gì đổi.")

	ten = {d.ma_hang: (d.ten_banh or "") for d in doc.dong}
	doc.append("doi_ruot", {
		"ngay": getdate(ngay) if ngay else getdate(),
		"ma_hop": hop,
		"ten_hop": ten.get(hop, ""),
		"so_hop": so,
		"ma_banh_bot": bot,
		"ten_banh_bot": ten.get(bot, ""),
		"sl_bot": cint(sl_bot) if bot else 0,
		"ma_banh_them": them,
		"ten_banh_them": ten.get(them, ""),
		"sl_them": cint(sl_them) if them else 0,
		"ghi_chu": (ghi_chu or "").strip(),
		"nguoi_khai": frappe.session.user,
		"luc_khai": now_datetime(),
	})
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)


@frappe.whitelist()
def xoa_doi_ruot(mua=None, dong=None):
	"""Bo mot dong doi ruot khai nham. Xoa theo TEN DONG chu khong theo noi dung.

	Hai don giong het nhau la chuyen thuong: cung ngay, cung hop, cung vi
	doi. Xoa theo noi dung thi mot lan bam bay mat ca hai.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = _ban_ghi_mua(mua)
	ten = str(dong or "").strip()
	con = [x for x in (doc.get("doi_ruot") or []) if x.name != ten]
	if len(con) == len(doc.get("doi_ruot") or []):
		frappe.throw("Không tìm thấy dòng đổi ruột này. Vui lòng tải lại màn hình.")
	doc.set("doi_ruot", con)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(mua)


# ===================================================================
# SAN LUONG BEP THEO NGAY
# ===================================================================
#
# Bep truong nhap moi ngay mot dong cho tung vi banh le. Tong cac dong nay
# chay vao o "San xuat" cua bang dong. O do KHONG trung voi o "Tong nha in
# giao": nha in giao VO HOP, bep lam RUOT BANH (anh Viet chot 21/08/2026).
#
# Moi ham deu nap lai doc roi luu, de validate chay lai va tinh lai ca ba cot
# co_the_ban, ghep_duoc, con_thuc_te. Khong ham nao tu tinh lay - mot cho tinh.


@frappe.whitelist()
def them_san_luong(mua=None, ngay=None, ma_hang=None, so_luong=0, ghi_chu=""):
	"""Bep nhap so lam duoc cua mot vi trong mot ngay.

	Cung mot ma trong cung mot ngay thi CONG DON vao dong da co, khong tao dong
	thu hai. Bep lam hai me sang chieu thi vao go hai lan, va con so phai cong
	lai chu khong phai de hai dong roi ai do tu cong tay.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = _ban_ghi_mua(mua)
	ma = str(ma_hang or "").strip()
	ng = getdate(ngay) if ngay else getdate()
	so = cint(so_luong)
	if not ma:
		frappe.throw("Chưa chọn mã hàng.")
	ten = ""
	for d in doc.dong:
		if d.ma_hang == ma:
			ten = d.ten_banh or ""
			break
	for x in doc.get("san_luong") or []:
		if x.ma_hang == ma and getdate(x.ngay) == ng:
			x.so_luong = cint(x.so_luong) + so
			x.nguoi_nhap = frappe.session.user
			if ghi_chu:
				x.ghi_chu = ghi_chu
			break
	else:
		doc.append(
			"san_luong",
			{
				"ngay": ng,
				"ma_hang": ma,
				"ten_banh": ten,
				"so_luong": so,
				"nguoi_nhap": frappe.session.user,
				"ghi_chu": ghi_chu or "",
			},
		)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(doc.name)


@frappe.whitelist()
def sua_san_luong(mua=None, ngay=None, ma_hang=None, so_luong=0):
	"""Dat lai so lam duoc cua mot vi trong mot ngay. Go nham thi sua o day."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = _ban_ghi_mua(mua)
	ma = str(ma_hang or "").strip()
	ng = getdate(ngay) if ngay else getdate()
	for x in doc.get("san_luong") or []:
		if x.ma_hang == ma and getdate(x.ngay) == ng:
			x.so_luong = cint(so_luong)
			x.nguoi_nhap = frappe.session.user
			break
	else:
		frappe.throw("Không thấy dòng sản lượng của mã %s ngày %s." % (ma, ng))
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(doc.name)


@frappe.whitelist()
def xoa_san_luong(mua=None, ngay=None, ma_hang=None):
	"""Xoa mot dong san luong. Nguon cung tu giam theo, khong phai sua tay."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	doc = _ban_ghi_mua(mua)
	ma = str(ma_hang or "").strip()
	ng = getdate(ngay) if ngay else getdate()
	con = [
		x for x in (doc.get("san_luong") or [])
		if not (x.ma_hang == ma and getdate(x.ngay) == ng)
	]
	doc.set("san_luong", [])
	for x in con:
		doc.append(
			"san_luong",
			{
				"ngay": x.ngay, "ma_hang": x.ma_hang, "ten_banh": x.ten_banh,
				"so_luong": x.so_luong, "nguoi_nhap": x.nguoi_nhap, "ghi_chu": x.ghi_chu,
			},
		)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return bang(doc.name)
def mo_so_san_luong_ngay(mua=None):
	"""Chỉ nâng ô đầu mùa chưa có giá trị; 0 đã lưu là lựa chọn hợp lệ.

	Không suy đoán lại số đầu mùa từ tổng cũ khi người dùng vừa sửa về 0.
	Danh sách mua (kể cả []) giới hạn đúng bản ghi được giao, dùng cho bench.
	Không commit: dấu chuyển và dữ liệu cùng giao dịch với lượt migrate.
	"""
	doi, can_nhap_lai = 0, []
	cac_mua = frappe.get_all(DT, pluck="name", limit_page_length=0) if mua is None else mua
	for ten in cac_mua:
		doc = frappe.get_doc(DT, ten)
		bep = san_luong_theo_ma([x.as_dict() for x in doc.get("san_luong") or []])
		co_doi = False
		for d in doc.dong:
			if d.get("sx_dau_mua") is not None:
				continue
			cu = cint(d.san_xuat)
			d.sx_dau_mua = max(0, cu - cint(bep.get(d.ma_hang, 0)))
			co_doi = True
			if not cint(d.sx_dau_mua) and bep.get(d.ma_hang):
				can_nhap_lai.append("%s/%s" % (ten, d.ma_hang))
		if co_doi:
			doc.save(ignore_permissions=True)
			doi += 1
	return {"mua_da_doi": doi, "can_nhap_lai": can_nhap_lai}


def chuyen_so_nha_in(mua=None):
	"""Chuyển phần đầu mùa khi ô nhà in thực sự chưa có giá trị.

	0 không chứng minh là chưa chuyển. Các dòng hiện hành đã lưu 0 được giữ
	nguyên, kể cả vừa khai thành hộp qua API, Desk hay nhập dữ liệu. Không tự
	sửa các dòng cũ đã bị cộng đôi vì không biết số nào người dùng đã sửa.

	Chỉ chuyển sx_dau_mua, giữ nguyên bảng sản lượng theo ngày. Phải sửa nguồn
	để validate không cộng lại phần đã chuyển. Ô nhà in do bảng đợt tính thì
	không chuyển vào nó vì validate sẽ ghi đè. Không commit giữa migrate.
	"""
	doi = 0
	cac_mua = frappe.get_all(DT, pluck="name", limit_page_length=0) if mua is None else mua
	for ten in cac_mua:
		doc = frappe.get_doc(DT, ten)
		la_hop = ma_la_hop([m.as_dict() for m in doc.get("dinh_muc") or []])
		co_dot = {x.ma_hang for x in doc.get("dot") or []}
		co_doi = False
		for d in doc.dong:
			if d.ma_hang not in la_hop or d.ma_hang in co_dot:
				continue
			if d.get("nha_in_giao") is not None:
				continue
			phan_dau = cint(d.get("sx_dau_mua"))
			if phan_dau <= 0:
				continue
			d.nha_in_giao = phan_dau
			d.sx_dau_mua = 0
			co_doi = True
		if co_doi:
			doc.save(ignore_permissions=True)
			doi += 1
	return {"mua_da_doi": doi}
# ===================================================================
# CUA CHO TRANG DAT BANH: NHOM "IN SEASON"
# ===================================================================


def _ruot_cua_hop(dinh_muc, ten_theo_ma):
	"""Chuoi mo ta ruot cua tung hop, vi du "2 x Banh 110g, 4 x Banh 80g". THUAN."""
	ra = {}
	for m in dinh_muc or []:
		m = m or {}
		hop = str(m.get("ma_hop") or "").strip()
		banh = str(m.get("ma_banh") or "").strip()
		sl = cint(m.get("so_luong"))
		if not hop or not banh or sl <= 0:
			continue
		ra.setdefault(hop, []).append(
			"%d x %s" % (sl, (ten_theo_ma or {}).get(banh) or banh)
		)
	return {k: ", ".join(v) for k, v in ra.items()}


def _anh_danh_muc_pancake(cac_ma):
	"""{ma: anh dau tien ben danh muc Pancake}, qua bo nho dem nua tieng
	cua kiem_banh. Thieu khoa hay Pancake hong thi tra rong, ben goi lui
	ve anh trong dong."""
	ra = {}
	try:
		from vagabond import kiem_banh
		from vagabond.lib import cfg as _cfg, key as _key

		c = _cfg()
		k = _key(c, "pancake_api_key")
		if not (k and c.pancake_shop_id):
			return ra
		for m in cac_ma or []:
			try:
				anhs = kiem_banh._anh_pancake(c, k, m) or []
			except Exception:
				anhs = []
			if anhs and anhs[0]:
				ra[m] = anhs[0]
	except Exception:
		pass
	return ra


def mua_cho_web():
	"""Ban ghi mua dang chay tren web, hoac None. MOT noi chon mua cho ca tab
	In season (hang_theo_mua) lan phep kiem luc tao don (mua_vu_web.kiem_don).

	Mot mua mot lan. Hai mua cung chay la chuyen hiem va luc do lay mua co
	ngay ket thuc gan nhat, vi do la mua dang gap."""
	cac_mua = mua_dang_chay(getdate())
	if not cac_mua:
		return None
	ten_mua = sorted(
		cac_mua, key=lambda m: str(frappe.db.get_value(DT, m, "den_ngay") or "9999-12-31")
	)[0]
	try:
		return frappe.get_doc(DT, ten_mua)
	except Exception:
		return None


@frappe.whitelist(allow_guest=True)
def hang_theo_mua():
	"""Nhom hang mua vu cho trang dat banh order.thevagabondpatisserie.com.

	KHONG dung chung nguon voi bang kiem banh theo ngay (anh Viet chot
	21/08/2026). Hai bang tra loi hai cau hoi khac han: ben ngay hoi "hom nay
	con bao nhieu cai", ben mua hoi "ca mua nay con bao nhieu cai". Hang mua vu
	mang tien to BASS, ma bang theo ngay chi dem BAWC va BAWS, nen tu truoc toi
	nay banh Trung thu chua bao gio len web.

	So dua ra web la **con_thuc_te**, tuc da lay so nho hon giua vo hop con va
	ruot ghep duoc. Dua co_the_ban ra la ban lo nhung hop ma bep khong con ruot
	de lam.

	Mon het hang van tra ve, kem co het = 1. Man hinh phai HIEN ma khoa nut chu
	khong an di: an di thi khach tuong tiem khong lam mon do, con hien ma khoa
	thi khach biet de hoi dot sau.
	"""
	rong = {"co": 0, "mon": []}
	doc = mua_cho_web()
	if not doc:
		return rong

	from vagabond import mien_phi_km, mua_vu_web

	# v693 (Codex #625): loại hiệu lực của từng mã, cùng phép với lúc tạo đơn.
	loai_theo_ma = mua_vu_web.loai_cua_mua(doc)
	ten_theo_ma = {d.ma_hang: (d.ten_banh or d.ma_hang) for d in doc.dong}
	ruot = _ruot_cua_hop([m.as_dict() for m in doc.get("dinh_muc") or []], ten_theo_ma)
	la_hop = ma_la_hop([m.as_dict() for m in doc.get("dinh_muc") or []])

	ds = frappe.get_all(
		"Item",
		filters={"item_code": ["in", [d.ma_hang for d in doc.dong]]},
		fields=["item_code", "item_name", "image", "standard_rate", "disabled", "is_sales_item"],
		limit_page_length=0,
	)
	it = {x["item_code"]: x for x in ds}
	anh_pancake = _anh_danh_muc_pancake([d.ma_hang for d in doc.dong if not cint(d.khong_tran)])

	mon = []
	for d in doc.dong:
		x = it.get(d.ma_hang) or {}
		# Mon da tat hoac khong phai hang ban ra thi khong bay len web.
		if cint(x.get("disabled")) or not cint(x.get("is_sales_item", 1)):
			continue
		# Banh chi lam theo hop thi khong ban le, khong dua ra web.
		if cint(d.khong_tran):
			continue
		# v1043: ma dong bo tu keo tu don cua mua truoc (banh Noel giao dau nam) thi khong len web.
		if not mua_vu_web.co_ban_tren_web(d.as_dict(), d.ma_hang in la_hop, loai_theo_ma.get(d.ma_hang)):
			continue
		# Anh: tu #367 (25/09/2026) ho so mon ERP truoc de marketing tu tai
		# anh, roi danh muc Pancake, roi anh luu trong dong, roi anh nen. Truoc
		# 03/09/2026 tab nay chi doc anh trong dong, ma dong chi duoc ghi luc
		# keo DON ve, nen Minh Vu doi anh ben Pancake ma web dung im. Thu tu
		# nam o MOT noi cho moi tab, xem vagabond/anh_web.py.
		anh = chon_anh(x.get("image"), [anh_pancake.get(d.ma_hang)], d.hinh,
			ma_hang=d.ma_hang)[0]
		con = cint(d.con_thuc_te)
		mon.append(
			{
				"ma": d.ma_hang,
				"ten": x.get("item_name") or d.ten_banh or d.ma_hang,
				"gia": int(x.get("standard_rate") or 0),
				"anh": anh,
				"con": con if con > 0 else 0,
				"het": 0 if con > 0 else 1,
				"la_hop": 1 if d.ma_hang in la_hop else 0,
				"ruot": ruot.get(d.ma_hang, ""),
				# v693: gop size va luat theo loai (Sales, Marketing dien o dong Mua vu).
				"nhom": " ".join(str(d.get("nhom_web") or "").split()),
				"nhan_size": " ".join(str(d.get("nhan_size") or "").split()),
				"loai": loai_theo_ma.get(d.ma_hang, ""),
			}
		)
	if not mon:
		return rong

	# Hop len truoc banh le, roi trong moi nhom thi con hang len truoc.
	mon.sort(key=lambda m: (-m["la_hop"], m["het"], m["ten"]))
	# v693: `mon` giu nguyen dang phang cho trang con mo tu truoc; `nhom` la cac
	# the cua tab In season (gop size), kem noi dung Marketing nhap o trinh bien tap.
	nhom = mua_vu_web.gom_nhom(mon)
	try:
		mua_vu_web.noi_dung_nhom(nhom)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được nội dung bánh mùa vụ")
	try:
		sot = mua_vu_web.sot_cho_web(doc)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được sốt chấm mùa vụ")
		sot = []
	# v697: trần mỗi ngày và ngày ngưng nhận để trang khách làm mờ ngày đã đủ. Đọc
	# hỏng thì không làm mờ (máy chủ vẫn xét lại dưới khoá ngày lúc tạo đơn).
	try:
		tran, da, ngung, _ten = mua_vu_web.doc_han_ngay(doc)
		han_ngay = mua_vu_web.han_ngay_cho_web(tran, da, ngung, frappe.utils.nowdate())
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được trần ngày mùa vụ")
		han_ngay = None
	return {
		"co": 1,
		"mua": doc.name,
		"ten_mua": doc.ten_mua,
		"den_ngay": str(doc.den_ngay or ""),
		"mon": mon,
		"nhom": nhom,
		"luat": mua_vu_web.luat_mua({k: doc.get(k) for k in ("panettone_thu", "panettone_truoc", "buche_thu", "buche_truoc")}),
		"ten_loai": mua_vu_web.ten_loai_cua_mua(doc),
		"sot": sot,
		"sot_moi_banh": mua_vu_web.SOT_MOI_BANH,
		"han_ngay": han_ngay,
		# 28/12/2026: câu miễn phí giao theo số hộp hiện dưới giá (mien_phi_km.cau_hop).
		"mien_phi_hop": mien_phi_km.hop_cua_mua(doc),
	}
