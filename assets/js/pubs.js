(function () {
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
