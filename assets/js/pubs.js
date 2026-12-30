(function () {
  // CV categories: sorted newest first (or by citations); each opens with six papers until "Show all".
  var SHOWN = 6;
  var cats = Array.prototype.slice.call(document.querySelectorAll(".pub-cv-category"));
  function layout(cat) {
    var pubs = Array.prototype.slice.call(cat.querySelectorAll(".pub-list > .pub"));
    var open = cat.dataset.open === "1";
    pubs.forEach(function (p, i) { p.hidden = !open && i >= SHOWN; });
  }
  function sortAll(key) {
    cats.forEach(function (cat) {
      var list = cat.querySelector(".pub-list");
      var pubs = Array.prototype.slice.call(list.children);
      pubs.sort(function (a, b) {
        if (key === "cites") {
          var d = (+b.dataset.cites || 0) - (+a.dataset.cites || 0);
          if (d) return d;
        }
        return (b.dataset.date || "").localeCompare(a.dataset.date || "");
      });
      pubs.forEach(function (p) { list.appendChild(p); });
      layout(cat);
    });
    Array.prototype.forEach.call(document.querySelectorAll(".pub-sort button"), function (b) {
      b.setAttribute("aria-pressed", b.dataset.sort === key ? "true" : "false");
    });
  }
  cats.forEach(function (cat) {
    var btn = cat.querySelector(".pub-show-all");
    if (!btn) return;
    btn.hidden = false;
    btn.addEventListener("click", function () { cat.dataset.open = "1"; layout(cat); btn.remove(); });
  });
  Array.prototype.forEach.call(document.querySelectorAll(".pub-sort button"), function (b) {
    b.addEventListener("click", function () { sortAll(b.dataset.sort); });
  });
  if (cats.length) sortAll("date");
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
