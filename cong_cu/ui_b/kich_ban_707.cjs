/* v707 (#631, Codex #642): kịch bản máy chụp đo bằng trình duyệt CÓ CSS các chỗ sửa của bản 707.
 * Chạy ĐÚNG app_bep.js với máy chủ giả (chup.cjs). Màn thật mở qua ô tìm nghiệp vụ như người dùng,
 * dữ liệu là dữ liệu bịa. Mỗi màn có hàm kiem trả danh sách lỗi đo được; rỗng là đạt.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_707.cjs --che-do bat \
 *     --khung 360x780,390x844,844x390,1366x768 --ra /tmp/anh707
 *
 * Chip điểm bán (UI108) và chip tên dài (UI105) đo trên ĐÚNG markup nguồn sinh ra (posChipNut thật
 * của 09-tinh-tien-quay.js và chuỗi nút của 56-doi-soat-ck.js), gắn vào trang để lớp vẽ ui-b tự xếp.
 */
'use strict';
var fs = require('fs');
var path = require('path');
var BEP = path.resolve(__dirname, '..', '..', 'vagabond', 'public', 'js', 'bep');

async function moMan(t, tu, tieuDe) {
  await t.fill('.vgbtim', tu);
  await t.waitForSelector('#vgbKQ .hub');
  var ok = await t.evaluate(function (td) {
    var h = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf(td) >= 0; })[0];
    if (!h) return false;
    h.click();
    return true;
  }, tieuDe);
  if (!ok) throw new Error('Ô tìm không ra "' + tieuDe + '"');
  await t.waitForSelector('#vgbBack');
  await t.waitForTimeout(600);
}

/* Nút Đối soát chuyển khoản đúng chuỗi trong 56-doi-soat-ck.js (dòng chip điểm bán). */
var CHIP_DIEM = '<button class="btn gh" style="width:auto;margin:0;padding:4px 12px;font-size:13px;border-radius:999px;white-space:nowrap">' +
  '🏪 TCV <b>1</b> · 390.000 đ</button>';
var DAI = 'Nhân Viên Bán Hàng Online Qua Fanpage (Sales Online) 5';

module.exports = [
  { ten: 'v707-van-don', cho: '.gwrap', du_lieu: { 'vagabond.van_don.danh_sach': { message: [] }, 'vagabond.van_don.bo_loc': { message: {} },
      'vagabond.van_don.ds_shipper': { message: [] }, 'vagabond.van_don.ds_diem_pickup': { message: [] } }, mo: async function (t) { await moMan(t, 'vận đơn', 'Vận đơn'); await t.waitForSelector('.vdfoot'); },
    kiem: async function (t, bat) {
      if (!bat) return [];
      return t.evaluate(function () {
        var loi = [], f = document.querySelector('.vdfoot');
        if (!f) return ['không thấy thanh nút đáy .vdfoot'];
        var nut = Array.prototype.slice.call(f.querySelectorAll('.btn'));
        var r = f.getBoundingClientRect(), cot = getComputedStyle(f).gridTemplateColumns.split(' ').filter(function (x) { return parseFloat(x) > 0; }).length;
        var gap = parseFloat(getComputedStyle(f).columnGap) || 0, oRong = (r.width - gap * (cot - 1)) / cot;
        nut.forEach(function (b) {
          var w = b.getBoundingClientRect().width;
          if (Math.abs(w - oRong) > 1.5) loi.push('nút "' + b.innerText.trim() + '" rộng ' + Math.round(w) + ', ô lưới ' + Math.round(oRong));
        });
        var hang = {};
        nut.forEach(function (b) { hang[Math.round(b.getBoundingClientRect().top)] = 1; });
        var soHang = Object.keys(hang).length;
        if (innerWidth >= 600 && soHang !== 1) loi.push('màn rộng ' + innerWidth + ' mà thanh đáy ' + soHang + ' hàng');
        if (innerWidth < 600 && soHang > 2) loi.push('màn hẹp ' + innerWidth + ' mà thanh đáy ' + soHang + ' hàng');
        var cao = document.querySelector('.vf') ? document.querySelector('.vf').getBoundingClientRect().height : r.height;
        if (cao / innerHeight > 0.3) loi.push('thanh đáy cao ' + Math.round(cao) + ' trên màn ' + innerHeight + ' (quá 30%)');
        var sau = document.querySelector('[aria-label="Ngày sau"]');
        if (sau && sau.querySelector('svg') && /play/i.test(sau.innerHTML)) loi.push('nút Ngày sau vẽ hình nút phát');
        return loi;
      });
    } },
  { ten: 'v707-xuat-tra-ncc', cho: '.gwrap', du_lieu: { 'vagabond.tra_ncc.khoi_dong': { message: {} }, 'vagabond.tra_ncc.ds_phieu': { message: [] } }, mo: async function (t) { await moMan(t, 'trả nhà', 'Xuất trả nhà cung cấp'); await t.waitForSelector('.xkttt'); },
    kiem: async function (t, bat) {
      /* UI107 bằng bàn phím thật của trình duyệt: Tab tới chip "30 ngày", Enter, màn vẽ lại, tiêu điểm phải ở
         chip "30 ngày" mới (không rơi về đầu trang). Rồi phím cách trên chip "7 ngày". */
      var phim = [];
      for (var lan = 0; lan < 2; lan++) {
        var nhan = lan ? '7 ngày' : '30 ngày', phimBam = lan ? ' ' : 'Enter';
        await t.locator('#vgb button', { hasText: nhan }).first().focus();
        await t.keyboard.press(phimBam === ' ' ? 'Space' : 'Enter');
        await t.waitForTimeout(1500);
        var o = await t.evaluate(function () { var a = document.activeElement; return a && a !== document.body ? (a.innerText || '').replace(/\s+/g, ' ').trim() + '|' + a.getAttribute('aria-pressed') : 'body'; });
        if (o.indexOf(nhan) !== 0 || !/\|true$/.test(o)) phim.push('chọn chip ' + nhan + ' bằng ' + (phimBam === ' ' ? 'phím cách' : 'Enter') + ' xong tiêu điểm ở ' + o);
      }
      return phim.concat(await t.evaluate(function (bat) {
        var loi = [];
        Array.prototype.slice.call(document.querySelectorAll('.xkttt .xktso')).forEach(function (s) {
          var h = s.getBoundingClientRect().height;
          if (h < 43.5) loi.push('số lọc "' + s.innerText.trim() + '" cao ' + Math.round(h));
          /* Ô flex nuốt khoảng trắng giữa chữ và <b>số</b> (bắt được ở ảnh 390 vòng 1 của #642). */
          var so = s.querySelector('b'), truoc = so && so.previousSibling, r = document.createRange();
          if (truoc && truoc.nodeType === 3) {
            r.selectNodeContents(truoc);
            var khe = so.getBoundingClientRect().left - r.getBoundingClientRect().right;
            if (khe < 2) loi.push('số lọc "' + s.innerText.trim() + '" dính chữ: khe ' + Math.round(khe));
          }
        });
        var chu = Array.prototype.slice.call(document.querySelectorAll('#vgb [data-tb], #vgb .posc')).map(function (c) { return c.innerText.replace(/\s+/g, ' ').trim(); });
        ['Tất cả', 'Chờ ghi sổ', 'Đã ghi sổ'].forEach(function (t) {
          var c = chu.filter(function (x) { return x.indexOf(t) === 0; })[0];
          if (!c) loi.push('không thấy chip ' + t);
          else if (!/\d\s*$/.test(c)) loi.push('chip "' + c + '" không có số');
        });
        return loi;
      }, bat));
    } },
  { ten: 'v707-but-toan', cho: '.gwrap', mo: async function (t) { await moMan(t, 'bút toán', 'Bút toán'); await t.waitForSelector('#btQ'); },
    du_lieu: { 'vagabond.but_toan.danh_sach': { message: { dem: {}, rows: [
      { name: 'PKT-2026-00001', user_remark: 'Ghi nhận khoản thử ngắn', posting_date: '2026-11-27', total_debit: 6255270, docstatus: 1 },
      { name: 'PKT-2026-00002', user_remark: 'Quyết toán khoản đã chi bằng tiền được cấp trước theo hồ sơ thử có diễn giải rất dài để xuống dòng', posting_date: '2026-11-23', total_debit: 22983000, docstatus: 1 }] } } },
    kiem: async function (t, bat) {
      return t.evaluate(function () {
        var loi = [], o = document.getElementById('btQ'), cs = getComputedStyle(o);
        if (cs.textAlign !== 'left' && cs.textAlign !== 'start') loi.push('ô tìm căn ' + cs.textAlign);
        if (parseFloat(cs.fontSize) > 16) loi.push('ô tìm chữ ' + cs.fontSize);
        if (+cs.fontWeight > 500) loi.push('ô tìm chữ đậm ' + cs.fontWeight);
        if (o.scrollWidth > o.clientWidth + 1 && o.value === '') {
          /* Chữ gợi ý dài hơn ô thì trình duyệt tự cắt, chỉ ghi nhận khi cỡ chữ lớn bất thường (đã đo ở trên). */
        }
        var phai = Array.prototype.slice.call(document.querySelectorAll('#vgb .hub')).map(function (h) {
          var b = Array.prototype.slice.call(h.querySelectorAll('b')).pop();
          return b ? Math.round(h.getBoundingClientRect().right - b.getBoundingClientRect().right) : null;
        }).filter(function (x) { return x != null; });
        if (phai.length >= 2 && Math.max.apply(null, phai) - Math.min.apply(null, phai) > 2) loi.push('số tiền không thẳng mép phải: cách mép ' + phai.join(', '));
        return loi;
      });
    } },
  { ten: 'v707-chip-diem-va-chip-dai', cho: '.gwrap', pham_vi: '#thu707', mo: async function (t) {
    var posChipNut = fs.readFileSync(path.join(BEP, '09-tinh-tien-quay.js'), 'utf8');
    var dau = posChipNut.indexOf('function posChipNut('), cuoi = posChipNut.indexOf('\n}\n', dau) + 2;
    await t.evaluate(function (a) {
      /* eslint-disable no-eval */
      var posChipNut = eval('(' + a.ham.replace(/^function posChipNut/, 'function') + ')');
      var w = document.createElement('div');
      w.id = 'thu707';
      w.setAttribute('style', 'position:fixed;left:12px;top:120px;z-index:60;width:340px');
      w.innerHTML = '<div id="thuDiem">' + a.diem + '</div><div id="thuDai" style="margin-top:12px">' +
        posChipNut('data-x="1"', a.dai, false) + '</div>';
      document.getElementById('vgb').appendChild(w);
    }, { ham: posChipNut.slice(dau, cuoi), diem: CHIP_DIEM, dai: DAI });
    await t.waitForTimeout(150); },
    kiem: async function (t, bat) {
      if (!bat) return [];
      return t.evaluate(function () {
        var loi = [], b = document.querySelector('#thuDiem button'), so = b.querySelector('b');
        var r = document.createRange();
        var truoc = Array.prototype.slice.call(b.childNodes).filter(function (n) { return n.nodeType === 3 && /TCV/.test(n.textContent); })[0];
        r.selectNodeContents(truoc);
        var chuTruoc = r.getBoundingClientRect(), bSo = so.getBoundingClientRect();
        if (bSo.left - chuTruoc.right < 2) loi.push('chữ TCV dính số: khe ' + Math.round(bSo.left - chuTruoc.right));
        var sau = so.nextSibling;
        r.selectNodeContents(sau);
        var chuSau = r.getBoundingClientRect();
        if (chuSau.left - bSo.right < 2) loi.push('số dính dấu chấm giữa: khe ' + Math.round(chuSau.left - bSo.right));
        if (b.getBoundingClientRect().height > 46) loi.push('chip điểm bán xuống dòng, cao ' + Math.round(b.getBoundingClientRect().height));
        var d = document.querySelector('#thuDai button'), rd = d.getBoundingClientRect();
        var rc = document.createRange(); rc.selectNodeContents(d);
        var dong = Array.prototype.slice.call(rc.getClientRects()), tren = Math.min.apply(null, dong.map(function (x) { return x.top; })), duoi = Math.max.apply(null, dong.map(function (x) { return x.bottom; }));
        if (tren - rd.top < 6 || rd.bottom - duoi < 6) loi.push('chip tên dài dính viền: trên ' + Math.round(tren - rd.top) + ', dưới ' + Math.round(rd.bottom - duoi));
        if (rd.height < 44) loi.push('chip tên dài cao ' + Math.round(rd.height));
        return loi;
      });
    } }
];

/* v708 (#631, ảnh iPhone 02/12): dòng Vận đơn trên điện thoại. Dữ liệu bịa cùng dạng một ngày giao thật:
   tên khách, địa chỉ dài, ghi chú, COD. Đo: cột chữ dùng ít nhất 70% bề ngang dòng; hàng nút nằm DƯỚI chữ;
   chip trạng thái một dòng. */
var VD_DONG = [
  { name: 'VD-THU-1', ma_don: '90001', khach: 'Chị Khách Thử', tag_gio: '18h - 20h', phuong: 'Phường Gia Định', kenh: 'Shipper nội bộ',
    dia_chi: '280/29 Đường Thử Nghiệm, chung cư Mẫu, Phường Gia Định, Hồ Chí Minh', mon_chinh: 'Bánh Ổ Roman De La Rose, size 12cm', so_mon: 2,
    trang_thai: 'Chờ giao', ghi_chu_in: '20h Happy Birthday bạn Thử', tien_thu_ho: 0 },
  { name: 'VD-THU-2', ma_don: '90002', khach: 'Anh Khách Hai', tag_gio: '14h - 16h', phuong: 'Phường 12', kenh: 'Shipper nội bộ',
    dia_chi: '2 Đường Mẫu, Phường 12, Quận Tân Bình, Hồ Chí Minh', mon_chinh: 'Bánh Ổ Mille Crepe Tiramisu, size 18cm', so_mon: 1,
    trang_thai: 'Chờ giao', ghi_chu_in: '15h30 / COD HAPPY BIRTHDAY, viết chữ lên bánh màu xanh, kèm nến số 3 và thiệp nhỏ ghi tên bé', tien_thu_ho: 870000, goi_truoc: 1, chup_truoc: 1 }
];
module.exports.push({ ten: 'v708-van-don-dong', cho: '.gwrap',
  du_lieu: { 'vagabond.van_don.danh_sach': { message: VD_DONG }, 'vagabond.van_don.bo_loc': { message: {} },
    'vagabond.van_don.ds_shipper': { message: [] }, 'vagabond.van_don.ds_diem_pickup': { message: [] } },
  mo: async function (t) { await moMan(t, 'vận đơn', 'Vận đơn'); await t.waitForSelector('.hub[data-vd]'); await t.evaluate(function () { var h = document.querySelector('.hub[data-vd]'); h.scrollIntoView({ block: 'start' }); scrollBy(0, -120); }); await t.waitForTimeout(300); },
  kiem: async function (t, bat) {
    if (!bat) return [];
    return t.evaluate(function () {
      var loi = [];
      Array.prototype.slice.call(document.querySelectorAll('.vdhub')).forEach(function (h) {
        var r = h.getBoundingClientRect(), ht = h.querySelector('.ht').getBoundingClientRect(), nut = h.querySelector('.vdnut');
        if (innerWidth < 600) {
          if (ht.width / r.width < 0.7) loi.push('cột chữ chỉ ' + Math.round(ht.width) + ' trên dòng ' + Math.round(r.width));
          if (nut && nut.children.length && nut.getBoundingClientRect().top < ht.bottom - 1) loi.push('hàng nút không nằm dưới chữ');
          var bs = Array.prototype.slice.call(h.querySelectorAll('.vdnutd>.btn'));
          if (bs.length > 1 && Math.abs(bs[0].getBoundingClientRect().top - bs[bs.length - 1].getBoundingClientRect().top) > 2) loi.push('nút bản đồ và Phân công không cùng hàng');
          bs.forEach(function (b) { if (b.getBoundingClientRect().height < 44) loi.push('nút cao ' + Math.round(b.getBoundingClientRect().height)); });
          bs.forEach(function (b) { if (b.getBoundingClientRect().right > r.right + 0.5) loi.push('nút tràn mép dòng ' + Math.round(b.getBoundingClientRect().right) + '>' + Math.round(r.right)); });
        }
        var gc = h.querySelector('.vdtag>.vdgc');
        if (gc && !/thiệp nhỏ ghi tên bé$/.test(gc.innerText.trim()) && h.getAttribute('data-vd') === 'VD-THU-2') loi.push('ghi chú bị cắt: ' + gc.innerText.trim());
        if (gc && gc.getBoundingClientRect().right > h.getBoundingClientRect().right) loi.push('ghi chú tràn mép dòng');
        Array.prototype.slice.call(h.querySelectorAll('.vdtag>span:not(.vdgc)')).forEach(function (s) {
          if (s.getBoundingClientRect().height > 26) loi.push('chip "' + s.innerText.trim() + '" gãy dòng, cao ' + Math.round(s.getBoundingClientRect().height));
        });
      });
      return loi;
    });
  } });

/* v708 (#631 UI113): danh sách Tặng quà khách VIP có hàng chip trạng thái đếm số và chip trên từng thẻ. */
module.exports.push({ ten: 'v708-tang-qua-dot', cho: '.gwrap',
  du_lieu: { 'vagabond.tang_qua.ds_dot': { message: {
    ds: [
      { name: 'TQ-THU-1', ten_dot: 'Trung thu 2026', dip: 'Trung thu', nam: 2026, trang_thai_dot: 'Dang chay', ten_tt_ngan: 'Đang chạy', tong: 42, da_lh: 30, da_tang: 12 },
      { name: 'TQ-THU-2', ten_dot: 'Tết 2027', dip: 'Tết', nam: 2027, trang_thai_dot: 'Nhap', ten_tt_ngan: 'Nháp', tong: 0, da_lh: 0, da_tang: 0 }
    ],
    chip_tt: [{ k: '', ten: 'Tất cả', so: 2 }, { k: 'Nhap', ten: 'Nháp', so: 1 }, { k: 'Dang chay', ten: 'Đang chạy', so: 1 }, { k: 'Da dong', ten: 'Đã đóng', so: 0 }]
  } } },
  mo: async function (t) { await moMan(t, 'tặng quà', 'Tặng quà khách VIP'); await t.waitForSelector('[data-tqtt]'); },
  kiem: async function (t, bat) {
    /* Giao diện cũ: chip posChipNut cao 37 ở mọi màn từ trước, nên chỉ đo 44 khi bật giao diện mới. */
    return t.evaluate(function (bat) {
      var loi = [];
      var c = Array.prototype.slice.call(document.querySelectorAll('[data-tqtt]'));
      if (c.length !== 4) loi.push('hàng chip trạng thái có ' + c.length + ' chip');
      c.forEach(function (x) {
        if (!/\d$/.test(x.innerText.trim())) loi.push('chip "' + x.innerText.trim() + '" thiếu số');
        if (bat && x.getBoundingClientRect().height < 44) loi.push('chip cao ' + Math.round(x.getBoundingClientRect().height));
      });
      /* Codex #643 P2: hàng chip cuộn ngang, bốn chip cùng một hàng, không xuống dòng. */
      if (c.length && Math.abs(c[0].getBoundingClientRect().top - c[c.length - 1].getBoundingClientRect().top) > 2) loi.push('hàng chip trạng thái xuống dòng');
      var hang = c.length ? c[0].parentNode : null;
      if (hang && getComputedStyle(hang).overflowX === 'visible') loi.push('hàng chip không cuộn ngang');
      var the = document.querySelectorAll('.tqd');
      if (the.length !== 2) loi.push('có ' + the.length + ' thẻ đợt');
      Array.prototype.slice.call(the).forEach(function (x) {
        if (/Dang chay|Nhap\b/.test(x.innerText)) loi.push('thẻ đợt còn mã không dấu');
      });
      return loi;
    }, !!bat);
  } });

/* v708 (anh Việt 02/12, ảnh Tin Zalo tự động): công tắc và nút gỡ tệp không bị giao diện mới kéo méo. Dựng nút
   bằng chính hàm của app (crmCongTac, dbCongTac, tdkO) trong một màn đang mở rồi đo rãnh và vùng bấm. */
module.exports.push({ ten: 'v708-cong-tac', cho: '.gwrap',
  du_lieu: { 'vagabond.tang_qua.ds_dot': { message: { ds: [], chip_tt: [] } } },
  mo: async function (t) { await moMan(t, 'tặng quà', 'Tặng quà khách VIP'); await t.waitForTimeout(300); },
  kiem: async function (t) {
    /* Hàm của app nằm trong vỏ kín nên cắt nguyên thân từ nguồn bep/ rồi dựng chuỗi HTML ở node. */
    var fs = require('fs'), path = require('path');
    var BEP = path.resolve(__dirname, '..', '..', 'vagabond', 'public', 'js', 'bep');
    function cat(tep, ten) { var m = fs.readFileSync(path.join(BEP, tep), 'utf8'); var i = m.indexOf('\nfunction ' + ten + '('); return m.slice(i + 1, m.indexOf('\n}\n', i) + 2); }
    var dung = new Function(cat('58-crm.js', 'crmCongTac') + cat('57-dat-ban.js', 'dbCongTac') +
      'return crmCongTac(\'data-thu="1"\', true) + crmCongTac(\'data-thu="2"\', false) + dbCongTac("thuDb1", true, false) + dbCongTac("thuDb2", false, true);');
    return t.evaluate(function (html) {
      var loi = [];
      var o = document.createElement('div');
      o.id = 'thuCongTac';
      o.style.cssText = 'display:flex;gap:16px;padding:16px;align-items:center';
      o.innerHTML = html;
      (document.querySelector('#vgb .gwrap') || document.querySelector('#vgb')).appendChild(o);
      Array.prototype.slice.call(o.querySelectorAll('button[role=switch]')).forEach(function (b, i) {
        var r = b.getBoundingClientRect(), ranh = b.firstElementChild.getBoundingClientRect(), nut = b.firstElementChild.firstElementChild.getBoundingClientRect();
        if (r.height < 44 || r.width < 44) loi.push('công tắc ' + i + ': vùng bấm ' + Math.round(r.width) + 'x' + Math.round(r.height));
        if (ranh.height > 32 || ranh.width / ranh.height < 1.5) loi.push('công tắc ' + i + ': rãnh méo ' + Math.round(ranh.width) + 'x' + Math.round(ranh.height));
        if (Math.abs((nut.top + nut.bottom) / 2 - (ranh.top + ranh.bottom) / 2) > 1) loi.push('công tắc ' + i + ': núm lệch khỏi giữa rãnh');
        if (getComputedStyle(b).backgroundColor !== 'rgba(0, 0, 0, 0)') loi.push('công tắc ' + i + ': nút còn tô nền');
      });
      return loi;
    }, dung());
  } });
