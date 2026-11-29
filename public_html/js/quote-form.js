// Turns the quote form into a ready-to-send email in the visitor's email app (no server needed)
document.querySelectorAll('.quote-form').forEach(function (form) {
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var f = e.target;
    var v = function (n) { return f.elements[n] ? f.elements[n].value : ''; };
    var body =
      'Name: ' + v('name') + '\n' +
      'Phone: ' + v('phone') + '\n' +
      'Email: ' + v('email') + '\n' +
      'Neighborhood / Zip: ' + v('area') + '\n' +
      'What I want lit: ' + v('service') + '\n\n' +
      v('message');
    window.location.href = 'mailto:service@san-antonio-christmas-light-installation.com' +
      '?subject=' + encodeURIComponent('Christmas Light Quote Request - ' + v('name')) +
      '&body=' + encodeURIComponent(body);
    var status = f.querySelector('.form-note');
    if (status) status.textContent =
      'Your email app should open with your message ready. Just press Send! If nothing opens, call or text (512) 679-9023.';
  });
});
