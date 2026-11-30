# T100 — Section de rapport : Modules D (Chiffrage) et E (Conformité)

> Brouillon. A completer/ajuster une fois le module B officiellement valide (Porte 2)
> et les modules D/E testes sur des donnees reelles (Porte 3, T60).

## 1. Objectif des modules

Le module **D (Chiffrage)** aide l'entreprise a proposer un prix competitif tout en
respectant les contraintes legales du Decret n° 2-22-431 relatif aux marches publics.
Le module **E (Conformite)** verifie que le dossier de reponse contient toutes les
pieces exigees, a jour, et alerte sur les anomalies avant le depot.

Les deux modules partagent une meme source de verite : un fichier de parametres
reglementaires versionnes (T50), construit a partir d'un inventaire detaille du decret
(T14). Cela garantit que toute mise a jour future du decret se repercute automatiquement
dans le code, sans avoir a chercher les regles eparpillees dans plusieurs fichiers.

## 2. Methodologie

### 2.1 Inventaire reglementaire (T14, T50)
Le decret (89 pages) a ete parcouru de maniere ciblee : plutot que de le lire
integralement, les articles pertinents ont ete identifies a partir des besoins
fonctionnels deja decrits dans le cahier des charges du projet (seuils de prix,
pieces administratives, delais), puis recoupes par mots-cles et references croisees
dans le texte. Six articles cles ont ete retenus (24, 28, 36, 23, 15, 44), couvrant :
cautionnement provisoire, pieces administratives et leur validite, delai de validite
des offres, delais de publicite, revision des prix, et seuils d'offres
excessives/anormalement basses.

Ces regles ont ete transformees en un fichier JSON versionne
(`reglementation_params.json`), associe a un numero de version du decret et une date
d'effet, afin de pouvoir faire evoluer les parametres sans perdre la tracabilite
historique.

### 2.2 Modele de prix de reference (T51)
En l'absence (a ce stade) de grand volume de donnees reelles, un modele de regression
lineaire classique s'est revele instable (R2 negatif sur un echantillon de 150 marches
historiques) : le nombre de variables categorielles (region, secteur) etait trop
important par rapport au nombre d'observations, menant a du surapprentissage.

Un modele plus simple et plus robuste a ete retenu : le rabais moyen historique par
(region, secteur), avec repli sur la moyenne globale quand l'echantillon local est
trop petit (< 5 marches). Ce choix illustre un principe courant en data science :
preferer un modele simple et honnete a un modele complexe mais instable, surtout
avec peu de donnees.

### 2.3 Simulation de scenarios de prix (T53) et alertes (T54)
A partir des seuils reglementaires (T50) et du modele de prix de reference (T51), le
systeme genere plusieurs scenarios de rabais et les classe en trois zones : sure,
a risque (marge de securite de 3 points avant le seuil legal), ou rejetee. Il
recommande le scenario le plus competitif restant hors zone de risque.

Un cas particulier important a ete identifie et corrige lors des tests de rejeu
(T59) : les marches d'etudes ne sont soumis a **aucun** seuil d'offre excessive ou
anormalement basse (article 44) ; leur evaluation se fait par note technico-financiere
(article 144). Le code traite desormais explicitement ce cas plutot que de lui
appliquer par erreur le seuil des fournitures/services.

### 2.4 Checklist, controles et rapport de conformite (T55, T56, T57)
La checklist des pieces est construite dynamiquement a partir des champs extraits du
DCE (caution exigee ou non, qualifications specifiques requises), plutot que d'etre
une liste statique. Les controles verifient deux points cles : la suffisance de la
caution fournie par rapport a la caution exigee (et le respect du plafond legal de
2%), et la validite temporelle des attestations fiscale/CNSS (moins d'1 an avant la
date de depot). Le rapport de conformite agrege ces controles avec la checklist et
une feuille de route des echeances cles du marche.

### 2.5 Remplissage assiste du BPU (T52)
Ce module compare chaque ligne de prix extraite du BPU a un corpus historique de
prix similaires (recherche par similarite de mots, limitee aux postes de meme unite
pour eviter de comparer un prix au m3 a un prix au forfait), et reverifie
independamment la coherence arithmetique (quantite x prix unitaire = montant). Il a
ete concu pour etre directement compatible avec le format de sortie reel du pipeline
d'extraction de tableaux de P2 (T27), deja partiellement livre au moment de la
redaction de ce rapport.

### 2.6 Tests de rejeu (T59)
L'ensemble du pipeline D/E a ete rejoue sur les 5 DCE synthetiques du jeu de donnees
partage (travaux, fournitures, services, etudes), ainsi que sur un dossier
volontairement incomplet (caution manquante, attestations perimees). Ce test a permis
de detecter et corriger le bug sur les marches d'etudes mentionne en 2.3, avant qu'il
n'atteigne la production.

## 3. Limites connues

- Le modele de prix de reference (T51) repose sur seulement 150 marches historiques ;
  il devra etre reevalue une fois une collecte reelle plus large disponible (T06/T80).
- La comparaison de prix unitaires (T52) utilise une similarite textuelle simple
  (indice de Jaccard sur les mots) : elle peut manquer des correspondances
  pertinentes formulees differemment, ou au contraire rapprocher des postes
  superficiellement similaires mais economiquement distincts.
- Les tests ont ete menes sur des donnees synthetiques ; la validation finale sur
  des DCE reels (Porte 3, T60) pourra reveler des cas non couverts ici.

## 4. A completer apres la Porte 3 (T60)
- Resultats chiffres de la validation sur dossiers rejoues reels
- Comparaison avant/apres integration avec le module B (T27 reel au lieu des
  donnees d'exemple)
- Captures d'ecran des interfaces (T58), une fois le design system de P5 disponible
