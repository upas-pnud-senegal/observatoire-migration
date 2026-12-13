# -*- coding: utf-8 -*-
"""Construit la version UPAS de l'Observatoire à partir du dossier source du site.
Usage : python3 construire_version_upas.py <dossier_source> <dossier_cible> <url_publique>
Le dossier cible reçoit le site complet, rebaptisé (auteur UPAS – PNUD Sénégal), sans lien vers le site d'origine.
"""
import os, re, shutil, subprocess, sys

SRC, DST, URL = sys.argv[1], sys.argv[2], sys.argv[3].rstrip('/') + '/'
AUTEUR = 'UPAS – PNUD Sénégal'
CONTACT_NOM, CONTACT_MAIL = 'Ousseynou NDOYE', 'ousseynou.ndoye@undp.org'

# 1. copie (sans l'historique git du dossier cible)
for n in os.listdir(DST) if os.path.isdir(DST) else []:
    if n not in ('.git', 'CNAME', '.nojekyll', 'outils'):
        p = os.path.join(DST, n)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
os.makedirs(DST, exist_ok=True)
for n in os.listdir(SRC):
    s, d = os.path.join(SRC, n), os.path.join(DST, n)
    shutil.copytree(s, d) if os.path.isdir(s) else shutil.copy2(s, d)
open(os.path.join(DST, '.nojekyll'), 'w').close()

def sub(rel, pairs):
    p = os.path.join(DST, rel); t = open(p, encoding='utf-8').read()
    for a, b in pairs:
        if a not in t:
            raise SystemExit(f'Motif introuvable dans {rel} : {a[:80]}')
        t = t.replace(a, b)
    open(p, 'w', encoding='utf-8').write(t)

# 2. page
idx = os.path.join(DST, 'index.html'); t = open(idx, encoding='utf-8').read()
t = re.sub(r'<script data-goatcounter=[^>]*></script>\n?', '', t)
t = t.replace('<script src="js/audience.js"></script>\n', '')
t = t.replace('<title>Observatoire de la migration irrégulière au départ du Sénégal — Impact ON</title>',
              f'<title>Observatoire de la migration irrégulière au départ du Sénégal — {AUTEUR}</title>')
t = t.replace('<p class="retour"><a href="../">← Impact ON</a></p>', f'<p class="retour">{AUTEUR}</p>')
t = t.replace('<li>Les analyses sont personnelles et n’engagent aucune institution.</li>',
              '<li>Document de travail de l’UPAS : les analyses n’engagent ni le PNUD ni le Système des Nations Unies.</li>')
t = t.replace(' <li>La fréquentation est mesurée de façon anonyme (GoatCounter), sans cookie ni donnée personnelle.</li>', '')
t = re.sub(r"<div class='pied-lab'>Une publication</div>.*?</div> <div class='pied-col'>",
           f"<div class='pied-lab'>Une publication</div> <div class='pied-nom'>{AUTEUR}</div> <p>Conception, collecte des données et analyses</p> <p>Dakar, Sénégal</p> <p class='pied-contact'>Pour plus d’information : {CONTACT_NOM}<br>✉ <a href='mailto:{CONTACT_MAIL}'>{CONTACT_MAIL}</a></p> </div> <div class='pied-col'>",
           t, count=1, flags=re.S)
t = re.sub(r"<p>Impact ON \(2026\)\. <i>Observatoire de la migration irrégulière au départ du Sénégal</i> \[tableau de bord en ligne\]\. [^<]*</p> <p><a href='\.\./'>Retour au site Impact ON</a></p>",
           f"<p>{AUTEUR} (2026). <i>Observatoire de la migration irrégulière au départ du Sénégal</i> [tableau de bord en ligne]. {URL}</p>", t)
t = t.replace("<a href='mailto:ndoye20d@gmail.com'>ndoye20d@gmail.com</a>", f"<a href='mailto:{CONTACT_MAIL}'>{CONTACT_MAIL}</a>")
t = t.replace('ndoye20d@gmail.com', CONTACT_MAIL)
open(idx, 'w', encoding='utf-8').write(t)
for f in ('js/audience.js',):
    p = os.path.join(DST, f)
    if os.path.exists(p): os.remove(p)

# 3. scripts et fichiers de la base
sub('js/donnees.js', [("https://ndoye20d.github.io/observatoire-migration/data/base/", URL + 'data/base/')])
sub('js/synth.js', [('(Impact ON)', '(' + AUTEUR + ')')])
sub('scripts/build_base.py', [
    ("URL = 'https://ndoye20d.github.io/observatoire-migration/'", f"URL = '{URL}'"),
    ("'editeur': 'Impact ON'", f"'editeur': '{AUTEUR}'"),
    ("'contact': 'ndoye20d@gmail.com'", f"'contact': '{CONTACT_NOM}, {CONTACT_MAIL}'"),
    ('f"Impact ON ({version[:4]}).', 'f"' + AUTEUR + ' ({version[:4]}).'),
    ("('Éditeur : Impact ON', False)", f"('Éditeur : {AUTEUR}', False)"),
])
lm = os.path.join(DST, 'data/base/LISEZMOI.md'); t = open(lm, encoding='utf-8').read()
t = t.replace('Éditeur : Impact ON · Site : https://ndoye20d.github.io/observatoire-migration/', f'Éditeur : {AUTEUR} · Site : {URL}')
t = t.replace('Contact : ndoye20d@gmail.com', f'Pour plus d’information : {CONTACT_NOM}, {CONTACT_MAIL}')
t = t.replace('Impact ON (2026).', AUTEUR + ' (2026).').replace('https://ndoye20d.github.io/observatoire-migration/', URL)
open(lm, 'w', encoding='utf-8').write(t)

# 4. régénère la base avec les nouvelles métadonnées (journal repris tel quel)
subprocess.run([sys.executable, 'scripts/build_base.py'], cwd=DST, check=True, stdout=subprocess.DEVNULL)

# 5. contrôle : plus aucune trace du site d'origine
reste = subprocess.run(['grep', '-rIl', '-i', '-e', 'impact on', '-e', 'impact-on', '-e', 'ndoye20d', '-e', 'goatcounter', '.'],
                       cwd=DST, capture_output=True, text=True).stdout.split()
reste = [r for r in reste if not r.startswith('./.git/')]
print('Fichiers contenant encore une référence :', reste or 'aucun')
