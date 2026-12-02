/* Ur documentation site: mark the section you are reading in the top bar. */
(function () {
  'use strict';
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav-links a'));
  if (!links.length || !('IntersectionObserver' in window)) { return; }
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) { return; }
      links.forEach(function (a) { a.removeAttribute('aria-current'); });
      var a = byId[e.target.id];
      if (a) { a.setAttribute('aria-current', 'true'); }
    });
  }, { rootMargin: '-45% 0px -50% 0px' });
  Object.keys(byId).forEach(function (id) {
    var s = document.getElementById(id);
    if (s) { io.observe(s); }
  });
})();

/* Presenting: press 1–6 to jump to a part, 0 for the top. */
(function () {
  'use strict';
  var parts = ['top', 'question', 'research', 'ideas', 'process', 'app', 'reflection'];
  document.addEventListener('keydown', function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey) { return; }
    var t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT|VIDEO)$/.test(t.tagName))) { return; }
    var i = '0123456'.indexOf(e.key);
    if (i < 0 || !e.key) { return; }
    var el = document.getElementById(parts[i]);
    if (el) { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
})();
