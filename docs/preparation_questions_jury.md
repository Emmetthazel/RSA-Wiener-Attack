# Préparation à la soutenance et aux questions du jury (Projet 10)

**Support visuel :** `docs/presentation_wiener_final.pptx` (9 diapositives, 100 % en français, sans diapositives de Q&A).  
**Auteurs :** BOULAHBACH Zineb (Partie A) & AIT-IDIR Abdelkhalek (Partie B).  
**Durée cible :** 10 minutes (binôme A / B) + questions du jury étudiant et de l'auditoire (**2 points**).  
**Conseil du professeur :** rester simple et clair (*« l'essentiel est de transmettre l'information »*).

---

## 1. Repères oraux & minutage (rester sous 10 min)

| Slide | Orateur | Durée | Idée clé à dire à l'oral |
|---:|---|---:|---|
| 1 | A | 0:40 | Présenter le sujet : pourquoi un petit $d$ accélère RSA, et pourquoi c'est une faille critique. |
| 2 | A | 0:55 | Rappeler $(e, N)$ public, $ed \equiv 1 \pmod{\varphi(N)}$. Insister : l'attaquant n'a **que** $(e, N)$. |
| 3 | A | 1:25 | Expliquer l'intuition en 3 étapes : $e/N \approx k/d$ $\Rightarrow$ Legendre $\Rightarrow$ réduites de $e/N$ si $d < N^{1/4}/3$. |
| 4 | B | 1:10 | Montrer comment valider $(k, d)$ ($\varphi = (ed-1)/k$, équation du 2nd degré, zéro faux positif) et illustrer sur l'exemple 17 bits ($N = 90\,581, e = 17\,993 \Rightarrow 1/5 \Rightarrow p=239, q=379$). |
| 5 | A | 0:50 | Présenter le protocole expérimental (820 clés, fenêtre $\pm 10\,\%$, 20 témoins robustes, moyenne $\pm$ SE) et le coût de l'échec (**3 à 4×** plus de réduites parcourues au-delà de la borne). Mentionner en une phrase le partage A/B. |
| 6 | B | 1:30 | **Démo en direct** (commandes ci-dessous) : 512 bits (`0,20 ms`), 1024 bits (`0,74 ms`), 2048 bits (`1,74 ms`, 302 réduites), puis clé robuste (`e=65537`) qui résiste. |
| 7 | B | 1:25 | Commenter la courbe (100 essais/point) : 100 % jusqu'à la borne (400/400), décroissance progressive (98 % $\to$ 73 % $\to$ 20 % $\to$ 6 %), 0 % en robuste. |
| 8 | A | 1:00 | Limites, mention de Boneh–Durfee ($N^{0{,}292}$ via LLL), contre-mesures ($e=65537$, RSA-CRT sans $d_p, d_q$ artificiellement petits). |
| 9 | B | 0:40 | Résumer les 3 points clés et terminer proprement. |

**Total : 9 min 30 s** (marge de sécurité de 30 s).

### Commandes pour la démo en direct (Slide 6)
Ouvrir un terminal dans le dossier du projet **avant** de passer :
```powershell
py -3 main.py demo --bits 512 1024 2048
py -3 main.py compare-secure --bits 512
```
*(Si le projecteur pose problème, le graphique et les cartes de la Slide 6 affichent déjà les mesures exactes : `0,20 ms`, `0,74 ms`, `1,74 ms`.)*

---

## 2. Questions probables du jury étudiant / professeur (2 points)

### Compréhension mathématique

1. **Pourquoi l'attaque réussit-elle encore à $1{,}5\times$ ou $2\times$ la borne $N^{1/4}/3$ ?**  
   Parce que $d < N^{1/4}/3$ est une **condition suffisante** (issue d'une majoration pire-cas sur $p+q$), pas une condition nécessaire. Juste au-dessus de la borne, $e/N$ reste souvent assez proche de $k/d$ pour que $k/d$ figure quand même parmi les réduites.

2. **Comment l'attaquant sait-il qu'il a trouvé la bonne réduite sans connaître $p$ ni $q$ ?**  
   Il calcule les racines candidates $\hat{p}, \hat{q}$ de $X^2 - (N - \hat{\varphi} + 1)X + N = 0$ et vérifie simplement $\hat{p} \times \hat{q} = N$ (avec $\hat{p}, \hat{q} > 1$). La vérification est immédiate et sans faux positif.

3. **Combien de réduites au maximum l'attaque doit-elle tester ?**  
   Au plus $O(\log N)$ réduites (environ 300 pour 2048 bits), car le développement en fraction continue suit l'algorithme d'Euclide.

4. **L'attaque a-t-elle besoin de messages chiffrés ou d'un oracle de déchiffrement ?**  
   Non, c'est une attaque **à clé publique seule** : $(e, N)$ suffit pour factoriser $N$.

5. **Que se passe-t-il si $p$ et $q$ ne sont pas de taille proche ?**  
   Si $p$ et $q$ sont très déséquilibrés, $p + q$ devient plus grand que $3\sqrt{N}$, ce qui dégrade l'approximation $\varphi(N) \approx N$ et resserre la borne de Wiener.

### Sécurité, limites et contre-mesures

6. **Pourquoi une clé RSA standard ($e = 65537$) résiste-t-elle toujours à Wiener ?**  
   Avec $e$ petit, l'inverse modulaire $d = e^{-1} \bmod \varphi(N)$ est presque toujours de la taille de $N$ ($\approx N$), donc très loin au-dessus de $N^{1/4}$ et même de $N^{0{,}292}$.

7. **Quelle est la différence entre Wiener et Boneh–Durfee ?**  
   Wiener (1990) utilise les fractions continues et casse RSA pour $d < N^{0{,}25}/3$. Boneh–Durfee (1999) utilise la méthode de Coppersmith / réduction de réseaux (LLL) et étend la borne à $d < N^{0{,}292}$.

8. **Si on veut accélérer le déchiffrement RSA sans risque, que faut-il faire ?**  
   Utiliser **RSA-CRT** (déchiffrement modulo $p$ et modulo $q$ séparément, ~4× plus rapide) tout en gardant un exposant global $d$ grand, des composantes $d_p, d_q$ suffisamment grandes, et une protection contre les attaques par fautes (Bellcore).

9. **Peut-on contrer Wiener en prenant simplement $d$ juste au-dessus de $N^{1/4}$ ?**  
   Non : nos expériences montrent que Wiener réussit encore à $1{,}5\times$–$2\times$ la borne, et Boneh–Durfee monte jusqu'à $N^{0{,}292}$. En pratique, il faut $d$ de l'ordre de $N$ (au moins $> N^{0{,}5}$).

### Méthodologie et code

10. **Pourquoi avoir fait la courbe de seuil en 192 bits et la démo en 512–2048 bits ?**  
    Le comportement du rapport $d / (N^{1/4}/3)$ ne dépend pas de la taille de $N$. Faire 100 essais/point en 192 bits donne des statistiques solides (avec moyenne et erreur standard) en quelques secondes, complétées par des démonstrations directes jusqu'à 2048 bits.

11. **Comment garantissez-vous la reproductibilité de vos expériences ?**  
    Le **protocole** expérimental (grille de ratios, 100 essais/point, tailles de modules, `SEED = 0`) est figé et automatisé dans `scripts/reproduce.py`. En revanche, les nombres premiers RSA sont tirés via le générateur cryptographique du système (`secrets`) : relancer le script produit donc des **résultats statistiquement équivalents** sur de nouvelles clés aléatoires (et non les mêmes clés bit à bit).

12. **Qu'est-ce que les 14 tests unitaires vérifient concrètement ?**  
    L'exactitude des fractions continues, la factorisation effective sur clés vulnérables (64 à 256 bits), l'échec attendu sur clés robustes ($e=65537$), et le bon fonctionnement de la CLI (`demo`, `attack`, `compare-secure`).
