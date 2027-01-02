"""v533: tự lưu phiếu đang soạn trên máy (48-ban-soan-do.js).

Loan Anh báo anh Việt 27/09/2026: soạn báo giá trên app, lỡ thoát ra hoặc
máy sập nguồn là mất hết. Anh Việt chốt: mọi màn lập phiếu đều phải có bản
nháp tự lưu.

Hành vi chạy thật (gõ, lùi, sập nguồn, mở lại, lưu) nằm ở
hanh_vi/ban_soan_do_533.js. Các ca ở đây chốt những thứ KHÔNG chạy được
trong node mà sai là lặng lẽ mất tính năng:
  - màn lập phiếu nào cũng được bọc, không màn nào bị bỏ quên;
  - tên hàm máy chủ khai là "lưu thành công" có thật trong mã (gõ sai một
    chữ là bản nháp không bao giờ tự xoá sau khi lưu);
  - mọi màn dựng trạng thái ngay trong hàm của nó đều có móc ghép bản nháp;
  - phần 48 nằm sau mọi phần có màn lập phiếu và trước phần đóng vỏ."""
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
BEP = GOC / "vagabond" / "public" / "js" / "bep"
MA48 = (BEP / "48-ban-soan-do.js").read_text(encoding="utf-8")
CAC_PHAN = {p.name: p.read_text(encoding="utf-8") for p in sorted(BEP.glob("*.js")) if p.name != "48-ban-soan-do.js"}
TAT_CA = "\n".join(CAC_PHAN.values())

# Moi man lap phieu phai co ban nhap. Them man lap phieu moi thi them vao day
# VA khai trong 48; bo mot man khoi day phai ghi ly do vao MIEN duoi.
MAN_LAP_PHIEU = [
	"scrBgSua", "scrTvSua", "scrDonBaoGia", "scrStep1", "scrStep2", "scrStep3", "scrStep4",
	"scrXkHuyNew", "scrXkCkNew", "scrRndNew", "scrDsNhapTay", "scrHdTao",
	"scrHdSuaSoLieu", "scrHdGhiSo", "scrVdTao", "scrVdChiPhi", "scrKgTao",
	"scrNccTao", "scrDeNghiChi", "scrHoSoTTTao", "scrHoanUngTao", "scrChiCongTyTao",
	"scrBtLap", "scrNopQuyTao", "scrNopQuySua", "scrCongThucSua", "scrTraTruocTao",
	"scrTiecXuat", "scrEvSua", "scrTqSua", "scrTqLenDon", "scrTqLapDot", "scrBntTao", "scrKPITuKhai",
	"scrXkNbNew", "scrXkTraNew", "scrXkPvNew", "scrRecvDoc",
	"scrNhpDon", "scrMfgDeclare", "scrCntTruocErp",
	"gvtManPhieu",  # v600 Codex #486: phiếu tính giá thử R&D, tên không theo mẫu scr*
	"hoanMoForm", "hoanMoFormDu", "hoanMoFormHuy", "dhMo", "kmSheetCtkm",
	"scrSoDuNap",  # v607 Codex #493 vòng 3: phiếu nạp số dư trả trước, tên không theo mẫu Tao/New
	"scrCrmCd",  # v614 Codex #505: lập chiến dịch CRM (kịch bản, khách, món, Sales), tên không theo mẫu Tao/New
	"scrMauZaloSoan",  # v964: soạn mẫu tin Zalo gửi duyệt (58, sau 48)
	"scrObPhieu",  # v699: phiếu onboard nhân viên mới
	"scrDgtv",  # v702 Codex #636: phiếu đánh giá thử việc
	"scrYc",  # v703: gửi yêu cầu nhân sự (lý do, giờ bổ sung công)
	"scrPpTao",  # v1273: lập phiếu phạt nhân sự
	"scrBdTao",  # v794 Codex #744: phiếu biến động nhân sự (nghỉ việc, đổi lương, chức vụ)
	"scrDxmPhieu",  # v732: đề xuất món mới (tên, nhóm, giá, thành phần)
	"scrBrfSoan",  # v949: brief thiết kế (yêu cầu, chữ bắt buộc, khổ, hạn)
	"scrKmkSoan",  # v954: kế hoạch marketing (tên, Ngày chính, ngân sách)
	"scrTksSoan",  # v956: quán đang chào sỉ (tên, khu vực, hẹn)
	"scrGgaLap",  # v958: đợt giảm giá Food App (mức, ngày, ghi chú)
	"scrTdViTri", "scrTdThemHs",  # v622: thêm, sửa vị trí tuyển dụng; thêm hồ sơ ứng viên tay
	"scrQuyKiem", "scrQuyNop",  # v628 Codex #527 vòng 2: kiểm quỹ, nộp tiền mặt vào ngân hàng
	"scrQuyChotDau",  # v635 Codex #536 vòng 2: chốt số dư đầu quỹ
	"scrGomMua",  # v646 Codex 549: gom yêu cầu mua, số thu mua sửa trước khi chốt
	"scrKeHoachMua",  # v859: kế hoạch mua hàng bánh mùa, số mua sửa trước khi tạo yêu cầu mua
	"scrDuChiXem",  # v653: dự chi công nợ, số trả Uyên sửa trước khi bấm Lưu
	"scrDuChiThem", "scrLichChi",  # v654 Codex #561: form Thêm dự chi, Lịch chi hằng tháng
	"scrDxSua",  # v656: phiếu đề xuất công thức (bánh mới, điều chỉnh)
	"scrSaoKeChoTraTruoc",  # v728 Codex #670: ghi tiền khách trả trước từ dòng sao kê (21, trước 48)
	"scrTbiSua", "scrTbiGhi",  # v838: khai, sửa máy; ghi Vệ sinh, Báo hỏng, Đã sửa (sổ Thiết bị và bảo trì)
	"scrTbiHd",  # v1319: sửa hướng dẫn máy (bài, bước, ảnh)
	"scrTsGiao", "scrTsThu",  # v889 Codex #846: Bàn giao tài sản, Thu về Kho
	"scrHoanCoc",  # v851: yêu cầu hoàn cọc khách vào TK cá nhân Giám đốc (55, sau 48)
	"scrVdCuoc",  # v1360 Codex #1421: ghi cuốc xe đặt ở app của hãng
	"qmtHoSo",  # v890 Codex #850: hồ sơ trừ tiền Meta, ghi chú Marketing gõ trước khi Gửi duyệt (80, sau 48)
]
# Man lap phieu nam o phan SAU 48, duoc duyet tung ten (v600 Codex #486).
# So phan 00-47 da het cho, ma man Phieu tinh gia thu thuoc 53-gia-von-tam.js.
# An toan vi ca app nam trong MOT vo ham: khai bao `function` duoc nang len
# dau vo, nen luc 48 chay `gvtManPhieu = sdBoc(...)` thi ham da co that. Dieu
# kien bat buoc (ca _thu_tu chot): khai bang `function` dung mot lan, va
# khong phan nao ngoai 48 gan lai ten do. Ca "Nap CA app ghep that" cua
# hanh_vi/ban_soan_do_533.js chot them: cuoi luc nap, ten van tro vao ban boc.
SAU_48_DUOC_BOC = {"gvtManPhieu": "53-gia-von-tam.js",
	# v607 Codex #493 vòng 3: màn Nạp tiền trả trước nằm ở 55, cùng lý do và
	# cùng điều kiện như gvtManPhieu ở trên.
	"scrSoDuNap": "55-so-du-tra-truoc.js",
	# v851: màn Hoàn cọc cho khách ở 55, cùng điều kiện như scrSoDuNap.
	"scrHoanCoc": "55-so-du-tra-truoc.js",
	# v890 Codex #850: hồ sơ trừ tiền Meta ở 80, cùng điều kiện như scrSoDuNap.
	"qmtHoSo": "80-chi-phi-meta.js",
	# v614 Codex #505: màn Chiến dịch ở 58, cùng điều kiện. Không móc sdGhep
	# (luật phần sau 48): ghép bản nháp bằng dat() vào crmCdKhoiPhuc.
	"scrCrmCd": "58-crm.js",
	# v964: màn Soạn mẫu tin Zalo cuối 58, ghép bằng dat() vào mzKhoiPhuc.
	"scrMauZaloSoan": "58-crm.js",
	# v622: hai màn lập phiếu của Tuyển dụng ở 60, cùng điều kiện như scrCrmCd:
	# ghép bản nháp bằng dat() vào tdVtKhoiPhuc, tdHsKhoiPhuc, không móc sdGhep.
	"scrTdViTri": "60-tuyen-dung.js", "scrTdThemHs": "60-tuyen-dung.js",
	# v628 Codex #527 vòng 2: hai màn lập phiếu của Quỹ tiền mặt ở 62. Trạng thái đặt
	# lại ở nút mở màn chứ không trong hàm màn, nên dat() ghi thẳng vào biến màn.
	"scrQuyKiem": "62-quy-tien-mat.js", "scrQuyNop": "62-quy-tien-mat.js",
	# v635 Codex #536 vòng 2: màn chốt số dư đầu quỹ ở 62, cùng điều kiện như scrQuyKiem.
	"scrQuyChotDau": "62-quy-tien-mat.js",
	# v646 Codex 549: màn Gom yêu cầu mua ở 70, ghép bằng dat() vào gmKhoiPhuc.
	"scrGomMua": "70-gom-mua.js",
	# v859: màn Kế hoạch mua hàng nằm cuối 70 (số phần đã hết), ghép bằng dat() vào khmKhoiPhuc.
	"scrKeHoachMua": "70-gom-mua.js",
	# v653: màn Dự chi công nợ ở 71, ghép bằng dat() vào dcnKhoiPhuc theo mã đợt.
	"scrDuChiXem": "71-du-chi.js",
	# v654 Codex #561: form Thêm, Sửa dự chi và Lịch chi hằng tháng ở 71, ghép bằng
	# dat() vào LDC.form, ldcKhoiPhuc, LDC.lichForm.
	"scrDuChiThem": "71-du-chi.js", "scrLichChi": "71-du-chi.js",
	# v656: Phiếu đề xuất công thức ở 72, ghép bằng dat() vào dxKhoiPhuc, màn tự
	# ghép lúc dựng (không móc sdGhep).
	"scrDxSua": "72-de-xuat-cong-thuc.js",
	# v699: Phiếu onboard ở 82, ghép bằng dat() vào obKhoiPhuc, màn tự ghép lúc dựng.
	"scrObPhieu": "82-onboard.js",
	# v702 Codex #636: Phiếu đánh giá thử việc ở 84, ghép bằng dat() vào dgKhoiPhuc, màn tự ghép lúc dựng.
	"scrDgtv": "84-thu-viec.js",
	# v703: gửi yêu cầu nhân sự ở 87, ghép bằng dat() vào ycKhoiPhuc, màn tự ghép lúc dựng.
	"scrYc": "87-cham-cong.js",
	# v794 Codex #744: phiếu biến động nhân sự ở 94, ghép bằng dat() vào bdKhoiPhuc, màn tự ghép lúc dựng.
	"scrBdTao": "94-nhan-su-them.js",
	"scrPpTao": "94-nhan-su-them.js",
	# v732: phiếu Đề xuất món mới ở 95, ghép bằng dat() vào dxmKhoiPhuc, màn tự ghép lúc dựng.
	"scrDxmPhieu": "96-de-xuat-mon.js",
	# v949: Brief thiết kế ở 75, ghép bằng dat() vào brfKhoiPhuc, màn tự ghép lúc dựng.
	"scrBrfSoan": "75-bai-dang.js",
	# v954: Kế hoạch marketing cũng ở 75, cùng cách ghép (kmkKhoiPhuc).
	"scrKmkSoan": "75-bai-dang.js",
	# v956: Tìm khách sỉ ở 64, cùng cách ghép (tksKhoiPhuc).
	"scrTksSoan": "64-banh-si.js", "scrGgaLap": "80-chi-phi-meta.js"}
# Man ten giong man lap phieu nhung CO Y khong boc, kem ly do.
MIEN = {
	# v662: bài đăng mạng xã hội tạo bản nháp trên máy chủ ngay khi mở, tự lưu sau mỗi lần gõ (bai_dang.luu).
	"scrBaiDangSoan": "bài đăng tự lưu lên máy chủ sau mỗi lần gõ, có đếm lần lưu",
	"scrKkNew": "kiểm kê đã tự lưu lên máy chủ mỗi 3 giây",
	# v711: màn chỉ chọn MỘT ngày chi rồi bấm soạn; không có ô gõ nào để mất. Đợt soạn ra lưu ngay trên máy chủ.
	"scrDuChiSoan": "chỉ chọn một ngày chi rồi bấm soạn, đợt soạn ra lưu ngay trên máy chủ",
	# v780: chỉ tích chọn hồ sơ có sẵn rồi bấm Lập lô, lô lưu ngay trên máy chủ.
	"scrLoChiTao": "chỉ tích chọn hồ sơ có sẵn rồi bấm Lập lô, lô lập ra lưu ngay trên máy chủ",
	# v890 Vagabond Atelier (#825): màn chỉ có một ô câu ngắn; bản nháp cấu hình giữ trong ATL suốt phiên, app chỉ đọc, không lập chứng từ.
	"scrAtelierTao": "một câu ngắn, cấu hình nháp giữ trong bộ nhớ phiên, app chỉ đọc không lập chứng từ",
	# v917 App AI: lời dặn ngắn, cấu hình nháp giữ trong ATLAI suốt phiên, app chỉ đọc không lập chứng từ.
	"scrAtlAiTao": "lời dặn ngắn, cấu hình nháp giữ trong bộ nhớ phiên, app chỉ đọc không lập chứng từ",
	"scrMfgNew": "danh sách lệnh do máy tính từ nhu cầu, mở lại là tính lại; bấm tạo là tạo lệnh ngay",
	"scrPhLap": "chỉ là màn chọn loại việc và chọn đơn, form hoàn tiền phía sau đã có bản nháp",
	"scrNhapSaoKe": "nhập tệp sao kê, không có ô gõ tay",
	# v975: thẻ Tạo đơn của Chat tư vấn khách mở ngoài chat; htkLuuNhap lưu từng lần gõ lên máy chủ theo Sales.
	"scrTaoDonNgoai": "thẻ Tạo đơn tự lưu nháp lên máy chủ sau mỗi lần gõ, mở lại còn đủ",
	"scrHuongDanSoan": "soạn hướng dẫn, không phải lập phiếu",
	"scrDiemBanSua": "màn cài đặt", "scrHangSua": "màn cài đặt", "scrMayInSua": "màn cài đặt",
	"scrPtSua": "màn cài đặt", "scrTaiKhoanSua": "màn cài đặt",
	# v741 Mời nhân viên: danh sách và màn chữ dán Zalo không có ô gõ. Form mời năm ô gửi một lần, chữ đã
	# gõ giữ trong bộ nhớ khi vẽ lại; CỐ Ý không lưu nháp trên máy vì có email, số điện thoại người mới.
	"scrMoiNv": "danh sách lời mời, không có ô gõ ngoài ô tìm",
	"scrMoiNvZalo": "màn chữ chỉ đọc để chép dán Zalo",
	"scrMoiNvForm": "form năm ô gửi một lần, không giữ email, số điện thoại người mới trên máy dùng chung",
	# v944: năm ô có sẵn giá trị đang dùng, bấm Lưu một lần; CỐ Ý không giữ email, địa chỉ trên máy dùng chung.
	"scrHsTuSua": "sửa vài ô liên hệ rồi lưu ngay, không giữ thông tin cá nhân trên máy dùng chung",
}


def _boc():
	ra = {}
	for m in re.finditer(r"^(\w+) = sdBoc(Hop)?\('(\w+)', '(\w+)', (\w+)\);$", MA48, re.M):
		ra[m.group(1)] = (m.group(3), m.group(4), m.group(5), bool(m.group(2)))
	return ra


def _khai():
	ra = {}
	for m in re.finditer(r"^sdKhai\('(\w+)', '(\w+)', \{", MA48, re.M):
		ra[m.group(1)] = m.group(2)
	# ba form hoan tien khai trong mot vong lap
	for m in re.finditer(r"'(\w+):(\w+):[^']+'", MA48):
		ra[m.group(1)] = m.group(2)
	return ra


def _than_khai(loai):
	i = MA48.find("sdKhai('%s'," % loai)
	if i < 0:
		i = MA48.find("'%s:" % loai)
		i = MA48.find("sdKhai(p[0]", i)
	j = MA48.find("\n});", i)
	return MA48[i:j]


@ca("v533 mọi màn lập phiếu đều được bọc tự lưu nháp, đúng tên, đúng loại")
def _du_man():
	boc = _boc()
	khai = _khai()
	for t in MAN_LAP_PHIEU:
		dung("%s được bọc" % t, t in boc)
		if t not in boc:
			continue
		loai, ten, goc, _ = boc[t]
		la("%s bọc đúng tên" % t, (ten, goc), (t, t))
		dung("%s có khai loại %s" % (t, loai), loai in khai)
	la("không bọc thừa màn ngoài danh sách", sorted(set(boc) - set(MAN_LAP_PHIEU)), [])


@ca("v533 màn tên giống lập phiếu mà không bọc thì phải nằm trong danh sách miễn, kèm lý do")
def _khong_sot():
	boc = _boc()
	ten = re.findall(r"^(?:async )?function (scr\w*(?:Tao|New|Lap|Moi|Sua|Soan|Nhap)\w*)\(", TAT_CA, re.M)
	sot = sorted(t for t in set(ten) if t not in boc and t not in MIEN)
	la("màn lập phiếu chưa có bản nháp", sot, [])
	for t, ly in MIEN.items():
		dung("miễn %s có lý do" % t, bool(ly.strip()))


@ca("v533 hàm được bọc có thật và khai đúng một lần ở các phần khác")
def _ham_that():
	for t in _boc():
		n = len(re.findall(r"^(?:async )?function %s\(" % t, TAT_CA, re.M))
		la("hàm %s khai một lần" % t, n, 1)


@ca("v533 hàm máy chủ khai là 'lưu thành công' có thật trong mã các màn")
def _ham_luu_that():
	cac_luu = re.findall(r"luu: \[([^\]]*)\]", MA48)
	dung("có khai hàm lưu", len(cac_luu) >= 30)
	for nhom in cac_luu:
		for m in re.findall(r"'(vagabond\.[\w.]+|frappe\.[\w.]+)'", nhom):
			dung("hàm lưu %s có trong mã" % m, ("'%s'" % m) in TAT_CA)
		for dt in re.findall(r"sdChen\('([^']+)'\)", nhom):
			dung("doctype %s có insert trong mã" % dt, ("doctype: '%s'" % dt) in TAT_CA)


@ca("v533 mỗi loại khai đều có hàm lưu, loại không đọc được trạng thái thì phải đọc ô nhập")
def _moi_loai_co_luu():
	for loai in _khai():
		than = _than_khai(loai)
		dung("loại %s có khai luu" % loai, "luu: [" in than)
		dung("loại %s có lay hoặc chạy theo ô nhập" % loai, ("lay:" in than) or ("phat: 1" in than))


@ca("v533 màn dựng trạng thái trong hàm của nó đều có móc ghép bản nháp")
def _moc_ghep():
	can = {"nhap_kho": "06-nhap-kho-kiem-ke.js", "nhan_hang": "06-nhap-kho-kiem-ke.js",
		"hoan_tien": "11-khach-ca-hop-dong.js", "hoan_du": "11-khach-ca-hop-dong.js",
		"hoan_huy": "11-khach-ca-hop-dong.js", "don_huy_hoan": "29-don-huy.js", "ctkm": "13-khuyen-mai.js"}
	for loai, tep in can.items():
		la("móc ghép %s nằm trong %s" % (loai, tep), CAC_PHAN[tep].count("sdGhep('%s'," % loai), 1)
	moc = set(re.findall(r"sdGhep\('(\w+)'", TAT_CA))
	la("không có móc ghép thừa", sorted(moc - set(can)), [])
	# hai form hoan tien mo bang then(): phai tra promise thi ban boc moi cho
	# duoc toi luc form ve xong (khong thi khong dang ky duoc hop).
	for ham, m in (("hoanMoFormDu", "xem_tien_du"), ("hoanMoFormHuy", "xem_huy_nhap")):
		dung("%s trả promise" % ham, ("return api('vagabond.hoan_tien.%s'" % m) in CAC_PHAN["11-khach-ca-hop-dong.js"])


@ca("v533 phần 48 ghép sau mọi màn lập phiếu, trước phần đóng vỏ")
def _thu_tu():
	ten = sorted(p.name for p in BEP.glob("*.js"))
	i = ten.index("48-ban-soan-do.js")
	# v550: phần 49-tru-kho-bu.js đứng sau 48 vì số 00-48 đã hết chỗ. Được
	# phép vì nó không có màn lập phiếu nào (không định nghĩa hàm nào trong
	# MAN_LAP_PHIEU, không có móc sdGhep) và không gán lại frame/api, tức là
	# không có gì 48 cần bọc hay bị nó đè. Phần mới đứng sau 48 phải qua đủ
	# ba điều kiện dưới, không thì đỏ.
	sau = ten[i + 1:]
	la("99 đứng cuối, sau 48", sau[-1:], ["99-dong-vo.js"])
	for f in sau[:-1]:
		m = CAC_PHAN[f]
		dinh = set(re.findall(r"^(?:async )?function (\w+)\(", m, re.M))
		duyet = {t for t, tep in SAU_48_DUOC_BOC.items() if tep == f}
		la("%s sau 48 không có màn lập phiếu ngoài danh sách duyệt" % f, sorted((dinh & set(MAN_LAP_PHIEU)) - duyet), [])
		for t in duyet:
			la("%s khai bằng function đúng một lần trong %s" % (t, f), len(re.findall(r"^(?:async )?function %s\(" % t, m, re.M)), 1)
			# CAC_PHAN không có 48; 48 gán đúng một lần (dòng bọc), phần khác không gán.
			gan = [n for n, ma in CAC_PHAN.items() if re.search(r"^\s*%s\s*=" % t, ma, re.M)]
			la("%s không bị phần nào ngoài 48 gán lại" % t, gan, [])
			la("%s được 48 bọc đúng một lần" % t, len(re.findall(r"^%s = sdBoc\(" % t, MA48, re.M)), 1)
		dung("%s sau 48 không có móc ghép bản nháp" % f, "sdGhep(" not in m)
		dung("%s sau 48 không gán lại frame/api" % f,
			not re.search(r"^\s*(frame|api)\s*=", m, re.M))
	# v554: 50-so-tay.js (màn Sổ tay, chỉ đọc) qua đủ ba điều kiện trên.
	# UI Nghệ sĩ công nghệ PR 1: 81-ui-b.js (lớp vẽ giao diện mới, không có màn lập phiếu) qua đủ ba điều kiện trên.
	# v570: 51-cai-dat-loi.js (màn Cài đặt lõi và API, không lập phiếu) qua đủ ba điều kiện trên.
	# v579: 52-doi-soat-vendor.js (màn Đối soát nhà cung cấp, chỉ đọc và nhận tệp, không lập phiếu) qua đủ ba điều kiện trên.
	# #482: 53-gia-von-tam.js (màn Giá vốn tạm tính, chỉ đọc và chốt bảng giá riêng, không lập phiếu) qua đủ ba điều kiện trên.
	# v600 Codex #486: 53 thêm màn Phiếu tính giá thử, duyệt riêng tên gvtManPhieu qua SAU_48_DUOC_BOC (xem lý do ở đó).
	# v607: 54-ly-do-tang.js (khối Hàng tặng dùng chung) và 55-so-du-tra-truoc.js
	# (màn Số dư trả trước) không lập phiếu nháp nào, qua đủ ba điều kiện trên.
	# v610: 56-doi-soat-ck.js (màn Đối soát chuyển khoản, chỉ đọc và mở bảng Dò tiền) không lập phiếu nháp, qua đủ ba điều kiện trên.
	# v611: 57-dat-ban.js (màn Thông tin đặt bàn, đổi trạng thái phiếu có sẵn, không lập phiếu nháp) qua đủ ba điều kiện trên.
	# v619: 59-chuong.js (màn Chuông thông báo, chỉ đọc tin đã gửi và ghi mốc đã đọc, không lập phiếu nháp) qua đủ ba điều kiện trên.
	la("chỉ phần được duyệt đứng giữa 48 và 99", sau[:-1], ["49-tru-kho-bu.js", "50-so-tay.js", "51-cai-dat-loi.js", "52-doi-soat-vendor.js", "53-gia-von-tam.js", "54-ly-do-tang.js", "55-so-du-tra-truoc.js", "56-doi-soat-ck.js", "57-dat-ban.js", "58-crm.js", "59-chuong.js", "60-tuyen-dung.js",
		# v626: phân hệ Tài chính, chỉ xem số và chốt số dư, không có màn lập phiếu.
		"61-tai-chinh.js",
		# v628: Quỹ tiền mặt công ty, dùng hàm nền của 61-tai-chinh.js.
		"62-quy-tien-mat.js",
		# v630: màn Đơn đặt trước, thao tác trên phiếu đặt có sẵn bằng bảng hỏi một bước
		# (thu tiền mặt, giao bánh, huỷ), không có form lập phiếu nháp nhiều ô.
		"63-don-dat-truoc.js",
		# v630: Đơn sỉ web và Khách sỉ web: duyệt đăng ký, khai một giá, giao một
		# đơn có sẵn bằng bảng hỏi một bước, không có form lập phiếu nháp nhiều ô.
		"64-banh-si.js",
		# v632: Bảng giá theo điểm bán, sửa giá có sẵn của món, không lập phiếu nháp.
		"65-bang-gia-diem.js",
		# v638: Gọi món tại bàn (dải chờ trên màn Tính tiền, nhận hay từ chối đơn có
		# sẵn) và màn In QR tại bàn: không có form lập phiếu nháp nhiều ô.
		"66-goi-mon-tai-ban.js",
		# v638: Hoa hồng giới thiệu, chỉ xem số, đưa vào phiếu KPI và đổi người
		# bằng bảng chọn một bước, không có form lập phiếu nháp nhiều ô.
		"67-hoa-hong-gioi-thieu.js",
		# v640: Biên tập menu, mọi thay đổi tự lưu vào bản nháp trên máy chủ
		# (Vagabond Menu), không có form lập phiếu nháp nhiều ô.
		"68-bien-tap-menu.js",
		# v646: Cài đặt tự động hoá, chỉ bật tắt và sửa giờ một việc bằng bảng hỏi
		# một bước, không có form lập phiếu nháp nhiều ô.
		"69-tu-dong-hoa.js",
		# v646: Gom yêu cầu mua, sửa số rồi chốt một nhóm có sẵn, không có form lập
		# phiếu nháp nhiều ô.
		"70-gom-mua.js",
		# v653: Dự chi công nợ, sửa số trả của một đợt máy đã soạn; bản nháp chỉ
		# giữ số đã sửa (scrDuChiXem được bọc ở danh sách trên).
		"71-du-chi.js",
		# v656: Phiếu đề xuất công thức; form lập phiếu duy nhất scrDxSua được bọc
		# ở danh sách trên.
		"72-de-xuat-cong-thuc.js",
		# v657: nhịp hỏi bản app mới và dải Tải lại; không có màn nào, gọi
		# sdLuuNgay để lưu nháp trước khi tải lại.
		"73-ban-moi.js",
		# v658: màn Khách sự kiện chỉ xem danh sách và bấm Đã vào cửa, không có
		# form lập phiếu nào để lưu nháp.
		"74-khach-su-kien.js",
		# v662: Bài đăng mạng xã hội, bản nháp nằm trên máy chủ và tự lưu sau mỗi
		# lần gõ (bai_dang.luu), không có form lập phiếu nháp trên máy.
		"75-bai-dang.js",

		# v663: Đơn giao của quầy: xác nhận, từ chối, gọi xe một đơn có sẵn bằng
		# bảng hỏi một bước, không có form lập phiếu nháp nhiều ô.
		"76-don-giao-quay.js",
		# v664: năm mẫu chuông O2O và chỗ chọn tiếng chuông, không có form lập phiếu.
		"77-chuong-mau.js", "78-mon-di-kem.js",
		# v674: Bảng kê 242 và đối soát chi phí Meta: danh sách, sheet khai và nút
		# lập bút toán theo tháng; không có form lập phiếu nhiều ô cần bản nháp.
		"79-chi-phi-242.js", "80-chi-phi-meta.js", "81-ui-b.js",
		# v699: Onboard và Cài đặt nhân sự; phiếu onboard scrObPhieu được bọc ở danh sách trên.
		"82-onboard.js",
		# v701: Hồ sơ nhân sự CỐ Ý không lưu bản nháp trên máy: hồ sơ có số căn cước, số tài
		# khoản, máy ở quầy dùng chung. Mỗi phần lưu thẳng lên máy chủ (Lưu phần này), tải
		# tệp tự lưu phần đang sửa trước.
		"83-ho-so-nhan-su.js",
		# v702: Đánh giá thử việc; phiếu scrDgtv được bọc ở danh sách trên (Codex #636).
		# Nhân viên: danh sách chỉ xem, không có ô nhập.
		"84-thu-viec.js", "85-nhan-vien.js",
		# v703: Chuyển hồ sơ từ iPOS HRM: chọn tệp, tích người, chọn bộ phận bằng sheet; không có
		# ô gõ chữ nên không cần bản nháp, tệp có dữ liệu cá nhân cũng không nên giữ trên máy.
		"86-chuyen-ho-so.js",
		# v703: Chấm công, Lịch làm việc (phiếu gửi yêu cầu scrYc được bọc ở danh sách trên);
		# Duyệt, Xếp lịch, Bảng chấm công, Cài đặt chấm công không có form lập phiếu nhiều ô.
		"87-cham-cong.js", "88-duyet-ns.js", "89-xep-lich.js", "90-bang-cong.js", "91-cai-dat-cham-cong.js", "92-dang-ky-ca.js", "93-quyen-ns.js",
		# v712: màn gom Cài đặt nhân sự và Báo cáo nhân sự chỉ đọc, không có form lập phiếu.
		"94-nhan-su-them.js",
		# v727: nút mũi tên, lăn và kéo chuột cho hàng chip lọc; không có màn, không có ô nhập.
		"95-cuon-ngang.js",
		# v732: Đề xuất món mới; phiếu scrDxmPhieu được bọc ở danh sách trên.
		"96-de-xuat-mon.js",
		# v729: Chat tư vấn khách. Thẻ Tạo đơn CỐ Ý không lưu nháp trên máy: nháp đơn là bản ghi
		# trên máy chủ (nút Lưu nháp, tự lưu 4 giây sau lần sửa cuối), Sales khác mở cùng
		# hội thoại cũng thấy; máy quầy dùng chung không giữ địa chỉ, số điện thoại khách.
		"97-hop-thu.js",
		# v741: Mời nhân viên; form mời khai miễn ở MIEN.
		"98-moi-nhan-vien.js"])
	for t in _boc():
		tep = [n for n, ma in CAC_PHAN.items() if re.search(r"^(?:async )?function %s\(" % t, ma, re.M)]
		if t in SAU_48_DUOC_BOC:
			la("%s nằm đúng phần đã duyệt" % t, tep, [SAU_48_DUOC_BOC[t]])
			continue
		dung("%s nằm ở phần trước 48" % t, bool(tep) and tep[0] < "48-ban-soan-do.js")


@ca("v533 bản nháp không lưu ảnh base64 và tệp, có hạn 14 ngày, khoá theo tài khoản")
def _chot_luat():
	dung("khoá có tài khoản", "SD_TIEN_TO + sdNguoi() + ':' + loai" in MA48)
	dung("hạn 14 ngày", "var SD_HAN_NGAY = 14;" in MA48)
	dung("bỏ Blob", "v instanceof Blob" in MA48)
	dung("bỏ data: base64", "base64," in MA48)
	# Chot o day vi da tung hong: khong goi ham doc o nhap cua man khi tu luu
	# (vai ham gan '' cho o khong co, xoa trang trang thai luc man dang tai).
	dung("không gọi hàm đọc ô nhập của màn", "cfg.doc(" not in MA48)


@ca("v533 ca hành vi chạy trong cổng trước deploy")
def _cong():
	sh = (GOC / "kiem_truoc_deploy.sh").read_text(encoding="utf-8")
	dung("cổng chạy ban_soan_do_533.js", "node vagabond/khung/kiem_thu/hanh_vi/ban_soan_do_533.js" in sh)
