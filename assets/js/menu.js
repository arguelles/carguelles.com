(function () {
  var nav = document.querySelector(".site-nav");
  var btn = nav && nav.querySelector(".menu-toggle");
  if (!btn) return;
  btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  });
})();
