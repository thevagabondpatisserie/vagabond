import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class KiemBanhNgay(Document):
	def validate(self):
		self._chan_huy_am()
		self._giu_nguon_ton()
		self._chan_sua_sx()
		self._ghi_nguoi_sx()
		self._bo_dem_cu()
		# "Co the ban" TINH o day, khong tin so tu ngoai gui vao.
		# Ton dau mang dau CONG (chot voi anh Viet 01/08): banh hom qua van
		# ban duoc, theo doi NSX de uu tien day hang cu di truoc.
		# "Cho chot" la don trang thai Moi - giu cho mem, TRU AO luon vao
		# co the ban (y Loan Anh 01/08): khach nhan tin hoi la sales tao don
		# Moi ngay, so tu giu; khach khong lay thi huy don, so tu tra lai.
		# "Kenh khac" (08/08/2026) la banh ban qua Grab, Shopee, khach si,
		# quay - nhung don khong di qua Pancake nen may khong dem duoc tu
		# don Pancake. Truoc day Loan Anh phai tao mot don Pancake gia de
		# tru so, thanh ra mot khach hai bill. Nay dem thang tu hoa don ban
		# ra co nguon khac Pancake trong ngay.
		# "Giu cho" (05/09/2026): phieu dat banh o tai cua hang, tinh theo
		# ngay khach ra nhan. Xem vagabond/dat_banh.py.
		for d in self.dong:
			d.co_the_ban = (
				(d.ton_cu or 0)
				+ (d.ton_d2 or 0)
				+ (d.ton_d1 or 0)
				+ (d.sx or 0)
				# "Huỷ trong ngày" (06/09/2026, anh Việt chốt hướng A của
				# issue #216): bánh hỏng, hết hạn, rơi vỡ, nếm thử. Cửa hàng
				# gõ tay ngay trên bảng này. Bánh đã huỷ thì KHÔNG bán được
				# nữa nên phải trừ, và lúc chốt ngày nó cũng ăn vào lô hàng
				# giống như bánh bán ra - xem kiem_banh.so_roi_tu.
				#
				# Vỏ BTP thì KHÔNG trừ theo huỷ: quy tắc đó chưa ai duyệt sửa,
				# xem chú thích trong kiem_banh.chot_ngay.
				#
				# Vì sao không đi qua phiếu xuất huỷ kho: tồn ERPNext của Kho
				# D1 không được nạp hàng ngày, 218 mã bánh chỉ 30 mã có tồn,
				# nên màn xuất huỷ không liệt kê được món nào để huỷ. Lý do
				# đầy đủ nằm trong vagabond/nhan_banh.py.
				- (d.huy or 0)
				- (d.da_dat or 0)
				- (d.phat_sinh or 0)
				- (d.cho_chot or 0)
				- (d.don_khac or 0)
				# "Giu cho" (05/09/2026) la banh khach da dat tai cua hang va
				# TRA TRUOC TOAN BO, nhung chua toi ngay ra lay. Tru vao ngay
				# NHAN chu khong phai ngay dat: hang phai co mat dung hom
				# khach toi. Phan da giao roi thi roi khoi cot nay va di vao
				# cot Kenh khac cua chinh ngay giao, nen tong luon can.
				- (d.giu_cho or 0)
				# v660: bánh bán SAU giờ chốt. Các cột trên khoá lúc chốt để mở
				# ngày cũ còn đúng số; phần bán thêm nằm ở hai ô này và vẫn
				# phải trừ để web, quầy không bán lố sau chốt.
				- (d.get("sau_chot_pc") or 0)
				- (d.get("sau_chot_khac") or 0)
				# Codex #569: bánh giữ chỗ lúc chốt mà khách đã tới nhận sau chốt
				# nằm ở cả Giữ chỗ lẫn Bán sau chốt, bù lại một lần.
				+ (d.get("sau_chot_nha_giu") or 0)
			)


	def _chan_huy_am(self):
		"""Số huỷ phải là số nguyên KHÔNG ÂM. Kiểm TRƯỚC khi ép kiểu.

		Codex bắt hai vòng liền trên PR #218.

		Vòng một: `kiem_banh.luu_o` có kẹp `max(0, ...)`, nhưng đó chỉ là MỘT
		đường vào. Doctype này mở quyền write cho Sales User và Stock User,
		nên lưu thẳng từ Desk hoặc từ API `frappe.client.set_value` không đi
		qua `luu_o` một tí nào. Số huỷ âm thì `co_the_ban` TĂNG lên - quầy
		được mời bán số bánh không tồn tại.

		Vòng hai: bản vá đầu viết `int(d.huy or 0)` rồi mới xét `n < 0`, tức
		là CẮT SỐ TRƯỚC KHI KIỂM. Đo trên chính lớp này: `huy = -0.5` được
		nhận và lưu thành 0, `huy = 1.9` được nhận và lưu thành 1. Giá trị
		không hợp lệ bị biến thành một con số khác mà không ai báo, đúng kiểu
		hỏng âm thầm mà cột này sinh ra để tránh. Nên nay kiểm giá trị trước,
		ép kiểu sau.

		Chính sách nhận, viết ra để khỏi đoán:

		  - Rỗng (None, "") coi là 0. Ô chưa điền là chưa huỷ gì.
		  - Số nguyên: nhận nếu không âm.
		  - Số thực: chỉ nhận khi hữu hạn VÀ tròn (3.0 được, 1.9 và -0.5 bị
		    chặn). Nửa cái bánh huỷ không phải là một con số đếm được.
		  - Chuỗi: chỉ nhận khi là số nguyên viết thẳng ("3", " 3 "). Chuỗi
		    "3.5" và "ba" bị chặn.
		  - Còn lại bị chặn.

		Chặn ở đây chứ không chỉ đặt `min="0"` cho ô nhập: ô nhập là gợi ý cho
		người gõ, không phải hàng rào cho máy.

		Vòng bốn (Codex, 06/09/2026, sau khi #218 đã merge): cửa `luu_o` cũng
		đọc ô huỷ bằng ĐÚNG hàm `_doc_so_huy` này (qua `kiem_banh.doc_so_o`),
		không còn `max(0, int(...))` riêng nữa. Trước đó cửa API cắt 1.9 thành
		1 và kẹp -0.5 thành 0 TRƯỚC khi lớp này kịp nhìn giá trị gốc. Nay một
		quy tắc, một chỗ; các cột khác của `luu_o` vẫn đọc theo cách cũ vì
		chưa ai duyệt đổi.

		KHÔNG kẹp `co_the_ban` về 0. Số âm ở cột đó là số có thật và phải hiện
		đỏ để người đối chiếu, khác hẳn số huỷ âm vốn là số vô nghĩa.
		"""
		for d in self.dong:
			d.huy = self._doc_so_huy(d.huy, d.ma_hang)

	def on_update(self):
		"""v649 (anh Việt chọn A 11/11/2026): bếp nhập hay sửa ô Bếp làm thì trừ
		BTP sẵn và Đủ decor ngay, theo phần chênh so với bản đang lưu. Đặt ở
		tầng doctype để mọi đường sửa (màn Kiểm bánh, Desk, API) đều trừ, và
		cùng giao dịch với lần lưu: lưu hỏng thì không trừ."""
		from vagabond import btp

		truoc = self._ban_truoc()
		btp.tru_vo_theo_sx(btp.chenh_sx(getattr(truoc, "dong", None) or [], self.dong), nguon=self.name)
		self._ghi_nhat_ky_sx(truoc)

	def _ghi_nhat_ky_sx(self, truoc):
		"""v653 Codex #560: mỗi lần ô Bếp làm đổi đều có một dòng Nhật ký BTP
		không sửa được (trước, sau, ai, lúc nào), kể cả bánh không có trên bảng
		BTP. Hai ô sx_nguoi, sx_luc chỉ giữ người sửa sau cùng; lần sửa trước
		vẫn tra được trong nhật ký. Cùng giao dịch với lần lưu."""
		from vagabond import btp

		cu = {d.get("name"): d for d in (getattr(truoc, "dong", None) or []) if d.get("name")}
		for d in self.dong:
			c = cu.get(d.get("name"))
			sx_moi, sx_cu = int(d.get("sx") or 0), int((c.get("sx") if c is not None else 0) or 0)
			if sx_moi != sx_cu and d.get("ma_hang"):
				btp.ghi_nhat_ky(d.get("ma_hang"), d.get("ten_banh"), "sx", sx_cu, sx_moi, "sua_bep_lam", nguon=self.name)

	def _sx_doi(self):
		"""Các mã có ô Bếp làm đổi so với bản trong CSDL. Dòng mới có Bếp
		làm khác 0 cũng tính là đổi. So cùng cách với _ghi_nguoi_sx."""
		truoc = self._ban_truoc()
		cu = {d.get("name"): d for d in (getattr(truoc, "dong", None) or []) if d.get("name")}
		ra = []
		for d in self.dong:
			c = cu.get(d.get("name"))
			sx_moi, sx_cu = int(d.get("sx") or 0), int((c.get("sx") if c is not None else 0) or 0)
			if sx_moi != sx_cu:
				ra.append(d.get("ma_hang"))
		return ra

	def _chan_sua_sx(self):
		"""v764 (Loan Anh 09/12/2026): ô Bếp làm chỉ bên Sales nhập. Chặn ở
		tầng doctype để màn Kiểm bánh, Desk và API document cùng một luật;
		màn chỉ ẩn bút chì theo cờ `sua_sx`. Đồng bộ, chốt ngày của máy không
		đổi Bếp làm nên không bị chặn."""
		if not self._sx_doi():
			return
		from vagabond import quyen_kiem_banh

		quyen_kiem_banh.chan_neu_khong_duoc()

	def _ghi_nguoi_sx(self):
		"""v653 (sự cố Tira 18cm 12/11/2026): ô Bếp làm ghi ai sửa, lúc nào.

		Ô Bếp làm đổi là máy trừ BTP sẵn, Đủ decor (on_update), nên phải biết
		ai đổi. Đặt ở tầng doctype để mọi đường (màn Kiểm bánh qua luu_o,
		Desk, API) đều ghi. Ô Bếp làm KHÔNG đổi thì giữ đúng vết cũ trong CSDL,
		không tin vết gửi lên trong payload, nên đồng bộ hay chốt của máy (không
		sửa Bếp làm) không bao giờ đè hai ô này."""
		truoc = self._ban_truoc()
		cu = {d.get("name"): d for d in (getattr(truoc, "dong", None) or []) if d.get("name")}
		for d in self.dong:
			c = cu.get(d.get("name"))
			sx_moi, sx_cu = int(d.get("sx") or 0), int((c.get("sx") if c is not None else 0) or 0)
			if sx_moi != sx_cu:
				d.set("sx_nguoi", frappe.session.user)
				d.set("sx_luc", now_datetime())
			elif c is not None:
				d.set("sx_nguoi", c.get("sx_nguoi"))
				d.set("sx_luc", c.get("sx_luc"))

	def _ban_truoc(self):
		"""Bản đang nằm trong CSDL trước lần lưu này, hoặc None nếu là bản mới.
		Tách ra để bàn giả kiểm thử thay được."""
		ham = getattr(self, "get_doc_before_save", None)
		return ham() if ham else None

	def _bo_dem_cu(self):
		"""v1206: bánh vào tủ sau lúc đếm thì bỏ số đếm cũ để đếm lại, không chốt sang mai bằng số đã lỗi thời."""
		from vagabond import kiem_cuoi_ngay

		kiem_cuoi_ngay.bo_dem_cu_sales(self, self._ban_truoc())

	def _giu_nguon_ton(self):
		"""Ai sửa ô tồn qua Desk hay API document thì cũng phải để lại nguồn.

		Codex P1 vòng 4 trên PR #224: `luu_o` đánh dấu Đã kiểm đếm, nhưng
		Sales User và Stock User có quyền write, sửa thẳng trên Desk hay qua
		frappe.client.set_value thì ô 7/Tự chuyển thành 2/Tự chuyển, chốt hôm
		trước ghi lại 7 và số người sửa mất. Hàng rào phải ở tầng dữ liệu:

		  - dòng MỚI chưa khai nguồn thì khai Chua ghi cho ba ô;
		  - dòng cũ có ô tồn ĐỔI GIÁ TRỊ so với bản đang lưu, mà không phải do
		    luu_o hay chot_ngay (hai đường đó tự ghi nguồn và giơ cờ
		    `vgb_ton_da_co_nguon`), thì coi là người đếm tay: ghi Đã kiểm đếm
		    kèm ai và lúc nào. Sửa về 0 cũng là một số đếm.
		"""
		from vagabond import kiem_banh

		truoc = self._ban_truoc()
		cu = getattr(truoc, "dong", None) or []
		theo_ten = {d.get("name"): d for d in cu if d.get("name")}
		con_ten = {d.get("name") for d in self.dong}
		# Frappe update_child_table xoá dòng vắng khỏi payload, không gọi
		# xoa_dong của app. Giữ invariant trước khi Frappe đồng bộ bảng con.
		for d in cu:
			if d.get("name") not in con_ten and not kiem_banh.dong_duoc_xoa(d):
				frappe.throw("Mã %s đã có số hoặc dấu kiểm đếm. Giữ dòng để đối chiếu, không xoá được." % d.get("ma_hang"))
		co_may = bool(getattr(frappe, "flags", None) and frappe.flags.get("vgb_ton_da_co_nguon"))
		for d in self.dong:
			c = theo_ten.get(d.get("name"))
			moi = not c and (truoc is not None or d.get("__islocal") or not d.get("name") or bool(getattr(self, "is_new", lambda: False)()))
			if moi:
				for o in kiem_banh.O_TON:
					if not d.get("nguon_" + o):
						d.set("nguon_" + o, kiem_banh.NGUON_TRONG)
			if co_may:
				continue
			if c is not None:
				# Metadata chỉ đọc trên Desk vẫn có thể đi trong payload API.
				# Giữ vết cũ trước khi ghi thêm lần đếm, không tin bản gửi lên.
				d.set("kiem_dem_ghi", c.get("kiem_dem_ghi"))
				for o in kiem_banh.O_TON:
					d.set("nguon_" + o, c.get("nguon_" + o))
					d.set("may_chuyen_" + o, c.get("may_chuyen_" + o))
			for o in kiem_banh.O_TON:
				# Ô mới có số người nhập hoặc xác nhận tay 0 phải được bảo vệ.
				# Số 0 mặc định chưa xác nhận vẫn là Chưa ghi; luu_o xác nhận 0.
				doi = c is not None and int(d.get(o) or 0) != int(c.get(o) or 0)
				nhap_moi = moi and (int(d.get(o) or 0) != 0 or d.get("nguon_" + o) == kiem_banh.NGUON_TAY)
				if doi or nhap_moi:
					kiem_banh.ghi_dem_tay(d, o, d.get(o), frappe.session.user, now_datetime())

	@staticmethod
	def _doc_so_huy(gia_tri, ma_hang=None):
		"""Đọc một ô huỷ. Trả về số nguyên không âm, hoặc ném lỗi có dấu."""
		import math

		def _chan():
			frappe.throw(
				"Số huỷ của mã %s đang là %s. Số huỷ phải là số nguyên không "
				"âm - sửa về 0 hoặc số dương rồi lưu lại."
				% (ma_hang or "(chưa có mã)", gia_tri)
			)

		v = gia_tri
		if v is None:
			return 0
		if isinstance(v, str):
			v = v.strip()
			if not v:
				return 0
			try:
				v = int(v)
			except ValueError:
				_chan()
		elif isinstance(v, float):
			if not math.isfinite(v) or v != int(v):
				_chan()
			v = int(v)
		elif not isinstance(v, int):
			_chan()
		if v < 0:
			_chan()
		return int(v)
