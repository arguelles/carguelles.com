(function () {
  var links = document.querySelectorAll("a.contact-link[data-user][data-domain]");
  Array.prototype.forEach.call(links, function (a) {
    var addr = a.dataset.user + "@" + a.dataset.domain;
    a.href = "mailto:" + addr;
    if (a.dataset.show === "address") a.textContent = addr;
  });
})();
