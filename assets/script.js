// Publication filter: buttons toggle visibility via data-tags on each entry.
(function () {
  var buttons = document.querySelectorAll('.filters button');
  var pubs = document.querySelectorAll('.pub');
  var groups = document.querySelectorAll('.group');

  function apply(tag) {
    pubs.forEach(function (p) {
      var tags = (p.getAttribute('data-tags') || '').split(' ');
      var show = tag === 'all' || tags.indexOf(tag) !== -1;
      p.hidden = !show;
    });
    groups.forEach(function (g) {
      var any = g.querySelector('.pub:not([hidden])');
      g.hidden = !any;
    });
    buttons.forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-filter') === tag ? 'true' : 'false');
    });
    try { history.replaceState(null, '', tag === 'selected' ? location.pathname + location.hash.split('?')[0] : '?pubs=' + tag + location.hash); } catch (e) {}
  }

  buttons.forEach(function (b) {
    b.addEventListener('click', function () { apply(b.getAttribute('data-filter')); });
  });

  var q = new URLSearchParams(location.search).get('pubs');
  var valid = Array.prototype.map.call(buttons, function (b) { return b.getAttribute('data-filter'); });
  apply(q && valid.indexOf(q) !== -1 ? q : 'selected');

  // Jumping to a paper from a research theme should reveal it even if filtered out.
  function reveal() {
    var id = location.hash.slice(1);
    var el = id && document.getElementById(id);
    if (el && el.hidden) { apply('all'); el.scrollIntoView(); }
  }
  window.addEventListener('hashchange', reveal);
  reveal();
})();
