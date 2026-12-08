// Explicit loading keeps unopened experiments from starting Python workers.
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.experiment').forEach(box => {
    const start = box.querySelector('.start');
    const stop = box.querySelector('.stop');
    const status = box.querySelector('.status');
    start.addEventListener('click', () => {
      if (box.querySelector('iframe')) return;
      const frame = document.createElement('iframe');
      frame.src = box.dataset.url;
      frame.title = box.dataset.title;
      frame.allow = 'microphone; fullscreen';
      frame.setAttribute('allowfullscreen', '');
      box.querySelector('.mount').append(frame);
      box.classList.add('loaded');
      start.disabled = true; stop.hidden = false;
      status.textContent = 'Live laboratory opened. On first use, wait for Python to download and the controls to respond. If it stalls, open the full app.';
    });
    stop.addEventListener('click', () => {
      box.querySelector('iframe')?.remove();
      box.classList.remove('loaded');
      start.disabled = false; stop.hidden = true;
      status.textContent = 'Experiment stopped. Reloading starts a fresh session.';
    });
  });
});
