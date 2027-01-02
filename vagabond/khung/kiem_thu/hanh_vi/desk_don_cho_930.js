/* v930: form Đơn mua hàng trên Desk báo trễ hẹn và có hai nút Hẹn lại ngày giao, Huỷ phần chưa giao. */
const fs = require('fs');
const vm = require('vm');
const kq = {};
const goi = [];
let tra = {};
let xacNhan = true;
const ctx = {
  frappe: {
    ui: { form: { on: (_dt, h) => { ctx.H = h; } } },
    utils: { escape_html: x => String(x).replace(/</g, '&lt;') },
    datetime: { get_today: () => '2026-12-21', add_days: (d, n) => '2026-12-2' + (1 + n) },
    call: o => {
      goi.push(o.method + ':' + o.args.don + ':' + (o.args.ngay || o.args.ly_do || '') + ('mua_lai' in o.args ? ':' + o.args.mua_lai : ''));
      return Promise.resolve({ message: o.method.endsWith('tinh_trang') ? tra : { ok: 1 } });
    },
    prompt: (_f, cb) => { ctx.traLoi(cb); },
    confirm: (_s, f) => { if (xacNhan) f(); },
    show_alert: () => {}, msgprint: () => {}
  }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync('vagabond/public/js/purchase_order.js', 'utf8'), ctx);

function frm(docstatus) {
  const f = { bao: null, nut: {}, nap: 0,
    doc: { name: 'PO-7', docstatus: docstatus, items: [], taxes: [] },
    is_new: () => false, fields_dict: {}, cscript: { calculate_taxes_and_totals: () => {} }, set_df_property: () => {}, refresh_field: () => {}, toggle_display: () => {},
    dashboard: { set_headline_alert: (c, m) => { f.bao = { cau: c, mau: m }; } },
    add_custom_button: (ten, fn) => { f.nut[ten] = fn; },
    reload_doc: () => { f.nap++; } };
  return f;
}
const cho = ms => new Promise(r => setTimeout(r, ms || 5));

(async () => {
  try {
    const nutCua = f => Object.keys(f.nut).filter(k => k.indexOf('giao') >= 0).sort();
    tra = { cho_giao: 1, qua_hen: 1, tre_ngay: 11, dang_nhan: 0, sua: 1 };
    let f = frm(1); ctx.H.refresh(f); await cho();
    kq.tre = { mau: f.bao && f.bao.mau, cau: !!(f.bao && f.bao.cau.indexOf('Trễ hẹn 11 ngày') >= 0), nut: nutCua(f) };
    tra = { cho_giao: 1, qua_hen: 1, tre_ngay: 11, dang_nhan: 1, sua: 1 };
    f = frm(1); ctx.H.refresh(f); await cho();
    kq.dang_nhan = { mau: f.bao && f.bao.mau, cau: !!(f.bao && f.bao.cau.indexOf('Kho đang nhận') >= 0), nut: nutCua(f).length };
    tra = { cho_giao: 1, qua_hen: 1, tre_ngay: 11, dang_nhan: 0, sua: 0 };
    f = frm(1); ctx.H.refresh(f); await cho();
    kq.khong_sua = { mau: f.bao && f.bao.mau, nut: nutCua(f) };
    goi.length = 0;
    f = frm(0); ctx.H.refresh(f); await cho();
    kq.nhap = goi.filter(x => x.indexOf('tinh_trang') >= 0);
    tra = { cho_giao: 0, sua: 1 };
    f = frm(1); ctx.H.refresh(f); await cho();
    kq.het = { bao: f.bao, nut: nutCua(f) };
    tra = { cho_giao: 1, qua_hen: 1, tre_ngay: 11, dang_nhan: 0, sua: 1 };
    f = frm(1); ctx.H.refresh(f); await cho();
    goi.length = 0;
    ctx.traLoi = cb => cb({ ngay: '2026-12-24', ly_do: 'NCC hứa' });
    f.nut['Hẹn lại ngày giao'](); await cho();
    ctx.traLoi = cb => cb({ ly_do: 'NCC hết hàng' });
    f.nut['Huỷ phần chưa giao'](); await cho();
    ctx.traLoi = cb => cb({ ly_do: 'NCC hết hàng', mua_lai: 1 });
    f.nut['Huỷ phần chưa giao'](); await cho();
    kq.goi = goi.slice();
    kq.nap = f.nap;
    goi.length = 0; xacNhan = false;
    f.nut['Huỷ phần chưa giao'](); await cho();
    kq.huy_khong_xn = goi.slice();
  } catch (e) { kq.loi = String(e && e.stack || e); }
  process.stdout.write(JSON.stringify(kq));
})();
