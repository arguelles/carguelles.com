(function () {
  // Long CV categories open with six papers; the button reveals the rest. Without JS all are shown.
  Array.prototype.forEach.call(document.querySelectorAll(".pub-cv-category"), function (cat) {
    var btn = cat.querySelector(".pub-show-all");
    var more = cat.querySelectorAll(".pub-more");
    if (!btn || !more.length) return;
    Array.prototype.forEach.call(more, function (p) { p.hidden = true; });
    btn.hidden = false;
    btn.addEventListener("click", function () {
      Array.prototype.forEach.call(more, function (p) { p.hidden = false; });
      btn.remove();
    });
  });
  // Jump links: open the category in full so the target is not hidden.
  if (location.hash && location.hash.indexOf("#cat-") === 0) {
    var target = document.getElementById(location.hash.slice(1));
    var b = target && target.querySelector(".pub-show-all");
    if (b) b.click();
  }

  var all = document.getElementById("all");
  if (!all) return;
  var yearSel = document.getElementById("pub-year");
  var search = document.getElementById("pub-search");
  var empty = all.querySelector(".pub-empty");
  var pubs = Array.prototype.slice.call(all.querySelectorAll(".pub"));
  var groups = Array.prototype.slice.call(all.querySelectorAll(".pub-year-group"));
  pubs.forEach(function (p) { p.dataset.search = p.textContent.toLowerCase(); });

  function apply() {
    var y = yearSel.value;
    var q = search.value.trim().toLowerCase();
    var shown = 0;
    pubs.forEach(function (p) {
      var ok = (!y || p.dataset.year === y) &&
        (!q || p.dataset.search.indexOf(q) !== -1);
      p.hidden = !ok;
      if (ok) shown++;
    });
    groups.forEach(function (g) {
      g.hidden = !g.querySelector(".pub:not([hidden])");
    });
    empty.hidden = shown > 0;
  }
  yearSel.addEventListener("change", apply);
  search.addEventListener("input", apply);
  apply();
})();
