/* ==========================================================================
   SALON DEVS LISTENED
   Le lien entre le jeu (src/09c-net.js) et les salons du site où il est publié : https://devslistened.tadhglewis.com. build.py charge leur
   bibliothèque, qui ajoute DevsListened à la page ; sa documentation : docs/multiplayer.md de https://github.com/tadhglewis/devslistened.
   Elle garde l'identifiant de chaque joueur, se reconnecte seule, et désigne l'hôte. Tous les messages du jeu passent par « m » :
   l'hôte écoute ceux des invités, un invité ceux de l'hôte, et tous l'état que chaque joueur publie ({ t: 'p' }).
   ========================================================================== */
const SALON = {
  r: null, n: 0, askT: 0, ended: 0, ph: '', // le salon, le numéro du dernier essai d'entrée, la phase annoncée
  /* Phase dite à tout le salon : l'hôte dont la page est rechargée sait ainsi qu'une partie tournait (netFriends) */
  phase(ph) { if (ph !== SALON.ph) { SALON.ph = ph; SALON.r.share({ ph }); } },
};
function netCan() { return !!window.DevsListened; }
/* Dans un salon (l'écran Multijoueur montre alors le salon, Retour demande de le quitter) */
function netInLobby() { return NET.role !== 'off'; }

/* Pourquoi un salon ne s'ouvre pas, ou s'est fermé (raisons de la bibliothèque, « silent » : l'hôte ne répond pas) */
function netWhy(why) {
  switch (why) {
    case 'not-found': return _t('Salon introuvable. Vérifiez le code, ou l\u0027hôte a fermé le salon.');
    case 'full': return _t('Ce salon est complet.');
    case 'removed': return _t('L\u0027hôte vous a exclu du salon.');
    case 'moved': return _t('Vous avez ouvert ce salon dans un autre onglet.');
    case 'silent': return _t('L\u0027hôte ne répond pas. Réessayez, ou demandez-lui de créer un nouveau salon.');
    case 'ended': return _t('Le salon est fermé.');
    default: return NET.joined ? _t('La connexion au serveur de jeu est perdue.') : _t('Le serveur de jeu est injoignable.');
  }
}

/* Entrée dans un salon, ou ouverture d'un nouveau (o.create) */
function netSalonJoin(o) {
  const n = ++SALON.n;
  DevsListened.join(Object.assign({ maxPlayers: NET_MAX, name: NET.nick, runHidden: true }, o)).then((room) => {
    if (n === SALON.n) netSalonIn(room); else room.leave(); // le joueur a renoncé entre-temps
  }, (e) => { if (n === SALON.n) netSalonRefused((e && e.reason) || 'offline'); });
}
function netSalonRefused(why) {
  const list = NET.quickList, o = NET.hostOpts;
  if (why === 'taken' && NET.role === 'host') { netReset(); netHost(o); return; } // code déjà pris : on en tire un autre
  if (list) { const g = NET.grp; netReset(); netQuickNext(list); NET.grp = g; return; }
  NETD.why = why; netFail(netWhy(why));
}
function netSalonIn(room) {
  Object.assign(SALON, { r: room, ph: '', ended: 0 });
  Object.assign(NET, { up: true, me: room.me.id, code: room.code, hostSeen: performance.now(), hostId: room.host ? room.host.id : '' });
  NET.nick = netRoomNick(room.me.name);
  NETD.code = room.code; netdLog('salon ' + room.code + ' : entré, hôte ' + room.isHost);
  const on = (e, f) => room.on(e, (...a) => { if (SALON.r === room) f(...a); });
  on('m', netSalonMsg);
  on('away', (p) => { if (NET.role === 'host') netHostDrop(p.id); else if (p.id === NET.hostId) netMigSoon(); }); // l'hôte n'est plus là : écran « Migration de l'hôte » s'il ne revient pas vite
  on('back', (p) => { if (NET.role === 'client' && p.id === NET.hostId) netMigDone(); });
  on('leave', (p) => netHostDrop(p.id, true));
  on('host', () => { if (room.isHost) { if (NET.role === 'client') netTakeOver(); } else if (NET.role === 'host') netDemote(); });
  on('change', (p) => { if (!p.isMe) return; netSiteNamed(); if (NET.code !== room.code) { NET.code = room.code; if (NET.role === 'host') netLobbyChanged(); else netRender(); } }); // le site a envoyé mon nom, ou un nouveau code
  on('offline', netSalonDown);
  on('online', netSalonBack);
  on('end', (why) => { NETD.why = why; SALON.r = null; netdLog('salon fermé (' + why + ')'); netLost(netWhy(why)); });
  if (room.isHost) { if (NET.role === 'client') NET.cfg = netMyCfg(); netHostUp(); return; } // (tous partis : le salon est à moi)
  NET.role = 'client'; NET.quickList = null;
  netSend(netHi());
}
/* Deux joueurs du même nom : le salon appelle le second « Sam 2 », et le jeu aussi (16 caractères au plus, le numéro compris) */
function netRoomNick(name) {
  const k = name.startsWith(NET.nick) ? /^ \d+$/.exec(name.slice(NET.nick.length)) : null;
  return k ? NET.nick.slice(0, 16 - k[0].length).trim() + k[0] : NET.nick;
}
function netSalonMsg(m, from) {
  if (!m || typeof m !== 'object' || from.id === NET.me) return;
  if (m.t === 'p') { // l'état d'un joueur de la partie, envoyé à tous
    const pl = NET.players.get(from.id); if (!pl || !pl.ig) return;
    pl.seen = performance.now(); netState(from.id, m.p, m.ts);
  } else if (NET.role === 'host') netHostMsg(from.id, m);
  else if (NET.role === 'client' && SALON.r.host && SALON.r.host.id === from.id) netClientMsg(m);
}
/* L'hôte demande à un joueur, ou à tous, de se présenter (netHi) */
function netSalonAsk(id) { SALON.r.send('m', { t: 'who' }, id === undefined ? SALON.r.others : id); }

/* Coupure : la bibliothèque se reconnecte seule pendant deux minutes, à la même place. Une partie avec d'autres joueurs est figée en
   attendant (playHold : ni tir ni touche qui ne compterait pas) ; seul avec des bots, l'hôte continue. */
function netSalonDown() {
  NET.up = false; netdLog('connexion perdue');
  if (NET.on && !MATCH.fin && (NET.role === 'client' || NET.players.size > 1)) netMigShow(_t('Connexion perdue. Retour dans la partie...'), _t('Reconnexion'));
}
function netSalonBack() {
  const now = performance.now();
  NET.up = true; NET.hostSeen = now; for (const p of NET.players.values()) p.seen = now;
  netdLog('reconnecté'); netKeyAll(); netMigDone();
  if (NET.role === 'client' && !SALON.r.isHost) netSend(netHi()); // (l'hôte a peut-être changé pendant ce temps : « host » suit)
}
function netSalonLeave() { const r = SALON.r; SALON.r = null; SALON.n++; if (r) r.leave(); }

/* Le jeu est chargé : le bouton « Inviter des amis » du site ouvre un salon, un lien d'invitation y entre, et une page rechargée ou rouverte
   y revient, sans entrer d'elle-même dans la partie (netFriends) */
function netAutoJoin() {
  if (!netCan()) return;
  const code = DevsListened.invitedTo;
  if (code) { uiOpen('multi', ['main']); netStatus(_t('Connexion au salon {0}...', code)); netRender(); } // (le serveur met quelques secondes s'il dormait)
  // le nom tapé dans le jeu, lu à chaque entrée ; celui du site, que la bibliothèque connaît, passe avant
  DevsListened.withFriends({ maxPlayers: NET_MAX, runHidden: true, get name() { return NET.own && !netSiteNick() ? netClean($('netName').value) : undefined; } }, netFriends, (e) => {
    if (NET.role !== 'off') return;
    netdReset('client', DevsListened.invitedTo || ''); NETD.why = (e && e.reason) || 'offline';
    if (MATCH.state === 'menu') uiOpen('multi', ['main']);
    netFail(netWhy(NETD.why));
  });
}
/* room.returned : la page a été rechargée, ou fermée puis rouverte. Le joueur retrouve son salon, et choisit lui-même de rejoindre la partie
   (« Rejoindre la partie ») : fermer le jeu doit laisser voir les menus et les Options. */
function netFriends(room) {
  const live = !!room.shared.ph && room.shared.ph !== 'lobby', back = room.returned;
  // il joue déjà à autre chose, ou il était seul contre des bots : rien à retrouver
  if (back && (MATCH.state !== 'menu' || UI.flow || (live && room.isHost && !room.others.length))) { room.leave(); return; }
  if (NET.role !== 'off') netReset();
  if (MATCH.state !== 'menu') toMenu(); // une partie solo en cours laisse la place au salon
  netNick();
  // l'hôte dont la page est rechargée ne sait plus rien de la partie qui tournait : un autre joueur la reprend, et il y revient en invité
  if (room.isHost && back && live && room.others.some((p) => !p.away)) {
    const code = room.code; room.leave();
    uiOpen('multi', ['main']); netJoinLobby(code);
    return;
  }
  Object.assign(NET, { role: room.isHost ? 'host' : 'client', joined: false, phase: 'lobby', t0: performance.now(), hostOpts: {} });
  if (room.isHost) NET.cfg = netMyCfg();
  else Object.assign(NET, { quickJoin: !back, guest: !back }); // invité dans une partie en cours : on y entre tout de suite
  netdReset(NET.role, room.code); SALON.n++;
  netSalonIn(room);
  uiOpen('multi', ['main']);
}
