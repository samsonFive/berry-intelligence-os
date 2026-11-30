/* A visible report page continues only its already-authorized research run. */
(() => {
  const form = document.querySelector('[data-company-report-check]');
  if (!form) return;
  let submitted = false;
  document.addEventListener('submit', () => { submitted = true; });
  const check = () => {
    if (submitted) return;
    if (document.visibilityState === 'visible') form.requestSubmit();
    else window.setTimeout(check, 15000);
  };
  window.setTimeout(check, 15000);
})();
