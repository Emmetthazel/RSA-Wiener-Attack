# Rapport de Cryptanalyse — Projet 10
## RSA à petit exposant privé : attaque de Wiener

**Cadre :** Contrôle Continu — Cryptanalyse en binôme  
**Sujet :** 10. RSA à petit exposant privé : attaque de Wiener  
**Langage d'implémentation :** Python 3  
**Répartition du binôme :** Membre A (génération de clés, arithmétique, fractions continues) / Membre B (attaque de Wiener, détection du candidat, campagne d'expériences, analyse des limites)

---

## Résumé

Le cryptosystème RSA repose sur la difficulté de factoriser un grand entier $N = pq$. Pour accélérer les opérations de déchiffrement ou de signature — notamment sur des systèmes embarqués — il est tentant de choisir un exposant privé $d$ de petite taille. En 1990, Michael J. Wiener a montré que ce choix compromet totalement la sécurité du système dès que $d < \frac{1}{3} N^{1/4}$ : la clé privée $d$ ainsi que les facteurs $p$ et $q$ peuvent être retrouvés en temps polynomial à partir de la seule clé publique $(e, N)$, grâce au développement en fraction continue de $e/N$.

Dans ce projet, nous concevons et implémentons un banc d'essai complet en Python permettant : (i) de générer des clés RSA vulnérables et robustes, (ii) d'exécuter l'attaque de Wiener sur des modules de 512 à 2048 bits, et (iii) d'évaluer expérimentalement le seuil d'efficacité sur une campagne rigoureuse de 100 essais par point de mesure. Nos résultats confirment un taux de succès de 100 % sous la borne théorique (y compris en moins de 2 ms pour un module de 2048 bits), une décroissance progressive au-delà du seuil, et un taux de succès de 0 % sur des clés RSA standard ($e = 65537$). Nous analysons enfin les limites de l'attaque classique, les contre-mesures recommandées et l'extension théorique de Boneh–Durfee.

---

## 1. Introduction et modèle de menace

### 1.1 Rappel sur le cryptosystème RSA

Soient $p$ et $q$ deux grands nombres premiers distincts de taille similaire (en pratique $q < p < 2q$), et $N = pq$ le module RSA. L'indicatrice d'Euler associée est :

$$\varphi(N) = (p - 1)(q - 1) = N - (p + q) + 1.$$

On choisit un exposant public $e$ tel que $1 < e < \varphi(N)$ et $\gcd(e, \varphi(N)) = 1$, puis l'exposant privé $d$ vérifiant :

$$e \cdot d \equiv 1 \pmod{\varphi(N)}.$$

Le chiffrement d'un message $m \in \mathbb{Z}_N$ est $c = m^e \bmod N$, et le déchiffrement est $m = c^d \bmod N$. La clé publique est $(e, N)$ ; la clé privée est $d$ (ou de manière équivalente la factorisation $(p, q)$).

### 1.2 Motivation d'un petit exposant privé et modèle de menace

Le coût d'une exponentiation modulaire $c^d \bmod N$ par exponentiation rapide (*square-and-multiply*) est proportionnel au nombre de bits de $d$. Dans des environnements contraints (cartes à puce, objets connectés, serveurs à fort débit de signatures), réduire la taille de $d$ accélère directement le déchiffrement et la signature.

**Modèle de menace :** l'attaquant dispose uniquement de la **clé publique** $(e, N)$. Il ne connaît ni $p$, ni $q$, ni $\varphi(N)$, ni $d$, et n'a besoin d'aucun oracle de déchiffrement. Son objectif est de factoriser $N$ (ou de retrouver $d$) en temps polynomial.

---

## 2. Fondements mathématiques de l'attaque de Wiener

### 2.1 Approximation rationnelle de $e/N$

De la congruence $ed \equiv 1 \pmod{\varphi(N)}$, il existe un entier $k \ge 1$ tel que :

$$e \cdot d - k \cdot \varphi(N) = 1.$$

En divisant les deux membres par $d \cdot \varphi(N)$, on obtient :

$$\left| \frac{e}{\varphi(N)} - \frac{k}{d} \right| = \frac{1}{d \cdot \varphi(N)}.$$

Comme $\varphi(N)$ est inconnu de l'attaquant, on remplace $\varphi(N)$ par $N$. Or $N - \varphi(N) = p + q - 1$. Sous l'hypothèse classique $q < p < 2q$, on a $p + q - 1 < 3\sqrt{N}$. On montre alors que :

$$\left| \frac{e}{N} - \frac{k}{d} \right| = \left| \frac{e d - k N}{d N} \right| = \left| \frac{1 + k(\varphi(N) - N)}{d N} \right| \le \frac{k(p + q - 1)}{d N} < \frac{3 k \sqrt{N}}{d N} = \frac{3k}{d\sqrt{N}}.$$

Puisque $k \varphi(N) = ed - 1 < ed$ et $e < \varphi(N)$, on a $k < d$. Ainsi :

$$\left| \frac{e}{N} - \frac{k}{d} \right| < \frac{3d}{d\sqrt{N}} = \frac{3}{\sqrt{N}}.$$

### 2.2 Théorème de Legendre et fractions continues

**Théorème (Legendre).** Soit $\alpha \in \mathbb{R}$ et $k/d \in \mathbb{Q}$ une fraction irréductible ($d > 0$). Si

$$\left| \alpha - \frac{k}{d} \right| < \frac{1}{2d^2},$$

alors $k/d$ est nécessairement l'une des **réduites** (*convergents*) du développement en fraction continue de $\alpha$.

En appliquant ce théorème à $\alpha = e/N$, la condition suffisante devient :

$$\frac{3}{\sqrt{N}} < \frac{1}{2d^2} \iff d^2 < \frac{\sqrt{N}}{6} \iff d < \frac{1}{\sqrt{6}} N^{1/4}.$$

En prenant une marge légèrement plus conservatrice (pour couvrir les constantes exactes sur $p+q-1$), on obtient la borne classique de **Wiener (1990)** :

$$d < \frac{1}{3} N^{1/4}.$$

Le développement en fraction continue de $e/N$ s'obtient directement par l'algorithme d'Euclide, ce qui produit au plus $O(\log N)$ quotients partiels et donc au plus $O(\log N)$ réduites $k_i / d_i$ à tester.

### 2.3 Validation d'un candidat et reconstruction de $p$ et $q$

Pour chaque réduite $(k, d)$ avec $k > 0$ et $d > 0$, l'attaquant effectue les vérifications suivantes :

1. **Divisibilité :** $(ed - 1)$ doit être divisible par $k$. On pose alors le candidat $\hat{\varphi} = (ed - 1)/k$.
2. **Somme des facteurs :** si $\hat{\varphi} = \varphi(N)$, alors $p + q = N - \hat{\varphi} + 1$. On note $s = N - \hat{\varphi} + 1$.
3. **Équation quadratique :** $p$ et $q$ sont les racines du polynôme :
   $$X^2 - s X + N = 0.$$
   Le discriminant $\Delta = s^2 - 4N$ doit être un **carré parfait** ($\Delta = r^2$ avec $r \in \mathbb{N}$), et $s \pm r$ doit être pair.
4. **Vérification finale :** on calcule $\hat{p} = (s - r)/2$ et $\hat{q} = (s + r)/2$, puis on vérifie $\hat{p} > 1$, $\hat{q} > 1$ et $\hat{p} \cdot \hat{q} = N$.

Cette procédure ne renvoie aucun faux positif : dès que $\hat{p} \cdot \hat{q} = N$ avec $\hat{p}, \hat{q} > 1$, la factorisation est mathématiquement certaine.

---

## 3. Architecture logicielle et répartition du binôme

Conformément aux consignes du projet, le travail a été structuré autour d'une interface claire entre la partie **construction (A)** et la partie **attaque et évaluation (B)**.

| Rôle | Modules Python | Responsabilités |
|---|---|---|
| **Membre A** | `src/number_theory.py`, `src/continued_fractions.py`, `src/keygen.py` | Test de primalité de Miller–Rabin (40 tours), inverse modulaire (`egcd`/`modinv`), racine entière $k$-ième, développement en fraction continue, génération de clés vulnérables et robustes |
| **Membre B** | `src/wiener.py`, `src/experiments.py` | Implémentation de `wiener_attack(e, N)`, validation quadratique des candidats, campagne de seuil, statistiques (moyenne et dispersion), tracé des courbes |
| **Commun** | `main.py`, `scripts/reproduce.py`, `tests/` | Interface en ligne de commande (CLI), script de reproductibilité, suite de 14 tests unitaires (`pytest`) |

### 3.1 Interface convenue

- `generate_vulnerable_rsa(bits, fraction_of_bound=0.5) -> RSAKey` : génère un module de taille `bits` et choisit un exposant privé impair $d$ premier avec $\varphi(N)$ dans une fenêtre centrée autour de $\text{fraction} \times \lfloor N^{1/4}/3 \rfloor$, puis calcule $e = d^{-1} \bmod \varphi(N)$.
- `generate_secure_rsa(bits, e=65537) -> RSAKey` : génère une clé RSA standard avec $e = 65537$ et vérifie $d > N^{1/4}/3$.
- `wiener_attack(e, n) -> AttackResult` : prend uniquement la clé publique $(e, N)$ et retourne les facteurs $(p, q)$, l'exposant $d$, et le nombre de réduites testées.

### 3.2 Complexité algorithmique

- **Développement en fraction continue :** $O(\log N)$ divisions euclidiennes, soit un coût polynomial en la taille de $N$.
- **Test de chaque réduite :** une division entière, un calcul de discriminant et une racine carrée entière (`math.isqrt`), soit $O(M(\log N))$ par réduite.
- **Complexité globale de l'attaque :** $O(\log^3 N)$ en arithmétique naïve (et quasi-linéaire en pratique avec l'arithmétique multiprécision de Python), ce qui explique les temps d'exécution inférieurs à 2 ms même pour $N$ de 2048 bits.

### 3.3 Validation par tests unitaires

La suite `pytest` (`tests/test_continued_fractions.py`, `tests/test_wiener.py`, `tests/test_keygen_cli.py`) comprend **14 tests unitaires** vérifiant :
- l'exactitude des fractions continues et réduites sur des cas connus ($22/7$, $89/55$),
- la factorisation effective sur des clés vulnérables de 64, 128 et 256 bits,
- l'échec attendu sur des clés robustes ($e = 65537$) et sur des clés très au-dessus de la borne,
- le bon fonctionnement de la CLI (`demo`, `attack`, `compare-secure`).

Tous les tests passent (`14 passed`).

---

## 4. Évaluation expérimentale

Le **protocole** expérimental (grille de rapports cibles, 100 essais par point, tailles de modules, `SEED = 0`) est figé et automatisé dans `scripts/reproduce.py`. La génération des nombres premiers RSA repose sur le générateur cryptographique du système (`secrets`) : chaque exécution teste donc l'attaque sur de nouvelles clés aléatoires et produit des **résultats statistiquement équivalents** (et non des clés identiques bit à bit).

### 4.1 Démonstration sur des modules de 512 à 2048 bits

Le tableau suivant présente les mesures obtenues sur des clés vulnérables générées avec $d \approx 0{,}5 \cdot \frac{N^{1/4}}{3}$, ainsi qu'un témoin négatif (clé robuste 512 bits avec $e = 65537$) :

| Configuration | Taille de $N$ | Taille de $d$ | Borne $\lfloor N^{1/4}/3 \rfloor$ | Réduites testées | Succès | Temps d'attaque |
|---|---:|---:|---:|---:|:---:|---:|
| Vulnérable | 512 bits | 126 bits | 127 bits | 70 | **Oui** | 0,20 ms |
| Vulnérable | 1024 bits | 254 bits | 255 bits | 160 | **Oui** | 0,74 ms |
| Vulnérable | 2048 bits | 510 bits | 511 bits | 302 | **Oui** | 1,74 ms |
| Robuste ($e=65537$) | 512 bits | 510 bits | 127 bits | 12 | **Non** | < 0,10 ms |

**Observation :** même sur un module de **2048 bits**, l'attaque factorise $N$ en **1,74 ms** en ne testant que 302 réduites. À l'inverse, une clé standard de 512 bits résiste totalement.

### 4.2 Étude expérimentale du seuil (100 essais par point de mesure)

Afin de respecter la rigueur statistique demandée (au moins 100 essais par point, avec moyenne et dispersion), nous faisons varier le rapport cible $d / (\lfloor N^{1/4}/3 \rfloor)$ sur un module de 192 bits (100 essais par point, plus 20 clés robustes en contrôle négatif). L'incertitude sur le taux de succès est mesurée par l'erreur standard binomiale $\mathrm{SE} = \sqrt{\hat{p}(1-\hat{p})/n}$, et la dispersion du temps par l'écart-type empirique.

| Rapport cible $d/\text{borne}$ | Moyenne mesurée $d/\text{borne}$ | Essais | Taux de succès ($\pm$ SE) | Temps moyen ($\pm$ écart-type) |
|---:|---:|---:|---:|---:|
| 0,25 | 0,249 | 100 | **1,000** $\pm$ 0,000 | 0,064 $\pm$ 0,012 ms |
| 0,50 | 0,499 | 100 | **1,000** $\pm$ 0,000 | 0,068 $\pm$ 0,018 ms |
| 0,90 | 0,899 | 100 | **1,000** $\pm$ 0,000 | 0,072 $\pm$ 0,038 ms |
| 1,00 | 0,997 | 100 | **1,000** $\pm$ 0,000 | 0,071 $\pm$ 0,019 ms |
| 1,50 | 1,487 | 100 | **0,980** $\pm$ 0,014 | 0,073 $\pm$ 0,019 ms |
| 2,00 | 1,982 | 100 | **0,730** $\pm$ 0,044 | 0,099 $\pm$ 0,046 ms |
| 4,00 | 4,005 | 100 | **0,200** $\pm$ 0,040 | 0,130 $\pm$ 0,053 ms |
| 8,00 | 7,880 | 100 | **0,060** $\pm$ 0,024 | 0,132 $\pm$ 0,052 ms |
| $\infty$ (clé robuste) | $\gg 10^{40}$ | 20 | **0,000** $\pm$ 0,000 | 0,032 $\pm$ 0,005 ms |

![Courbe du taux de succès de l'attaque de Wiener en fonction de d / borne](../out/reproduce/success_curve.png)

### 4.3 Interprétation des résultats

1. **Régime garanti ($d/\text{borne} \le 1$) :** le taux de succès est strictement égal à **100 %** (400/400 essais). Cela confirme expérimentalement la validité du théorème de Wiener.
2. **Régime de transition ($1 < d/\text{borne} \le 8$) :** la borne $N^{1/4}/3$ est une **condition suffisante** et non une condition nécessaire. Juste au-dessus de la borne ($1{,}5$), l'attaque réussit encore dans 98 % des cas car $p + q$ est en moyenne plus petit que la majoration pire-cas $3\sqrt{N}$, et le théorème de Legendre reste souvent satisfait. La probabilité chute ensuite nettement : 73 % à $2\times$, 20 % à $4\times$, et 6 % à $8\times$.
3. **Régime robuste ($e = 65537$) :** $d$ est de l'ordre de $N$ (très supérieur à $N^{1/4}$), la fraction $k/d$ n'apparaît jamais parmi les réduites de $e/N$, et le taux de succès tombe à **0 %**.

---

## 5. Analyse critique, limites et contre-mesures

### 5.1 Limites de l'attaque classique de Wiener

- **Seuil limité à $N^{1/4}$ :** dès que $d$ dépasse de quelques facteurs la borne $N^{1/4}/3$, le développement en fraction continue ne contient plus $k/d$.
- **Hypothèse sur les facteurs premiers :** l'analyse suppose $p$ et $q$ de taille équilibrée ($q < p < 2q$). Si $p$ et $q$ sont très déséquilibrés, $p + q$ augmente et la borne se resserre.
- **Taille de $e$ :** l'attaque exploite le fait que $e$ est grand (de l'ordre de $N$) lorsque $d$ est petit. Si $e$ était artificiellement choisi encore plus grand (par ajout de multiples de $\varphi(N)$), la borne de Wiener s'affaiblirait, mais cela n'a pas d'intérêt pratique.

### 5.2 Amélioration théorique : Boneh–Durfee (1999/2000)

En 1999, Dan Boneh et Glenn Durfee ont montré que la borne de Wiener n'est pas optimale. En reformulant le problème comme la recherche de petites racines modulaires d'un polynôme bivarié via la méthode de Coppersmith et la réduction de réseaux euclidiens (algorithme LLL), ils ont étendu l'attaque jusqu'à :

$$d < N^{0{,}292} \quad \left(\text{au lieu de } N^{0{,}25}\right).$$

Conformément au sujet, cette extension n'est pas implémentée dans notre outil, mais elle montre qu'il ne faut **pas** se contenter de choisir $d$ juste au-dessus de $N^{1/4}$ : une marge de sécurité bien plus large est indispensable.

### 5.3 Contre-mesures recommandées

1. **Choisir un exposant privé $d$ grand :** la pratique standard consiste à fixer un petit exposant public (typiquement $e = 65537 = 2^{16} + 1$) et à déduire $d = e^{-1} \bmod \varphi(N)$. Sauf cas pathologique, $d$ est alors de la taille de $N$ ($\approx N$), ce qui met le système totalement hors de portée de Wiener et de Boneh–Durfee.
2. **Utiliser RSA-CRT avec précaution :** pour accélérer le déchiffrement sans réduire $d$, les implémentations modernes utilisent le théorème des restes chinois (CRT) avec $d_p = d \bmod (p-1)$ et $d_q = d \bmod (q-1)$, qui divisent le coût par environ 4. Il faut toutefois veiller à ne pas choisir $d_p$ et $d_q$ trop petits (vulnérables à d'autres attaques par réseaux) et à protéger l'implémentation CRT contre les attaques par fautes (attaque de Bellcore).
3. **Contrôle à la génération de clés :** vérifier systématiquement lors de la génération que $d > N^{0{,}5}$ (ou suivre les recommandations NIST SP 800-56B / FIPS 186-5).

### 5.4 Cadre éthique

L'ensemble des clés testées dans ce projet sont générées localement par notre propre banc d'essai (« Games »). Aucun système réel ni aucune clé externe n'a été attaqué.

---

## 6. Conclusion

Ce projet démontre concrètement qu'une optimisation apparemment anodine de RSA — la réduction de la taille de l'exposant privé $d$ — entraîne une rupture totale et instantanée de la sécurité. Notre implémentation vérifie le théorème de Wiener sur des modules allant jusqu'à 2048 bits (factorisation en moins de 2 ms), caractérise précisément la zone de transition autour de $N^{1/4}/3$ sur 100 essais par point, et met en évidence l'efficacité des contre-mesures standards ($e = 65537$, $d$ grand, RSA-CRT bien paramétré).

---

## Références

1. M. J. Wiener, *Cryptanalysis of Short RSA Secret Exponents*, IEEE Transactions on Information Theory, vol. 36, no. 3, pp. 553–558, 1990.
2. D. Boneh, *Twenty Years of Attacks on the RSA Cryptosystem*, Notices of the American Mathematical Society, vol. 46, no. 2, pp. 203–213, 1999.
3. D. Boneh et G. Durfee, *Cryptanalysis of RSA with Private Key $d$ Less Than $N^{0.292}$*, IEEE Transactions on Information Theory, vol. 46, no. 4, pp. 1339–1349, 2000.
4. A. J. Menezes, P. C. van Oorschot et S. A. Vanstone, *Handbook of Applied Cryptography*, CRC Press, 1996.
