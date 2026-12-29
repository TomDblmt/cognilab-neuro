# Cognilab Neuro : reconnaître une erreur dans l'EEG

Quand on appuie sur la mauvaise touche, l'EEG aide-t-il à repérer l'erreur, essai par essai, chez une personne que le modèle n'a jamais vue ?

**Résultat.** Dans une étude externe de 168 participants, ajouter l'EEG au comportement améliore la réussite équilibrée de **8,9 points** (IC 95 % : 7,4 à 10,3). Mais les fausses alertes atteignent **9,8 %**, pour une cible fixée à 5 %. Les seuils de décision se transfèrent donc mal d'une étude à l'autre.

![Écart par personne et fausses alertes dans l'étude externe](figures/validation_externe_168.png)

*À gauche, un point par personne : la fusion fait mieux que le comportement seul chez 140 personnes et moins bien chez 28. À droite, les fausses alertes par personne.*

## Principe

Les participants indiquent le sens d'une flèche centrale malgré ses voisines. Trois sources d'information sont comparées avec le même type de classificateur linéaire (Ridge) :

- **Comportement** : temps de réaction et type d'essai.
- **EEG** : signal prétraité des 500 ms qui suivent l'appui.
- **UBM** : caractéristiques extraites du même signal par Universal Brain Model Tiny, un modèle pré-entraîné de Meta dont les poids restent figés.

La méthode principale fait la moyenne du score comportement et du score UBM (`C + UBM 50/50`).

La **réussite équilibrée** est la moyenne de deux taux : erreurs détectées et bonnes réponses reconnues. Un modèle qui répond toujours « correct » n'obtient que 50 %.

| Étape | Données | Participants | Rôle |
|---|---|---|---|
| Pilote | ERP CORE | 8 | Apprentissage et réglage des seuils |
| Phase 1 | ERP CORE | 32 | Premier test, même étude |
| Phase 2 | ds004883 | 168 | Validation externe : autre équipe, autre casque |

## Résultats

| Méthode | Réussite équilibrée, phase 1 | Réussite équilibrée, phase 2 | AUC, phase 2 | Fausses alertes, phase 2 |
|---|---|---|---|---|
| Comportement seul | 63,4 % | 68,8 % | 0,845 | 6,5 % |
| Comportement + EEG | 83,1 % | 73,0 % | 0,833 | 9,7 % |
| **Comportement + UBM** | **86,0 %** | **77,7 %** | **0,871** | **9,8 %** |

Réussite équilibrée et AUC : moyennes par personne. Fausses alertes : total rapporté à l'ensemble des bonnes réponses.

L'écart de phase 1 (22,7 points) est à lire avec prudence : le seuil du comportement seul y était trop strict, ce qui gonflait le gain. À 5 % de fausses alertes pour chaque méthode, la fusion détecte encore 8,7 points d'erreurs de plus en phase 2 (IC 95 % : 6,4 à 10,9). Cette dernière analyse est exploratoire.

## Limites

- **Écart au protocole.** Deux des 170 candidats ont été exclus avant tout calcul de score, pour un capteur saturé. Le protocole prévoyait de les mettre en attente, pas de les exclure. S'ils avaient eu le pire résultat possible, le gain serait de 7,6 points (IC 95 % : 5,1 à 9,7).
- **Pas de preuve sur le mécanisme.** Les mouvements et les artefacts oculaires peuvent contribuer aux scores. Rien ne montre que le modèle utilise une onde cérébrale précise, ni qu'il mesure la conscience de l'erreur.
- **Hors ligne.** La détection se fait après l'appui, pas en temps réel.
- **Préentraînement d'UBM.** ERP CORE figure dans la liste de jeux publiée par Meta ; ds004883 n'y apparaît pas. Le sous-ensemble utilisé pour la version Tiny n'est pas précisé.
- **Gel local.** Le protocole a été figé par empreinte SHA-256 avant l'évaluation, sans préenregistrement public.
- **Aucun usage médical ou diagnostique.**

## Vérifier les chiffres

Sans télécharger d'EEG, ce script recalcule les gains et leurs intervalles à partir des scores par personne :

```bash
pip install numpy pandas
python verifier_resultats.py
```

## Parcourir le projet

Pour une lecture rapide : [08](notebooks/08_phase1_validation_32.ipynb), [12](notebooks/12_phase2_D_gel_du_protocole.ipynb), puis [14](notebooks/14_phase2_F_evaluation.ipynb).

| Notebooks | Contenu |
|---|---|
| [01](notebooks/01_premier_decodage.ipynb), [02](notebooks/02_potentiels_evoques.ipynb), [03](notebooks/03_decodage_essai_par_essai.ipynb) | Apprentissage : un seul participant, sons et damiers (MNE Sample) |
| [04](notebooks/04_erreurs_pilote.ipynb) | Pilote : détecter les erreurs chez 8 personnes |
| [05](notebooks/05_seuils_fausses_alertes.ipynb), [06](notebooks/06_decodage_temporel.ipynb), [07](notebooks/07_effet_du_centrage.ipynb) | Explorations sur le pilote : seuils, moment du signal, centrage |
| [08](notebooks/08_phase1_validation_32.ipynb) | Phase 1 : modèles figés, puis test sur 32 personnes |
| [09](notebooks/09_phase2_A_preparation.ipynb), [10](notebooks/10_phase2_B_montages.ipynb), [11](notebooks/11_phase2_C_controle_technique.ipynb) | Phase 2 : choix de l'étude, passage d'un casque à l'autre, contrôle technique |
| [12](notebooks/12_phase2_D_gel_du_protocole.ipynb) | Phase 2 : gel du protocole |
| [13](notebooks/13_phase2_E_extraction.ipynb) | Phase 2 : extraction, contrôle qualité, exclusions |
| [14](notebooks/14_phase2_F_evaluation.ipynb) | Phase 2 : évaluation unique et analyses de sensibilité |

- `resultats/` : scores par personne et tableaux de synthèse
- `protocole/` : règles figées, exclusions et écart au protocole
- `MODIFICATIONS.md` : différences avec les notebooks de travail

## Relancer les calculs

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate     macOS ou Linux : source .venv/bin/activate
pip install -r requirements.txt
```

Ouvrir les notebooks depuis le dossier `notebooks/`, dans l'ordre. Les données et les poids d'UBM se téléchargent depuis leurs sources ; ERP CORE seul représente environ 4 Go.

Une relance complète depuis zéro n'a pas été testée. Les notebooks 13 et 14 exigent en plus l'empreinte exacte du protocole figé, qui contient sa date de création : un nouveau gel aura une autre empreinte, à reporter dans la variable `GEL`. D'autres contrôles d'intégrité peuvent aussi bloquer.

## Mon rôle et celui de l'IA

Projet personnel de Tom Dablemont (Master 1 TECH, Université de Bordeaux), né de l'envie d'explorer UBM par la pratique.

**Mes choix :** étudier la détection d'erreurs, tester sur 32 personnes au-delà des 8 du pilote, examiner certaines périodes du signal repérées sur les graphiques, écarter les deux enregistrements au capteur saturé, comparer les méthodes et les phases pour interpréter les résultats.

**L'aide de l'IA :** elle a écrit une grande partie du code et proposé la validation sur une autre étude, que j'ai retenue. Elle m'a aussi aidé pour les interprétations les plus poussées. Le notebook 14, le script de vérification et ce README ont été rédigés avec Claude.

Contact : tom.dablemont@gmail.com

## Sources et licences

- **Code de ce dépôt** : [licence MIT](LICENSE), sauf mention contraire. Elle ne couvre pas les données ni leurs adaptations, qui suivent les licences ci-dessous.
- **ERP CORE** : Kappenman et coll., [NeuroImage, 2021](https://doi.org/10.1016/j.neuroimage.2020.117465). Les adaptations de ces données sont partagées sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **ds004883, version 1.0.1** : Clayson et Larson, [OpenNeuro](https://doi.org/10.18112/openneuro.ds004883.v1.0.1), CC0.
- **MNE Sample** : [documentation MNE](https://mne.tools/stable/documentation/datasets.html#sample).
- **Universal Brain Model** : [code](https://github.com/facebookresearch/universal-brain) et [poids Tiny](https://huggingface.co/facebook/universal-brain-tiny), sous CC BY-NC 4.0 pour les poids.
- Le notebook 01 adapte un tutoriel de Meta sous licence MIT, reproduite à la fin du notebook.

Ce dépôt ne contient ni signaux EEG, ni poids UBM, ni coefficients des classificateurs.
