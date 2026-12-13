// Signal « Nouvelle note d'analyse » : pastille flottante qui renvoie vers l'encadré de téléchargement.
(function () {
  const CLE = 'obs-note-vue-2026-12';
  const pill = document.getElementById('note-pill');
  const bloc = document.getElementById('note-analyse');
  if (!pill || !bloc) return;
  let vu = false;
  try { vu = localStorage.getItem(CLE) === '1'; } catch (e) { /* rien */ }
  const marquer = () => { try { localStorage.setItem(CLE, '1'); } catch (e) { /* rien */ } pill.hidden = true; };
  if (!vu) setTimeout(() => { pill.hidden = false; }, 1500);
  pill.addEventListener('click', (e) => {
    if (e.target.closest('.note-pill-x')) { e.preventDefault(); marquer(); return; }
    e.preventDefault();
    if (window.OBS_ouvrir) window.OBS_ouvrir('tableau');
    setTimeout(() => { bloc.scrollIntoView({ behavior: 'smooth', block: 'center' }); bloc.classList.add('note-flash'); setTimeout(() => bloc.classList.remove('note-flash'), 1600); }, 60);
  });
  bloc.querySelectorAll('a[download]').forEach((a) => a.addEventListener('click', marquer));
})();
