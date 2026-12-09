/* #367: trang biên nhận đặt bánh.

   VIỆC ĐẦU TIÊN là gỡ token khỏi đường dẫn, TRƯỚC khi nạp Meta Pixel: Pixel
   tự gửi địa chỉ trang trong sự kiện PageView, để token trên đó là giao chìa
   khoá biên nhận của khách cho một bên thứ ba. Dữ liệu biên nhận giữ trong
   bộ nhớ phiên của chính tab này, nên khách tải lại trang vẫn thấy.

   Sự kiện GuiDon chỉ bắn MỘT lần cho một event_id (cờ trong bộ nhớ phiên).
   Máy chủ gửi cùng event_id qua Conversions API; Meta tự khử trùng. */
(function () {
  'use strict';
  var D = window.VGB_BIEN_NHAN || {};
  var KHOA = 'vgb_bien_nhan';
  function doc(k) { try { return window.sessionStorage.getItem(k); } catch (e) { return null; } }
  function ghi(k, v) { try { window.sessionStorage.setItem(k, v); } catch (e) { /* che do rieng tu */ } }

  /* v603 (Codex #489): giu ?ban=cu khi go token, de tai lai van la ban cu. */
  var BAN_CU = /(^|[?&])ban=cu(&|$)/i.test((window.location && window.location.search) || '');
  try {
    if (/^\/banh\/xong\/./.test(window.location.pathname)) window.history.replaceState(null, '', '/banh/xong' + (BAN_CU ? '?ban=cu' : ''));
  } catch (e) { /* trinh duyet cu */ }

  var o = document.getElementById('bien-nhan');
  function chu(k, macDinh) { return '<span data-vgb-chu="' + k + '">' + htmlChuWeb(k, macDinh) + '</span>'; }
  if (D.khong_token) {
    var cu = doc(KHOA);
    /* v603 (Codex #489): cong tac doi giua chung (bat hoac tat ban moi) thi
       tai lai /banh/xong ra trang kia. Tab chi co ban tom tat cua bien nhan ban
       moi thi chuyen sang dung trang ban moi de khach van thay bien nhan. */
    if (!cu && doc('vgb_bien_nhan_vue')) {
      try { window.location.replace('/web_moi/banh/xong'); return; } catch (e) { /* de trang mac dinh */ }
    }
    if (o) {
      o.innerHTML = cu || (("<main class=\"bn\">" + "<div class=\"bn-in\">" + "<p class=\"bn-nhan\">" + chu("bien_nhan_fae8f9966", "BIÊN NHẬN") + "</p>")
        + ("<h1>" + chu("bien_nhan_37a6f269e", "Biên nhận chỉ mở được từ đường dẫn The Vagabond hiện ngay sau khi đặt.") + "</h1>")
        + ("<p class=\"bn-cau\">" + chu("bien_nhan_bbd687e19", "Quý khách xem lại mã yêu cầu trong tin nhắn của The Vagabond, hoặc nhắn The Vagabond qua Zalo, Messenger ở cuối trang.") + "</p>")
        + ("<div class=\"bn-nut\">" + "<a class=\"nut chinh\" href=\"/banh\">" + chu("bien_nhan_6be58a5f5", "Về trang đặt bánh") + "</a>" + "</div>" + "</div>" + "</main>"));
    }
    return;
  }
  if (D.than) ghi(KHOA, D.than);

  var px = String(D.pixel_id || '').replace(/\D/g, '');
  var ev = D.su_kien || {};
  /* v664: gửi đơn sang GA4 (purchase), mã giao dịch là mã sự kiện; không gửi lần hai. */
  if (ev.ban && ev.event_id && typeof window.gtag === 'function' && !doc('vgb_ga_' + ev.event_id)) {
    window.gtag('event', 'purchase', {transaction_id: String(ev.event_id), value: Number(ev.gia_tri) || 0, currency: 'VND',
      items: (function () {
        /* Codex #575: giữ số lượng (mon_sl), gộp cùng mã; máy chủ cũ chỉ có ma_mon thì số lượng 1. */
        var ds = (ev.mon_sl && ev.mon_sl.length) ? ev.mon_sl : (ev.ma_mon || []).map(function (ma) { return {ma: ma, sl: 1}; });
        var gop = {}, thu = [];
        ds.forEach(function (x) {
          var ma = String((x && x.ma) || '').trim(); if (!ma) return;
          var sl = Math.max(1, Math.floor(Number(x.sl) || 0));
          if (!(ma in gop)) { gop[ma] = 0; thu.push(ma); }
          gop[ma] += sl;
        });
        return thu.map(function (ma) { return {item_id: ma, quantity: gop[ma]}; });
      }())});
    ghi('vgb_ga_' + ev.event_id, '1');
  }
  if (!px) return;
  /* Doan nap chuan cua Meta, viet lai cho doc duoc. */
  if (!window.fbq) {
    var n = window.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
    if (!window._fbq) window._fbq = n;
    n.push = n; n.loaded = true; n.version = '2.0'; n.queue = [];
    var t = document.createElement('script'); t.async = true; t.src = 'https://connect.facebook.net/en_US/fbevents.js';
    var s = document.getElementsByTagName('script')[0]; s.parentNode.insertBefore(t, s);
  }
  window.fbq('init', px);
  window.fbq('track', 'PageView');
  /* v762: máy đặt hộ thì máy chủ trả meta false, không bắn Pixel. */
  if (ev.ban && ev.meta !== false && ev.event_id && !doc('vgb_ev_' + ev.event_id)) {
    window.fbq('trackCustom', 'GuiDon',
      {value: Number(ev.gia_tri) || 0, currency: 'VND', content_ids: ev.ma_mon || [], content_type: 'product'},
      {eventID: String(ev.event_id)});
    ghi('vgb_ev_' + ev.event_id, '1');
  }
}());
