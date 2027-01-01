# Flashpoint, ce qui n'est pas sous licence MIT

Flashpoint est une adaptation de Riposte: Frontline, de BenDBS (https://github.com/BenDBSS/Riposte-Frontline-Source). Ce n'est pas le jeu
officiel, qui est à https://www.playriposte.com. Le code du jeu est sous licence MIT (fichier `LICENSE`). Les éléments ci-dessous n'en relèvent pas : ils restent sous leurs propres
conditions, que la licence MIT ne remplace pas. Pour faire votre propre jeu à partir de ce code, remplacez-les ou vérifiez que leurs
conditions vous le permettent.

1. **Nom et logo.** Le nom « Riposte: Frontline » et son logo appartiennent à BenDBS, tous droits réservés. Cette adaptation porte donc un
   autre nom et un autre logo, faits pour ce dépôt : `assets/logo.webp`, `assets/apercu.jpg`, les images de `assets/icon/` et
   `assets/deck/`. L'ancien nom ne reste que pour citer le jeu d'origine, et dans des noms de
   fichiers internes.
2. **Musiques** : le thème des menus, `assets/music/menu-theme.mp3`, est « Battle for Mars » de sperrylion
   (https://opengameart.org/content/battle-for-mars), CC0, remix de « Predynastic Dawn » de Bobjt (CC0). `assets/rankup.mp3`, `assets/sfx/fin/m_victory.mp3` et
   `assets/sfx/fin/m_defeat.mp3` sont écrits pour ce dépôt et rendus par `tools/sfx/musique.py` avec les instruments de VSCO 2 Community
   Edition (https://github.com/sgossner/VSCO-2-CE), CC0 : ces trois morceaux sont sous licence MIT comme le code. Ils remplacent les
   morceaux du jeu d'origine, faits avec l'offre gratuite de Suno.
3. **Animations des soldats**, cuites à partir d'animations Mixamo (Adobe). Les conditions d'Adobe permettent de s'en servir dans un jeu,
   pas de les redistribuer à part : ce dépôt ne les contient que dans une copie du socle du jeu (`assets/socle.js`), où `build.py` les reprend.
   Pour votre jeu, refaites-les depuis votre compte Mixamo (`tools/dev/anim/cuire.mjs`).
4. **Son de touche** (`HIT_SAMPLE` dans `src/05-audio.js`) : assemblé par `tools/sfx/musique.py` à partir d'enregistrements CC0 du paquet
   `assets/sfx/impacts/` (FilmmakersManual, Kenney, mlsulli, rubberduck ; voir `assets/sfx/credits.json`), sous licence MIT comme le code. Il
   remplace un échantillon de flashkit.com dont les conditions ne sont plus publiées.
5. **Sons et voix** (`assets/sfx/`) : chaque source garde sa licence, donnée dans `assets/sfx/credits.json`. La plupart
   sont en CC0 ; celles en CC BY demandent de citer leur auteur comme le fait ce fichier.
6. **Textures et ciels** (`assets/tex/`, `assets/sky/`, `assets/vendor/hdri/`) : Poly Haven et ambientCG, licence CC0.
7. **Polices** (`assets/fonts/`) : Barlow Condensed et Saira Stencil One, SIL Open Font License 1.1 (https://openfontlicense.org).
8. **Bibliothèques** : three.js (licence MIT, notice en tête de `assets/vendor/three-r147.js`) ; les paquets npm dont dépendent le site
   et les outils gardent leur licence.

---

# Flashpoint, what is not under the MIT License

Flashpoint is an adaptation of Riposte: Frontline by BenDBS (https://github.com/BenDBSS/Riposte-Frontline-Source). It is not the official
game, which is at https://www.playriposte.com. The game code is under the MIT License (`LICENSE` file). The items below are not: they keep their own terms, which the MIT License
does not replace. To build your own game from this code, replace them or check that their terms allow it.

1. **Name and logo.** The name "Riposte: Frontline" and its logo belong to BenDBS, all rights reserved. So this adaptation has another
   name and another logo, made for this repository: `assets/logo.webp`, `assets/apercu.jpg`, the images in `assets/icon/` and
   `assets/deck/`. The old name only remains to credit the original game, and in internal file names.
2. **Music**: the menu theme, `assets/music/menu-theme.mp3`, is "Battle for Mars" by sperrylion (https://opengameart.org/content/battle-for-mars), CC0,
   a remix of "Predynastic Dawn" by Bobjt (CC0).
   `assets/rankup.mp3`, `assets/sfx/fin/m_victory.mp3` and `assets/sfx/fin/m_defeat.mp3` were written for this repository and are rendered
   by `tools/sfx/musique.py` with the instruments of VSCO 2 Community Edition (https://github.com/sgossner/VSCO-2-CE), CC0: these three
   tracks are under the MIT License like the code. They replace the original game's tracks, made with Suno's free plan.
3. **Soldier animations**, baked from Mixamo (Adobe) animations. Adobe's terms allow using them in a game, not redistributing them on
   their own: this repository only has them inside a copy of the game's base file (`assets/socle.js`), where `build.py` picks them up again. For your
   game, bake them again from your own Mixamo account (`tools/dev/anim/cuire.mjs`).
4. **Hit sound** (`HIT_SAMPLE` in `src/05-audio.js`): assembled by `tools/sfx/musique.py` from CC0 recordings in `assets/sfx/impacts/`
   (FilmmakersManual, Kenney, mlsulli, rubberduck; see `assets/sfx/credits.json`), under the MIT License like the code. It
   replaces a sample from flashkit.com whose terms are no longer published.
5. **Sounds and voices** (`assets/sfx/`): each source keeps its license, listed in `assets/sfx/credits.json`. Most are
   CC0; the CC BY ones require crediting their author, as that file does.
6. **Textures and skies** (`assets/tex/`, `assets/sky/`, `assets/vendor/hdri/`): Poly Haven and ambientCG, CC0.
7. **Fonts** (`assets/fonts/`): Barlow Condensed and Saira Stencil One, SIL Open Font License 1.1 (https://openfontlicense.org).
8. **Libraries**: three.js (MIT License, notice at the top of `assets/vendor/three-r147.js`); the npm packages used by the site and
   the tools keep their own licenses.
