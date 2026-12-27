"""v1123: gọi hành vi chuyển số, lưu mùa và cập nhật site; chỉ dữ liệu giả."""
from contextlib import ExitStack, contextmanager
from copy import deepcopy
from types import SimpleNamespace
import sys
from unittest.mock import Mock, patch

import frappe

from vagabond import mua_vu as mv
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.vagabond.doctype.vagabond_mua_vu.vagabond_mua_vu import VagabondMuaVu


class Dong(dict):
    def __getattr__(self, key):
        if key.startswith("__"):
            raise AttributeError(key)
        return self.get(key)
    __setattr__ = dict.__setitem__

    def as_dict(self):
        return dict(self)


class Mua(Dong):
    def save(self, **kw):
        VagabondMuaVu.validate(self)
        self.luu = (self.luu or 0) + 1
        return self

    def is_new(self):
        return True

    def has_value_changed(self, field):
        return False

    def append(self, field, value):
        self.setdefault(field, []).append(Dong(value))

    def set(self, field, value):
        self[field] = value


def mua(sx=500, nha=0, ngay=0, hop=True):
    d = Mua(name="MUA-THU-1099", flags=SimpleNamespace(),
        dong=[Dong(ma_hang="HOP-THU", ten_banh="Hộp thử", sx_dau_mua=sx,
                   san_xuat=(sx or 0)+ngay, nha_in_giao=nha),
              Dong(ma_hang="RUOT-THU", ten_banh="Ruột thử", sx_dau_mua=5000, san_xuat=5000, nha_in_giao=0)],
        dinh_muc=[Dong(ma_hop="HOP-THU", ma_banh="RUOT-THU", so_luong=1)] if hop else [],
        san_luong=[Dong(ma_hang="HOP-THU", so_luong=ngay, ngay="2026-12-01")] if ngay else [], dot=[])
    return d


@contextmanager
def he_mua(d):
    with ExitStack() as s:
        s.enter_context(patch.dict(sys.modules, {"vagabond.ban_hang": SimpleNamespace(_kiem_quyen=lambda: None)}))
        s.enter_context(patch.object(frappe, "get_all", return_value=[d.name]))
        s.enter_context(patch.object(frappe, "get_doc", return_value=d))
        s.enter_context(patch.object(frappe.db, "commit", create=True))
        s.enter_context(patch.object(frappe.db, "get_value", return_value="Món thử", create=True))
        s.enter_context(patch.object(mv, "bang", return_value={}))
        yield


@ca("v1123: chuyển số không nhân đôi nguồn khi validate tính lại sx_dau_mua")
def _chuyen():
    d = mua(nha=None, ngay=75)
    truoc = mv.nguon_cung(d.dong[0].san_xuat, d.dong[0].nha_in_giao)
    ngay = deepcopy(d.san_luong)
    with he_mua(d):
        mv.chuyen_so_nha_in()
        la("nguồn vẫn 575", mv.nguon_cung(d.dong[0].san_xuat, d.dong[0].nha_in_giao), truoc)
        la("chỉ chuyển số đầu mùa", (d.dong[0].sx_dau_mua, d.dong[0].san_xuat, d.dong[0].nha_in_giao), (0, 75, 500))
        la("giữ dòng bếp theo ngày", d.san_luong, ngay)
        cu = deepcopy(d)
        mv.chuyen_so_nha_in()
        la("lần hai không lưu hay đổi gì", d, cu)
        d.save()
        la("lưu lại không hồi sinh nguồn", d.dong[0].co_the_ban, 575)


@ca("v1123: số nhà in 0 chủ ý giữ nguyên; có đợt thì không ghi ô máy tính")
def _so_khong():
    for nha, dot in [(0, []), (37, []), (None, [Dong(ma_hang="HOP-THU", so_luong=200, da_ve=0)])]:
        d = mua(nha=nha, ngay=75)
        d.dot = dot
        cu = deepcopy(d)
        with he_mua(d):
            mv.chuyen_so_nha_in()
            mv.chuyen_so_nha_in()
        la("không suy đoán từ số 0 hoặc ô có đợt", d, cu)


@ca("v1123: thêm, sửa, xoá định mức qua API, Desk và nhập rồi cập nhật giữ nguồn")
def _dinh_muc():
    for duong in ("api", "desk", "nhap"):
        d = mua(hop=False, ngay=25)
        with he_mua(d):
            d.save()
            truoc = d.dong[0].co_the_ban
            if duong == "api":
                mv.them_dinh_muc(d.name, "HOP-THU", "RUOT-THU", 1)
                mv.them_dinh_muc(d.name, "HOP-THU", "RUOT-THU", 2)
            else:
                d.set("dinh_muc", [Dong(ma_hop="HOP-THU", ma_banh="RUOT-THU", so_luong=2)])
                d.save()
            mv.mo_so_san_luong_ngay()
            mv.chuyen_so_nha_in()
            d.save()
            la(duong + " giữ số còn bán", d.dong[0].co_the_ban, truoc)
            la(duong + " giữ nguồn bếp", (d.dong[0].sx_dau_mua, d.dong[0].san_xuat, d.dong[0].nha_in_giao), (500, 525, 0))
            mv.xoa_dinh_muc(d.name, "HOP-THU", "RUOT-THU")
            mv.chuyen_so_nha_in()
            la("xoá không chuyển nguồn", d.dong[0].co_the_ban, truoc)


@ca("v1123: mở sổ không lấy tổng cũ lấp số đầu mùa đã đặt 0")
def _mo_so():
    d = mua(sx=0, ngay=75)
    d.dong[0].san_xuat = 575
    with he_mua(d):
        mv.mo_so_san_luong_ngay()
        la("0 vẫn là 0", d.dong[0].sx_dau_mua, 0)
        d.save()
        la("chỉ còn sản lượng theo ngày", d.dong[0].san_xuat, 75)


@ca("v1123: mở sổ còn thiếu giữ tổng cũ và không tự commit giữa migrate")
def _mo_so_thieu():
    d = mua(sx=None, ngay=75)
    d.dong[0].san_xuat = 575
    with he_mua(d), patch.object(frappe.db, "commit") as commit:
        mv.mo_so_san_luong_ngay()
        la("phần đầu mùa bằng phần chưa ở sổ ngày", d.dong[0].sx_dau_mua, 500)
        la("tổng không đổi", d.dong[0].san_xuat, 575)
        mv.mo_so_san_luong_ngay()
        dung("không commit", not commit.called)


@ca("v1123: danh sách mùa rỗng không quét toàn site, danh sách riêng không đọc ngoài")
def _pham_vi():
    d = mua(nha=None)
    with he_mua(d), patch.object(frappe, "get_all", side_effect=AssertionError("không quét site")), patch.object(frappe, "get_doc", return_value=d) as doc:
        mv.chuyen_so_nha_in(mua=[])
        mv.mo_so_san_luong_ngay(mua=[])
        dung("rỗng không đọc", not doc.called)
        mv.chuyen_so_nha_in(mua=[d.name])
        la("chỉ đọc mùa thử", doc.call_args.args, (mv.DT, d.name))
        la("500 vẫn 500", mv.nguon_cung(d.dong[0].san_xuat, d.dong[0].nha_in_giao), 500)


@ca("v1123: hộp thư đã có giữ ô trống và máy chủ quản trị chọn")
def _hop_thu():
    from vagabond import hop_thu as h

    with patch.object(frappe.db, "get_value", return_value="HOP-THU-GIA", create=True), patch.object(h, "_don_rac_cu") as sua:
        la("giữ hộp thư", h.dung(), "HOP-THU-GIA")
        h.dung()
        dung("không sửa cấu hình hộp thư có sẵn", not sua.called)


@contextmanager
def he_patch(singles, lich_su=()):
    """Chạy execute thật, cách ly các nhánh cấu trúc không thuộc ca này."""
    import vagabond
    from vagabond.patches import dong_bo_cau_truc as p

    ds = {
        "truong_tu_them": ["dung"], "bao_gia": ["sua_kieu_thue_bi_dat_mac_dinh"],
        "ngan_hang": ["nap_danh_muc"], "de_nghi_chi": ["dung_danh_muc_chung_tu", "chuyen_phieu_mot_dong"],
        "mau_in": ["dong_bo"], "trang": ["dong_bo"], "quyen_ap": ["dung", "cap_xuat_excel_v537"],
        "mua_vu": ["chuyen_so_nha_in", "mo_so_san_luong_ngay"],
        "buoc_hoa_don_mua": ["nap_lai_hang_loat"], "nghiep_vu_tien": ["nap_lai_hang_loat"],
        "tham_chieu_tien": ["dung"], "thanh_vien": ["dam_bao_ctkm_qua"],
    }
    mods = {ten: SimpleNamespace(**{ham: Mock(return_value={}) for ham in hams}) for ten, hams in ds.items()}
    mods["doi_chieu_mua"] = SimpleNamespace(VAI_VUOT_GIA_MAC_DINH="VAI-THU")
    mods["gia_khi_nhan"] = SimpleNamespace(NGUONG_NHAN_DU=10)
    ghi = []

    def sql(cau, args=(), **kw):
        return [(singles[tuple(args)],)] if tuple(args) in singles else []

    def set_single(dt, field, val):
        singles[dt, field] = val
        ghi.append((dt, field, val))

    with ExitStack() as s:
        s.enter_context(moc_gieo(lich_su))
        for ten, mod in mods.items():
            s.enter_context(patch.object(vagabond, ten, mod, create=True))
        s.enter_context(patch.dict(sys.modules, {"vagabond." + k: v for k, v in mods.items()}))
        s.enter_context(patch.object(frappe.db, "get_single_value", side_effect=lambda dt, f: singles.get((dt, f)), create=True))
        s.enter_context(patch.object(frappe.db, "set_single_value", side_effect=set_single, create=True))
        s.enter_context(patch.object(frappe.db, "sql", side_effect=sql))
        s.enter_context(patch.object(frappe.db, "exists", return_value=True))
        s.enter_context(patch.object(frappe, "clear_cache", create=True))
        s.enter_context(patch.object(frappe, "logger", return_value=Mock(), create=True))
        yield p, ghi, mods


def cai_dat_cu():
    return {("Buying Settings", "maintain_same_rate"): 1,
            ("Buying Settings", "role_to_override_stop_action"): "",
            ("Buying Settings", "maintain_same_rate_action"): "Stop",
            ("Stock Settings", "over_delivery_receipt_allowance"): 0,
            ("Accounts Settings", "over_billing_allowance"): 0,
            ("Accounts Settings", "role_allowed_to_over_bill"): "",
            ("Buying Settings", "set_landed_cost_based_on_purchase_invoice_rate"): 0}


@ca("v1123: execute không lấp 0, trống, Stop và công tắc tắt đã lưu, kể cả lần nâng đầu")
def _cai_dat():
    singles = cai_dat_cu()
    truoc = dict(singles)
    with he_patch(singles, [338]) as (p, ghi, mods):
        p.execute()
        p.execute()
        la("giữ mọi lựa chọn", singles, truoc)
        la("không ghi lại", ghi, [])


@ca("v1123: gieo ô chưa từng lưu rồi người dùng xoá hoặc đặt 0 không bị bật lại")
def _cai_dat_moi():
    singles = {("Buying Settings", "maintain_same_rate"): 1}
    with he_patch(singles) as (p, ghi, mods):
        p.execute()
        la("ô chưa có được gieo", singles.get(("Stock Settings", "over_delivery_receipt_allowance")), 10)
        singles.update(cai_dat_cu())
        ghi.clear()
        p.execute()
        la("đã sửa không gieo lại", ghi, [])


@ca("v1123: cập nhật không tự chữa báo giá cũ hay dựng lại bảng kê đã xoá")
def _khong_chua_chung_tu():
    with he_patch(cai_dat_cu()) as (p, ghi, mods):
        p.execute()
        dung("không chữa thuế báo giá lịch sử", not mods["bao_gia"].sua_kieu_thue_bi_dat_mac_dinh.called)
        dung("không chép lại bảng kê", not mods["de_nghi_chi"].chuyen_phieu_mot_dong.called)


@ca("v1123: cập nhật cả lượt hai lần không chuyển muộn số vừa mở sổ ở lượt trước")
def _thu_tu_mua():
    import vagabond

    d = mua(sx=None, nha=None, ngay=75)
    d.dong[0].san_xuat = 575
    with he_patch(cai_dat_cu()) as (p, ghi, mods), he_mua(d), \
            patch.object(vagabond, "mua_vu", mv), patch.dict(sys.modules, {"vagabond.mua_vu": mv}):
        p.execute()
        cu = deepcopy(d)
        p.execute()
        la("lượt hai không đổi mùa", d, cu)
        la("nguồn giữ 575", mv.nguon_cung(d.dong[0].san_xuat, d.dong[0].nha_in_giao), 575)


@contextmanager
def moc_gieo(lich_su=()):
    from vagabond import ghi_moc

    moc = {}
    with ExitStack() as s:
        s.enter_context(patch.object(frappe.db, "get_global", side_effect=moc.get, create=True))
        s.enter_context(patch.object(ghi_moc, "ghi", side_effect=lambda k, v: moc.update({k: v})))
        s.enter_context(patch.object(frappe, "get_all", side_effect=lambda dt, **kw: [{"patch": "vagabond.patches.dong_bo_cau_truc #v%s" % v} for v in lich_su] if dt == "Patch Log" else []))
        yield moc


@ca("v1123: bảng giá sỉ đã xoá hết không mọc lại, cả site cũ chưa có dấu mới")
def _gia_si():
    from vagabond import gia_si as g

    for lich_su in ([], [890]):
        bang = []
        doc = Mock()
        doc.insert.side_effect = lambda **kw: bang.append("Bảng giả")
        with moc_gieo(lich_su), patch.object(frappe.db, "table_exists", return_value=True, create=True), \
                patch.object(frappe.db, "count", side_effect=lambda dt: len(bang), create=True), \
                patch.object(frappe, "get_doc", return_value=doc):
            g.dam_bao()
            la("site mới gieo, site cũ giữ rỗng", len(bang), 0 if lich_su else len(g.BANG_MAC_DINH))
            bang.clear()
            g.dam_bao()
            la("xoá hết không gieo lại", bang, [])


@ca("v1123: phương thức đã bỏ không quay lại; thêm mặc định mới giữ nguyên dòng cũ")
def _phuong_thuc():
    import json
    from vagabond import pt_thanh_toan as p

    mac_dinh = [{"ten": "PT-THU-A", "dung": 1}, {"ten": "PT-THU-B", "dung": 1}]
    cu = [{"ten": "PT-THU-A", "dung": 0, "thu_tu": 0, "nhan": "", "truong_rieng": "giữ"}]
    for lich_su in ([], [678]):
        gia_tri = [json.dumps(cu)]
        with moc_gieo(lich_su), patch.object(p, "MAC_DINH", mac_dinh), \
                patch.object(p, "cfg_o", side_effect=lambda o: gia_tri[0]), \
                patch.object(p, "_mo_loi_next"), patch.object(p, "_ghi_vet"), \
                patch.object(frappe.db, "set_single_value", side_effect=lambda dt, o, v: gia_tri.__setitem__(0, v), create=True):
            p.bo_sung_mac_dinh()
            ds = json.loads(gia_tri[0])
            la("giữ nguyên từng ô dòng cũ", ds[0], cu[0])
            la("không phục hồi mục đã bỏ trên site cũ", len(ds), 1 if lich_su else 2)
            gia_tri[0] = json.dumps(cu)
            p.bo_sung_mac_dinh()
            la("xoá sau gieo không phục hồi", json.loads(gia_tri[0]), cu)


@ca("v1123: tài khoản thanh toán đã bỏ không tự nối lại ở lần migrate sau")
def _tai_khoan_pt():
    from vagabond import pt_thanh_toan as p

    doc = Mock()
    with moc_gieo([678]), patch.object(p, "_cty", return_value="CONG-TY-THU"), \
            patch.object(frappe.db, "exists", side_effect=lambda dt, *a, **k: dt == "Mode of Payment"), \
            patch.object(frappe.db, "get_value", return_value={"name": "BANK-THU", "account": "TK-THU"}), \
            patch.object(frappe, "get_doc", return_value=doc), patch.object(p, "_ghi_vet"):
        p.khai_tk_shinhan()
        p.khai_tk_shinhan()
        dung("không dựng lại dòng tài khoản", not doc.append.called)


@ca("v1123: gợi ý đã có lúc nâng cấp, sau xoá hết không gieo lại")
def _goi_y():
    from vagabond import goi_y_mua as g

    with moc_gieo([668]), patch.object(frappe.db, "get_default", return_value=None, create=True), \
            patch.object(frappe.db, "count", return_value=0, create=True), \
            patch.object(frappe.db, "set_default", create=True) as ghi, \
            patch.object(frappe, "new_doc", create=True) as moi:
        # Ca chỉ cho phép đọc lịch sử patch, không đọc hay gieo lại món cũ.
        g.gieo_nhap()
        dung("không tạo gợi ý", not moi.called)
        dung("không chạy lại lượt gieo cũ", not ghi.called)


@ca("v1123: gợi ý có sẵn lúc mở site mới cũng ghi mốc, xoá hết không gieo lại")
def _goi_y_co_san():
    from vagabond import goi_y_mua as g

    with moc_gieo(), patch.object(frappe.db, "get_default", return_value=None, create=True), \
            patch.object(frappe.db, "count", side_effect=[1, 0], create=True), \
            patch.object(frappe.db, "set_default", create=True) as ghi:
        g.gieo_nhap()
        g.gieo_nhap()
        dung("không chạy lại sau khi xoá hết", not ghi.called)


@ca("v1123: cấu hình phương thức lưu trống không tự khai lại bên Next")
def _phuong_thuc_trong():
    from vagabond import pt_thanh_toan as p

    for co in ([], [("",)]):
        with moc_gieo(), patch.object(p, "cfg_o", return_value=""), \
                patch.object(frappe.db, "sql", return_value=co), \
                patch.object(p, "_mo_loi_next") as gieo:
            p.bo_sung_mac_dinh()
            p.bo_sung_mac_dinh()
            la("chỉ gieo khi chưa có ô", gieo.call_count, 0 if co else 1)


@ca("v1123: không đọc được ô hoa hồng thì không được coi là chưa lưu để bật lại")
def _hoa_hong():
    from vagabond import gioi_thieu as g

    with patch.object(frappe.db, "sql", side_effect=RuntimeError("Lỗi đọc giả")), \
            patch.object(frappe.db, "set_single_value", create=True) as ghi:
        try:
            g.gieo_mac_dinh()
        except RuntimeError:
            pass
        dung("không ghi khi chưa biết giá trị hiện tại", not ghi.called)


@ca("v1123: chuyển số không commit riêng và mùa hơn 20 bản ghi được đọc hết")
def _giao_dich():
    d = mua(nha=None)
    with he_mua(d), patch.object(frappe.db, "commit") as commit, patch.object(frappe, "get_all", return_value=[d.name] * 25) as ds:
        mv.chuyen_so_nha_in()
        dung("không commit giữa migrate", not commit.called)
        la("không giới hạn 20 mùa", ds.call_args.kwargs.get("limit_page_length"), 0)


@ca("v1123: lỗi gieo không đặt mốc xong; retry vẫn gieo được")
def _gieo_loi():
    from vagabond import gia_si as g

    doc = Mock()
    doc.insert.side_effect = RuntimeError("Lỗi ghi giả")
    with moc_gieo() as moc, patch.object(frappe.db, "table_exists", return_value=True, create=True), \
            patch.object(frappe.db, "count", return_value=0, create=True), patch.object(frappe, "get_doc", return_value=doc):
        try:
            g.dam_bao()
        except RuntimeError:
            pass
        la("lỗi không đánh dấu", moc, {})
        doc.insert.side_effect = None
        g.dam_bao()
        dung("thành công mới có dấu", bool(moc))


@ca("v1123: patch bị skipped, mã patch lạ và bản cũ không được coi là đã gieo")
def _lich_su():
    from vagabond import gieo_mot_lan as g

    with moc_gieo([667]):
        la("chưa tới bản gieo", g.da_qua("moc-thu", 668), False)
    with moc_gieo([1123]), patch.object(frappe, "get_all", return_value=[]) as ds:
        la("không có patch đạt", g.da_qua("moc-thu", 668), False)
        la("bỏ patch skipped", ds.call_args.kwargs["filters"]["skipped"], 0)
        la("đọc hết lịch sử", ds.call_args.kwargs["limit_page_length"], 0)
    with moc_gieo(), patch.object(frappe, "get_all", return_value=[{"patch": "patch_khac #v9999"}, {"patch": "vagabond.patches.dong_bo_cau_truc #v9999-thu"}]):
        la("không lấy số bản từ mã patch khác", g.da_qua("moc-thu", 668), False)


@ca("v1123: ghi mốc thành công chỉ quên bảng mốc, không xoá bộ nhớ đệm cả site")
def _moc_bo_dem():
    from vagabond import gieo_mot_lan as g

    da_ghi = []

    def doc(value):
        return SimpleNamespace(insert=lambda **kw: da_ghi.append(value))

    cache = Mock()
    with patch.object(frappe.db, "sql", return_value=[]), \
            patch.object(frappe, "get_doc", side_effect=doc), \
            patch.object(frappe, "client_cache", cache, create=True), \
            patch.object(frappe, "clear_cache", create=True) as xoa_het, \
            patch.object(frappe.db, "set_global", create=True) as ghi_cu, \
            patch.object(frappe.db, "after_commit", Mock(), create=True), \
            patch.object(frappe.db, "after_rollback", Mock(), create=True):
        g.xong("moc-thu-1099")
        la("đã lưu mốc", [(d["defkey"], d["defvalue"]) for d in da_ghi], [("moc-thu-1099", "1")])
        dung("không gọi đường xoá cả site", not ghi_cu.called and not xoa_het.called)
        la("chỉ quên đúng bảng mốc", cache.delete_value.call_args_list, [(('defaults::__global',), {})])


def lich_su_gio(ban_cai=1123):
    return [{"patch": "vagabond.patches.dau_tien", "creation": "2026-01-01 00:00:00"}] + [
        {"patch": "vagabond.patches.dong_bo_cau_truc #v%s" % v, "creation": "2026-01-01 00:00:01"}
        for v in (668, 678, 890, ban_cai) if v <= ban_cai]


def thu_bon_noi(ten):
    from vagabond import gia_si, goi_y_mua, pt_thanh_toan as p, goi_y_nhap
    from vagabond.banh_web import DT as BANH

    ham = {"gia": gia_si.dam_bao, "goi_y": goi_y_mua.gieo_nhap,
           "pt": p.bo_sung_mac_dinh, "tk": p.khai_tk_shinhan}[ten]
    for cach in ("moi", "moi_nang", "cu", "nang_dan"):
        cu = cach in ("cu", "nang_dan")
        logs = lich_su_gio(700 if cach == "nang_dan" else 950 if cu else 1123)
        if cach == "nang_dan":
            logs.append({"patch": "vagabond.patches.dong_bo_cau_truc #v890", "creation": "2026-01-15 00:00:00"})
        if cach != "moi":
            logs.append({"patch": "vagabond.patches.dong_bo_cau_truc #v1126", "creation": "2026-02-01 00:00:00"})
        # Dòng cần xét nằm sau trang mặc định 20 dòng.
        logs.extend({"patch": "vagabond.patches.phu_%s" % i, "creation": "2026-01-01 00:00:02"} for i in range(25))
        dong, mac_dinh = [], {}
        doc = Mock()
        doc.insert.side_effect = lambda **kw: dong.append("dòng giả")
        doc.append.side_effect = lambda *a: dong.append("tài khoản giả")
        def ds(dt, **kw):
            if dt == "Patch Log":
                la("đọc hết log, không lấy trang mặc định", kw.get("limit_page_length"), 0)
                la("lọc đúng app trước phân trang", kw["filters"]["patch"], ["like", "vagabond.patches.%"])
                rows = list(reversed(logs))
                return rows[:kw.get("limit_page_length", 20)] if kw.get("limit_page_length", 20) else rows
            if dt == "Item": return [SimpleNamespace(name="MON-THU")]
            if dt == BANH: return [SimpleNamespace(khoa="banh-thu")]
            return []
        with moc_gieo(), patch.object(frappe, "get_all", side_effect=ds), \
                patch.object(frappe.db, "table_exists", return_value=True, create=True), \
                patch.object(frappe.db, "count", side_effect=lambda dt: len(dong), create=True), \
                patch.object(frappe.db, "get_default", side_effect=mac_dinh.get, create=True), \
                patch.object(frappe.db, "set_default", side_effect=lambda k,v: mac_dinh.update({k:v}), create=True), \
                patch.object(frappe.db, "sql", return_value=[]), \
                patch.object(frappe.db, "exists", side_effect=lambda dt,*a,**kw: dt == "Mode of Payment" and ten == "tk"), \
                patch.object(frappe.db, "get_value", return_value={"name":"BANK-THU", "account":"TK-THU"}), \
                patch.object(frappe, "get_doc", return_value=doc), patch.object(frappe, "new_doc", return_value=doc, create=True), \
                patch.object(goi_y_nhap, "NHAP", [("banh-thu", "MON-THU", "Thử", "Test", 1)]), \
                patch.object(p, "cfg_o", return_value=""), patch.object(p, "_cty", return_value="CTY-THU"), patch.object(p, "_ghi_vet"):
            ham()
            dung(ten + ": cài mới phải gieo, site cũ giữ phần đã xoá", not dong if cu else bool(dong))
            truoc = list(dong)
            logs.append({"patch": "vagabond.patches.dong_bo_cau_truc #v1126", "creation": "2026-03-01 00:00:00"})
            ham()
            la(ten + ": nâng bản giữ dữ liệu, không gieo thêm", dong, truoc)
            dong.clear()
            ham()
            la(ten + ": xoá sau gieo không mọc lại", dong, [])


@ca("v1123 P1: giá sỉ gieo khi cài mới, giữ khi nâng và khi xoá")
def _p1_gia(): thu_bon_noi("gia")


@ca("v1123 P1: gợi ý mua gieo khi cài mới, giữ khi nâng và khi xoá")
def _p1_goi_y(): thu_bon_noi("goi_y")


@ca("v1123 P1: phương thức phải tạo Mode of Payment khi cài mới")
def _p1_pt(): thu_bon_noi("pt")


@ca("v1123 P1: tài khoản Shinhan gieo khi cài mới, giữ khi nâng và khi xoá")
def _p1_tk(): thu_bon_noi("tk")


@ca("v1123 P1: lịch sử theo bản nhỏ nhất, giờ cài app, thiếu ngày và skipped")
def _p1_log():
    from vagabond import gieo_mot_lan as g
    base = lich_su_gio()
    for logs, mong in [
            (base, False),
            (base + [{"patch":"vagabond.patches.dong_bo_cau_truc #v1126", "creation":"2026-02-01 00:00:00"}], False),
            ([base[0], {"patch":"vagabond.patches.dong_bo_cau_truc #v678", "creation":"2026-01-01 01:00:00"}, base[-1]], False),
            ([base[0], {"patch":"vagabond.patches.dong_bo_cau_truc #v678", "creation":"2026-01-01 01:00:01"}, base[-1]], True),
            ([base[0], {"patch":"vagabond.patches.dong_bo_cau_truc #v678"}], True),
            ([{"patch":"vagabond.patches.dau_tien"}, base[2]], True),
            ([base[0], {"patch":"vagabond.patches.dong_bo_cau_truc #v678", "skipped":1}], False),
            (lich_su_gio(700), True),
            (lich_su_gio(667), False)]:
        with moc_gieo(), patch.object(frappe, "get_all", return_value=logs):
            la("nhận diện " + repr(logs), g.da_qua("moc-thu", 678), mong)


@ca("v1123 P1: thêm tên phương thức phải đặt mốc gieo mới và ca chuyển tiếp")
def _p1_ten_pt():
    from vagabond import pt_thanh_toan as p
    la("MAC_DINH đổi: đặt mốc gieo mới trong bo_sung_mac_dinh, chỉ thêm mục mới và cập nhật ca chuyển tiếp trước khi đổi danh sách chốt này",
       [d["ten"] for d in p.MAC_DINH], ["Tiền mặt", "Chuyển khoản", "Chuyển khoản - Shinhan", "Thẻ - Payoo", "Thẻ - ShinhanBank", "OnePay", "Grab Dine-Out", "Công nợ", "Hàng tặng", "Trả trước", "Số dư trả trước", "GrabFood", "BeFood", "GreenSM Food", "ShopeeFood"])


@ca("v1123: mặc định ERPNext có sẵn phải nhận đủ sáu cài đặt tiệm một lần")
def _settings_defaults():
    singles = cai_dat_cu()
    singles["Buying Settings", "maintain_same_rate"] = 0
    with he_patch(singles) as (p, ghi, mods):
        p.gieo_cai_dat_con_thieu()
        la("đủ sáu ô", len(ghi), 6)
        la("vai vượt hoá đơn", singles["Accounts Settings", "role_allowed_to_over_bill"], "Accounts Manager")
        la("ngưỡng vượt", singles["Accounts Settings", "over_billing_allowance"], 10)
        la("ngưỡng nhận", singles["Stock Settings", "over_delivery_receipt_allowance"], 10)
        la("giá vốn", singles["Buying Settings", "set_landed_cost_based_on_purchase_invoice_rate"], 1)
        la("Warn", singles["Buying Settings", "maintain_same_rate_action"], "Warn")
        la("vai vượt giá kể cả công tắc đang tắt", singles["Buying Settings", "role_to_override_stop_action"], "VAI-THU")
        singles.update(cai_dat_cu())
        ghi.clear()
        p.gieo_cai_dat_con_thieu()
        la("đã gieo không đè lựa chọn mới", ghi, [])


@ca("v1123: thiếu vai chưa đánh dấu ô, vai xuất hiện thì gieo; lỗi ghi không đánh dấu")
def _settings_retry():
    singles = cai_dat_cu()
    with he_patch(singles) as (p, ghi, mods):
        with patch.object(frappe.db, "exists", return_value=False):
            p.gieo_cai_dat_con_thieu()
        la("chỉ bốn ô không cần vai", len(ghi), 4)
        ghi.clear()
        p.gieo_cai_dat_con_thieu()
        la("bổ sung đúng hai ô vai", len(ghi), 2)
    with he_patch(cai_dat_cu()) as (p, ghi, mods):
        with patch.object(frappe.db, "set_single_value", side_effect=RuntimeError("Lỗi giả")):
            try: p.gieo_cai_dat_con_thieu()
            except RuntimeError: pass
        p.gieo_cai_dat_con_thieu()
        la("lỗi không làm mất lượt gieo", len(ghi), 6)


@ca("v1123: mốc từng ô là v316, v318, v338, không gộp sai lịch sử")
def _settings_versions():
    for v, so in ((315, 6), (316, 5), (318, 3), (338, 0)):
        with he_patch(cai_dat_cu(), [v]) as (p, ghi, mods):
            p.gieo_cai_dat_con_thieu()
            la("bản cũ " + str(v), len(ghi), so)


@ca("v1123: site cài mới không chạy execute vẫn gieo qua after_migrate")
def _settings_hook():
    import importlib
    from vagabond import hooks
    singles = cai_dat_cu()
    with he_patch(singles) as (p, ghi, mods):
        for path in hooks.after_migrate:
            if path == "vagabond.patches.dong_bo_cau_truc.gieo_cai_dat_con_thieu":
                module, name = path.rsplit(".", 1)
                getattr(importlib.import_module(module), name)()
        la("hook đặt đủ sáu ô", len(ghi), 6)


@ca("v1123: bench bỏ v460 rồi ghi lại muộn không biến lô cài thành đã gieo")
def _settings_bench():
    logs = [{"patch":"vagabond.patches.dau_tien", "creation":"2026-01-01 00:00:00"}] + [
        {"patch":"vagabond.patches.dong_bo_cau_truc #v%s" % v, "creation":"2026-01-01 00:00:01"}
        for v in (316, 318, 338, 668, 678, 890, 1123)]
    for them_460 in (False, True):
        if them_460:
            logs.append({"patch":"vagabond.patches.dong_bo_cau_truc #v460", "creation":"2026-02-01 00:00:00"})
        with he_patch(cai_dat_cu()) as (p, ghi, mods), patch.object(frappe, "get_all", return_value=logs):
            p.execute()
            la("bench gieo đủ", len(ghi), 6)
            ghi.clear()
            p.execute()
            la("lượt hai không ghi lại", ghi, [])


@ca("v1123: site cài từ v1109 tới v1118 rồi nâng bản gộp thì giữ 0, trống và công tắc tắt")
def _settings_cai_truoc_gop():
    for ban_cai in (1109, 1118, 1122):
        logs = [d for d in lich_su_gio(ban_cai)] + [
            {"patch": "vagabond.patches.dong_bo_cau_truc #v%s" % v, "creation": "2026-02-01 00:00:00"}
            for v in (1123, 1126)]
        singles = cai_dat_cu()
        truoc = dict(singles)
        with he_patch(singles) as (p, ghi, mods), patch.object(frappe, "get_all", return_value=logs):
            p.gieo_cai_dat_con_thieu()
            la("cài v%s: không ghi đè" % ban_cai, (ghi, singles), ([], truoc))
