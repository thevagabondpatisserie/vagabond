"""Ba cửa kho #243 cần giao dịch thật, CHỈ trên bench dùng một lần.

Từ thư mục sites của bench:
    ../env/bin/python -m vagabond.khung.bench_thu.kho_tang_243

Có commit và hai tiến trình MariaDB riêng. Không nhập vào nen.CA, không
chạy bằng savepoint, không chạy trên site thật. Kết quả nằm trong
VGB_ARTIFACTS/kho-tang-243.json. Bench CI bị huỷ sau job.
"""
import json
import hashlib
import os
from pathlib import Path
import subprocess
import socket
import sys
import time
import traceback

import frappe

SITE = 'bench-ci.localhost'
_KET_NOI = socket.socket.connect


def _noi_noi_bo(sock, dia_chi):
    if isinstance(dia_chi, tuple) and dia_chi[0] not in ('127.0.0.1', '::1', 'localhost'):
        raise RuntimeError('Bench cấm kết nối ra ngoài: %s' % dia_chi[0])
    return _KET_NOI(sock, dia_chi)


def _tep(hd):
    return hashlib.sha256(hd.encode()).hexdigest()


def _mo():
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Chỉ chạy trong GitHub Actions trên bench dùng một lần.')
    socket.socket.connect = _noi_noi_bo
    frappe.init(site=SITE, sites_path='.')
    frappe.connect()
    if not frappe.conf.get('vagabond_bench_thu'):
        raise RuntimeError('Thiếu khoá vagabond_bench_thu.')
    frappe.set_user('Administrator')
    frappe.flags.vagabond_kiem_that = True


def _dong():
    frappe.db.rollback()
    frappe.destroy()


def _dung(dieu, ten):
    if not dieu:
        raise AssertionError(ten)


def _duyet(hd):
    from vagabond import hang_tang
    hd.save(ignore_permissions=True)
    # Fixture cần nháp đã duyệt để hai tiến trình cùng tranh kho lúc submit.
    hang_tang._ghi_duyet(hd, 'Kiểm bench giao dịch thật #243, không giao bánh')
    hd.reload()
    hd.flags.ignore_permissions = True


def _anh(hd):
    """Giữ cả tên dòng, số lượng và tiền để phát hiện bút toán thay/nhân đôi."""
    return {
        'status': frappe.db.get_value('Sales Invoice', hd, 'docstatus'),
        'sle': frappe.get_all('Stock Ledger Entry', filters={
            'voucher_type': 'Sales Invoice', 'voucher_no': hd},
            fields=['name', 'actual_qty', 'stock_value_difference', 'is_cancelled'], order_by='name'),
        'gl': frappe.get_all('GL Entry', filters={
            'voucher_type': 'Sales Invoice', 'voucher_no': hd},
            fields=['name', 'account', 'debit', 'credit', 'is_cancelled'], order_by='name'),
        'bundle': frappe.get_all('Serial and Batch Bundle', filters={
            'voucher_type': 'Sales Invoice', 'voucher_no': hd},
            fields=['name', 'docstatus', 'total_qty'], order_by='name'),
    }


def _tien(anh, cty):
    tk = frappe.db.get_value('Account', {'company': cty, 'account_number': '64181'}, 'name')
    gia = -sum(d.stock_value_difference for d in anh['sle'] if not d.is_cancelled)
    chi = sum(d.debit-d.credit for d in anh['gl'] if not d.is_cancelled and d.account == tk)
    _dung(gia > 0 and abs(gia-chi) < 0.01, '64181 phải bằng giá vốn thực SLE')
    _dung(abs(sum(d.debit-d.credit for d in anh['gl'] if not d.is_cancelled)) < 0.01, 'GL phải cân')


def _con(hd, thu_muc, mat_phan_hoi=False):
    _mo()
    try:
        doc = frappe.get_doc('Sales Invoice', hd)
        doc.flags.ignore_permissions = True
        thu_muc = Path(thu_muc)
        (thu_muc / (_tep(hd) + '.ready')).touch()
        han = time.monotonic() + 100
        while not ((thu_muc / 'go').exists() or (thu_muc / (_tep(hd) + '.go')).exists()):
            if time.monotonic() > han:
                raise TimeoutError('Không nhận được hàng rào bắt đầu')
            time.sleep(0.02)
        try:
            doc.submit()
            frappe.db.commit()
            kq = {'hoa_don': hd, 'ghi_so': True, 'pid': os.getpid()}
        except Exception as e:
            frappe.db.rollback()
            from vagabond.loi_csdl import chet_giao_dich
            kq = {'hoa_don': hd, 'ghi_so': False, 'pid': os.getpid(), 'loai': type(e).__name__,
                'tam_thoi': chet_giao_dich(e), 'loi': str(e)}
        if mat_phan_hoi:
            # Commit đã thành công nhưng không trả kết quả cho caller.
            # Không ném trong bench execute vì cửa đó có thể gọi lại hàm.
            _dung(kq['ghi_so'], 'Không mô phỏng mất phản hồi khi submit thực sự thất bại')
        else:
            (thu_muc / (_tep(hd) + '.json')).write_text(json.dumps(kq, ensure_ascii=False))
    finally:
        _dong()


def _tien_trinh(ds, ten, mat_phan_hoi=False, lan_luot=False):
    thu_muc = Path(os.environ['VGB_ARTIFACTS']) / ten
    thu_muc.mkdir(parents=True, exist_ok=False)
    tien_trinh = []
    try:
        for hd in ds:
            args = [sys.executable, '-m', 'vagabond.khung.bench_thu.kho_tang_243', '--con', hd, str(thu_muc)]
            if mat_phan_hoi:
                args.append('--mat-phan-hoi')
            tien_trinh.append(subprocess.Popen(args))
        han = time.monotonic() + 30
        while not all((thu_muc / (_tep(hd) + '.ready')).exists() for hd in ds):
            _dung(all(p.poll() is None for p in tien_trinh), 'Tiến trình con hỏng trước hàng rào')
            if time.monotonic() > han:
                raise TimeoutError('Hai tiến trình không tới hàng rào đúng hạn')
            time.sleep(0.02)
        if lan_luot:
            # Mọi tiến trình đã mở ảnh chụp dữ liệu; cho từng tờ ghi xong rồi mới tới tờ sau.
            for hd, p in zip(ds, tien_trinh):
                (thu_muc / (_tep(hd) + '.go')).touch()
                _dung(p.wait(timeout=90) == 0, 'Tiến trình con thoát lỗi')
        else:
            (thu_muc / 'go').touch()
        for p in tien_trinh:
            _dung(p.wait(timeout=90) == 0, 'Tiến trình con thoát lỗi')
        if mat_phan_hoi:
            _dung(not (thu_muc / (_tep(ds[0]) + '.json')).exists(), 'Caller không nhận phản hồi')
            return []
        return [json.loads((thu_muc / (_tep(hd) + '.json')).read_text()) for hd in ds]
    finally:
        for p in tien_trinh:
            if p.poll() is None:
                p.kill()
                p.wait()


def _hai_don_4():
    from vagabond.khung.kiem_that.thu_hang_tang_kho_243 import _nen
    _mo()
    try:
        hd, kho, lo = _nen()
        hd.items[0].qty = 4
        _duyet(hd)
        hd2 = frappe.copy_doc(hd)
        hd2.insert(ignore_permissions=True)
        _duyet(hd2)
        ds, mon, cty = [hd.name, hd2.name], hd.items[0].item_code, hd.company
        frappe.db.commit()
        return ds, mon, cty, kho, lo
    finally:
        _dong()


def _mot_du_mot_bu(ds, mon, kho, cty):
    """Tồn 5, hai đơn tặng 4 bánh: một tờ xuất 4, tờ kia trừ bù đúng 1 vào 64181, tồn về 0."""
    cho = {t: frappe.db.get_value('Sales Invoice', t, 'vgb_chua_tru_kho') for t in ds}
    _dung(sorted(cho.values()) == [0, 1], 'Một tờ đủ hàng, một tờ chờ trừ bù: %s' % cho)
    thang, thua = sorted(ds, key=lambda t: cho[t])
    a, b = _anh(thang), _anh(thua)
    _dung(a['status'] == 1 and b['status'] == 1, 'Cả hai đã ghi sổ')
    _dung(sum(d.actual_qty for d in a['sle']) == -4, 'Tờ đủ hàng xuất đúng 4 bánh')
    _dung(not b['sle'] and not b['bundle'], 'Tờ chờ trừ bù không tự xuất kho')
    _dung(abs(sum(d.debit-d.credit for d in b['gl'])) < 0.01, 'GL tờ chờ trừ bù phải cân')
    phieu = frappe.get_all('Stock Entry', filters={'vgb_hd_tru_bu': thua, 'docstatus': 1}, pluck='name')
    bu = frappe.get_all('Stock Ledger Entry', filters={'voucher_type': 'Stock Entry',
        'voucher_no': ['in', phieu or ['']], 'is_cancelled': 0}, fields=['actual_qty', 'stock_value_difference'])
    _dung(sum(d.actual_qty for d in bu) == -1, 'Phiếu trừ bù chỉ lấy 1 bánh còn lại')
    tk = frappe.db.get_value('Account', {'company': cty, 'account_number': '64181'}, 'name')
    no = frappe.get_all('GL Entry', filters={'voucher_type': 'Stock Entry', 'voucher_no': ['in', phieu],
        'is_cancelled': 0, 'account': tk}, fields=['debit', 'credit'])
    _dung(abs(sum(d.debit-d.credit for d in no) + sum(d.stock_value_difference for d in bu)) < 0.01, 'Trừ bù vào đúng 64181')
    _dung(frappe.db.get_value('Bin', {'item_code': mon, 'warehouse': kho}, 'actual_qty') == 0, 'Tồn về 0, không âm')
    _tien(a, cty)
    return a, b, thua


def dong_thoi():
    ds, mon, cty, kho, lo = _hai_don_4()
    kq = _tien_trinh(ds, 'dong-thoi-243-' + frappe.generate_hash(length=6))
    _mo()
    try:
        _dung(len({d['pid'] for d in kq}) == 2, 'Phải là hai tiến trình riêng')
        # v1262: thiếu tồn không chặn đơn tặng. Tờ tới sau vẫn ghi sổ, chờ trừ bù. Chỉ lỗi khoá cơ sở dữ
        # liệu (deadlock, chờ khoá quá hạn) mới được làm rớt một tờ trong lượt tranh; tờ đó phải còn nguyên nháp.
        print('TRANH KHO TANG ' + json.dumps(kq, ensure_ascii=False), flush=True)
        rot = [d for d in kq if not d['ghi_so']]
        _dung(len(rot) <= 1 and all(d['tam_thoi'] for d in rot), 'Chỉ lỗi khoá tạm thời mới được làm rớt một tờ: %s' % rot)
        for d in rot:
            nhap = _anh(d['hoa_don'])
            _dung(nhap['status'] == 0 and not nhap['sle'] and not nhap['gl'] and not nhap['bundle'], 'Tờ rớt không để lại SLE/GL/bundle')
            lai = frappe.get_doc('Sales Invoice', d['hoa_don'])
            lai.flags.ignore_permissions = True
            lai.submit()
            frappe.db.commit()
        a, b, _ = _mot_du_mot_bu(ds, mon, kho, cty)
        return {'dat': True, 'ket_qua_con': kq, 'thang': a, 'thua': b, 'kho': kho, 'lo': lo}
    finally:
        _dong()


def anh_chup_cu():
    """v1269: tờ sau đã đọc dữ liệu TRƯỚC khi tờ đầu ghi xong, rồi mới ghi sổ. Không tranh khoá nên không
    deadlock che mất: đúng thứ tự làm bench đỏ lúc có lúc không ở dong_thoi."""
    ds, mon, cty, kho, lo = _hai_don_4()
    kq = _tien_trinh(ds, 'anh-chup-243-' + frappe.generate_hash(length=6), lan_luot=True)
    _dung(all(d['ghi_so'] for d in kq), 'Cả hai tờ phải ghi sổ: %s' % kq)
    _mo()
    try:
        thua = ds[1]
        try:
            _mot_du_mot_bu(ds, mon, kho, cty)
        except AssertionError as e:
            print('DO TREN MA CU 1: %s' % e, flush=True)
        _dung(thua == ds[1], 'Tờ ghi sau là tờ chờ trừ bù')
    finally:
        _dong()
    try:
        _trung_luot_bu(thua, mon, kho, lo)
    except AssertionError as e:
        print('DO TREN MA CU 2: %s' % e, flush=True)
    return {'dat': True, 'ket_qua_con': kq}


def _trung_luot_bu(hd, mon, kho, lo):
    """Lượt trừ bù mở trước, lượt khác trừ xong một phần rồi lượt này mới chạy: không được trừ lần hai."""
    from vagabond import tru_kho_bu as tb
    from vagabond.khung.kiem_that.thu_hang_tang_kho_243 import _nhap_kho
    _mo()
    try:
        cu = frappe.get_doc('Sales Invoice', hd)
        frappe.flags.vgb_dang_may_ghi_sx = True
        _nhap_kho(cu.company, kho, mon, 10, lo)
        frappe.db.commit()
        frappe.db.get_value('Sales Invoice', hd, 'vgb_tru_bu')  # mở ảnh chụp trước lượt kia
        subprocess.run([sys.executable, '-m', 'vagabond.khung.bench_thu.kho_tang_243', '--bu', hd], check=True, timeout=90)
        kq = tb.tru_bu(hd, nguon='bench: lượt mở trước')
        frappe.db.commit()
        _dung(bool(kq.get('bo_qua')), 'Lượt mở trước phải nhận ra lượt kia đã trừ: %s' % kq)
        _dung(frappe.db.get_value('Bin', {'item_code': mon, 'warehouse': kho}, 'actual_qty') == 7, 'Chỉ trừ 3 bánh còn thiếu một lần')
        _dung(frappe.db.get_value('Sales Invoice', hd, 'vgb_chua_tru_kho') == 0, 'Hoá đơn hết chờ trừ kho')
    finally:
        frappe.flags.vgb_dang_may_ghi_sx = False
        _dong()


def _con_bu(hd):
    _mo()
    try:
        from vagabond import tru_kho_bu as tb
        kq = tb.tru_bu(hd, nguon='bench: lượt chen giữa')
        frappe.db.commit()
        _dung(len(kq.get('phieu') or []) == 1, 'Lượt chen giữa phải lập một phiếu: %s' % kq)
    finally:
        _dong()


def nhieu_dong_nhieu_lo():
    from vagabond.khung.kiem_that.thu_hang_tang_kho_243 import _nen
    from vagabond.khung.kiem_that.thu_ma_cap_so import _lo_thu
    from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry
    _mo()
    try:
        hd, kho, lo1 = _nen()
        mon = hd.items[0].item_code
        lo2 = _lo_thu(mon).name
        ph = make_stock_entry(item_code=mon, qty=3, company=hd.company,
            to_warehouse=kho, rate=18000, do_not_save=True)
        ph.items[0].batch_no = lo2
        ph.items[0].use_serial_batch_fields = 1
        ph.insert(ignore_permissions=True)
        ph.submit()
        hd.set_posting_time = 1
        hd.posting_date = frappe.utils.today()
        hd.posting_time = frappe.utils.nowtime()
        hd.items[0].qty = 4
        hd.append('items', {'item_code': mon, 'qty': 4, 'rate': 108000})
        _duyet(hd)
        hd.submit()
        hd.reload()
        a = _anh(hd.name)
        _dung(sum(d.actual_qty for d in a['sle']) == -8, 'Hai dòng phải xuất đủ 8')
        _dung(frappe.db.get_value('Bin', {'item_code': mon, 'warehouse': kho}, 'actual_qty') == 0, 'Tồn hai lô phải hết')
        tong = {}
        for d in hd.items:
            _dung(bool(d.serial_and_batch_bundle), 'Mỗi dòng cần bundle')
            bo = frappe.get_doc('Serial and Batch Bundle', d.serial_and_batch_bundle)
            _dung(sum(abs(e.qty) for e in bo.entries) == 4, 'Bundle mỗi dòng đúng 4 bánh')
            for e in bo.entries:
                tong[e.batch_no] = tong.get(e.batch_no, 0) + abs(e.qty)
        _dung(tong == {lo1: 5, lo2: 3}, 'Không dùng lại tồn lô giữa hai dòng')
        _tien(a, hd.company)
        frappe.db.commit()
        return {'dat': True, 'hoa_don': hd.name, 'phan_bo': tong, 'anh': a}
    finally:
        _dong()


def mat_phan_hoi():
    from vagabond.khung.kiem_that.thu_hang_tang_kho_243 import _nen
    _mo()
    try:
        hd, kho, lo = _nen()
        ten, cty = hd.name, hd.company
        frappe.db.commit()
    finally:
        _dong()
    _tien_trinh([ten], 'mat-phan-hoi-243-' + frappe.generate_hash(length=6), mat_phan_hoi=True)
    _mo()
    try:
        truoc = _anh(ten)
        _dung(truoc['status'] == 1, 'Commit phải tồn tại dù caller không nhận phản hồi')
        _dung(sum(d.actual_qty for d in truoc['sle']) == -2, 'Lần đầu xuất đúng 2')
        for _ in range(2):
            hd = frappe.get_doc('Sales Invoice', ten)
            hd.flags.ignore_permissions = True
            try:
                hd.submit()
            except frappe.ValidationError:
                pass
            frappe.db.commit()
            _dung(_anh(ten) == truoc, 'Thử lại sau reload không thêm hoặc sửa dòng SLE/GL/bundle')
        _tien(truoc, cty)
        return {'dat': True, 'hoa_don': ten, 'anh': truoc, 'lan_thu_lai': 2}
    finally:
        _dong()


def chay():
    tep = Path(os.environ['VGB_ARTIFACTS']) / 'kho-tang-243.json'
    kq = {}
    try:
        for ten, ham in [('anh_chup_cu', anh_chup_cu), ('nhieu_dong_nhieu_lo', nhieu_dong_nhieu_lo), ('mat_phan_hoi', mat_phan_hoi)]:
            kq[ten] = ham()
            tep.write_text(json.dumps(kq, ensure_ascii=False, indent=2, default=str))
            print('PASS ' + ten, flush=True)
    except Exception:
        kq['loi'] = traceback.format_exc()
        tep.write_text(json.dumps(kq, ensure_ascii=False, indent=2, default=str))
        raise


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--con':
        _con(sys.argv[2], sys.argv[3], '--mat-phan-hoi' in sys.argv)
    elif len(sys.argv) > 1 and sys.argv[1] == '--bu':
        _con_bu(sys.argv[2])
    else:
        chay()
