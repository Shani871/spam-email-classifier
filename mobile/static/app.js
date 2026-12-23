// Progressive extras: installable app, "Warn your family" sharing. The page works without this file.
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/m/sw.js', { scope: '/m/' }).catch(() => {});
}

let installPrompt = null;
window.addEventListener('beforeinstallprompt', (event) => {
  event.preventDefault();
  installPrompt = event;
  document.querySelectorAll('[data-install]').forEach((button) => { button.hidden = false; });
});

document.addEventListener('click', async (event) => {
  const install = event.target.closest('[data-install]');
  if (install && installPrompt) {
    installPrompt.prompt();
    await installPrompt.userChoice;
    installPrompt = null;
    install.hidden = true;
  }
  const share = event.target.closest('[data-share]');
  if (share) {
    // Shares the verdict and the warning names only, never the message itself.
    const text = share.dataset.shareText + '\n' + location.origin + '/m/';
    if (navigator.share) {
      try { await navigator.share({ text }); } catch (error) { /* closed by the user */ }
    } else if (navigator.clipboard) {
      await navigator.clipboard.writeText(text);
      share.textContent = share.dataset.shareDone;
    }
  }
});

document.addEventListener('DOMContentLoaded', () => {
  if (navigator.share || navigator.clipboard) {
    document.querySelectorAll('[data-share]').forEach((button) => { button.hidden = false; });
  }
});
