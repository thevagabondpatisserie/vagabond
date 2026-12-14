"""v808 (#772): dựng món GIẢ khai Bếp phụ trách D1 trên bench CI để chụp màn Desk.

Chỉ chạy trên bench CI riêng (van_don_ci.khoa). Ô custom_bep_phu_trach do nen_bench
dựng như site thật (chỉ Pastry, Baker, Lab); lựa chọn D1 phải đến từ after_migrate
của hai lượt `bench migrate` trong dung_ci.sh. Ở đây chỉ KIỂM điều đó, không tự thêm.
"""
import json
import os
from pathlib import Path

MA = 'KT808-ANH-D1'
O = 'custom_bep_phu_trach'


def tao():
    import frappe
    from vagabond.khung.staging.van_don_ci import khoa

    khoa()
    frappe.set_user('Administrator')
    ket = {}
    for dt in ('Item', 'Item Group'):
        op = frappe.db.get_value('Custom Field', {'dt': dt, 'fieldname': O}, 'options')
        if op is None:
            raise RuntimeError('Bench CI thiếu ô Bếp phụ trách trên ' + dt)
        dong = [x.strip() for x in op.split('\n')]
        if dong.count('D1') != 1:
            raise RuntimeError('Sau hai lượt migrate, D1 không xuất hiện đúng một lần trên ' + dt + ': ' + repr(dong))
        if [x for x in dong if x and x != 'D1'][:3] != ['Bếp Pastry', 'Bếp Baker', 'Bếp Lab']:
            raise RuntimeError('Mất hoặc đổi thứ tự lựa chọn cũ trên ' + dt + ': ' + repr(dong))
        ket[dt] = dong
    if frappe.db.exists('Item', MA):
        raise RuntimeError('Món giả đã tồn tại: ' + MA)
    frappe.get_doc({
        'doctype': 'Item', 'item_code': MA, 'item_name': 'Món thử D1 (giả)',
        'item_group': 'All Item Groups', 'stock_uom': 'Nos', 'is_stock_item': 0, O: 'D1',
    }).insert()
    frappe.db.commit()
    if frappe.db.get_value('Item', MA, O) != 'D1':
        raise RuntimeError('Món giả không lưu được D1')
    ket['mon'] = MA
    (Path(os.environ['VGB_ARTIFACTS']) / 'bep-d1-fixture.json').write_text(json.dumps(ket, ensure_ascii=False, indent=2))
    print(json.dumps(ket, ensure_ascii=False))


if __name__ == '__main__':
    import frappe
    frappe.init(site='bench-ci.localhost', sites_path=str(Path.cwd()))
    frappe.connect()
    try:
        tao()
    finally:
        frappe.destroy()
