/* Footer config.
   adslyBadgeHtml stays empty until Adsly sends the "Featured on Adsly" snippet.
   Paste that HTML here and it appears in the footer badge slot. */
var adslyBadgeHtml = "";

(function () {
  var slot = document.querySelector("[data-adsly-badge]");
  if (!slot || !adslyBadgeHtml) return;
  slot.innerHTML = adslyBadgeHtml;
})();
