// Turns any .quote-form into a ready-to-send email in the visitor's email app (no server needed).
// Every field with a name="" is included automatically.
document.querySelectorAll('.quote-form').forEach(function (form) {
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var f = e.target, lines = [], who = '';
    Array.prototype.forEach.call(f.elements, function (el) {
      if (!el.name || el.type === 'submit') return;
      lines.push(el.name.charAt(0).toUpperCase() + el.name.slice(1) + ': ' + el.value);
      if (!who && /name|business/i.test(el.name)) who = el.value;
    });
    var subject = (f.getAttribute('data-subject') || 'Christmas Light Quote Request') + (who ? ' - ' + who : '');
    window.location.href = 'mailto:service@san-antonio-christmas-light-installation.com' +
      '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(lines.join('\n'));
    var status = f.querySelector('.form-note');
    if (status) status.textContent =
      'Your email app should open with your message ready. Just press Send! If nothing opens, call or text (512) 679-9023.';
  });
});
