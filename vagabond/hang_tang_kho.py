"""#243: xuất hàng tặng một lần bằng SI, giá vốn lấy từ sổ kho của core.

Không biến kiểm bánh thành chứng từ. Dấu chính sách chỉ cấp cho SI mới;
phiếu cũ không tự bật kho khi migrate, huỷ hoặc tính lại giá vốn.
"""
import frappe
from frappe.utils import cint, flt

# Ô Cài đặt: đơn tặng ghi từ ngày này mới tự xuất kho (v1262).
O_BAT = 'hang_tang_xuat_kho_that'
O_TU = 'hang_tang_xuat_kho_tu'

TRUONG = {
    'Sales Invoice': [
        dict(fieldname='vgb_tang_kho_moi', label='Luồng xuất kho hàng tặng mới',
             fieldtype='Check', read_only=1, hidden=1, no_copy=1, insert_after='vgb_tang_cho_gia_von'),
        dict(fieldname='vgb_tang_kho', label='Kho xuất hàng tặng', fieldtype='Link',
             options='Warehouse', read_only=1, no_copy=1, insert_after='vgb_tang_kho_moi'),
    ],
    'Stock Entry': [dict(fieldname='vgb_hoa_don_tang', label='Hoá đơn hàng tặng liên quan',
        fieldtype='Link', options='Sales Invoice', no_copy=1, insert_after='purpose',
        description='Hoá đơn đã tự xuất kho thì không lập thêm phiếu xuất cho cùng hàng tặng.')],
}


def kiem_kho(kho, cong_ty):
    d = frappe.get_cached_doc('Warehouse', kho)
    if d.company != cong_ty or d.is_group or d.disabled:
        frappe.throw('Kho %s phải là kho chi tiết còn dùng của %s. Kiểm Cài đặt > Điểm bán.' % (kho, cong_ty))
    # ERPNext de59166, erpnext/controllers/stock_controller.py:
    # get_inventory_account_map: if self.use_item_inventory_account:
    #     return self.get_item_wise_inventory_account_map()
    # return get_warehouse_account_map(self.company)
    # erpnext/stock/__init__.py, get_warehouse_account_map:
    # if not d.account: d.account = get_warehouse_account(d, warehouse_account)
    # if d.account: warehouse_account.setdefault(d.name, d)
    # Core dùng tài khoản cấu hình của kho, không kiểm tiền tố 155.
    # Anh Việt chốt 09/09: bán/tặng dùng cùng kho điểm bán. Không ép mã
    # tài khoản 155: kho đang dùng 152/156 vẫn hạch toán theo cấu hình đó.
    if not d.account:
        frappe.throw('Kế toán gắn tài khoản tồn kho cho kho %s trước khi dùng xuất hàng tặng.' % kho)
    tk = frappe.get_cached_doc('Account', d.account)
    if (tk.company != cong_ty or tk.is_group or tk.disabled or tk.root_type != 'Asset'
            or tk.account_type != 'Stock' or tk.account_currency != 'VND'):
        frappe.throw('Tài khoản kho %s chưa hợp lệ. Kế toán kiểm tài khoản tồn kho VND của công ty.' % kho)
    return d


def kiem_lo_da_chon(doc):
    """get_item_details.get_basic_details xoá ctx.batch_no khi sai món.

    Phải kiểm trước super().set_missing_values: sau đó lựa chọn tay đã
    mất, phần tự chia lô không còn biết người dùng chọn nhầm. Áp dụng
    cho cả SI bán thường và tặng, giữ nguyên chứng từ đã ghi sổ/huỷ.
    """
    if doc.docstatus == 2 or getattr(doc, '_action', None) == 'update_after_submit':
        return
    for d in doc.get('items') or []:
        if not d.get('batch_no') or not d.get('item_code'):
            continue
        ma_lo = frappe.get_cached_value('Batch', d.batch_no, 'item')
        if ma_lo != d.item_code:
            frappe.throw('Dòng %s, món %s: lô %s thuộc món %s. Chọn lại đúng lô của món này '
                'trước khi lưu hoặc ghi sổ; máy không tự đổi lô đã chọn.'
                % (d.idx, d.item_code, d.batch_no, ma_lo or 'không còn tồn tại'))


def dang_bat(ngay, bat, tu):
    """Đơn tặng ghi ngày này có tự xuất kho không. Ô ngày trống thì theo riêng ô bật. THUẦN."""
    from vagabond.hach_toan_kho import ap_dung
    return bool(cint(bat) and (not tu or ap_dung(ngay, tu)))


def _moc_bat():
    from vagabond.hach_toan_kho import _moc
    return _moc(O_TU)


def _go_64181(doc):
    for d in doc.items:
        if d.get('expense_account') and frappe.get_cached_value('Account', d.expense_account, 'account_number') == '64181':
            d.expense_account = None


def _hang_xuat(doc):
    """Dòng phải xuất kho: món theo dõi tồn, và bộ sản phẩm (lõi xuất theo từng thành phần)."""
    from vagabond.hach_toan_kho import _la_bo
    return [d for d in doc.items if frappe.get_cached_value('Item', d.item_code, 'is_stock_item') or _la_bo(d.item_code)]


def tk_gia_von(kho, cong_ty):
    """Tài khoản giá vốn hàng tặng 64181 nếu kho và tài khoản dùng được; chưa được thì ném kèm việc cần làm."""
    from vagabond.hang_tang_so_cai import tai_khoan
    from erpnext import is_perpetual_inventory_enabled
    kiem_kho(kho, cong_ty)
    if not is_perpetual_inventory_enabled(cong_ty):
        frappe.throw('Kế toán bật kế toán kho liên tục cho công ty trước khi ghi giá vốn hàng tặng.')
    return tai_khoan(cong_ty, '64181', 'Expense')


def _kho_va_tk(doc):
    from vagabond.hach_toan_kho import _kho_diem_ban
    kho = _kho_diem_ban(doc)
    if not kho:
        frappe.throw('Điểm bán chưa khai kho xuất (Cài đặt > Điểm bán).')
    return kho, tk_gia_von(kho, doc.company)


def chuan_bi(doc):
    """Gọi sau set_missing_values, trước core kiểm kho và tính giá.

    Không tin marker client. Ô ngày trống: chỉ SI tạo sau khi bật nhận chính
    sách mới. Có ngày (v1262): mọi tờ nháp ghi từ ngày đó, như bán trừ kho
    v542. SI đã ghi sổ luôn giữ dấu đã lưu.

    v1262: kho, tài khoản chưa khai đúng thì KHÔNG chặn lưu (anh Việt
    23/12/2026: ghi sổ và xuất hoá đơn không bao giờ được chặn). Tờ đi tiếp
    không trừ kho, truoc_ghi_so ghi lý do và để trừ bù.
    """
    if not doc.meta.has_field('vgb_tang_kho_moi'):
        return
    if doc.docstatus == 2 or getattr(doc, '_action', None) == 'update_after_submit':
        return
    cu = None if doc.is_new() else frappe.db.get_value('Sales Invoice', doc.name,
        ['docstatus', 'vgb_tang_kho_moi'], as_dict=True)
    if cu and cu.docstatus != 0:
        doc.vgb_tang_kho_moi = cint(cu.vgb_tang_kho_moi)
        return
    from vagabond.minvoice_an_toan import la_hang_tang
    # ERPNext v16.28.0 sales_invoice.py on_submit: if self.update_stock == 1
    # thì ghi SLE; stock_controller.py get_gl_entries dùng expense_account.
    # Dọn chuyển loại trước khi tắt chính sách, không để dấu 0 che kho/64181 cũ.
    if not la_hang_tang(doc):
        if doc.get('vgb_tang_kho'):
            # Đổi đơn nháp từ tặng sang bán thường phải trả lại luồng cũ.
            # Không để 64181 và cờ xuất kho tự động đi theo bill thu tiền.
            doc.update_stock = 0
            _go_64181(doc)
            doc.vgb_tang_kho = None
    tu = _moc_bat()
    bat_kho = dang_bat(doc.get('posting_date'), frappe.db.get_single_value('Vagabond Settings', O_BAT), tu)
    doc.vgb_tang_kho_moi = (1 if doc.is_new() or tu else cint(cu and cu.vgb_tang_kho_moi)) if bat_kho else 0
    if not la_hang_tang(doc) or (bat_kho and not doc.vgb_tang_kho_moi):
        return
    if not bat_kho:
        # #290: kho chưa được nhập đủ thì chỉ ghi VAT, chờ giá vốn như luồng cũ.
        # Không sửa dấu của tờ đã ghi sổ/huỷ, để core vẫn đảo đúng SLE lịch sử.
        doc.update_stock = 0
        doc.vgb_tang_kho = None
        _go_64181(doc)
        return
    if doc.get('is_return') or doc.get('is_debit_note'):
        frappe.throw('Hàng tặng cần xử lý huỷ đúng hoá đơn gốc, không tạo phiếu trả hàng độc lập.')
    hang = _hang_xuat(doc)
    doc.update_stock = 0
    doc.vgb_tang_kho = None
    for d in hang:
        if d.get('delivery_note') or d.get('is_fixed_asset'):
            frappe.throw('Dòng %s đã có phiếu giao hàng hoặc tài sản. Kế toán đối chiếu chứng từ gốc trước.' % d.idx)
    if not hang or doc.flags.get('vgb_lui_tru_kho'):
        # Cờ lùi: lõi vừa từ chối trừ kho, HoaDonHangTang._save đang ghi sổ lại không trừ kho.
        return
    try:
        kho, tk = _kho_va_tk(doc)
    except Exception:
        frappe.clear_last_message()
        _go_64181(doc)
        return
    doc.update_stock = 1
    doc.vgb_tang_kho = kho
    for d in hang:
        if d.warehouse != kho:
            # Lô chọn ở kho khác không dùng được cho kho này: máy chia lại lô lúc ghi sổ, như bán hàng.
            d.warehouse = kho
            d.batch_no = None
            d.serial_and_batch_bundle = None
        d.expense_account = tk
        d.cost_center = d.cost_center or doc.cost_center or frappe.get_cached_value('Company', doc.company, 'cost_center')
        d.allow_zero_valuation_rate = 0


def _vi_sao_chua_tru(doc, hang):
    """Vì sao tờ này không tự xuất kho được, '' là xuất được."""
    try:
        kho, tk = _kho_va_tk(doc)
    except Exception as loi:
        frappe.clear_last_message()
        return 'Cấu hình kho hoặc tài khoản hàng tặng chưa hợp lệ: %s' % loi
    # Hook thanh_toan_nhieu đặt lại phương thức sau validate của core, và kho
    # của điểm bán có thể vừa đổi: tờ mang kho cũ không được xuất theo kho cũ.
    if not doc.update_stock or doc.get('vgb_tang_kho') != kho or any(
            d.warehouse != kho or d.expense_account != tk for d in hang):
        return 'Phương thức thanh toán, kho hoặc tài khoản hàng tặng đổi ngay lúc ghi sổ.'
    return ''


def truoc_ghi_so(doc):
    """before_submit của đơn tặng luồng mới: trừ được thì hoá đơn tự trừ, chưa được thì ghi sổ rồi trừ bù.

    v1262: KHÔNG chặn ghi sổ vì kho. Đủ hàng: hoá đơn xuất kho, giá vốn lấy
    từ SLE vào 64181. Thiếu hàng, thiếu lô, kho chưa khai: tờ vẫn ghi VAT,
    mang dấu Chưa trừ kho, tru_kho_bu lập phiếu xuất bù vào 64181. Phép đếm
    tồn, khoá Bin và chia lô dùng chung với hoá đơn bán (hach_toan_kho.xet_ton).
    """
    if not doc.get('vgb_tang_kho_moi'):
        return
    from vagabond import hach_toan_kho as hk
    doc.vgb_tru_kho_ban = 1
    hang = _hang_xuat(doc)
    if doc.flags.get('vgb_lui_tru_kho'):
        doc.update_stock = 0
    elif not hang:
        doc.update_stock = 0
        doc.vgb_chua_tru_kho = 0
    else:
        doc.vgb_chua_tru_kho = 0
        doc.vgb_ly_do_chua_tru_kho = None
        ly_do = _vi_sao_chua_tru(doc, hang)
        if ly_do:
            hk._bo_tru_kho(doc, ly_do)
        else:
            hk.xet_ton(doc)
    doc.vgb_tang_cho_gia_von = cint(doc.get('vgb_chua_tru_kho'))


def doi_sang_ban(doc):
    """Đơn vừa đổi từ tặng sang bán ngay lúc ghi sổ: không xuất theo kho và 64181 của đơn tặng, để trừ bù vào 632."""
    from vagabond import hach_toan_kho as hk
    doc.vgb_tang_kho = None
    doc.vgb_tang_kho_moi = 0
    _go_64181(doc)
    if hk.ban_tru_kho_dang_bat(doc.company, doc.get('posting_date')):
        doc.vgb_tru_kho_ban = 1
        hk._bo_tru_kho(doc, 'Phương thức thanh toán đổi từ Hàng tặng sang bán ngay lúc ghi sổ.')
    else:
        doc.update_stock = 0


def chia_lo_xuat(doc, nhom):
    """Chia lô theo hạn dùng cho các cặp (mã, kho) trong nhom, tạo gói lô xuất.

    Tách ra từ truoc_ghi_so (#243) để hoá đơn bán trừ kho v542 dùng lại
    đúng một đường chia lô, không viết bản thứ hai.

    Codex #397: thành phần có lô của bộ sản phẩm (packed_items) cũng được
    chia lô, nếu cặp (mã, kho) của nó nằm trong nhom. Lõi ghép dòng thành
    phần vào SLE với voucher_detail_no là dòng hàng cha và lượng p.qty
    (selling_controller.get_item_list), nên gói lô dựng đúng như vậy.
    """
    from erpnext.stock.serial_batch_bundle import SerialBatchCreation
    from erpnext.stock.doctype.batch.batch import get_available_batches
    lo_con = {}
    for ma, kho in sorted(nhom):
        if frappe.get_cached_value('Item', ma, 'has_batch_no'):
            lo_con[(ma, kho)] = dict(get_available_batches(frappe._dict(item_code=ma,
                warehouse=kho, qty=0, based_on='Expiry', posting_date=doc.posting_date,
                posting_time=doc.posting_time)))
    # (dòng, lượng kho, dòng hàng làm voucher_detail_no, nhãn báo lỗi)
    dong_ds = [(d, flt(d.stock_qty), d.name, 'Dòng %s' % d.idx) for d in doc.items]
    for p in doc.get('packed_items') or []:
        dong_ds.append((p, flt(p.qty), p.get('parent_detail_docname'),
            'Thành phần %s của bộ %s' % (p.item_code, p.get('parent_item'))))
    # Trừ phần đã chọn tay trước, rồi chia phần tự chọn cho cả hoá đơn.
    # Hai dòng cùng mã không được cùng lấy nguyên một lượng của lô đầu.
    for d, sl_can, _, nhan in dong_ds:
        con = lo_con.get((d.item_code, d.warehouse))
        if con is None:
            continue
        da_chon = []
        if d.get('batch_no'):
            da_chon = [(d.batch_no, sl_can)]
        elif d.get('serial_and_batch_bundle'):
            goi_cu = frappe.get_doc('Serial and Batch Bundle', d.serial_and_batch_bundle)
            da_chon = [(r.batch_no, abs(flt(r.qty))) for r in goi_cu.entries if r.batch_no]
        for lo, sl in da_chon:
            con[lo] = flt(con.get(lo)) - sl
            if con[lo] < -0.000001:
                frappe.throw('%s: lô %s tại %s không đủ lượng đã chọn hoặc hết hạn. Chọn lại lô đúng.' % (nhan, lo, d.warehouse))
    for d, sl_can, chi_tiet, nhan in dong_ds:
        if not frappe.get_cached_value('Item', d.item_code, 'has_batch_no'):
            continue
        if d.get('batch_no') or d.get('serial_and_batch_bundle'):
            continue  # lõi kiểm lô đã chọn, không âm thầm đổi sang lô khác
        con = lo_con.get((d.item_code, d.warehouse))
        if con is None:
            if d.doctype == 'Packed Item':
                continue  # thành phần ngoài nhom: giữ như cũ
            con = lo_con[(d.item_code, d.warehouse)]
        chon, can = {}, sl_can
        for lo, sl in con.items():
            lay = min(max(0, flt(sl)), can)
            if lay:
                chon[lo] = lay
                con[lo] -= lay
                can -= lay
            if can < 0.000001:
                break
        if can > 0.000001:
            frappe.throw('%s, món %s tại %s thiếu %s theo lô còn dùng. Kiểm lô trước khi ghi sổ.' % (nhan, d.item_code, d.warehouse, can))
        goi = SerialBatchCreation(dict(item_code=d.item_code, warehouse=d.warehouse,
            company=doc.company, voucher_type=doc.doctype, voucher_no=doc.name,
            voucher_detail_no=chi_tiet, posting_date=doc.posting_date, posting_time=doc.posting_time,
            posting_datetime='%s %s' % (doc.posting_date, doc.posting_time),
            actual_qty=-sl_can, qty=sl_can, batches=chon, type_of_transaction='Outward',
            do_not_submit=True)).make_serial_and_batch_bundle()
        if not goi.get('name'):
            frappe.throw('Món %s tại %s chưa đủ lô còn dùng. Kiểm lô và hạn dùng trước khi ghi sổ.' % (d.item_code, d.warehouse))
        d.serial_and_batch_bundle = goi.name


def chan_xuat_tay(doc, method=None):
    """Chặn cả Desk/API ở Document, không chỉ giấu nút của app.

    Không thể suy ra phiếu xuất không khai nguồn là của khách nào. Vì vậy
    phiếu dùng 64181 phải dẫn về hoá đơn; SI mới tự xuất thì không xuất lại.
    """
    if doc.docstatus == 2:
        return
    if doc.flags.get('vgb_may_tru_bu'):
        # Phiếu trừ bù do máy lập cho đúng phần còn thiếu của hoá đơn (tru_kho_bu._lap_phieu).
        # Cờ chỉ nằm trong bộ nhớ của lượt lập, người dùng và API không gửi được.
        return
    tk = {d.expense_account for d in doc.items if d.get('s_warehouse') and d.get('expense_account')}
    la_tang = any(frappe.get_cached_value('Account', t, 'account_number') == '64181' for t in tk)
    ten = doc.get('vgb_hoa_don_tang')
    if not la_tang and not ten:
        return
    if not ten:
        frappe.throw('Phiếu xuất dùng 64181 cần chọn Hoá đơn hàng tặng liên quan. '
            'Hoá đơn đã tự xuất kho thì không lập thêm phiếu xuất tay.')
    hd = frappe.get_doc('Sales Invoice', ten)
    if hd.company != doc.company:
        frappe.throw('Hoá đơn hàng tặng và phiếu kho phải cùng công ty.')
    if hd.get('vgb_tang_kho_moi'):
        frappe.throw('Hoá đơn %s dùng luồng tự xuất kho khi ghi sổ. Không xuất tay thêm cho cùng hàng; '
            'kiểm Sổ kho từ hoá đơn.' % ten)
    # Phiếu cũ chỉ đối chiếu, không tự lập hoặc sửa chứng từ quá khứ.
    from vagabond.minvoice_an_toan import la_hang_tang
    if not la_hang_tang(hd) or hd.docstatus != 1:
        frappe.throw('Chọn đúng hoá đơn hàng tặng cũ đã ghi sổ để kế toán đối chiếu phiếu xuất riêng.')
    frappe.db.get_value('Sales Invoice', ten, 'name', for_update=True)
    trung = frappe.db.get_value('Stock Entry', {'vgb_hoa_don_tang': ten,
        'docstatus': ['!=', 2], 'name': ['!=', doc.name or '']}, 'name')
    if trung:
        frappe.throw('Hoá đơn %s đã có phiếu xuất %s. Mở phiếu đó để đối chiếu, không lập thêm lần xuất.' % (ten, trung))
